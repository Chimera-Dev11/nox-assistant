"""How Nox trains himself to understand people. He makes up sentences, answers them, looks at what he got wrong, and learns from that.
What he learns is about the words around a file, never the file: names are swapped for FILE before anything is kept.
python3 coach.py train      trains from nothing and writes taught.json
python3 coach.py exam       his score on sentences he never practiced"""
import collections, json, random, re, sys
from pathlib import Path

PLACES = r"downloads?|desktop|documents?|pictures?|photos?|movies|videos?|music"
KIND = r"pdfs?|screen ?shots?|photos?|pictures?|images?|pics?|videos?|movies|songs?|essays?|documents?|docs?|spreadsheets?|zips?|zip files?|dmgs?|installers?"
FILLS = ("um", "uh", "like", "so", "ok", "okay", "hey", "yo", "bro", "please", "just", "real", "quick", "actually", "well", "kinda", "man", "dude")

# ---- what people say. [a|b] picks one, and [|x] may leave it out
SAY = {
    "move": ["[move|put|stick|drag|slide|transfer|send|throw|drop|bring|shift|relocate|stash|toss|place|store|save|keep] [the |my |that |]FILE [to|in|into|on|onto|over to|inside] [the |my |]PLACE[| folder]", "[take|grab|get] [the |my |]FILE[| out of PLACE| off my PLACE| from PLACE] and [put|move|stick|drop] it [in|on|to|into] [my |the |]PLACE",
             "[get|pull|move] [the |my |]FILE [out of|off|from] [my |the |]PLACE [and |]into [my |the |]PLACE", "[the |my |]FILE [belongs|goes|should go|should be|needs to be|needs to go|has to go|should live|should stay|is supposed to be] [in|on|to|with] [my |the |]PLACE",
             "[i want|i need|i'd like|i'd rather have|i want to have|i would like] [the |my |]FILE [in|on|to be in|to go in|to be on] [my |the |]PLACE", "can we [get|have|put] [the |my |]FILE [on|in|onto|into] [the |my |]PLACE", "[in|on] [my |the |]PLACE put [the |my |]FILE", "FILE to [my |the |]PLACE", "make [the |my |]FILE [go to|go in|be in|be on] [my |the |]PLACE",
             "[why is|how come] [the |my |]FILE [not in|not on|in] [my |the |]PLACE [move it|put it there|fix that]", "[file|sort] [the |my |]FILE [away |]under PLACE", "[the |my |]FILE is in the wrong place it [goes|belongs|should be] [in|on] [my |the |]PLACE"],
    "copy": ["[copy|duplicate|back up|clone] [the |my |]FILE[| to my PLACE| to PLACE| onto the PLACE| in PLACE]", "[make|create|i need|i want|give me|keep] [a|another|a second|an extra|a spare] [copy|duplicate|backup] of [the |my |]FILE[| on my PLACE| in PLACE| to PLACE]", "[make|keep|put|save|leave] [a|another|an extra|a spare] [copy of |]FILE [on|in] [my |the |]PLACE",
             "i [want|need] [the |my |]FILE in both places [on|in] [my |the |]PLACE too", "[have|put] [the |my |]FILE [on|in] [my |the |]PLACE too [but keep the old one|and leave the first one]", "[make|get] me two of [the |my |]FILE"],
    "trash": ["[delete|trash|erase|remove|toss|dump|ditch|kill|nuke|bin|scrap|destroy|wipe|wipe out|get rid of|throw away|throw out|clear out|chuck] [the |my |that |]FILE[| for good| forever| please]", "i [don't need|don't want|hate|never need|am done with|no longer need|no longer want] [the |my |]FILE[| anymore| any more][| delete it| trash it| get rid of it| you can delete it| you can trash it]",
              "[the |my |]FILE [can go|has to go|needs to go|is trash|is garbage|is useless|is old delete it|isn't needed anymore]", "make [the |my |]FILE [disappear|go away|vanish|be gone]", "i'm [done|finished|over] with [the |my |]FILE [delete it|trash it|you can delete it|you can trash it|throw it out|get rid of it]", "[put|throw|drop|move|send] [the |my |]FILE [in|to|into] the [trash|bin|garbage|trash can]",
              "[take|get] [the |my |]FILE [off my computer|off my mac|out of here]", "i never want to see [the |my |]FILE again", "[lose|drop] [the |my |]FILE i don't need it"],
    "zip": ["[zip|zip up|compress|archive|pack|pack up|squeeze] [the |my |]FILE[| into a zip| up| please]", "[make|turn|put|shrink|squash|pack|change] [the |my |]FILE [into|in|to] a zip[| file]", "[make|create|give me|i need|i want] a zip [of|with|from|out of] [the |my |]FILE", "make [the |my |]FILE smaller [so i can send it|with a zip|in a zip]"],
    "unzip": ["[unzip|extract|unpack|decompress|uncompress|unarchive] [the |my |]FILE[| zip| please| for me]", "[open up|open|undo] [the |my |]FILE zip", "[get|take] [the files|everything|the stuff] out of [the |my |]FILE[| zip]", "[what's inside|what's in|show me what's in] [the |my |]FILE zip[| open it up| open it]", "turn [the |my |]FILE [back into a folder|into a folder]"],
    "open": ["[open|open up|pull up|bring up|show me|show|launch|display|load] [the |my |that |]FILE[| for me| please]", "[let me|can i|i want to|i wanna|i need to|i gotta|i have to] [see|look at|read|check|view|open|work on|edit|finish|watch] [the |my |]FILE", "[i need|get me|give me] [the |my |]FILE[| up on the screen| open| right now]", "[put|get|throw] [the |my |]FILE up on [the |my |]screen", "[start|play] [the |my |]FILE file"],
    "find": ["[where is|where's|where did i put|where did i save|where did you put|where are|find|locate|look for|search for|track down] [the |my |]FILE[| at| file]", "[where did|where'd] [the |my |]FILE [go|end up]", "i [can't find|lost|can't see|misplaced|don't know where i put|don't know where i saved] [the |my |]FILE[| where is it| where did it go| help]", "[what|which] folder [is|has] [the |my |]FILE[| in]",
             "[any idea|do you know|tell me|can you tell me] where [the |my |]FILE [is|went|ended up|is at]", "[do i have|is there|did i save] [a |the |my |any |]FILE[| somewhere| on here| on this computer| in my PLACE]", "have you seen [the |my |]FILE", "[the |my |]FILE where is it"],
    "size": ["how [big|large|heavy] is [the |my |]FILE", "what's the size of [the |my |]FILE", "how [much space|many megabytes|much storage] [does|is] [the |my |]FILE [take|take up|use|using]", "is [the |my |]FILE [big|huge|small|really big|too big]", "how many megabytes is [the |my |]FILE", "[the |my |]FILE how big is it"],
    "date": ["when did i [make|save|download|get|change|edit|write|create|last open|last edit] [the |my |]FILE", "how [old|new|recent] is [the |my |]FILE", "when [was|is] [the |my |]FILE [from|made|saved|created|downloaded|changed|last changed]", "what [day|date] is [the |my |]FILE from", "what day did i [make|save|download|get] [the |my |]FILE"],
    "list": ["[what's|what is|what do i have|what do i got|what files are|what have i got|what's all] [in|on] [my |the |]PLACE[| folder| right now]", "[list|show me|show|read me|tell me|name|say] [the files|my files|everything|all the files|the list of files|what's|what files are] [in|on] [my |the |]PLACE", "[show me|let me see|go through|read out] [my |the |]PLACE[| folder]", "[anything|is there anything|is anything] [in|on] [my |the |]PLACE"],
    "count": ["how many [files|things|KIND] [are in|are on|do i have in|do i have on|do i got in|did i leave on|in] [my |the |]PLACE", "count [the |my |all my |][files|things|KIND] [in|on] [my |the |]PLACE", "[what's the number of|tell me the number of|number of] [files|KIND] [in|on] [my |the |]PLACE"],
    "sort": ["[sort|clean|clean up|clean out|organize|tidy|tidy up|fix|fix up|declutter|arrange|straighten up|tidy out] [my |the |]PLACE[| folder| up| please| for me| by type| into folders]", "[my |the |]PLACE [is|are|looks|look|got] [|so |such |really |super |all |a |kind of ][messy|a mess|a disaster|gross|crazy|out of control|cluttered|terrible|bad|full of junk|horrible]",
             "put [everything|all the files|my files|all my stuff] in [my |the |]PLACE [where it belongs|where they belong|where they go|in folders|into folders|in the right folders|in order]", "i can't find anything in [my |the |]PLACE[| clean it up| fix it| it's a mess]", "[help me|can you help me] [clean|organize|sort] [my |the |]PLACE", "make [my |the |]PLACE [clean|neat|organized|look better|less messy]"],
    "biggest": ["[what's|what is|which is|show me|find] the [biggest|largest|heaviest] [file|thing|one][| in my PLACE| in PLACE| on my PLACE| i have]", "[what's|what is|what file is|what|which file is] [taking up|using|eating|hogging|eating up|filling up] [all my|the most|so much|all the|my] [space|storage|room]", "[which|what] file [is the biggest|takes the most space|is the largest|uses the most space]", "why is my [storage|computer|mac|PLACE] so full"],
    "newest": ["[what's|what was|which is|show me] the [newest|latest|last|most recent] [file|thing|one|download][| in my PLACE| i downloaded| that got downloaded| i got]", "what did i [just|last] download[| again]", "what [just|did i just] [got downloaded|finished downloading|download]", "[what|which] file is the newest[| in my PLACE]"],
    "folder": ["[make|create|add|start|set up|build|give me|i need|i want] [a|a new|me a|another|an empty] folder [called|named|for|and call it|and name it|with the name] NEW[| on my PLACE| in PLACE| in my PLACE]", "[make|create|start|set up|add|i need|i want] [a|a new|me a|] NEW folder[| on my PLACE| in PLACE| in my PLACE| on the PLACE]", "[make|create|i want|i need|put] [a|a new|me a] folder [on|in] [my |the |]PLACE [called|named|and call it|and name it|for] NEW", "new folder NEW[| on my PLACE| in PLACE]"],
    "rename": ["[rename|change the name of|retitle|relabel] [the |my |]FILE [to|as|into] NEW", "[call|name|label|title] [the |my |]FILE NEW[| instead| from now on]", "[change|switch|turn] [the |my |]FILE['s name|] to NEW", "[the |my |]FILE [should be called|needs to be called|is now called|should be named|has the wrong name call it|needs a new name call it|is named wrong it's] NEW", "i want [the |my |]FILE to be [called|named] NEW", "give [the |my |]FILE [the name|a new name] NEW"],
    "none": ["[don't|do not|never|please don't|you better not] [move|delete|touch|open|trash|rename|zip|copy|change|lose] [the |my |]FILE[| ever| to PLACE]", "[remind me to|i should|i forgot to|maybe i should|should i|did you|did i|have you|did you already|why did you|who|when should i|tell me tomorrow to|i already|i might] [move|delete|open|finish|rename|zip|copy|send|check] [the |my |]FILE[| tomorrow| later| yet| to PLACE| at 5]",
             "i [like|love|made|wrote|finished|worked on|hate how|remember|miss] [the |my |]FILE[| a lot| so much| yesterday| at school]", "[the |my |]FILE is [so cool|awesome|for school|due tomorrow|really hard|really good|about dogs|my favorite|almost done|pretty]", "my [teacher|mom|friend|brother|dad] [likes|loved|hates|made|wants|saw|asked about|has] [the |my |]FILE",
             "what is [a|an|the] FILE[| for| about]", "how do [i|you] [move|delete|rename|zip|copy|unzip|find] [a file|files|things|a folder|the FILE][| to PLACE| on a mac]", "[write|make|draw|send|email|text|explain|summarize|print|share] [me |][a |the |my |][FILE|new FILE][| to my mom| for school| about volcanoes]", "what does [the |my |]FILE [mean|say|do]", "[turn|put] on [some |the |]PLACE", "[play|pause|skip|stop|turn up|turn down] [the |some |my |][FILE|PLACE|song|video]",
             "[open|close|quit|launch] [safari|spotify|discord|chrome|notes|roblox|minecraft|the app|my email]", "[change|set|make] [my |the |][PLACE background|PLACE wallpaper|brightness|volume] [to 50|lighter|higher|blue]", "[what time is it|how are you|tell me a joke|good morning|thank you|what's the weather|who made you|i'm bored|never mind|what's 5 times 7|search for volcanoes|go to youtube|set a timer for 5 minutes]", "[go to|open|show] [my |the |]PLACE", "[add|put] [milk|eggs|FILE] [on|to] my [list|schedule|calendar]", "take a [picture|photo|video|screenshot]"]}
