"""Lets him study with a real AI, then gives him a test he never saw. Needs Ollama with the model in it.
python3 tests/study_real.py [minutes] [model]"""
import json, os, random, sys, tempfile, time
from pathlib import Path
os.environ.setdefault("NOX_HOME", tempfile.mkdtemp())
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
import coach, nox, study

# FIRST was the sealed test for 0.56.0, written before the AI had made up a single sentence: 4 of 36 right before studying, 18 of 36 after 45 minutes, with 3 of 56 wrong.
# Some topics never got practiced in that run. After fixing that, SECOND went from 5 of 36 to 11 (normal AI) and 14 (small AI), with 4 and 6 of 56 wrong.
# That's too many wrong, so now seven brains have to agree. SEALED was written after that and scored once,
# after learning from the sentences of those runs: 10 of 36 before, 21 (normal AI) and 26 (small AI) after, 0 of 56 wrong. With only the ways written in study.py: 19. The ones with nothing after the line are meant to do nothing
FIRST = """go ahead and get APP started|open
i wanna mess around on APP|open
throw APP on the screen|open
could you pop open APP|open
ok i'm all done here, shut APP|close
APP is just sitting there, close it out|close
wrap up APP for me|close
pump the volume|louder
give me more sound|louder
i need this louder than that|louder
that hurts my ears|quieter
take the sound down a notch|quieter
bring it down a bit it's loud|quieter
no noise please|mute
shut the audio off|mute
let me hear stuff again|unmute
undo the mute|unmute
hold the song for a sec|pause
cut the tunes|pause
put my tunes on|play
get some music going|play
hit play|play
nah not this one skip it|next
move on to the next track|next
rewind to the last song|previous
i wanna hear the one before this|previous
give me a brighter display|brighter
bump the brightness up|brighter
tone down the brightness|dimmer
the display is blinding me|dimmer
flip it to dark mode|dark
go dark|dark
white background mode please|light
back to light mode|light
grab what's on my screen|shot
screen cap this|shot
APP kept crashing on me last night|
is APP better than the other one|
my cousin showed me APP|
please leave APP alone|
i can't stand APP|
we should get APP for the class|
nobody told me the song was over|
that song goes so hard|
did you like that song|
the speaker at the assembly was loud|
i heard a loud noise|
turn to the next page|
it gets dark at five now|
my backpack is lighter|
the last one was better honestly|
how bright is the sun|
i'm going to play soccer|
pause the oven timer in the kitchen|
don't mute me|
wait don't skip it|
she sent me a screenshot|
can you believe he closed APP|
the volume of a sphere|
stop it leo|""".split("\n")
SECOND = """alright let's go into APP|open
hook me up with APP|open
jump into APP real quick|open
APP needs to be up on my screen|open
kick me out of APP|close
APP is slowing me down, close that|close
turn APP off already|close
my ears can't pick this up, volume up|louder
blast it|louder
a little more volume please|louder
ease up on the volume|quieter
that's way louder than i want|quieter
keep the sound lower|quieter
i want zero sound|mute
silence please|mute
bring back the audio|unmute
i want to hear it again, sound on|unmute
freeze the music|pause
music off for now|pause
drop some music|play
start my songs up|play
i'm over this song|next
give me a new track|next
that last song, run it back|previous
play what was on before this|previous
the screen is kinda dim fix that|brighter
light up my screen|brighter
less light from the screen|dimmer
my screen is way too bright right now|dimmer
change everything to dark colors|dark
i like it dark, switch the theme|dark
make the theme light again|light
stop with the dark theme|light
get me a pic of this screen|shot
save a picture of what i'm looking at|shot
take a snapshot of the display|shot
my teacher lets us use APP|
APP is down for everybody|
is it bad to leave APP running|
don't touch APP|
remember when APP looked different|
let's talk about something other than APP|
i got the high score in APP|
the band played really loud|
grandpa can't hear very well|
music class got canceled|
that song was stuck in my head|
i'd never skip that song|
the lights went out last night|
it's darker than i expected outside|
bright colors look good on you|
i lost my last pencil|
what song were they dancing to|
mute people talk with their hands|
that picture came out blurry|
play fair you two|
close enough|
next week we have a test|""".split("\n")
SEALED = """i feel like using APP|open
boot up APP|open
APP please and thank you|open
switch me over to APP|open
bring APP to the front|open
exit out of APP|close
APP can close now|close
get APP out of here|close
raise the sound a bit|louder
turn it up some more|louder
i want it louder|louder
make the volume higher|louder
turn that down please|quieter
softer please|quieter
my mom's asleep, make it quieter|quieter
reduce the volume|quieter
make the computer silent|mute
turn off all sound|mute
sound back please|unmute
turn my sound on again|unmute
pause what's playing|pause
stop this song|pause
can i get some music|play
keep the music going|play
skip ahead one song|next
put on a different song|next
the song before this one please|previous
go back to that last track|previous
turn my brightness up|brighter
too dark, brighten the screen|brighter
bring the brightness down|dimmer
make my screen less bright|dimmer
dark mode would be nice|dark
swap to dark theme|dark
put it back on light mode|light
can you screenshot this|shot
APP made me laugh today|
who even invented APP|
i paid ten dollars for APP|
hands off APP|
does APP work on a phone|
APP or the other one, what do you pick|
that alarm was super loud|
the choir sang so quietly|
i was so mad i muted him|
music makes me happy|
we listened to that song on the bus|
the next stop is ours|
it was the brightest star|
i'm scared of the dark|
light rain is coming|
he took my picture without asking|
pause and think before you answer|
my grandma plays piano|
turn around and look|
i already turned it down|""".split("\n")


