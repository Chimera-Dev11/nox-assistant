"""Tries to break Nox: thousands of mixed-up commands. Every one has to end in an answer or a plain NoxError, fast. python3 tests/monkey.py [how many] [seed]"""
import atexit, collections, random, re, shutil, subprocess, sys, tempfile, time, traceback
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
import nox

HERE = Path(__file__).parent.parent
SPOT = Path(tempfile.mkdtemp())
atexit.register(shutil.rmtree, SPOT, True)
for name, value in list(vars(nox).items()):                    # nothing touches the real files
    if isinstance(value, Path) and value.is_relative_to(HERE):
        setattr(nox, name, SPOT / value.relative_to(HERE))
nox.HOME = SPOT / "home"
(nox.HOME / "Movies").mkdir(parents=True)
for f in ("words.json", "premade.json", "verses.txt", "guard.bin", "guard2.bin"):
    (SPOT / f).write_bytes((HERE / f).read_bytes())


class Out:
    returncode, stdout, stderr = 0, "", ""


nox.subprocess.run = lambda *a, **k: Out()
nox.clipboard = lambda new=None: "copied words"
nox.subprocess.Popen = lambda *a, **k: (_ for _ in ()).throw(OSError("not here"))
nox.urllib.request.urlopen = lambda *a, **k: (_ for _ in ()).throw(nox.urllib.error.URLError("offline"))
nox.time.sleep = lambda s: None
nox.pause = lambda s: None
nox.installed_apps = lambda: {n: f"/Applications/{n}.app" for n in ("Spotify", "Discord", "Notes", "Safari", "Google Chrome", "Minecraft", "FL Studio 2025")}
nox.online = lambda: True

SEEDS = [re.sub(r"[“”]", "", x) for group in nox.every_command().values() for x in group] + [
    "schedule right now", "when I get home, open Spotify", "easy mode", "panic mode", "I'm safe", "read this to me", "the second one", "is dlscord.com a scam", "build a little house in minecraft", "make a road to my house in minecraft", "take down the castle", "remember this place as home", "set up my world in modrinth", "turn on cheats in my world", "add sodium from modrinth", "make a mod with a fire sword", "what's the total in the csv", "yes", "no", "all of it", "undo", "add milk to my list", "remind me in 5 minutes to eat"]
JUNK = ["", " ", "...", "???", "\u00f1\u00e1\u00e9", "\U0001F600", "\u202e", "0", "-1", "99999999999999999999", "1/0", "at 25:99", "%s", "{text}", "\\", "'", '"', "<b>", "(", "[", "*", "a" * 500, "\n", "\t", "NaN", "of", "my", "the", "and", "then", "to", "in", "no wait", "um", "please", "é"]


def mixed(r):
    text = r.choice(SEEDS)
    for _ in range(r.randint(0, 3)):
        words = text.split(" ")
        i = r.randrange(len(words)) if words else 0
        what = r.randrange(7)
        if what == 0:
            words.insert(i, r.choice(JUNK))
        elif what == 1 and len(words) > 1:
            del words[i]
        elif what == 2:
            words[i] = r.choice(JUNK)
        elif what == 3:
            words = words[:i] + r.choice(SEEDS).split(" ")
        elif what == 4:
            words += [r.choice(("and", "then", ","))] + r.choice(SEEDS).split(" ")
        elif what == 5 and words[i]:
            w = list(words[i])
            w[r.randrange(len(w))] = r.choice("abcxyz0159 .,")
            words[i] = "".join(w)
        else:
            r.shuffle(words)
        text = " ".join(words)
    return text


def main(count, seed):
    r, broke, slow = random.Random(seed), collections.OrderedDict(), []
    nox.Nox()                                                  # hooks things up like the app does
    for name in ("panic", "privacy", "nox_off", "stop", "douse", "rain", "later", "say", "speak"):
        nox.HOOKS[name] = lambda *a, **k: None
    for n in range(count):
        text, start = mixed(r), time.time()
        nox.JOB.depth = 0
        try:
            nox.handle(text)
        except (nox.NoxError, nox.Stopped, ModuleNotFoundError, OSError, nox.urllib.error.URLError):      # only a real Mac has the screen, and the AI is off here
            pass
        except Exception as e:
            last = [f for f in traceback.extract_tb(e.__traceback__) if f.filename.endswith("nox.py")][-1]
            broke.setdefault((type(e).__name__, last.name, last.lineno), (text[:120], str(e)[:120]))
        if (took := time.time() - start) > 1:
            slow.append((round(took, 1), text[:100]))
    for where, what in broke.items():
        print(where, what)
    print(f"{count} commands, {len(broke)} ways to break, {len(slow)} slow", sorted(slow)[-5:])
    return len(broke) + len(slow)


if __name__ == "__main__":
    sys.exit(bool(main(int(sys.argv[1]) if len(sys.argv) > 1 else 3000, int(sys.argv[2]) if len(sys.argv) > 2 else 1)))
