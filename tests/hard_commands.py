"""Nox's gym: long, messy commands checked against the real language model.

    ~/Nox/venv/bin/python tests/hard_commands.py [rounds]

Each line is what someone says and what should happen, in order: "kind:word that must be in the target".
Nothing is really done; this only checks that Nox understood."""
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path[:0] = [str(Path.home() / "Nox"), str(Path(__file__).resolve().parent.parent)]
import nox  # noqa: E402

APPS = {a: a for a in ("Discord", "Spotify", "Notes", "Blender", "Safari", "Google Chrome", "Calendar", "Claude",
                       "Visual Studio Code", "Terminal", "Photos", "Messages", "BambuStudio", "Calculator")}
HARD = [
    ("open that art program, the blender one, and also my music", "open_app:blender open_app:spotify"),
    ("I'm bored of this song and I wanna draw in 3D", "music:next open_app:blender"),
    ("pull up discord, hit the friends tab, look for Marco and let him know I'll be there in five", "message:marco"),
    ("hey can you message Ana on discord that practice is cancelled then open my calendar", "message:ana open_app:calendar"),
    ("what did Marco want on Discord", "read_chat:marco"),
    ("click new message in Discord and type hello there", "click:new message type_text:hello there"),
    ("go in Notes, click new note, then type buy more filament", "open_app:notes click:new note type_text:buy more filament"),
    ("I need to focus, so close discord and spotify, open my notes and set a timer for 25 minutes",
     "close_app:discord close_app:spotify open_app:notes reminder:25"),
    ("make me a big essay about why sharks matter and put it in the folder", "ask_claude:shark"),
    ("write me a python game with levels and a boss", "ask_claude:game"),
    ("open Claude and tell it to make slides about volcanoes for school", "ask_claude:volcano"),
    ("look up how to fix a stringy 3D print and open Bambu Studio", "web_search:string open_app:bambu"),
    ("find that file I made about the solar system", "open_file:solar system"),
    ("get rid of everything distracting, like discord and spotify", "close_app:discord close_app:spotify"),
    ("remind me when half an hour goes by to take the pizza out", "reminder:half"),
    ("open the code editor and the terminal and then github", "open_app:visual studio code open_app:terminal open_site:github"),
    ("tell Marco on Discord happy birthday, then play my music again, then close Discord",
     "message:marco music: close_app:discord"),
    ("could you maybe get my calculator going, I gotta do math", "open_app:calculator"),
    ("throw on some tunes and start a new survival world in Minecraft called Base Two",
     "music: minecraft_new_world:base two"),
    ("have my guy in minecraft grab like thirty iron and then come home", "autopilot:iron autopilot:home"),
    # twenty steps
    ("okay so open Discord, open Spotify, close Safari, open my notes, set a timer for ten minutes, "
     "get that terminal thing up, look up the weather on Mars, close the calendar, open YouTube, add a chess widget, "
     "change the wallpaper to space, open Google Chrome, remind me in two hours to feed the dog, "
     "message Ana on Discord that I'm almost done, open Photos, close Blender, open GitHub, "
     "pull up my science project file, open the calculator, and then lock my computer",
     "open_app:discord open_app:spotify close_app:safari open_app:notes reminder:ten open_app:terminal web_search:mars "
     "close_app:calendar open_site:youtube add_widget:chess wallpaper:space open_app:chrome reminder:two hours "
     "message:ana open_app:photos close_app:blender open_site:github open_file:science project open_app:calculator privacy:"),
]
# Written after tuning and never used to tune, to see if Nox really understands or just learned the list above
FRESH = [
    ("fire up Safari and quit whatever is playing music, I mean Spotify", "open_app:safari close_app:spotify"),
    ("message Leo on Discord that the server is back up", "message:leo"),
    ("I wanna print something, get Bambu going, and time me fifteen minutes", "open_app:bambu reminder:15"),
    ("write a report on black holes for me", "ask_claude:black hole"),
    ("where did I put that math worksheet, open it", "open_file:math"),
    ("close Photos, then see what Ana said on Discord", "close_app:photos read_chat:ana"),
    ("can you google the best chess openings and pull up Calendar", "web_search:chess open_app:calendar"),
    ("start my editor, start the terminal, and skip this track", "open_app:visual studio code open_app:terminal music:next"),
    ("in Notes click on share", "click:share"),
    ("go chop some wood in Minecraft and then head home", "autopilot:wood autopilot:home"),
]
# A second unseen batch, written after the first one was used to fix things
FRESH2 = [
    ("get my calendar up and kill Safari", "open_app:calendar close_app:safari"),
    ("ping Sofia on Discord and say I can't make it tonight", "message:sofia"),
    ("start a timer for the noodles, like four minutes", "reminder:four"),
    ("code me a website for my lemonade stand", "ask_claude:lemonade"),
    ("search for cheap ESP32 boards then open the terminal", "web_search:esp32 open_app:terminal"),
    ("in Discord press the mute button", "click:mute"),
    ("open Photos and Messages, close Notes, then next song", "open_app:photos open_app:messages close_app:notes music:next"),
    ("I lost my history slides, find them", "open_file:history"),
    ("tell Leo on Discord what time practice starts tomorrow, it's at six", "message:leo"),
    ("ask Claude to explain how black holes work", "ask_claude:black holes"),
]
# Third unseen batch
FRESH3 = [
    ("bring up my browser and tap the share button in Notes", "open_app:safari click:share"),
    ("I'm done with Blender, get rid of it, and open Bambu Studio", "close_app:blender open_app:bambu"),
    ("where's my science fair poster", "open_file:science fair poster"),
    ("dm Max on Discord to bring his charger", "message:max"),
    ("write a letter to my principal about longer lunch", "ask_claude:lunch"),
    ("what's Sofia saying on Discord", "read_chat:sofia"),
    ("open YouTube, pause the music and remind me at 8 to do homework", "open_site:youtube music: reminder:8"),
    ("look up when the next Minecraft update comes out", "web_search:minecraft update"),
    ("get me the terminal and also type hello world", "open_app:terminal type_text:hello world"),
    ("close Safari Discord and Notes", "close_app:safari close_app:discord close_app:notes"),
]
REMEMBER = [          # what happened before, the command, what should happen
    ([("open Discord", "Opened Discord"), ("open Spotify", "Opened Spotify")], "close that", "close_app:spotify"),
    ([("open Discord", "Opened Discord"), ("open Spotify", "Opened Spotify")], "no, the other one, close that instead",
     "close_app:discord"),
    ([("open Blender", "Opened Blender"), ("close that", "Closed Blender")], "actually open it again", "open_app:blender"),
    ([("open my notes", "Opened Notes")], "close it and open Safari", "close_app:notes open_app:safari"),
]


