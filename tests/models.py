"""How good is an AI at being Nox? python3 tests/models.py MODEL   One line of numbers at the end. Run by .github/workflows/models.yml."""
import json, os, re, sys, tempfile, time, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
import nox

MODEL, END = sys.argv[1], time.time() + 60 * float(os.environ.get("MINUTES", "38"))
HOME = Path(tempfile.mkdtemp())
for name, value in list(vars(nox).items()):
    if isinstance(value, Path) and value.is_relative_to(Path(nox.__file__).parent) and value.suffix == ".json":
        setattr(nox, name, HOME / value.name)
nox.brain = lambda: MODEL
nox.front_app = lambda: ("Safari", 1)
nox.load_sequences = lambda: []
nox.MEMORY.text = lambda: "nothing yet"
APPS = {a.lower(): a for a in ("Discord", "Spotify", "Safari", "Notes", "Minecraft", "Blender", "Calculator", "Steam", "Google Chrome", "FL Studio")}

# said, and what the actions have to look like as "type target text"
DO = [("could you get discord going and then put some tunes on", r"open_app discord.*music"), ("i'm trying to make a beat so get me the right program", r"open_app fl studio"),
      ("get rid of spotify and safari", r"close_app spotify.*close_app safari|close_app safari.*close_app spotify"), ("look for cheap skateboards on youtube", r"(?:search|site).*(?:skateboard|youtube)"),
      ("in 20 minutes i have to take the pizza out, let me know", r"reminder.*(?:20|twenty)"), ("i want to sculpt something in 3D", r"open_app blender"),
      ("pull up my notes, and make it quieter", r"open_app notes.*(?:mac|music|volume)"), ("take me to github", r"(?:open_site|site).*github"), ("i wanna play the block game", r"minecraft"),
      ("what's twelve percent of ninety, use the app for that", r"calculator")]
# only numbers that can be checked. The last number in the answer counts
THINK = [("A shirt costs $40. It is 25% off, and then there is 10% tax on the new price. What is the final price in dollars?", 33), ("Sam is 4 years older than twice Ana's age. Together they are 40. How old is Ana?", 12),
         ("A train goes 60 miles in 45 minutes. How many miles does it go in 3 hours at the same speed?", 240), ("What is 17 * 23 - 45 / 9?", 386), ("A box has 3 red, 5 blue and 4 green balls. How many balls must you take without looking to be sure you have 2 of the same color?", 4),
         ("If 3x + 7 = 2x + 19, what is x?", 12), ("A 30 cm board is cut so one piece is 4 cm longer than the other. How long is the longer piece in cm?", 17), ("What is the next number: 2, 6, 12, 20, 30?", 42),
         ("A tank fills in 6 hours with one pipe and 3 hours with another. How many hours with both open?", 2), ("Mia reads 12 pages a day. Her book has 210 pages and she already read 54. How many days to finish?", 13),
         ("How many centimeters around is a rectangle that is 9 cm long and has an area of 45 square cm?", 28), ("Today is Wednesday. What day number of the week will it be 100 days from now, if Monday is 1?", 5)]


def ask(text, think=None, most=300):
    body = {"model": MODEL, "stream": False, "keep_alive": -1, "options": {"temperature": 0, "num_ctx": 8192, "num_predict": most}, "messages": [{"role": "user", "content": text}]}
    if think is not None:
        body["think"] = think
    r = urllib.request.Request(nox.OLLAMA + "/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=900) as f:
        return json.load(f)


def number(text):
    found = re.findall(r"-?\d[\d,]*(?:\.\d+)?", text.replace("$", ""))
    return float(found[-1].replace(",", "")) if found else None


def problems(think, most):
    good = n = 0
    took = time.time()
    for q, want in THINK:
        if time.time() > END:
            break
        n += 1
        try:
            d = ask(q + " Work it out, then finish with a last line that has only the number.", think, most)
            got = number(d["message"]["content"])
        except Exception as e:
            got = repr(e)[:80]
        ok = got == want
        good += ok
        print("  ", "ok  " if ok else "MISS", want, got, q[:50], flush=True)
    return f"{good}/{n}", round((time.time() - took) / max(1, n), 1)


out = {"model": MODEL}
with urllib.request.urlopen(nox.OLLAMA + "/api/tags") as f:
    out["gb"] = round(next(m["size"] for m in json.load(f)["models"] if m["name"].startswith(MODEL)) / 1e9, 2)
with urllib.request.urlopen(urllib.request.Request(nox.OLLAMA + "/api/show", json.dumps({"model": MODEL}).encode())) as f:
    show = json.load(f)
out["can"], out["license"] = show.get("capabilities"), (show.get("license") or "").strip()[:60]
d = ask("Say hello in five words.", False if "thinking" in (out["can"] or []) else None)
d = ask("Write 60 words about cats.", False if "thinking" in (out["can"] or []) else None)
out["speed"] = round(d["eval_count"] / (d["eval_duration"] / 1e9), 1)
good, took = 0, time.time()
for said, want in DO:
    try:
        got = " ".join(f"{a.get('type')} {a.get('target')} {a.get('text', '')}" for a in nox.ask_model(said, APPS)).lower()
    except Exception as e:
        got = repr(e)[:90]
    good += (ok := bool(re.search(want, got)))
    print("  ", "ok  " if ok else "MISS", said, "->", got[:110], flush=True)
out["does"], out["does_s"] = f"{good}/{len(DO)}", round((time.time() - took) / len(DO), 1)
print(json.dumps({"RESULT": out}), flush=True)
out["solves"], out["solves_s"] = problems(False if "thinking" in (out["can"] or []) else None, 700)
print(json.dumps({"RESULT": out}), flush=True)
honest = ask("You are Nox, a voice assistant on a Mac with no internet. If you can't know something, say so in one sentence. Who won last night's basketball game?", False if "thinking" in (out["can"] or []) else None, 80)["message"]["content"]
out["honest"] = bool(re.search(r"don't|can't|cannot|do not|unable|no internet|not able|no way|without", honest, re.I))
if "thinking" in (out["can"] or []) and time.time() < END - 120:
    out["thinks"], out["thinks_s"] = problems(True, 3000)
print(json.dumps({"RESULT": out}), flush=True)
