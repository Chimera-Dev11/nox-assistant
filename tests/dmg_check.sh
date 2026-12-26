#!/bin/bash
# Installs Nox.dmg on a real Mac the way a person would, over an older Nox, and checks what the Mac calls him.
set -uo pipefail
bad=0; mkdir -p shots
check() { if eval "$2"; then echo "ok    $1"; else echo "FAIL  $1"; bad=1; fi; }
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OLD="$HOME/Applications/Nox.app"
mkdir -p "$OLD/Contents/MacOS" "$HOME/Nox/venv/bin"; cp "$ROOT/app/Info.plist" "$OLD/Contents/"; printf '#!/bin/bash\n' > "$OLD/Contents/MacOS/nox"
echo '{"name": "Tester"}' > "$HOME/Nox/about.json"
cp "$HOME/Nox/about.json" /tmp/about.json
echo "home = /opt/homebrew/opt/python@3.12/bin" > "$HOME/Nox/venv/pyvenv.cfg"

hdiutil attach -quiet -nobrowse -mountpoint /tmp/noxdmg "$1"
ls -la /tmp/noxdmg
cp -R /tmp/noxdmg/Nox.app /Applications/ && hdiutil detach -quiet /tmp/noxdmg
open /Applications/Nox.app
for i in $(seq 60); do sleep 3; pgrep -f "Nox.app/Contents/MacOS/nox" >/dev/null && [ -d "$HOME/Nox/venv" ] && ls "$HOME"/Nox/venv/lib/python3.12/site-packages/kokoro_onnx >/dev/null 2>&1 && [ -f "$HOME/Nox/.lock" ] && break; done
echo "ready after $((i * 3))s"; sleep 12
screencapture -x shots/open.png
lsappinfo list | grep -i -A3 '"nox"\|python' | head -20
check "the Mac calls him Nox" "lsappinfo list | grep -q '\"Nox\"'"
check "nothing is called Python" "! lsappinfo list | grep -q '\"Python\"'"
check "he's running" "pgrep -f 'Applications/Nox.app/Contents/MacOS/nox' >/dev/null"
check "the older Nox is gone" "[ ! -e '$OLD' ]"
check "what he saved is still there" "[ -s '$HOME/Nox/about.json' ]"
export NUMBA_CACHE_DIR="$HOME/Nox/venv/cache"            # the starter sets this too
PY="$HOME/Nox/venv/bin/python"; B=/Applications/Nox.app/Contents/Resources
check "everything loads" "'$PY' -c 'import mlx_whisper, sounddevice, kokoro_onnx, sherpa_onnx, rumps, WebKit, AVFoundation, nbtlib, segno, cryptography, psutil'"
check "the AI's program runs" "'$B/ollama/ollama' --version"
check "the brightness tool runs" "'$B/bin/m1ddc' 2>&1 | grep -qi 'usage\|display\|m1ddc'"
say -o /tmp/s.aiff "Open Discord and Spotify."; afconvert -f WAVE -d LEI16@16000 -c 1 /tmp/s.aiff /tmp/s.wav
cat > /tmp/hear.py <<'PY'
import sys, wave, pathlib, numpy as np
import mlx.core as mx, mlx_whisper
nox = pathlib.Path.home() / "Nox"
sys.path.insert(0, str(nox))
w = wave.open("/tmp/s.wav"); x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype("f4") / 32768
t = mlx_whisper.transcribe(x, path_or_hf_repo=str(nox / "whisper"), language="en")["text"]
print("heard:", t)
from kokoro_onnx import Kokoro
a, r = Kokoro(str(nox / "voice/kokoro-v1.0.int8.onnx"), str(nox / "voice/voices-v1.0.bin")).create("Hello, I'm Nox.", voice="bf_emma")
print("spoke:", len(a) / r, "seconds")
assert "Discord" in t and len(a) > r / 2
PY
check "he hears and speaks" "'$PY' /tmp/hear.py"
check "the app is still in one piece" "codesign --verify --deep --verbose=4 /Applications/Nox.app 2>&1 | tee /tmp/seal | grep -q 'valid on disk'"
grep -i "added\|modified\|missing" /tmp/seal | head
pkill -f "Nox.app/Contents/MacOS/nox"; sleep 2
start=$(date +%s); open /Applications/Nox.app; for i in $(seq 40); do sleep .5; lsappinfo list | grep -q '"Nox"' && break; done
sleep 5; echo "second open: $(($(date +%s) - start - 5))s"
check "he opens a second time" "pgrep -f 'Applications/Nox.app/Contents/MacOS/nox' >/dev/null"
pkill -f "Nox.app/Contents/MacOS/nox"
# he updates himself: the same .dmg as if it were a new version, then a broken one
cat > /tmp/update.py <<'PY'
import hashlib, pathlib, plistlib, subprocess, sys, os
home = pathlib.Path.home() / "Nox"
sys.path.insert(0, str(home))
import updates
dmg = pathlib.Path(sys.argv[1]).resolve()
v = plistlib.loads((updates.APP / "Contents/Info.plist").read_bytes())["CFBundleShortVersionString"]
u = updates.Updates("0.0.1", home / "update", lambda: subprocess.run(["pkill", "-f", "Nox.app/Contents/MacOS/nox"]), RuntimeError)
if len(sys.argv) > 2:                                   # a new version that can't start
    real = u.unpack
    def unpack(new):
        app = real(new)
        (app / "Contents/MacOS/nox").write_text("#!/bin/bash\nexit 1\n")
        return app
    u.unpack = unpack
