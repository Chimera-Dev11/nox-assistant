#!/bin/bash
# Installs Nox into ~/Nox and ~/Applications/Nox.app
set -euo pipefail

echo "This is the PREVIEW version of Nox. It has ideas that aren't fully tested, so things can break."
echo "It replaces the normal Nox on this Mac. Your settings and notes stay."
read -r -p "Type yes to install it: " answer
[ "$answer" = "yes" ] || { echo "Nothing was installed."; exit 1; }
SRC="$(cd "$(dirname "$0")" && pwd)"
[ "$(uname -sm)" = "Darwin arm64" ] || { echo "Nox needs an Apple silicon Mac."; exit 1; }
BREW=$(command -v brew || echo /opt/homebrew/bin/brew)
[ -x "$BREW" ] || { echo "Install Homebrew first from https://brew.sh, then run this again."; exit 1; }
eval "$("$BREW" shellenv)"

echo "== Installing Python and Ollama"
brew list python@3.12 >/dev/null 2>&1 || brew install python@3.12
command -v ollama >/dev/null || brew install ollama
command -v m1ddc >/dev/null || brew install m1ddc || echo "Skipped m1ddc. Nox can still change the brightness of Apple screens."

mkdir -p "$HOME/Nox" "$HOME/Applications"
# Macs ignore capitals in folder names, so a clone at ~/nox IS ~/Nox: nothing to copy then
[ "$SRC" -ef "$HOME/Nox" ] || cp "$SRC/nox.py" "$SRC/builds.py" "$SRC/homes.py" "$SRC/coach.py" "$SRC/ears.py" "$SRC/study.py" "$SRC/taught.json" "$SRC/farms.py" "$SRC/ui.html" "$SRC/lock.html" "$SRC/drop.html" "$SRC/tab.html" "$SRC/words.json" "$SRC/moon.js" "$SRC/widgets.js" "$SRC/moon3d.js" "$SRC/verses.txt" "$SRC/extra.js" "$SRC/premade.json" "$SRC/pair.html" "$SRC/icon.png" "$SRC/guard.bin" "$SRC/guard2.bin" "$SRC/nox-helper.jar" "$HOME/Nox/"
[ "$SRC" -ef "$HOME/Nox" ] || { mkdir -p "$HOME/Nox/icons"; cp "$SRC"/icons/*.png "$HOME/Nox/icons/"; }
cd "$HOME/Nox"

echo "== Installing Python packages"
[ -x venv/bin/python ] || "$(brew --prefix python@3.12)/bin/python3.12" -m venv venv
venv/bin/pip install -q --upgrade pip
venv/bin/pip install -q "mlx-whisper==0.4.3" sounddevice rumps pyobjc-framework-Quartz pyobjc-framework-WebKit pyobjc-framework-ApplicationServices pyobjc-framework-AVFoundation psutil segno "nbtlib==2.0.4" "kokoro-onnx==0.6.1" "sherpa-onnx>=1.12" cryptography

echo "== Downloading the speech model"
venv/bin/python -c 'from huggingface_hub import snapshot_download as d; d("mlx-community/whisper-small-mlx", local_dir="whisper")'

echo "== Downloading the natural voices (120 MB)"
mkdir -p voice
voice_file() {   # name, sha256: skips what's already there, and never keeps a broken download
  echo "$2  voice/$1" | shasum -a 256 -c - >/dev/null 2>&1 && return 0
  curl -fL --retry 3 -sS -o "voice/$1.part" "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$1" \
    && echo "$2  voice/$1.part" | shasum -a 256 -c - >/dev/null && mv "voice/$1.part" "voice/$1"
}
voice_file kokoro-v1.0.int8.onnx 6e742170d309016e5891a994e1ce1559c702a2ccd0075e67ef7157974f6406cb \
  && voice_file voices-v1.0.bin bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d \
  || { rm -f voice/*.part; echo "The voices didn't download. Nox will use the Mac's voice. Run this again later to get them."; }

echo "== Downloading the tiny ear that knows his name (17 MB)"
if [ ! -f wake/tokens.txt ]; then
  EAR=sherpa-onnx-kws-zipformer-gigaspeech-3.3M-2024-01-01
  curl -fL --retry 3 -sS -o wake.tar.bz2 "https://github.com/k2-fsa/sherpa-onnx/releases/download/kws-models/$EAR.tar.bz2" \
    && echo "f170013b4716e41b62b9bfd809687c207cef798ef9bc6534d524e17af9b6561a  wake.tar.bz2" | shasum -a 256 -c - >/dev/null \
    && tar xjf wake.tar.bz2 && mkdir -p wake && mv "$EAR"/*.int8.onnx wake/ && mv "$EAR/tokens.txt" wake/ \
    || echo "The tiny ear didn't download. Nox works, but you can't wake him by name. Run this again later to get it."
  rm -rf wake.tar.bz2 "$EAR"
fi

# The AI is picked in the hello screen, and Nox downloads it there with a bar that shows how far it is

pkill -f "$HOME/Nox/nox.py" 2>/dev/null || true   # close an older Nox before updating
sleep 1
echo "== Making Nox.app"
APP="$HOME/Applications/Nox.app"
mkdir -p "$APP/Contents/MacOS"
cat > "$APP/Contents/Info.plist" <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>CFBundleName</key><string>Nox</string>
<key>CFBundleIdentifier</key><string>local.nox.voice</string>
<key>CFBundleExecutable</key><string>nox</string>
<key>CFBundlePackageType</key><string>APPL</string>
<key>CFBundleIconFile</key><string>nox</string>
<key>CFBundleVersion</key><string>1</string>
<key>LSUIElement</key><true/>
<key>NSMicrophoneUsageDescription</key><string>Nox listens for "hey Nox". Audio stays on this Mac.</string>
<key>NSAppleEventsUsageDescription</key><string>Nox plays your music and closes apps when you ask it to.</string>
<key>NSDownloadsFolderUsageDescription</key><string>You asked Nox about a file. He looks at the names here to find it.</string>
<key>NSDesktopFolderUsageDescription</key><string>You asked Nox about a file. He looks at the names here to find it.</string>
<key>NSDocumentsFolderUsageDescription</key><string>You asked Nox about a file. He looks at the names here to find it.</string>
</dict></plist>
PLIST
cat > "$APP/Contents/MacOS/nox" <<'RUN'
#!/bin/bash
exec "$HOME/Nox/venv/bin/python" "$HOME/Nox/nox.py"
RUN
chmod +x "$APP/Contents/MacOS/nox"
SET="$(mktemp -d)/nox.iconset"
mkdir -p "$SET" "$APP/Contents/Resources"
for size in 16 32 128 256 512; do
  sips -z $size $size icons/app.png --out "$SET/icon_${size}x${size}.png" >/dev/null
  sips -z $((size * 2)) $((size * 2)) icons/app.png --out "$SET/icon_${size}x${size}@2x.png" >/dev/null
done
iconutil -c icns "$SET" -o "$APP/Contents/Resources/nox.icns"
touch "$APP"
codesign --force -s - "$APP" 2>/dev/null || true

open "$APP"
echo
echo "Done. Look for Nox in the menu bar, and allow the microphone when asked."
echo "If the mic never works, quit Nox and run:  ~/Nox/venv/bin/python ~/Nox/nox.py"