def exam(brain, built_in=True, rows=None):
    """(right, asked to do something, wrong, meant to do nothing), and the misses."""
    right = wrong = n = 0
    misses, asks = [], [0, 0]
    for row in rows or SEALED:
        s, want = row.split("|")
        got = (nox.STUDY.known(s) if built_in else None) or study.guess(brain, coach.marks(s)) or ""
        maybe = got or study.guess(brain, coach.marks(s), study.MOST) or ""
        asks[0] += not got and bool(maybe) and maybe == want
        asks[1] += not got and bool(maybe) and maybe != want
        n, right, wrong = n + bool(want), right + bool(want and got == want), wrong + bool(got and got != want)
        if got != want:
            misses.append((s, want, got))
    return (right, n, wrong, *asks), misses


if __name__ == "__main__":
    minutes, model = float(sys.argv[1]), sys.argv[2]
    nox.ROOM.model = model
    end, r, S = time.time() + minutes * 60, random.Random(4), nox.STUDY
    S.away = lambda *a: time.time() < end
    d, n = S.load(), 0
    try:
        while S.away():
            t, before, note = time.time(), len(d["kept"]), d["note"]
            S.step(d, r)
            n += 1
            if n < 4 or n % 10 == 0 or d["note"] != note:
                print(f"{n}: {time.time() - t:.0f}s, kept {len(d['kept']) - before}, all {len(d['kept'])}, {d['score']} {d['note']}", flush=True)
    except nox.Back:
        print("stopped in the middle of a sentence")
    S.away = lambda *a: True
    S.test(d)
    print("AT THE END", d["first"], d["score"], d["note"])
    for k in [*study.WANTS, "none"]:
        print(" ", k, sum(b == k for _, b in d["kept"]), [a for a, b in d["kept"] if b == k][:9])
    for name, b in (("as he comes", None), ("only the ways I wrote", next(c for i in range(30) if study.careful(c := study.learn([], i)) == 0)), ("after studying", S.brain)):
        got, misses = exam(b)
        print(f"SEALED {name}: {got[0]} of {got[1]} right, {got[2]} wrong, {got[3]} more after asking, {got[4]} asked for nothing")
    print("MISSED", misses)
    # hanging up: he has to stop right away when you're back, and the AI has to be free for you
    S.away = lambda *a: True
    short = {"type": "object", "properties": {"say": {"type": "string", "maxLength": 5}}, "required": ["say"]}
    S.ask("Say hi.", short, 0)
    t = time.time()
    S.ask("Say hi.", short, 0)
    usual = time.time() - t
    t = time.time()
    S.away = lambda *a: time.time() < t + 4
    try:
        S.ask("Name 200 animals.", {"type": "object", "properties": {"list": {"type": "array", "minItems": 200, "items": {"type": "string"}}}, "required": ["list"]}, .5)
        print("didn't need to stop")
    except nox.Back:
        print(f"STOPPED {time.time() - t - 4:.2f}s after you came back")
    S.away = lambda *a: True
    t = time.time()
    S.ask("Say hi.", short, 0)
    print(f"STOPPED for real: the next question took {time.time() - t:.1f}s, usually {usual:.1f}s")
