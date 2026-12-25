"""Runs the real app on a real Mac and pokes every Mac-only part. Used by GitHub Actions.

    python tests/mac_smoke.py shots/

It uses a throwaway data folder and doesn't start the microphone or the language model."""
import os
import shutil
import subprocess
import sys
import re
import tempfile
import threading
import time
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOME = Path(tempfile.mkdtemp())
shutil.copytree(ROOT / "icons", HOME / "icons")
copied = next(l for l in (ROOT / "install.sh").read_text().split("\n") if "$SRC/nox.py" in l and "cp " in l)      # the same files as the installer
for f in re.findall(r'\$SRC/([\w.-]+\.\w+)"', copied):
    shutil.copy(ROOT / f, HOME / f)
sys.path.insert(0, str(HOME))
from PyObjCTools import AppHelper  # noqa: E402
import nox  # noqa: E402

SHOTS = Path(sys.argv[1] if len(sys.argv) > 1 else "shots").resolve()
SHOTS.mkdir(exist_ok=True)
failed, app = [], {}


def check(name, good, detail=""):
    print(("ok    " if good else "FAIL  ") + name, detail, flush=True)
    if not good:
        failed.append(name)


def shot(name):
    subprocess.run(["screencapture", "-x", str(SHOTS / f"{name}.png")], timeout=20)


def pixels(name):
    """The screenshot as an array of red, green, blue."""
    import numpy as np
    from PIL import Image
    return np.asarray(Image.open(SHOTS / f"{name}.png").convert("RGB")).astype(int)


def near(a, color, slack=26):
    """How much of the picture is about this color, from 0 to 1."""
    return float((abs(a - color).max(axis=-1) < slack).mean())


def pretend_discord():
    """Builds FakeDiscord.swift into ~/Applications/Discord.app."""
    box = Path.home() / "Applications/Discord.app/Contents"
    (box / "MacOS").mkdir(parents=True, exist_ok=True)
    (box / "Info.plist").write_text("""<?xml version="1.0" encoding="UTF-8"?><plist version="1.0"><dict>
<key>CFBundleName</key><string>Discord</string><key>CFBundleExecutable</key><string>Discord</string>
<key>CFBundleIdentifier</key><string>test.fake.discord</string><key>CFBundlePackageType</key><string>APPL</string>
</dict></plist>""")
    subprocess.run(["swiftc", "-o", str(box / "MacOS/Discord"), str(ROOT / "tests/FakeDiscord.swift")], check=True)


def use_apps(n):
    """Find a friend, read, write, click. Needs the Accessibility permission, which test Macs may not give."""
    import ApplicationServices
    if not ApplicationServices.AXIsProcessTrusted():
        print("skip  using apps: this Mac hasn't given the Accessibility permission", flush=True)
        return
    apps, seen = nox.installed_apps(), []
    nox.write_message = lambda who, gist, lines: seen.extend(lines) or f"hey, {gist}"
    nox.ask_model = lambda *a: [dict(x) for x in todo]
    said = lambda: nox.read_history()["rows"][0]["did"]     # noqa: E731

    def run(text, *actions):
        nonlocal todo
        todo = list(actions)
        n.ui_command(text)
        time.sleep(1)
        end = time.time() + 40
        while n.jobs and time.time() < end:
            time.sleep(0.2)
        time.sleep(0.3)
        return said()

    todo = []
    got = run("zz message", {"type": "message", "target": "Marco", "text": "it works"})
    check("Discord: finds Marco and writes a draft", bool(nox.PENDING.now) and "it works" in nox.PENDING.now["body"], got)
    check("Discord: reads the chat first", any("new app" in x for x in seen), str(seen[-4:]))
    chat = nox.Discord(apps)
    check("Discord: nothing is sent yet", not any("SENT" in x for x in chat.lines()))
    shot("6-discord")
    check("Discord: sends after a yes", run("send it").startswith("Sent it to"), said())
    check("Discord: the message arrived whole", any("SENT hey, it works" in x for x in chat.lines()), str(chat.lines()[-2:]))
    got = run("zz message", {"type": "message", "target": "Nobody", "text": "hi"})
    check("Discord: won't guess at a stranger", "couldn't open" in got, got)
    check("clicks a button by name", run("click the mute button in Discord", {"type": "click", "target": "mute button", "text": "Discord"}) == "Clicked Mute", said())
    got = run("click send friend request in Discord", {"type": "click", "target": "send friend request", "text": "Discord"})
    check("risky buttons ask first", got.endswith("?") and nox.PENDING.get() is not None, got)
    n.ui_confirm(False)
    subprocess.run(["pkill", "-x", "Discord"])