u.run({"version": v, "url": dmg.as_uri(), "size": dmg.stat().st_size, "sha": hashlib.sha256(dmg.read_bytes()).hexdigest()})
print("state:", u.state())
PY
open /Applications/Nox.app; sleep 5; touch /Applications/Nox.app/old-one; before=$(stat -f %i /Applications/Nox.app)
"$PY" /tmp/update.py "$1"; sleep 32; cat "$HOME/Nox/update.log"
check "the update put the new app in" "[ $before != \$(stat -f %i /Applications/Nox.app) ] && [ ! -e /Applications/Nox.app/old-one ]"
check "and opened him, and cleaned up" "pgrep -f 'Applications/Nox.app/Contents/MacOS/nox' >/dev/null && [ ! -e '$HOME/Nox/update' ]"
check "what he saved is still there after it" "[ -s '$HOME/Nox/about.json' ]"
before=$(stat -f %i /Applications/Nox.app)
"$PY" /tmp/update.py "$1" broken; sleep 35; cat "$HOME/Nox/update.log"
check "a broken update goes back to the old one" "[ $before = \$(stat -f %i /Applications/Nox.app) ] && pgrep -f 'Applications/Nox.app/Contents/MacOS/nox' >/dev/null"
pkill -f "Nox.app/Contents/MacOS/nox"
# the same starter with Homebrew's Python, the way install.sh makes it
brew list python@3.12 >/dev/null 2>&1 || brew install -q python@3.12 >/dev/null 2>&1
if P="$(brew --prefix python@3.12 2>/dev/null)/Frameworks/Python.framework/Versions/3.12/Python" && [ -f "$P" ]; then
  check "install.sh's starter builds" "clang -O2 -o /tmp/nox '$ROOT/app/launcher.c' '$P'"
  T=$(mktemp -d); mkdir -p "$T/Nox"; "$(brew --prefix python@3.12)/bin/python3.12" -m venv "$T/Nox/venv"
  echo 'import sys; print(sys.executable, sys.prefix)' > "$T/Nox/nox.py"
  check "and uses his own Python folder" "HOME='$T' /tmp/nox | tee /dev/stderr | grep -q 'Nox/venv/bin/python .*Nox/venv'"
fi
exit $bad
