"""How Nox studies while you're away. The AI on this Mac makes up new ways to say everyday things, and then, without seeing which is which, it has
to say what each one means. Only the ones that match are kept. He learns from three of every four and is tested on the fourth, and what he learned
counts only if his score went up and he still leaves alone everything that wasn't an order."""
import collections, random, re, zlib
from coach import Coach, NOT_NOW, marks, messy, spin

# what it's called: (the plain way to say it, what it means, ways people say it)
WANTS = {
    "open": ("open APP", "open or start the app", ["[open|start|launch|pull up|bring up|fire up|load|run] [|up ]APP", "[get|have] APP [open|up|going|running]", "[i need|i want|let me see|take me to|show me|gimme] APP", "[can we|let's] [use|get on|go on|hop on] APP", "APP [open it|please|now]"]),
    "close": ("close APP", "close or quit the app", ["[close|quit|exit|kill|shut|end|stop] [|down ]APP", "[get rid of|get out of|make] APP [|go away]", "i'm [done|finished] with APP", "i don't need APP [anymore|now]", "APP [close it|can go away|off]"]),
    "louder": ("louder", "make the sound louder", ["[turn it|turn the volume|turn the sound|crank it|bump it] up", "[make it|a bit|little] louder", "i can't hear [it|this|anything]", "[raise|increase|more] [the |]volume", "it's too quiet"]),
    "quieter": ("quieter", "make the sound quieter", ["[turn it|turn the volume|turn the sound|bring it] down", "[make it|a bit|little] quieter", "[it's|this is|that's] too loud", "[lower|decrease|less] [the |]volume", "not so loud"]),
    "mute": ("mute", "turn the sound all the way off", ["[mute|silence] [it|everything|the sound|this]", "[no|kill the|cut the|turn off the] [sound|audio]", "make it [silent|quiet completely]", "sound off"]),
    "unmute": ("unmute", "turn the sound back on after muting", ["unmute[| it| everything]", "[turn|put|bring] the sound back[| on]", "sound [back |]on", "i want sound again"]),
    "pause": ("pause the music", "pause the song that's playing", ["[pause|stop|hold] [the |this |my ][music|song]", "[stop|quit] playing", "give the music a break", "no more music[| for now]"]),
    "play": ("play music", "start or continue playing music", ["[play|start|continue|resume] [the |some |my |]music", "[put on|turn on] [some |the |]music", "[keep|start] playing", "i want to [hear|listen to] [some |]music", "music please"]),
    "next": ("next song", "skip to the next song", ["[next|skip][| song| one| track| this song]", "[play|go to|put on] the next [one|song|track]", "i don't like this [song|one]", "[change|switch] the song", "different song"]),
    "previous": ("previous song", "go back to the song before", ["[previous|last] [song|track|one]", "go back [a|one] song", "[play|put] that [last |]one again", "[play|go back to] the song before"]),
    "brighter": ("brighter", "make the screen brighter", ["[make|turn] [the |my ]screen [brighter|up]", "[turn up|raise|more] [the |]brightness", "[the|my] screen is too dark", "i can't see [the|my] screen"]),
    "dimmer": ("dimmer", "make the screen less bright", ["[make|turn] [the |my ]screen [dimmer|darker|down]", "[turn down|lower|less] [the |]brightness", "[the|my] screen is too bright", "dim [it|the screen]"]),
    "dark": ("dark mode", "switch the computer to dark mode", ["[turn on|put on|switch to|use|go to|i want] dark mode", "make everything [dark|black]", "dark [theme|colors] please"]),
    "light": ("light mode", "switch the computer to light mode", ["[turn on|put on|switch to|use|go to|i want] light mode", "[turn off|no more|get out of] dark mode", "make everything [white|light]"]),
    "shot": ("take a screenshot", "take a screenshot", ["[take|grab|get|snap] a [screenshot|screen shot|picture of my screen|picture of the screen]", "[capture|save] [the|my] screen", "screenshot[| this| that]"])}
