#!/bin/bash
# Makes Nox.dmg: open it, drag Nox into Applications, done. Runs on GitHub's Mac (dmg.yml) or any Apple silicon Mac.
set -euo pipefail
export MACOSX_DEPLOYMENT_TARGET=14.0
SRC="$(cd "$(dirname "$0")/.." && pwd)"
OUT="${1:-$SRC/dist}"
rm -rf "$OUT"; mkdir -p "$OUT/dmg"
APP="$OUT/dmg/Nox.app"; RES="$APP/Contents/Resources"
mkdir -p "$APP/Contents/MacOS" "$RES/nox/icons" "$RES/bin" "$RES/ollama" "$RES/voice" "$RES/wake"
VERSION=$(sed -n 's/^VERSION = "\(.*\)"/\1/p' "$SRC/nox.py")

release() {   # repo, name pattern, file: the newest release, checked against the sum GitHub has for it
  gh api "repos/$1/releases/latest" --jq ".assets[]|select(.name|test(\"$2\"))|\"\(.browser_download_url) \(.digest)\"" | head -1 > "$OUT/asset"
  read -r url sum < "$OUT/asset"
  echo "$url $sum"
  curl -fL --retry 3 -sS -o "$3" "$url"
  echo "${sum#sha256:}  $3" | shasum -a 256 -c -
}

echo "== Python"
release astral-sh/python-build-standalone '^cpython-3\\.12\\..*-aarch64-apple-darwin-install_only_stripped\\.tar\\.gz$' "$OUT/python.tgz"
tar xzf "$OUT/python.tgz" -C "$RES"
PY="$RES/python/bin/python3.12"
"$PY" -m pip install -q --no-compile rumps pyobjc-framework-Quartz pyobjc-framework-WebKit pyobjc-framework-ApplicationServices pyobjc-framework-AVFoundation psutil segno "nbtlib==2.0.4" "sherpa-onnx>=1.12" cryptography sounddevice \
  numba numpy scipy tiktoken more-itertools tqdm huggingface_hub requests
# the kind for macOS 14, so it works there too, whatever Mac this is made on
"$PY" -m pip install -q --no-compile --no-deps --platform macosx_14_0_arm64 --only-binary=:all: --target "$("$PY" -c 'import site; print(site.getsitepackages()[0])')" mlx mlx-metal
"$PY" -m pip install -q --no-compile --no-deps "mlx-whisper==0.4.3"        # it asks for torch too (300 MB), and never uses it here

echo "== The AI's program and the brightness tool"
release ollama/ollama '^ollama-darwin\\.tgz$' "$OUT/ollama.tgz"
tar xzf "$OUT/ollama.tgz" -C "$RES/ollama"
git clone -q --depth 1 https://github.com/waydabber/m1ddc.git "$OUT/m1ddc"
make -s -C "$OUT/m1ddc"
cp "$OUT/m1ddc/m1ddc" "$RES/bin/"

echo "== His files, ears and voices"
eval "$(grep -E '^\[ "\$SRC" -ef "\$HOME/Nox" \] \|\| cp ' "$SRC/install.sh" | sed 's/^\[[^]]*\] || //; s#"\$HOME/Nox/*"#"$RES/nox/"#')"
cp "$SRC"/icons/*.png "$RES/nox/icons/"
"$PY" -c 'import sys; from huggingface_hub import snapshot_download as d; d("mlx-community/whisper-small-mlx", local_dir=sys.argv[1])' "$RES/whisper"
rm -rf "$RES/whisper/.cache"
for f in kokoro-v1.0.int8.onnx:6e742170d309016e5891a994e1ce1559c702a2ccd0075e67ef7157974f6406cb voices-v1.0.bin:bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d; do
  curl -fL --retry 3 -sS -o "$RES/voice/${f%%:*}" "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/${f%%:*}"
  echo "${f##*:}  $RES/voice/${f%%:*}" | shasum -a 256 -c -
done
EAR=sherpa-onnx-kws-zipformer-gigaspeech-3.3M-2024-01-01
curl -fL --retry 3 -sS -o "$OUT/wake.tar.bz2" "https://github.com/k2-fsa/sherpa-onnx/releases/download/kws-models/$EAR.tar.bz2"
echo "f170013b4716e41b62b9bfd809687c207cef798ef9bc6534d524e17af9b6561a  $OUT/wake.tar.bz2" | shasum -a 256 -c -
tar xjf "$OUT/wake.tar.bz2" -C "$OUT"
mv "$OUT/$EAR"/*.int8.onnx "$OUT/$EAR/tokens.txt" "$RES/wake/"

echo "== Nox.app $VERSION"
sed "s#<string>1</string>#<string>$VERSION</string>#" "$SRC/app/Info.plist" > "$APP/Contents/Info.plist"
plutil -insert CFBundleShortVersionString -string "$VERSION" "$APP/Contents/Info.plist"
plutil -insert LSMinimumSystemVersion -string "$MACOSX_DEPLOYMENT_TARGET" "$APP/Contents/Info.plist"
cp "$SRC/app/setup.py" "$SRC/COPYRIGHT.md" "$RES/"
LIB="$RES/python/lib/libpython3.12.dylib"
install_name_tool -id @rpath/libpython3.12.dylib "$LIB" && codesign --force -s - "$LIB"
clang -O2 -o "$APP/Contents/MacOS/nox" "$SRC/app/launcher.c" "$LIB" -Wl,-rpath,@executable_path/../Resources/python/lib
SET="$OUT/nox.iconset"; mkdir -p "$SET"
for size in 16 32 128 256 512; do
  sips -z $size $size "$SRC/icons/app.png" --out "$SET/icon_${size}x${size}.png" >/dev/null
  sips -z $((size * 2)) $((size * 2)) "$SRC/icons/app.png" --out "$SET/icon_${size}x${size}@2x.png" >/dev/null
done
iconutil -c icns "$SET" -o "$RES/nox.icns"
find "$RES/python" -name __pycache__ -type d -prune -exec rm -rf {} +
"$PY" -B -m compileall -q -f --invalidation-mode unchecked-hash "$RES/python/lib/python3.12" >/dev/null || true   # so Python never writes inside the signed app
codesign --force --deep -s - "$APP"
codesign --verify --deep "$APP"

echo "== Nox.dmg"
ln -s /Applications "$OUT/dmg/Applications"
cp "$SRC/app/Read me first.txt" "$OUT/dmg/"
du -sh "$APP"; du -sh "$RES"/*
hdiutil create -quiet -volname Nox -srcfolder "$OUT/dmg" -format ULMO "$OUT/Nox.dmg"
ls -lh "$OUT/Nox.dmg"
