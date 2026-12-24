"""Everyday commands, said the way people talk. Each one has to do exactly what the plain way of saying it does.
python3 tests/everyday.py [set]     the ones meant to do nothing are paired with "" """
import re, sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
import mac, nox

# written before any training for 0.54.0. The first try before was 19 of 42, and the first try after was 38 of 42
SEALED = """yo can you get spotify going for me|open spotify
lemme get discord real quick|open discord
discord, open it|open discord
i need to be on youtube|open youtube
take me over to youtube would ya|open youtube
i'm done with spotify, close that|close spotify
get spotify off my screen|close spotify
could we have the sound at like 30|volume 30
bring the volume down to 20 percent|volume 20
crank it all the way up|max volume
it's way too loud|quieter
i can barely hear this|louder
shush the computer|mute
make my screen darker|dimmer
my eyes hurt, turn on dark mode|dark mode
snap a picture of my screen|take a screenshot
gimme a nudge in 15 minutes to stretch|remind me in 15 minutes to stretch
in like 20 minutes tell me to check the oven|remind me in 20 minutes to check the oven
don't let me forget to call grandma at 6 pm|remind me at 6 pm to call grandma
i gotta feed the dog at 7 pm, remind me|remind me at 7 pm to feed the dog
wake me at 6 30 tomorrow|set an alarm for tomorrow at 6:30 am
put 12 minutes on the clock|set a timer for 12 minutes
start me a 5 minute countdown|set a timer for 5 minutes
what's the time right now bro|what time is it
yo what day is today|what day is it
skip this trash song|next song
this song is bad, next|next song
play that last song again|previous song
stop the music for a sec|pause the music
let the music keep going|play music
look up how to draw a dragon on google|search google for how to draw a dragon
google me some cheap skateboards|search google for cheap skateboards
flip me a coin|flip a coin
each day at 5 pm start spotify|every day at 5 pm open spotify
i was gonna open spotify but whatever|
don't open discord|
why does spotify keep closing|
my brother opened discord yesterday|
should i mute it|
i never said to turn the volume up|
do you like dark mode|
spotify is so loud in the car|"""

# what he trained with
PRACTICE = """could you get safari up for me|open safari
let me get notes up|open notes
pull notes up for me real fast|open notes
i wanna be on netflix|open netflix
safari, open that|open safari
spotify open please|open spotify
get me to youtube|open youtube
bring me to roblox.com|open roblox.com
i need discord|open discord
hop on discord|open discord
fire up spotify for me would you|open spotify
i'm finished with discord, close it|close discord
i don't need safari anymore|close safari
get rid of discord off my screen|close discord
we're done with notes|close notes
take spotify away|close spotify
make the volume like 50|volume 50
i want the sound at 40|volume 40
drop the volume to 10|volume 10
raise the sound to 80 percent|volume 80
volume all the way up|max volume
blast it|max volume
this is so loud|quieter
that's too loud bro|quieter
i can't hear anything|louder
it's too quiet|louder
silence the computer|mute
be quiet computer|mute
the screen is too bright|dimmer
my screen's too dark|brighter
make the screen brighter please|brighter
go dark mode|dark mode
it's too bright in here put dark mode on|dark mode
grab a screenshot real quick|take a screenshot
get a pic of my screen|take a screenshot
nudge me in 10 minutes to drink water|remind me in 10 minutes to drink water
in 30 minutes tell me to take out the trash|remind me in 30 minutes to take out the trash
in about 5 minutes remind me to check my phone|remind me in 5 minutes to check my phone
don't let me forget to text my dad at 8 pm|remind me at 8 pm to text my dad
make sure i call mom at 5 pm|remind me at 5 pm to call mom
i have to take my pill at 9 pm, remind me|remind me at 9 pm to take my pill
i need to leave at 4 pm so remind me|remind me at 4 pm to leave
get me up at 7 tomorrow|set an alarm for tomorrow at 7 am
wake me up at 6 45|set an alarm for 6:45 am
time 10 minutes for me|set a timer for 10 minutes
do a 3 minute timer|set a timer for 3 minutes
give me 20 minutes on the timer|set a timer for 20 minutes
count down 2 minutes|set a timer for 2 minutes
got the time|what time is it
what time it is|what time is it
what's today|what day is it
i hate this song|next song
not this song, next one|next song
change the song|next song
can we skip this|next song
go back one song|previous song
play the one before|previous song
run that song back|previous song
hold the music|pause the music
pause it for a minute|pause the music
keep playing|play music
turn the music back on|play music
look up pizza places on google|search google for pizza places
google how tall is the eiffel tower|search google for how tall is the eiffel tower
can you google some shoes for me|search google for shoes
search up funny cats|search google for funny cats
toss a coin|flip a coin
heads or tails|flip a coin
every day at 6 pm start discord|every day at 6 pm open discord
each morning at 8 am play music|every day at 8 am play music
i almost opened discord|
don't close spotify|
don't turn it up|
why is discord so slow|
my mom hates loud music|
i was about to open safari|
never open discord again|
did i mute it|
i like dark mode|
should i open spotify|
i didn't say open discord|
my sister closed spotify last night|
is spotify better than apple music|
nah forget spotify|"""

