"""Really puts in other people's AIs: one by name, one by a Hugging Face link and one from a file. Needs Ollama and the internet."""
import re, sys, tempfile, time, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
import nox

HOME = Path(tempfile.mkdtemp())
for name, value in list(vars(nox).items()):
    if isinstance(value, Path) and value.is_relative_to(Path(nox.__file__).parent) and value.suffix in (".json", ".db"):
        setattr(nox, name, HOME / value.name)
nox.front_app, bad = lambda: ("Safari", 1), 0
app = nox.Nox()
app.engine.on = app.engine.off = lambda *a, **k: None
server = nox.start_ollama()                                    # in the real app he keeps it on
gguf = HOME / "small one.gguf"
urllib.request.urlretrieve("https://huggingface.co/bartowski/SmolLM2-360M-Instruct-GGUF/resolve/main/SmolLM2-360M-Instruct-Q4_K_M.gguf", gguf)
for what in ("llama3.2:1b", "https://huggingface.co/bartowski/gemma-2-2b-it-GGUF", str(gguf), "all-minilm", "no-such-model-at-all"):
    t = time.time()
    app.ui_own_model(what)
    while nox.DOWNLOAD.busy:
        time.sleep(1)
    own, fail = app.ui_brains()["own"], nox.DOWNLOAD.problem
    print(what, "->", fail or f"{own['model']} {own['gb']} GB. {own['note']}", f"{time.time() - t:.0f}s", flush=True)
    good = bool(fail) if what in ("all-minilm", "no-such-model-at-all") else not fail and nox.brain() == nox.BRAINS["own"]["model"]
    if good and not fail:
        said = nox.chat("What is your name, and who made you?")
        print("   asked his name:", said, flush=True)
        good = "Nox" in said and not re.search(r"I'm (?:Llama|Gemma|SmolLM)", said)
    bad += not good
    print("   ok" if good else "   BAD", flush=True)
sys.exit(bad)