NAMES = ("robots", "math", "science stuff", "homework", "final essay", "chores", "trip photos", "history", "my game", "spanish", "stuff for mom", "lava", "old things", "week two", "art", "school", "fractions", "important")
SLOTTED = {"move": ("FILE", "PLACE"), "copy": ("FILE",), "trash": ("FILE",), "zip": ("FILE",), "unzip": ("FILE",), "open": ("FILE",), "find": ("FILE",), "size": ("FILE",), "date": ("FILE",), "list": ("PLACE",), "count": ("PLACE",), "sort": ("PLACE",), "biggest": (), "newest": (), "folder": (), "rename": ("FILE",)}


def spin(t, r):
    """One way to say it."""
    while m := re.search(r"\[([^\[\]]*)\]", t):
        t = t[:m.start()] + r.choice(m[1].split("|")) + t[m.end():]
    return re.sub(r"\s+", " ", t).strip()


def messy(t, r):
    """The way it comes out of a mouth: extra words, repeated words, missing small words."""
    ws = t.split()
    if r.random() < .3:
        ws = r.choice(("um", "ok", "hey", "yo", "so", "can you", "could you", "please", "can you please", "i need you to", "bro", "okay so", "go ahead and", "nox", "hey can you", "just", "alright")).split() + ws
    if r.random() < .15:
        ws.insert(r.randrange(len(ws) + 1), r.choice(FILLS))
    if r.random() < .12 and len(ws) > 4:
        small = [i for i, w in enumerate(ws) if w in ("the", "my", "a", "to", "it", "is", "in", "on")]
        if small:
            ws.pop(r.choice(small))
    if r.random() < .15:
        ws += r.choice(("please", "for me", "real quick", "right now", "thanks", "ok", "bro", "nox")).split()
    return " ".join(ws)


