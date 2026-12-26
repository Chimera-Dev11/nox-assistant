"""Nox updates himself: gets the newest Nox.dmg from his GitHub page, checks it, and swaps the app. Your files in ~/Nox stay.
He only looks when you ask, or when you open Settings. GitHub sees that somebody asked, and nothing about you."""
import hashlib
import json
import os
import plistlib
import re
import shutil
import subprocess
import threading
import urllib.error
import urllib.request
from pathlib import Path

REPO = "Chimera-Dev11/nox-assistant"
NEWEST = f"https://api.github.com/repos/{REPO}/releases/latest"
FROM = f"https://github.com/{REPO}/releases/download/"
APP = Path("/Applications/Nox.app")
ROOM = 5_000_000_000                         # the download, the new app, and the old one until the new one runs

# Runs after Nox closes. The old app stays until the new one has run for 20 seconds, and comes back if it doesn't
SWAP = r"""
for i in $(seq 100); do kill -0 "$1" 2>/dev/null || break; sleep .2; done
kill -0 "$1" 2>/dev/null && exit 1
up() { pgrep -f "$2/Contents/MacOS/nox" >/dev/null; }
rm -rf "$4/old.app"
if [ -e "$2" ]; then mv "$2" "$4/old.app" || { open "$2"; open "$4/Nox.dmg"; exit 1; }; fi
if mv "$3" "$2"; then
  open "$2"
  sleep 20
  if up "$@"; then rm -rf "$4"; exit 0; fi
fi
rm -rf "$2"
[ -e "$4/old.app" ] && mv "$4/old.app" "$2"
echo "The new version didn't open, so I went back to the one you had" > "$4/problem"
if [ -e "$2" ]; then open "$2"; elif [ -e "$HOME/Applications/Nox.app" ]; then open "$HOME/Applications/Nox.app"; fi
exit 1
"""


def number(version):
    """"v0.62.0" -> (0, 62, 0), or None for anything else."""
    m = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)", version or "")
    return tuple(map(int, m.groups())) if m else None


def pick(release, now):
    """The part of GitHub's answer he needs, or None when there's nothing newer."""
    new = number(release.get("tag_name"))
    if not new or not number(now) or new <= number(now) or release.get("draft") or release.get("prerelease"):
        return None
    for a in release.get("assets", []):
        sha = re.fullmatch(r"sha256:([0-9a-f]{64})", a.get("digest") or "")
        if a.get("name") == "Nox.dmg" and sha and str(a.get("browser_download_url", "")).startswith(FROM):
            return {"version": ".".join(map(str, new)), "url": a["browser_download_url"], "size": int(a["size"]), "sha": sha[1]}
    return None


class Updates:
    def __init__(self, version, folder, close, error):
        self.now, self.folder, self.close, self.error = version, Path(folder), close, error
        self.lock, self.found, self.step, self.percent, self.problem, self.cancel = threading.Lock(), None, "", 0, "", False
        note = self.folder / "problem"
        if note.exists():
            self.problem = note.read_text().strip()
            shutil.rmtree(self.folder, ignore_errors=True)

    def state(self):
        return {"now": self.now, "new": self.found and self.found["version"], "size": self.found and self.found["size"], "step": self.step, "percent": self.percent, "problem": self.problem}

    def get(self, url, seconds=20):
        return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": f"Nox/{self.now}"}), timeout=seconds)

    def look(self):
        if self.step:
            return self.state()
        if not number(self.now):
            raise self.error("This is the version with your own model. Update it with git pull and ./install.sh")
        try:
            with self.get(NEWEST, 8) as r:
                self.found = pick(json.load(r), self.now)
        except urllib.error.HTTPError as e:
            if e.code != 404:                        # 404: nothing is out yet
                raise self.error("GitHub isn't answering right now. Try again later")
            self.found = None
        except (OSError, ValueError):
            raise self.error("I can't reach GitHub. Is the Mac online?")
        return self.state()

    def start(self):
        with self.lock:
            if self.step:
                return self.state()
            if not self.found:
                raise self.error("You already have the newest Nox")
            if shutil.disk_usage(self.folder.parent).free < ROOM:
                raise self.error("I need 5 GB of free space to update. Empty the Trash, then try again")
            self.step, self.percent, self.problem, self.cancel = "Downloading", 0, "", False
        threading.Thread(target=self.run, args=(self.found,), daemon=True).start()
        return self.state()

    def stop(self):
        self.cancel = True

    def run(self, new):
        try:
            shutil.rmtree(self.folder, ignore_errors=True)
            self.folder.mkdir(parents=True)
            if not self.download(new):
                shutil.rmtree(self.folder, ignore_errors=True)
                self.step = ""
                return
            self.step = "Checking it"
            app = self.unpack(new)
            self.step = "Restarting"
            self.swap(app)
            self.close()
        except (OSError, ValueError, subprocess.SubprocessError) as e:
            print("update:", repr(e), flush=True)
            self.step, self.problem = "", str(e) if isinstance(e, ValueError) else "The update stopped. Nothing changed, so you can try again"
            shutil.rmtree(self.folder, ignore_errors=True)

    def download(self, new):
        sha, got = hashlib.sha256(), 0
        with self.get(new["url"]) as r, open(self.folder / "Nox.dmg", "wb") as f:
            while part := r.read(1 << 20):
                if self.cancel:
                    return False
                f.write(part)
                sha.update(part)
                got += len(part)
                if got > new["size"]:
                    break
                self.percent = got * 100 // new["size"]
        if got != new["size"] or sha.hexdigest() != new["sha"]:
            raise ValueError("The download came out wrong, so I deleted it. Try again")
        return True

    def unpack(self, new):
        """The new app, copied out of the .dmg and checked."""
        disk, app = self.folder / "disk", self.folder / "Nox.app"
        subprocess.run(["hdiutil", "attach", "-quiet", "-nobrowse", "-readonly", "-mountpoint", str(disk), str(self.folder / "Nox.dmg")], check=True, timeout=300)
        try:
            subprocess.run(["ditto", str(disk / "Nox.app"), str(app)], check=True, timeout=600)
        finally:
            subprocess.run(["hdiutil", "detach", "-quiet", "-force", str(disk)], timeout=60)
        with open(app / "Contents/Info.plist", "rb") as f:
            info = plistlib.load(f)
        if info.get("CFBundleIdentifier") != "local.nox.voice" or info.get("CFBundleShortVersionString") != new["version"]:
            raise ValueError("That download isn't the Nox I asked for, so I didn't use it")
        subprocess.run(["codesign", "--verify", "--deep", "--strict", str(app)], check=True, timeout=300)
        return app

    def swap(self, app):
        with open(self.folder.parent / "update.log", "w") as log:
            subprocess.Popen(["/bin/bash", "-c", SWAP, "nox-update", str(os.getpid()), str(APP), str(app), str(self.folder)],
                             start_new_session=True, stdin=subprocess.DEVNULL, stdout=log, stderr=log)
