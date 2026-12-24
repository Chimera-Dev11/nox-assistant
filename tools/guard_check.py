"""The final exam for the link checker: scams from OpenPhish that came out later and were never practiced on, and real sites that were held back.
python3 tools/guard_check.py scams.txt real.txt known.txt    (known = every scam address it practiced on)"""
import collections, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
import nox
scams, real, known = (([x for x in Path(f).read_text(errors="ignore").split("\n") if x]) for f in sys.argv[1:4])
known = set(known)
nox.load_settings = lambda: {**nox.DEFAULTS}
seen, new = set(), []
for u in scams:                                              # one per site, and nothing he has seen
    host = nox.GUARD.tidy(u).split("/")[0]
    own = nox.SECOND.split(host)[0]
    if host in known or "www." + host in known or own in known or host in seen:
        continue
    seen.add(host)
    new.append(u)
out = {}
for name, links in (("scams", new), ("real", real)):
    c = collections.Counter(nox.GUARD.judge(u)["answer"] for u in links)
    out[name] = {k: c[k] / len(links) for k in ("yes", "maybe", "no")}
    print(name, len(links), {k: f"{v:.1%}" for k, v in out[name].items()}, c)
right, wrong = out["real"]["yes"] + out["scams"]["no"], out["real"]["no"] + out["scams"]["yes"]
print(f"when he says yes or no, he's right {right / (right + wrong):.1%} of the time")
print("missed:", [u for u in new if nox.GUARD.judge(u)["answer"] == "yes"][:25])
