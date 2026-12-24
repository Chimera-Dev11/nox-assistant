"""On a real Mac with the real AI: does it put odd sentences about files into plain words, and does "train yourself" work? Uses pretend files."""
import re, subprocess, sys, tempfile, time, traceback
from pathlib import Path
sys.path.insert(0, str(Path.home() / "Nox"))
import nox  # noqa: E402

home = Path(tempfile.mkdtemp())
for folder, names in {"Downloads": ["song.mp3", "math worksheet.pdf", "volcano photo.png", "old essay.docx", "setup.dmg", "project.zip"], "Desktop": ["todo.txt"], "Documents": ["science report.docx", "budget.xlsx"], "Pictures": ["dog.jpg"], "Movies": [], "Music": []}.items():
    (home / folder).mkdir()
    for n in names:
        (home / folder / n).write_text("x" * 100)
nox.HOME, nox.FOLDERS = home, {k: home / k.title() for k in nox.FOLDERS}
before = {p.relative_to(home) for p in home.rglob("*")}
real = nox.load_settings
nox.load_settings = lambda: {**real(), "heavy": True, "brain": "normal"}
server = None
if not nox.ollama_up():
    server = subprocess.Popen(["ollama", "serve"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    while not nox.ollama_up():
        time.sleep(.5)
bad = 0
SAY = [("yo that volcano pic is cluttering my downloads, it'd look better with the other photos", "move volcano photo.png"), ("I wanna hear birthday tunes so stick the song with the rest of my tracks", "song.mp3"), ("the worksheet for math, could it chill on my desktop screen", "math worksheet.pdf"),
       ("my science paper needs to be tiny so I can email the file", "zip science report.docx"), ("this essay is so old, I'm embarrassed, make the file vanish", "old essay.docx"), ("the todo file would be better named chores", "chores"), ("what kind of files are chilling in my downloads", "thing|song"), ("tell me a story about a file that got lost", "")]
for said, want in SAY:
    t = time.time()
    nox.PENDING.clear()
    try:
        got = str(nox.SHELF.reword(said) or "")
    except nox.NoxError as e:
        got = f"No: {e}"
    ok = bool(re.search(want, got, re.I)) if want else nox.PENDING.now is None and {p.relative_to(home) for p in home.rglob("*")} == before
    bad += not ok
    print("ok   " if ok else "MISS ", said, "->", got[:100], f"{time.time() - t:.1f}s", flush=True)
nox.PENDING.clear()
changed = {p.relative_to(home) for p in home.rglob("*")} != before
print("FAIL  files changed without asking" if changed else "ok    nothing changed without a yes", flush=True)
crashed = False
for n in range(1):
    t = time.time()
    try:
        print("train yourself:", nox.SHELF.practice(most=700), f"{time.time() - t:.0f}s", flush=True)
    except nox.NoxError as e:
        print("train yourself said no:", e, flush=True)
        crashed = True
    except Exception:
        traceback.print_exc()
        crashed = True
for ws, task in nox.SHELF.lessons()[:25]:
    print("      learned:", task, "|", ws)
try:
    print("a long answer:", str(nox.chat("Why do cats purr?"))[:200])
except Exception:
    traceback.print_exc()
    crashed = True
if server:
    server.terminate()
print(len(SAY) - bad, "of", len(SAY))
sys.exit(changed or crashed or bad > 4)
