"""Has the Mac's own voice say commands, then checks the speech model hears them. Used by GitHub Actions."""
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import mlx.core as mx  # noqa: E402
import mlx_whisper  # noqa: E402
import nox  # noqa: E402

if "--cpu" in sys.argv:
    mx.set_default_device(mx.cpu)
apps = {a: a for a in ("Discord", "Spotify", "Notes", "Minecraft")}
good = total = 0
for said, want in [("Hey Nox, open Discord and Spotify.", ["open_app", "open_app"]),
                   ("Hey Nox, mining trip.", ["sequence"]),
                   ("Hey Nox, open Minecraft and make a new world.", ["minecraft_new_world"]),
                   ("Hey Nox, remind me in ten minutes to stretch.", ["reminder"]),
                   ("Hey Nox, mine twenty iron.", ["autopilot"]),
                   ("Hey Nox, lock my computer.", ["privacy"]),
                   ("I went to the store yesterday.", None)]:
    subprocess.run(["say", "-o", "said.aiff", said], check=True)
    subprocess.run(["afconvert", "-f", "WAVE", "-d", "LEI16@16000", "-c", "1", "said.aiff", "said.wav"], check=True)
    with wave.open("said.wav") as w:
        sound = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype("f4") / 32768
    text = " ".join(s["text"] for s in mlx_whisper.transcribe(
        sound, path_or_hf_repo="mlx-community/whisper-small-mlx", language="en", temperature=0.0,
        condition_on_previous_text=False, initial_prompt="The assistant is named Nox.")["segments"]).strip()
    command = nox.after_wake(text)
    got = None if command is None else [a["type"] for a in nox.quick_parse(command, apps) or []]
    total += 1
    good += got == want
    print("ok   " if got == want else "MISS ", repr(said), "-> heard", repr(text), "->", got, flush=True)
print(f"{good} of {total}")

# other names people might pick
for name in ("Layla", "Nora", "Jarvis", "Bella", "Nyx"):
    subprocess.run(["say", "-o", "said.aiff", f"Hey {name}, open Discord."], check=True)
    subprocess.run(["afconvert", "-f", "WAVE", "-d", "LEI16@16000", "-c", "1", "said.aiff", "said.wav"], check=True)
    with wave.open("said.wav") as w:
        sound = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype("f4") / 32768
    text = " ".join(s["text"] for s in mlx_whisper.transcribe(
        sound, path_or_hf_repo="mlx-community/whisper-small-mlx", language="en", temperature=0.0,
        condition_on_previous_text=False, initial_prompt=f"The assistant is named {name}.")["segments"]).strip()
    woke = nox.after_wake(text, name)
    print("ok   " if woke and "discord" in woke.lower() else "MISS ", "named", name, "-> heard", repr(text), flush=True)

# real time: feed the sentence in as it would arrive and note when each app would open
live_apps = {a: a for a in ("Discord", "Spotify", "Notes")}
subprocess.run(["say", "-o", "said.aiff", "Hey Nox, open Discord and Spotify, and then remind me in ten minutes to stretch."], check=True)
subprocess.run(["afconvert", "-f", "WAVE", "-d", "LEI16@16000", "-c", "1", "said.aiff", "said.wav"], check=True)
with wave.open("said.wav") as w:
    sound = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype("f4") / 32768
live, opened = nox.Live(live_apps), {}
for end in range(9600, len(sound) + 5760, 5760):                 # a look every 0.36 seconds
    text = " ".join(s["text"] for s in mlx_whisper.transcribe(
        sound[:end], path_or_hf_repo="mlx-community/whisper-small-mlx", language="en", temperature=0.0,
        condition_on_previous_text=False, initial_prompt="The assistant is named Nox.")["segments"]).strip()
    for hit in live.feed(nox.after_wake(text) or ""):
        live.done.append(hit)
        opened[hit[1]] = end / 16000
    print(f"      {end / 16000:4.1f}s {text}", flush=True)
print(f"opened while still talking ({len(sound) / 16000:.1f}s sentence):", opened)
good -= set(opened) != {"Discord", "Spotify"}
sys.exit(good < total - 1)
