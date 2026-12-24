"""Runs Nox's real main program with a pretend macOS under it: every window, menu, timer and thread. Nothing is drawn, but a wrong name, a missing file or a crash shows up here.
python3 tests/pretend_mac_app.py      prints what broke, or "all fine" """
import io, json, os, sys, tempfile, threading, time, traceback, types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORDS = (ROOT / "install.sh").read_text()


class Thing:
    """Says yes to everything, like macOS on a good day. As a number it's 100."""
    def __init__(self, name="thing"):
        self.__dict__.update(_name=name, _kept={})

    def __getattr__(self, k):
        if k.startswith("__"):
            raise AttributeError(k)
        kept = self.__dict__["_kept"]
        return kept.setdefault(k, Thing(k))

    def __setattr__(self, k, v):
        self._kept[k] = v

    def __call__(self, *a, **k):
        return "" if self._name in ("localizedName", "stringValue", "string", "bundleIdentifier") else Thing(self._name)

    def __iter__(self):
        return iter((Thing(), Thing()))

    def __len__(self):
        return 2

    def __getitem__(self, k):
        return Thing()

    def __setitem__(self, k, v):
        pass

    def __contains__(self, k):
        return False

    def __bool__(self):
        return True

    __float__ = lambda s: 100.0
    __int__ = __index__ = __hash__ = lambda s: 100
    __str__ = __repr__ = lambda s: "thing"
    __fspath__ = lambda s: "/tmp/thing"


def number(op):
    return lambda s, o=0: op(100.0, float(o) if not isinstance(o, tuple) else 0)


import operator as O     # noqa: E402
for n in "add sub mul truediv floordiv mod pow lt le gt ge and or".split():
    f = getattr(O, n + "_" if n in ("and", "or") else n)
    if n in ("and", "or"):
        setattr(Thing, f"__{n}__", lambda s, o: 0)
        setattr(Thing, f"__r{n}__", lambda s, o: 0)
        continue
    setattr(Thing, f"__{n}__", number(f))
    if n not in ("lt", "le", "gt", "ge"):
        setattr(Thing, f"__r{n}__", (lambda f: lambda s, o: f(float(o), 100.0))(f))
Thing.__neg__, Thing.__round__, Thing.__abs__, Thing.__invert__ = (lambda s: -100.0), (lambda s, n=0: 100), (lambda s: 100.0), (lambda s: 0)
Thing.__eq__, Thing.__ne__ = (lambda s, o: s is o), (lambda s, o: s is not o)


class Cocoa(type):
    """The parent of Nox's own windows and views. Whatever a class doesn't have, macOS would have."""
    def __new__(m, name, bases, d, **more):
        return super().__new__(m, name, bases, d)

    def __init__(c, name, bases, d, **more):
        super().__init__(name, bases, d)

    def alloc(c):
        return c.__new__(c)

    def __getattr__(c, k):
        if k.startswith("__"):
            raise AttributeError(k)
        return Thing(k)


class NSObject(metaclass=Cocoa):
    def init(self):
        return self

    def __getattr__(self, k):
        if k.startswith("__"):
            raise AttributeError(k)
        if k.startswith("init"):
            return lambda *a: self
        return Thing(k)


class Module(types.ModuleType):
    def __getattr__(self, k):
        if k.startswith("__"):
            raise AttributeError(k)
        v = NSObject if k in ("NSObject", "NSView", "NSPanel", "NSWindow", "NSTextField", "WKWebView") else Thing(k)
        setattr(self, k, v)
        return v


broken, timers = [], []


class Timer:
    def __init__(self, do, every):
        self.do, self.on = do, False
        timers.append(self)

    def is_alive(self):
        return self.on

    def start(self):
        self.on = True

    def stop(self):
        self.on = False


class Item:
    def __init__(self, title="", callback=None, **k):
        self.title, self.callback, self.state = title, callback, 0

    def set_callback(self, c):
        self.callback = c


def check(name, do):
    try:
        return do()
    except Exception:
        broken.append((name, traceback.format_exc().strip().split("\n")[-7:]))