def marks(t):
    """The words he looks at."""
    t = re.sub(r"[^a-zA-Z0-9' ]", " ", t.replace("\u2019", "'"))
    ws = [w if w in ("FILE", "PLACE", "NEW", "KIND", "APP") else w.lower() for w in t.split()]
    return [w for w in ws if w not in ("um", "uh", "nox", "bro", "hey", "yo", "dude", "man", "please", "ok", "okay")]


def signs(ws):
    """What he goes by: each word, each pair, how it starts and ends, and what's in it."""
    ends = ["<", *ws, ">"]
    return ["bias", *(f"w:{w}" for w in ws), *(f"p:{a} {b}" for a, b in zip(ends, ends[1:])),
            f"has:{'F' * ('FILE' in ws)}{'P' * ('PLACE' in ws)}{'N' * ('NEW' in ws)}{'K' * ('KIND' in ws)}{'A' * ('APP' in ws)}", f"long:{min(len(ws) // 3, 4)}", *(f"after:{w}" for i, w in enumerate(ws) if "FILE" in ws[:i])]


# never a request, whatever else is in it
NOT_NOW = re.compile(r"^(?:please )?(?:don'?t|do not|never|you better not|did|have|should|how do|how can|how to|remind|why|who|when should|maybe|what if|is it ok|what does|what is a)\b(?! any)"
                     r"|\b(?:don'?t|do not|never|not) (?:\w+ )?(?:move|delete|touch|open|trash|rename|zip|copy|change|lose|remove|erase)\b|\b(?:tomorrow|later|yesterday|remind me)\b", re.I)


