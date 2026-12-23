"""A pretend person who keeps messing up. It ruins normal commands in random ways, and Nox has to hear what was meant.
python3 tests/messy.py [rounds] [sentences]   ->   counts how many rounds in a row are perfect"""
import random, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
import nox

APPS = {a: f"/Applications/{a}.app" for a in ("Spotify", "Discord", "Notes", "Safari", "Blender", "Calendar", "Photos", "Messages", "Roblox")}
GOOD = ["open Discord", "open Spotify and Notes", "close Blender", "open Safari and close Photos", "set a timer for 10 minutes", "volume 50", "turn it up",
        "remind me in 20 minutes to feed the dog", "remind me at 5 pm to call grandma", "open Discord and turn it down", "pause the music", "next song", "take a screenshot",
        "put Spotify and Notes side by side", "turn on dark mode", "open youtube", "open Calendar and Messages", "what's the capital of Peru", "in 2 minutes open Spotify",
        "minimize Discord", "lock my mac", "mute", "what time is it", "open Roblox and set a timer for 30 minutes", "read this to me", "check my screen"]
OOPS = ["no wait", "oh sorry", "sorry", "bad, bad, oh sorry", "no no no", "wait no", "ugh, sorry", "my bad", "oops", "I mean", "no, I meant", "sorry sorry", "no, not that", "let me start over",
        "wait, let me start over", "oh no, sorry", "hold on", "scratch that", "bad, sorry", "wrong, wrong, sorry", "no, wait, sorry"]
STARTS = ["open, close", "open", "close", "can you open", "open the", "close, open", "set a", "I want you to", "open Blen", "close Pho", "open Spotify", "close Notes", "set a timer for 3 minutes",
          "turn on", "open Notes and", "put the", "can you, can you", "open up the", "volume 10", "go to", "remind me to", "mute"]
UM = ["um", "uh", "uhh", "you know", "um, like", "how do you say", "er"]


def stutter(words, r):
    """'open Discord' -> 'o- open Dis Discord'."""
    out = []
    for w in words.split(" "):
        roll = r.random()
        if roll < .12 and len(w) > 4 and w.isalpha():
            out.append(w[:r.randint(2, 3)] + r.choice(["-", "", "..."]))
        elif roll < .2 and w.lower() in ("open", "close", "the", "a", "and", "to", "set", "turn", "put", "in", "my"):
            out.append(w + r.choice(["", ","]))
        out.append(w)
    return " ".join(out)


def ruin(good, r):
    """(how it came out). What was meant is still `good`."""
    said = stutter(good, r) if r.random() < .6 else good
    if r.random() < .45:                                              # um in the middle, never inside a name or a time
        spots = [m.end() for m in re.finditer(r"\b(?:open|close|set|turn|put|to) ", said)]
        if spots:
            at = r.choice(spots)
            said = f"{said[:at]}{r.choice(UM)}, {said[at:]}"
    for _ in range(r.choice((0, 1, 1, 1, 2, 3))):
        said = f"{r.choice(STARTS)}{r.choice([', ', ' ', '. '])}{r.choice(OOPS)}{r.choice([', ', ', ', ' '])}{said}"
    if r.random() < .3:
        said = r.choice(["um, ", "hey nox, ", "okay so ", "uh "]) + said
    return said


SWAPS = [("set a timer for {} minutes", ("5", "10", "25")), ("open {}", ("Discord", "Notes", "Blender")), ("volume {}", ("20", "60", "90")), ("remind me in {} minutes to stretch", ("5", "15", "30")),
         ("open Safari and {}", ("Photos", "Messages", "Notes")), ("turn it {}", ("up", "down")), ("remind me at {} pm to eat", ("4", "6", "9")), ("what's the capital of {}", ("Peru", "Chile", "Japan"))]


def swapped(r):
    """'set a timer for 5, no, 10 minutes': only one piece was wrong. (how it came out, what was meant)."""
    shape, picks = r.choice(SWAPS)
    wrong, right = r.sample(picks, 2)
    before, after = shape.split("{}")
    oops = r.choice([", no, ", ", sorry, ", " no wait ", ", I mean, ", ", oh sorry, ", " no ", ", oops, ", " I mean ", ", no, sorry, "])
    whole = r.random() < .5
    return (before + wrong + (after if whole else "") + oops + right + after).strip(), shape.format(right)


def meaning(text):
    """What Nox would do with it, without doing it."""
    t = nox.smooth(nox.settle(re.sub(r"^\s*(?:hey|hi|ok|okay|yo)[\s,]+k?nox\b[\s,.!]*(?=\w)", "", text, flags=re.I)))
    return [(k, v if isinstance(v, str) else [{a: b for a, b in x.items() if a != "source"} for x in v]) for k, v in nox.pieces(t, APPS)] if t else "nothing"


def one_round(seed, count):
    """The ones he got wrong: (said, meant, heard)."""
    r, wrong = random.Random(seed), []
    for _ in range(count):
        said, good = swapped(r) if r.random() < .3 else (None, r.choice(GOOD))
        said = said or ruin(good, r)
        if meaning(said) != meaning(good):
            wrong.append((said, good, nox.untangle(said)))
    return wrong


if __name__ == "__main__":
    rounds, count = int(sys.argv[1]) if len(sys.argv) > 1 else 10, int(sys.argv[2]) if len(sys.argv) > 2 else 1000
    perfect, start = 0, random.randrange(10**6)
    for n in range(rounds):
        bad = one_round(start + n, count)
        perfect = 0 if bad else perfect + 1
        print(f"round {n + 1}: {count - len(bad)} of {count}" + ("" if bad else f"   perfect, {perfect} in a row"))
        for said, good, heard in bad[:int(sys.argv[3]) if len(sys.argv) > 3 else 4]:
            print(f"   said:  {said}\n   meant: {good}\n   heard: {heard}")