ASKS = {"close"}                                               # a guess at one of these waits for your yes
NOTHING = ["[don't|do not|never|please don't] [open|close|start|play|pause|mute|skip|turn down|turn up] [APP|the music|it|this]", "[why|how come] [is|does|did] [APP|the music|the screen|it] [so loud|closing|so dark|not working|open|stop]",
           "[should i|did i|can you ever|do you] [open|close|use|like|mute|play] [APP|music|dark mode|it]", "my [brother|mom|friend|sister|teacher] [opened|closed|likes|hates|was using|turned off] [APP|the music|dark mode|the sound]",
           "i [was about to|almost|already|forgot to|used to] [open|opened|close|closed|play|use|mute|pause] [APP|music|it|the song]", "[APP|the music|that song|dark mode] [is|was] [cool|so good|really loud yesterday|boring|better than before|my favorite]",
           "[what is|who made|how much is|when did] [APP|dark mode|this song|a screenshot]", "[tell|text|ask|remind] [leo|mom|me|her] [to|about] [open|close|play|the music|APP|mute]", "[the weather|my homework|the game|dinner|my room] [is|was] [nice|hard|fun|too dark|too loud|ready]",
           "i [like|love|hate|miss] [APP|this song|music|dark mode|loud music]", "[never mind|forget it|wait no|not that]", "[the|a|that] [next|last|previous|first|new] [song|one|track|game|day] [is|was|of|on|in] [the|my|a] [list|album|show|week|movie|radio]", "[my|the|his|a] [phone|tv|book|dog|friend|room|house|car|tablet] [is|was|has|looks] [bright|brighter|dark|quiet|loud|open|closed|a dark one]",
           "[take|make|draw|get|show me] [a picture|a photo|a video|a drawing] of [my dog|my friend|the car|the moon|us]", "i [can't|can] [hear|see|find|open] my [friend|sister|homework|phone|shoes|book]", "we [have|need|want|got] a [dark|quiet|loud|bright|new] [room|house|car|street|game]",
           "[turn|put|bring|get] [the light|the tv|the fan|the oven|my shoes|the dog|the volume knob] [on|off|down|back|out]", "[play|start|stop|skip|close|open] [outside|the game|running|yelling|class|the door|the window|lunch|a book]", "[that|this] [movie|game|video|picture|app] [is|was] [too loud|so dark|bright|over|good]"]
# He's never taught these. If a new lesson would make him act on even one, the lesson is thrown away
LEAVE = """don't you dare close APP|i closed APP already|why did APP open|is APP safe for kids|APP is so loud in the car|my mom said no APP today|what do you think about APP|i wish APP was free|he said open APP but i didn't|should i mute my friend
i was going to skip school|the next song on the list is sad|my screen broke|i like when it's dark outside|turn left at the light|the light in my room is on|close the door please|open the window it's hot|play outside with your brother|my phone screen is brighter
i can't hear my mom|stop yelling|the music teacher is nice|pause for a second and think|we have a quiet house|it's too loud at school|take a picture of my dog|i took a screenshot yesterday|how do i take a screenshot|what does mute mean|skip to the part where he wins
nobody uses APP anymore|APP won the award|i might open APP later|did you close APP|maybe we should play a game|dark chocolate is better|light blue is my favorite color|who sings this song|i was playing music all day|do not turn it up|never open APP again
let me tell you about APP|she turned the volume down|the volume of a cube is hard|how loud is a rocket|last song of the concert|i'm not done with APP|don't stop the music|the previous owner left|previous homework was easier|what time does the show start""".replace("\n", "|").split("|")
APPS = ("Spotify", "Discord", "Notes", "Safari", "Chrome", "Minecraft", "Calculator", "Photos")
OUT = re.compile(r"^(?:i (?:was|already|almost|just (?!want|need)|said|didn'?t|like|love|hate|used|might|took|closed|opened|forgot)|my (?:brother|sister|mom|dad|friend|teacher)|i(?:'m| am) not|i never|we (?:have|got|need)|he|she|they|who|what (?:is|does|do|did|time)|how (?:do|does|much|loud)|did|does|should|why|maybe|nobody)\b"
                 r"|\b(?:yesterday|later|tomorrow|homework|school|teacher)\b", re.I)


def tested(sentence):
    """One of every four is only for the test, always the same ones."""
    return zlib.crc32(sentence.encode()) % 4 == 0


VOTES, MOST = 7, 5                                              # he learns seven times over. All seven agree: he does it. Five or six: he asks


def guess(brains, ws, need=VOTES):
    """What he thinks you want, or None when not enough of them agree."""
    k, n = collections.Counter(one(c, ws) for c in brains or [None]).most_common(1)[0]
    return k if n >= need else None


def one(c, ws, least=.55):
    said = " ".join(ws)
    if c is None or not 1 < len(ws) < 15 or NOT_NOW.search(said) or OUT.search(said) or re.search(r"\d", said) or sum(f"w:{w}" not in c.w for w in ws) > len(ws) // 6:
        return None
    k, sure = c.answer(ws)
    return k if k in WANTS and sure >= least and ("APP" in ws) == ("APP" in WANTS[k][0]) else None


def learn(kept, seed=0, still=lambda: None):
    """still() is asked before each one, so it can stop in the middle."""
    return [still() or brain(kept, seed * VOTES + i + 1) for i in range(VOTES)]