class Coach:
    def __init__(self, brain=None, kinds=None):
        self.w = collections.defaultdict(dict)                 # sign -> {task: how much it points there}
        for sign, more in (brain or {}).items():
            self.w[sign] = dict(more)
        self.kinds = list(kinds or SAY)

    def scores(self, ws):
        out = dict.fromkeys(self.kinds, 0.0)
        for s in signs(ws):
            for k, v in self.w.get(s, {}).items():
                out[k] += v
        return out

    def answer(self, ws):
        """(what he thinks it is, how sure: 0 and up)"""
        s = self.scores(ws)
        a, b = sorted(self.kinds, key=lambda k: -s[k])[:2]
        return a, (s[a] - s[b]) / max(3, len(ws)) ** .5

    def guess(self, ws, least=.3):
        """The task, or None when it isn't about files, he isn't sure, or he doesn't know most of the words."""
        said = " ".join(ws)
        strange = sum(f"w:{w}" not in self.w for w in ws if not w.isupper())
        if NOT_NOW.search(said) and not re.search(r"^(?:did i save|when did|have you seen|why is my)", said, re.I) or strange > max(1, len(ws) / 3):
            return None
        task, sure = self.answer(ws)
        if task == "none" or sure < least or any(slot not in ws for slot in SLOTTED[task]):
            return None
        need = {"biggest": r"space|storage|room|full|big\w*|large\w*|heav\w*", "newest": r"new\w*|latest|last|recent|download\w*", "folder": r"folder"}.get(task)
        return task if not need or re.search(rf"\b(?:{need})\b", said) else None

    def learn(self, ws, right, push=1.0, sure=1.2):
        """Learns from it if he got it wrong, or right but not sure. True if he already knew it."""
        got, margin = self.answer(ws)
        if got == right and margin >= sure:
            return True
        s = self.scores(ws)
        wrong = max((k for k in self.kinds if k != right), key=lambda k: s[k])
        for f in signs(ws):
            d = self.w[f]
            d[right] = d.get(right, 0) + push
            d[wrong] = d.get(wrong, 0) - push
        return got == right

    def brain(self, least=.05, digits=2):
        return {s: k for s, d in sorted(self.w.items()) if (k := {a: round(v, digits) for a, v in sorted(d.items()) if abs(v) > least})}