def main(ticks=25):
    home = Path(tempfile.mkdtemp())
    import atexit, re, shutil
    atexit.register(shutil.rmtree, home, True)
    for f in sorted(set(re.findall(r'\$SRC/([\w.-]+)"', WORDS))):      # only what the installer copies
        shutil.copy(ROOT / f, home / f)
    shutil.copytree(ROOT / "icons", home / "icons")
    for m in "AppKit objc WebKit Quartz Foundation ApplicationServices AVFoundation PyObjCTools CoreMedia".split():
        sys.modules[m] = Module(m)
    objc = sys.modules["objc"]
    objc.python_method = objc.IBAction = lambda f: f
    objc.super = super
    objc.protocolNamed = lambda n: n
    rumps = sys.modules["rumps"] = Module("rumps")
    apps = []

    class App:
        def __init__(self, *a, icon=None, **k):
            self.icon, self.menu = icon, []
            apps.append(self)

        def run(self):
            time.sleep(.3)
            for i in range(ticks):
                for t in [t for t in timers if t.on]:
                    check("tick", lambda: t.do(t))
                if extra:
                    name, do = extra.pop(0)
                    check(name, do)
                time.sleep(.02)
    rumps.App, rumps.MenuItem, rumps.Timer = App, Item, Timer
    rumps.quit_application = lambda *a: None
    os.environ["HOME"] = str(home)
    sys.path.insert(0, str(home))
    import nox
    nox.BASE = nox.BASE if nox.BASE == home else home
    threading.excepthook = lambda a: broken.append((f"thread {a.thread.name}", traceback.format_exception(a.exc_type, a.exc_value, a.exc_traceback)[-3:])) if not isinstance(a.exc_value, (OSError, ImportError, SystemExit)) else None
    nox.run = lambda cmd, *a, **k: ""
    nox.front_app = lambda: ("Safari", 5)
    nox.Engine.on = lambda self, *a, **k: None
    nox.Engine.off = lambda self, *a, **k: None
    made = []
    real = nox.Nox

    class Spy(real):
        def __init__(self):
            super().__init__()
            made.append(self)
    nox.Nox = Spy
    n = lambda: made[0]
    extra = [("a bubble", lambda: n().bubbles.put(("Hello", 3))), ("numbers on buttons", lambda: setattr(type(nox.HANDS), "tags", [(1, 50, 60), (12, 90, 200)])), ("numbers go away", lambda: setattr(type(nox.HANDS), "tags", [])),
             ("rain", lambda: setattr(n(), "rain", True)), ("rain stops", lambda: setattr(n(), "rain", "stop")), ("a question in the drop-down", lambda: nox.PENDING.ask("Send it?", "Hi", lambda: "Sent", always=True)), ("answering", lambda: nox.answer_pending("no")),
             ("menu", lambda: [i.callback(i) for i in apps[0].menu if isinstance(i, Item) and i.callback and i.title in ("Open Nox", "Stop everything")]), ("moon on the desktop", lambda: nox.save_settings({**nox.load_settings(), "desk_moon": True}) if hasattr(nox, "save_settings") else None),
             ("panic check", lambda: n().look_for_hacking()), ("privacy mode", lambda: setattr(n().lock_screen, "on", True)), ("unlocked", lambda: setattr(n().lock_screen, "on", False)), ("RAM", lambda: n().total_ram())]
    check("main", nox.main)
    alive = [t.name for t in threading.enumerate()]
    if not made:
        broken.append(("main", ["Nox never started"]))
    elif not any("watch" in a for a in alive):
        broken.append(("watcher", ["the thread that watches memory stopped", *alive]))
    if extra:
        broken.append(("ticks", [f"never got to: {extra[0][0]}"]))
    return broken


if __name__ == "__main__":
    out, sys.stdout = sys.stdout, io.StringIO()
    bad = main()
    sys.stdout = out
    seen = set()
    for name, lines in bad:
        key = "".join(lines)[-160:]
        if key not in seen:
            seen.add(key)
            print("##", name)
            print("\n".join(l.rstrip() for l in lines))
    print("all fine" if not bad else f"{len(seen)} things broke")
    sys.stdout.flush()
    os._exit(bool(bad))