def brain(kept, seed, rounds=14, each=700):
    """One new brain, from the ways written above plus everything he made up and checked. The average of the later rounds, which is steadier than the last."""
    r, c, total, used = random.Random(seed), Coach({}, [*WANTS, "none"]), {}, 0
    kept = [(marks(s), k) for s, k in kept if not tested(s)]
    for n in range(rounds):
        for _ in range(each):
            if kept and r.random() < .5:
                ws, k = r.choice(kept)
            else:
                k = r.choice(list(WANTS)) if r.random() < .6 else "none"
                ws = marks(messy(spin(r.choice(WANTS[k][2] if k in WANTS else NOTHING), r), r))
            c.learn([w if w.isupper() or r.random() > .12 else "?" for w in ws], k, push=1.0 if n < rounds // 2 else .4)
        if n >= rounds // 3:
            used += 1
            for s, d in c.w.items():
                t = total.setdefault(s, {})
                for k, v in d.items():
                    t[k] = t.get(k, 0) + v
    return Coach({s: {k: round(v / used, 2) for k, v in d.items()} for s, d in total.items()}, [*WANTS, "none"])


def score(c, kept, known=lambda s: None):
    """(right, wrong thing done, asked) on the sentences saved for the test. known(sentence) is what he gets without any of this."""
    right = wrong = asked = 0
    for s, k in kept:
        if tested(s):
            asked += 1
            got = known(s) or guess(c, marks(s)) or "none"
            right += got == k
            wrong += got not in (k, "none")
    return right, wrong, asked


def careful(c):
    """How many of the ones to leave alone he'd act on. It has to be none."""
    return sum(guess(c, marks(s)) is not None for s in LEAVE)


def write(ask, k, r, many=8):
    """The AI makes up new ways to say one thing. [(sentence with APP in it, k)]"""
    app = r.choice(APPS)
    show = lambda ways: "\n".join("- " + spin(w, r).replace("APP", app) for w in r.sample(ways, min(4, len(ways))))
    if k == "none":
        text = (f"A kid is talking near a computer, but NOT asking it to do anything. Write {many} short things the kid could say about {app}, music, the volume or the screen. "
                f"Mix them: opinions, stories about what happened, questions, plans for later, and saying not to do something. Never write an order.\nLike these:\n{show(NOTHING)}")
    else:
        text = (f"Write {many} different ways a kid could ask a computer out loud to {WANTS[k][1].replace('the app', app)}. Short and casual, the way kids really talk. "
                f"Use different words each time, not the same sentence with one word changed. Each one has to mean exactly that and nothing else{f', and has to say {app}' if 'APP' in WANTS[k][0] else ''}.\nLike these, but new:\n{show(WANTS[k][2])}")
    got = ask(text, {"type": "object", "properties": {"say": {"type": "array", "minItems": many, "maxItems": many, "items": {"type": "string", "maxLength": 90}}}, "required": ["say"]}, .9)
    out = []
    for s in (got.get("say") or []) if isinstance(got, dict) else []:
        s = re.sub(rf"\b{app}\b", "APP", re.sub(r"\s+", " ", str(s).replace("\u2019", "'")).strip(" .!?-\"'"), flags=re.I)
        ws = marks(s)
        if 1 < len(ws) < 15 and (k == "none" or ("APP" in ws) == ("APP" in WANTS[k][0])) and ws.count("APP") < 2 and not re.search(r"[^\x20-\x7e]", s):
            out.append((" ".join(ws), k))
    return out


def check(ask, made, r):
    """The AI reads them mixed up, without the answers, and says what each one means. Only the ones that match are kept."""
    made = r.sample(made, len(made))
    app = r.choice(APPS)
    menu = "\n".join(f"{k}: {means.replace('the app', app)}" for k, (_, means, _) in WANTS.items())
    text = (f"People said these near a computer. For each number, pick what they want the computer to do right now.\n{menu}\nnone: nothing. It's a story, an opinion, a question, something for later, or saying not to\n\n"
            + "\n".join(f"{i + 1}. {s.replace('APP', app)}" for i, (s, _) in enumerate(made)))
    item = {"type": "object", "properties": {"n": {"type": "integer"}, "wants": {"type": "string", "enum": [*WANTS, "none"]}}, "required": ["n", "wants"]}
    got = ask(text, {"type": "object", "properties": {"list": {"type": "array", "minItems": len(made), "maxItems": len(made), "items": item}}, "required": ["list"]}, 0)
    said = {x.get("n"): x.get("wants") for x in (got.get("list") or []) if isinstance(x, dict)} if isinstance(got, dict) else {}
    return [(s, k) for i, (s, k) in enumerate(made) if said.get(i + 1) == k]
