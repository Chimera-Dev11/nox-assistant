"""Runs each time the downloaded Nox.app opens, before Nox does. Puts his files in ~/Nox and clears away an older Nox.
Your settings and everything else he saved in ~/Nox are left alone."""
import os
import plistlib
import shutil
import subprocess
import sys
from pathlib import Path

RES = Path(__file__).resolve().parent
APP = RES.parent.parent
NOX = Path.home() / "Nox"
VENV = NOX / "venv"


def tell(words, wait=True):
    cmd = ["osascript", "-e", "on run a", "-e", 'display dialog (item 1 of a) with title "Nox" buttons {"OK"} default button 1' + ("" if wait else " giving up after 30"), "-e", "end run", words]
    p = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if wait:
        p.wait()
    return p


def files():
    """His own files, fresh from the app. The big models stay in the app, with a link to them."""
    NOX.mkdir(exist_ok=True)
    shutil.copytree(RES / "nox", NOX, dirs_exist_ok=True)
    for name in ("whisper", "voice", "wake"):
        spot = NOX / name
        if spot.is_symlink():
            spot.unlink()
        if not spot.exists():
            spot.symlink_to(RES / name)


def python():
    """~/Nox/venv, made with the Python in this app. Things he adds later, like yt-dlp, go there and not in the app."""
    home, cfg = RES / "python/bin", VENV / "pyvenv.cfg"
    if not (cfg.exists() and f"home = {home}\n" in cfg.read_text() and (VENV / "bin/python").exists()):
        subprocess.run([sys.executable, "-m", "venv", "--clear", "--without-pip", "--system-site-packages", str(VENV)], check=True)
    if not list(VENV.glob("lib/python*/site-packages/kokoro_onnx")):
        # The voice uses eSpeak NG, which has its own license (GPL), so it's downloaded and isn't part of the app
        note = tell("Getting Nox's voice ready. This takes about a minute the first time.", wait=False)
        done = subprocess.run([str(VENV / "bin/python"), "-m", "pip", "install", "-q", "--disable-pip-version-check", "kokoro-onnx==0.6.1"], timeout=600).returncode == 0
        note.terminate()
        if not done:
            tell("Nox couldn't download his voice, so he'll use the Mac's voice for now. He tries again the next time you open him.")


def older():
    """The Nox that install.sh made goes to the Trash, so there's only one."""
    old = Path.home() / "Applications/Nox.app"
    if not old.exists() or old.resolve() == APP:
        return
    with open(old / "Contents/Info.plist", "rb") as f:
        if plistlib.load(f).get("CFBundleIdentifier") != "local.nox.voice":
            return
    from Foundation import NSURL, NSFileManager
    if not NSFileManager.defaultManager().trashItemAtURL_resultingItemURL_error_(NSURL.fileURLWithPath_(str(old)), None, None)[0]:
        tell("There's an older Nox in the Applications folder inside your home folder. You can move that one to the Trash.")


def main():
    if str(APP).startswith("/Volumes/") or "/AppTranslocation/" in str(APP):
        tell("Drag Nox into Applications first, then open him from there.")
        return 1
    subprocess.run(["pkill", "-f", f"{NOX}/nox.py"])                     # an older Nox that's still on
    files()
    try:
        python()
    except (OSError, subprocess.SubprocessError) as e:
        if not (VENV / "bin/python").exists():
            tell(f"Nox couldn't get ready: {e}")
            return 1
    try:
        older()
    except Exception as e:                                              # never a reason not to start
        print("older Nox:", e)
    return 0


if __name__ == "__main__":
    os.chdir("/")
    sys.exit(main())