def sentences(r, many, keep=lambda i: True, extra=()):
    """[(words, task)], made up on the spot. keep picks which patterns to use, so some can be saved for the exam."""
    out, pool = [], [(k, t) for k, ts in SAY.items() for i, t in enumerate(ts) if keep((k, i, len(ts)))]
    for _ in range(many):
        if extra and r.random() < .15:
            out.append((marks(r.choice(extra)), "none"))
            continue
        k = r.choice(list(SAY)) if r.random() < .75 else "none"
        ts = [t for a, t in pool if a == k]
        if ts:
            t = messy(spin(r.choice(ts), r), r)
            t = " ".join(r.choice(NAMES) if w == "NEW" else w for w in t.split())
            out.append((marks(t), k))
    return out


def train(rounds=40, each=1500, seed=1, others=(), start=None, keep=lambda i: True, report=None):
    """He trains himself: make sentences up, answer them, learn from the wrong ones, again. The result is the average of all the rounds, which is steadier than the last one."""
    r, c, total, used = random.Random(seed), Coach(start), collections.defaultdict(lambda: collections.defaultdict(float)), 0
    for n in range(rounds):
        right = 0
        batch = sentences(r, each, keep, others)
        for ws, k in batch:
            ws = [w if w.isupper() or r.random() > .3 else "?" for w in ws]      # some words are hidden, so he can't just remember the sentence
            right += c.learn(ws, k, push=1.0 if n < rounds // 2 else .4)
        if report:
            report(n + 1, right / len(batch))
        if n >= rounds // 3:
            used += 1
            for s, d in c.w.items():
                for k, v in d.items():
                    total[s][k] += v
    return Coach({s: {k: v / used for k, v in d.items()} for s, d in total.items()})


def exam(c, r, many=1500, keep=lambda i: True, others=()):
    """(right, asked, acted when he shouldn't have)"""
    good = bad = 0
    qs = sentences(r, many, keep, others)
    for ws, k in qs:
        got, _ = c.answer(ws)
        good += got == k
        bad += k == "none" and got != "none"
    return good, len(qs), bad


if __name__ == "__main__":
    here = Path(__file__).parent
    others = [s for s in json.loads((here / "tests/other_talk.json").read_text())]
    hidden = lambda i: i[1] % 4 == 3                            # every fourth way of saying it is saved for the exam
    if sys.argv[1:] == ["exam"]:
        c = train(keep=lambda i: not hidden(i), others=others[::2], report=lambda n, s: print(f"round {n}: {s:.0%} right") if n % 8 == 1 else None)
        good, asked, bad = exam(c, random.Random(99), keep=hidden, others=others[1::2])
        print(f"on ways of saying it he never practiced: {good} of {asked}, and {bad} times he would have done something when he shouldn't")
    else:
        c = train(others=others, report=lambda n, s: print(f"round {n}: {s:.0%} right") if n % 8 == 1 else None)
        (here / "taught.json").write_text(json.dumps(c.brain(), separators=(",", ":")))
        print("saved", (here / "taught.json").stat().st_size // 1000, "KB")