def fits(actions, want):
    """Right steps in the right order. 'kind:word' pairs may have spaces, so split on known kinds."""
    kinds = [*nox.KINDS, "music", "wallpaper", "add_widget", "privacy"]
    pairs, words = [], want.split()
    for w in words:
        kind, colon, rest = w.partition(":")
        if colon and kind in kinds:
            pairs.append([kind, rest])
        else:
            pairs[-1][1] += " " + w
    if len(actions) != len(pairs):
        return False
    same = {"music": ("music", "open_app")}                 # playing music may just open the player
    return all(a["type"] in same.get(k, (k,)) and w.lower() in f'{a["target"]} {a.get("text", "") if k in ("reminder", "web_search") else ""}'.lower()
               for a, (k, w) in zip(actions, pairs))


def main():
    rounds = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    nox.Memory.FILE = Path("/tmp/nox-gym-memory.json")
    server = None
    if not nox.ollama_up():
        server = subprocess.Popen([shutil.which("ollama") or "/opt/homebrew/bin/ollama", "serve"],
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        while not nox.ollama_up():
            time.sleep(0.5)
    good = total = 0
    fresh = [0, 0]
    for _ in range(rounds):
        for past, said, want in [([], s, w) for s, w in HARD + FRESH + FRESH2 + FRESH3] + REMEMBER:
            nox.MEMORY.forget()
            for you, did in past:
                nox.MEMORY.add(you, did)
            start = time.time()
            try:
                got = list(nox.steps(said, APPS))
            except Exception as e:
                got = [{"type": "crash", "target": repr(e)}]
            hit = fits(got, want)
            good, total = good + hit, total + 1
            if (said, want) in FRESH3:
                fresh = [fresh[0] + hit, fresh[1] + 1]
            print(f"{'ok  ' if hit else 'MISS'} {time.time() - start:5.1f}s  {said[:90]}", flush=True)
            if not hit:
                print("      wanted", want)
                print("      got   ", json.dumps([f'{a["type"]}:{a["target"]}' + (f' [{a["text"]}]' if a.get("text") else "")
                                                 for a in got]), flush=True)
    if server:
        server.terminate()
    print(f"{good} of {total}, and {fresh[0]} of {fresh[1]} on the unseen batch")
    return good / total


if __name__ == "__main__":
    sys.exit(main() < 0.85)