# catch the pieces as main() makes them, and leave the heavy models out
make = nox.Nox.__init__


def remember(self):
    make(self)
    app["nox"], self.calls = self, []
    real = self.call
    self.call = lambda m: (self.calls.append(m), real(m))[1]


nox.Nox.__init__ = remember
nox.Engine.on = lambda self: (setattr(self, "wanted", True), self.events.put({"state": "on", "problem": ""}))
nox.Engine._stop = lambda self, why: self.events.put({"state": "off", "problem": why})
for name in ("Overlay", "Rain", "Bubble", "DeskMoon"):
    def wrap(cls=getattr(nox, name), name=name):
        first = cls.__init__

        def init(self, *more):
            first(self, *more)
            app[name] = self
        cls.__init__ = init
    wrap()
shield_maker = nox.make_shield
window_maker = nox.make_window
nox.make_window = lambda n: app.setdefault("window", window_maker(n))
drop_maker = nox.make_drop
nox.make_drop = lambda n: app.setdefault("drop", drop_maker(n))
nox.make_shield = lambda lock: app.setdefault("shield", shield_maker(lock))


def poke():
    try:
        time.sleep(8)
        n = app["nox"]
        check("window opens and its page talks to Nox", any('"state"' in m for m in n.calls), f"{len(n.calls)} messages")
        idle, quiet = n.idle(), nox.nobody_here()
        check("he can tell if somebody's here", isinstance(idle, float) and idle >= 0 and quiet in (True, False), f"{idle:.0f}s since the last key or click, nothing playing: {quiet}")
        check("widgets load", any('"widgets"' in m for m in n.calls))
        shot("0-hello")
        page = app["window"].view
        AppHelper.callAfter(lambda: page.evaluateJavaScript_completionHandler_("document.querySelector('#hello .foot .quiet').click()", None))
        time.sleep(2.5)
        check("the hello screen can be skipped", nox.load_settings()["welcomed"])
        AppHelper.callAfter(lambda: page.evaluateJavaScript_completionHandler_("open('Apps')", None))      # the page with every app on it
        time.sleep(3)
        check("icons reach the page", any('"app_icons"' in m for m in n.calls))
        AppHelper.callAfter(lambda: page.evaluateJavaScript_completionHandler_("open('Home')", None))
        time.sleep(1.5)
        shot("1-window")

        n.ui_command("open Calculator")
        time.sleep(0.6)
        check("glow and moon cursor show", app["Overlay"].shown)
        shot("2-glow")
        time.sleep(4)
        row = nox.read_history()["rows"][0]
        check("opens an app", row["ok"] and row["did"] == "Opened Calculator", row["did"])
        check("glow goes away", not app["Overlay"].shown)
        n.ui_command("close Calculator")
        time.sleep(4)
        print("      close said:", nox.read_history()["rows"][0]["did"], flush=True)

        use_apps(n)
        n.ui_stop()
        time.sleep(0.9)
        check("rain falls", bool(app["Rain"].panels))
        shot("3-rain")
        time.sleep(2.5)
        check("rain stops", not app["Rain"].panels)

        n.lock_screen.set_code("2468", "")
        n.privacy()
        time.sleep(3)
        check("lock covers every screen", bool(app["shield"].windows))
        shot("4-lock")
        for k in "1111":
            n.lock_screen.press(k)
        check("wrong code stays locked", n.lock_screen.on)
        for k in "2468":
            n.lock_screen.press(k)
        time.sleep(1)
        check("right code unlocks", not n.lock_screen.on and not app["shield"].windows)

        found = nox.voices()
        check("speech voices listed", len(found) > 2, str([v["name"] for v in found[:4]]))
        n.voice.speak("Hey, I'm Nox")
        time.sleep(0.4)
        check("speech runs", n.voice.talking and n.voice.proc is not None)
        n.voice.stop()

        check("open apps can be saved as a mode", isinstance(nox.open_apps(), list), str(nox.open_apps()))
        n.want_passwords("save", "Roblox")
        time.sleep(2.5)
        check("password panel slides down and asks", app["drop"].panel is not None and any('"drop"' in m for m in n.calls))
        shot("7-password-panel")
        n.ui_drop_close()
        time.sleep(1)
        check("password panel goes away", app["drop"].panel is None)
        check("the Keychain keeps a key", len(nox.mac_key(make=True) or b"") == 32 and nox.mac_key() == nox.mac_key(make=True))
        nox.copy_secret("test")
        check("copying works", subprocess.run(["pbpaste"], capture_output=True, text=True).stdout == "test")

        icons = n.ui_app_icons(["Calculator", "Safari", "Notes"])
        check("real app icons", len(icons) == 3 and all(len(v) > 1500 for v in icons.values()), str({k: len(v) for k, v in icons.items()}))
        check("lists every app", len(n.ui_apps()) > 20, str(len(n.ui_apps())))
        check("mac stats", nox.mac_stats()["ram"] > 0)
        check("music check doesn't hang", isinstance(nox.now_playing(), dict), str(nox.now_playing()))
        check("file search runs", nox.find_file("zzqqxx") is None)
        n.remote_pair = n.ui_remote_pair()
        check("remote makes a QR code", n.remote_pair["picture"].startswith("data:image/svg"), str(n.remote_pair["addresses"]))
        n.ui_remote_on(False)
        n.ui_toggle()
        time.sleep(3)
        check("moon turns Nox off", n.state == "off")
        shot("5-off")
        import Quartz
        check("keyboard watching works", isinstance(Quartz.CGEventSourceFlagsState(1), int))
    except Exception:
        traceback.print_exc()
        failed.append("the test itself crashed")
    try:
        one, glow, rain, lock, off = (pixels(n) for n in ("1-window", "2-glow", "3-rain", "4-lock", "5-off"))
        print("      screen", one.shape, "colors", [round(near(one, c), 3) for c in ((29, 36, 80), (22, 27, 64), (246, 231, 180))])
        check("picture: window is drawn", near(one, (246, 231, 180)) > 0.02)
        side = glow[glow.shape[0] // 3:glow.shape[0] // 2, :6]
        check("picture: screen edge glows", side[..., 0].mean() > side[..., 2].mean() + 15, str(side.mean(axis=(0, 1)).round()))
        check("picture: rain darkens the screen", rain.mean() < one.mean() - 8, f"{one.mean():.0f} to {rain.mean():.0f}")
        corner = lock[:40, :40].mean(axis=(0, 1)).round()
        check("picture: lock hides everything", abs(corner - (11, 13, 20)).max() < 14, str(corner))
        check("picture: lock keypad is drawn", max(near(lock, (27, 30, 42), 5), near(lock, (38, 42, 57), 5)) > 0.01 and lock.max() > 200)
        check("picture: daytime when off", near(off, (169, 213, 247)) > 0.02)
    except Exception:
        traceback.print_exc()
        failed.append("reading the pictures")
    print("\nFAILED: " + ", ".join(failed) if failed else "\nEverything worked", flush=True)
    os._exit(1 if failed else 0)


pretend_discord()
threading.Thread(target=poke, daemon=True).start()
nox.main()