SETS = {"sealed": SEALED, "practice": PRACTICE}


SAME = {"turn it up": "louder", "turn it down": "quieter", "volume all the way up": "max volume", "go dark mode": "dark mode", "turn on dark mode": "dark mode", "make the screen brighter": "brighter", "make the screen darker": "dimmer"}


def same(a):
    """Two ways of writing the same action come out equal."""
    kind, target = a["type"], str(a["target"]).lower()
    if kind == "reminder":
        due, label, repeat = nox.parse_when(target)
        target = f"{label} {round(due / 60)} {repeat}"
    return kind, SAME.get(target, target), a.get("text", "")


def outcome(said):
    """What really happened: commands run on the Mac, reminders, settings and questions. Not the words of the answer, except for facts."""
    p = mac.Patch()
    m = mac.Mac(p)
    for f in (nox.REMINDERS, nox.SETTINGS):                    # every sentence starts from nothing, and never from the real files
        assert not f.is_relative_to(Path(nox.__file__).parent)
        f.unlink(missing_ok=True)
    try:
        apps = {a.lower(): a for a in ("Spotify", "Discord", "Safari", "Notes", "Calculator", "Google Chrome")}
        p(nox, "installed_apps", lambda: dict(apps))
        p(nox, "open_apps", lambda: ["Spotify", "Discord", "Safari"])
        did = []
        p(nox, "do", lambda a, apps: did.append(same(a)) or f"did {a['type']}")
        p(nox.random, "choice", lambda l: list(l)[0])
        before = nox.load_settings()
        try:
            reply = nox.handle(said)
        except nox.NoxError as e:
            reply = "No: " + str(e)
        except Exception as e:
            return ("CRASH", repr(e))
        with nox.reminders() as items:
            rem = [(re.sub("^start ", "open ", i["label"].lower()), round(i["due"] / 60), str(i.get("repeat")), re.sub("^start ", "open ", i.get("do") or "")) for i in items]
        ran = [tuple(map(str, c)) for c in m.ran if c and str(c[0]) not in ("pbpaste", "scutil", "ps", "mdfind")]
        new = {k: v for k, v in nox.load_settings().items() if before[k] != v}
        ask = nox.PENDING.now["title"] if nox.PENDING.now else ""
        fact = reply if not (did or rem or ran or new or ask) else ""
        nox.PENDING.clear()
        return (list(dict.fromkeys(did)), rem, ran, new, ask, fact)
    finally:
        p.undo()


def score(rows):
    good, bad = 0, []
    for line in rows.strip().split("\n"):
        said, plain = line.split("|")
        got = outcome(said)
        want = outcome(plain) if plain else None
        ok = got[0] != "CRASH" and (got == want and not str(want[5] if want else "").startswith("No:") if plain else not any(got[:5]))
        good += ok
        if not ok:
            bad.append((said, plain, got))
    return good, len(rows.strip().split("\n")), bad


if __name__ == "__main__":
    for name in sys.argv[1:] or SETS:
        good, total, bad = score(SETS[name])
        print(f"{name}: {good} of {total}")
        for b in bad:
            print("   ", *b, sep=" | ")
