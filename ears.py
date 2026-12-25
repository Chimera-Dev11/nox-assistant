"""A second listen. The speech model writes down whatever it thinks it heard, even "close the furry". Here the same model gets the sound again
and says how well each real command fits it: "close Safari", "open Claude", "skip this song". It uses the model that's already loaded, and keeps nothing."""
import re
import numpy as np

COMMON = """louder|quieter|turn it up|turn it down|turn the volume up|turn the volume down|mute|unmute|max volume|pause|play|pause the music|play some music|play music|stop the music|next song|skip this song|previous song|go back a song
brighter|dimmer|make the screen brighter|make the screen darker|dark mode|light mode|take a screenshot|what time is it|what day is it|what's the weather|flip a coin|tell me a joke|lock my screen|empty the trash|close everything|close all my apps
close this tab|new tab|open a new tab|close this window|go back|refresh|scroll down|scroll up|full screen|copy that|paste it|undo|stop|never mind|cancel|go to sleep|set a timer for one minute|set a timer for five minutes|set a timer for ten minutes
set a timer for twenty minutes|set a timer for thirty minutes|cancel the timer|what are my reminders|read my reminders|privacy mode|school mode|easy mode|whisper mode|gaming mode|study mode|open my downloads|open downloads|open documents|open settings
open YouTube|open Gmail|open Google|open Netflix|open TikTok|open Instagram|open ChatGPT|open Google Docs|open WhatsApp|open Roblox|open Minecraft|open Minecraft and make a new world""".replace("\n", "|").split("|")
KNOWN = {c.lower() for c in COMMON}
# How much worse a real command may fit than the words he wrote down, the worst fit that still counts, and how clearly it has to beat the next one.
# Set with 720 clips: Mexican accents, light and strong, half of them with echo, music or a cut-off start. Right went from 449 to 528 of 560,
# and he acted on 2 of the 160 sentences that weren't for him. Both only opened an app
MARGIN, FLOOR, GAP = 1.0, -1.5, .15
CAREFUL, STRICT = re.compile(r"close|empty|turn off|lock|cancel|go to sleep"), .4      # these have to fit better
LEAD = re.compile(r"^((?:(?:hey|hi|ok|okay|yo)[\s,]+\w+[\s,.!]+)?(?:(?:no|um|uh|so|okay)[\s,]+)?(?:i said[\s,]+)?(?:(?:can|could|will|would) you )?(?:please )?)", re.I)
KEEP = 64                                                          # how many are still in the race after each piece of a word


def phrases(apps, sites=()):
    """Everything short he could have been told, with the apps on this Mac."""
    names = [a for a in dict.fromkeys(apps) if 2 < len(a) < 26]
    return list(dict.fromkeys([*COMMON, *(f"open {a}" for a in names), *(f"close {a}" for a in names), *(f"open {s}" for s in sites)]))


def leads(text):
    """How the sentence starts, the way it was heard, and without it."""
    lead = LEAD.match(text)[1]
    return list(dict.fromkeys([lead, "", "Can you "]))


def rank(audio, model, tokenizer, prompt, wanted, mx):
    """[(how well it fits, sentence)], best first. The score is the average for each piece, so long and short ones can be compared."""
    from mlx_whisper.audio import N_FRAMES, N_SAMPLES, log_mel_spectrogram, pad_or_trim
    mel = pad_or_trim(log_mel_spectrogram(audio, n_mels=model.dims.n_mels, padding=N_SAMPLES), N_FRAMES, axis=-2).astype(model.decoder.ln.weight.dtype)
    sound = model.embed_audio(mel[None])
    start = ([tokenizer.sot_prev] + tokenizer.encode(" " + prompt.strip())[-(model.dims.n_text_ctx // 2 - 1):] if prompt else []) + list(tokenizer.sot_sequence_including_notimestamps)
    lists = {s: tuple(tokenizer.encode(" " + s.strip())) + (tokenizer.eot,) for s in wanted}
    logits, cache, _ = model.decoder(mx.array([start]), sound)
    odds = lambda x: x.astype(mx.float32) - mx.logsumexp(x.astype(mx.float32), axis=-1, keepdims=True)      # noqa: E731
    here = {(): (0.0, None)}
    table, rows = odds(logits[:, -1]), {(): 0}
    done, alive = {}, dict(lists)
    for depth in range(max(map(len, lists.values()))):
        reach = {}
        need = {(t[:depth], t[depth]) for t in alive.values()}
        mx.eval(table)
        table = np.asarray(table)
        for head, piece in need:
            reach[head + (piece,)] = here[head][0] + float(table[rows[head], piece])
        for s, t in list(alive.items()):
            if len(t) == depth + 1:
                done[s] = reach[t] / len(t)
                del alive[s]
        best = sorted({t[:depth + 1] for t in alive.values()}, key=lambda h: -reach[h])[:KEEP]
        alive = {s: t for s, t in alive.items() if t[:depth + 1] in set(best)}
        if not alive:
            break
        order = mx.array([rows[h[:-1]] for h in best])
        cache = [((k[order], v[order]), cross) for (k, v), cross in cache]
        logits, cache, _ = model.decoder(mx.array([[h[-1]] for h in best]), sound, kv_cache=cache)
        table, rows, here = odds(logits[:, -1]), {h: i for i, h in enumerate(best)}, {h: (reach[h], None) for h in best}
    return sorted(((v, s) for s, v in done.items()), reverse=True)


def better(audio, text, command, model, tokenizer, prompt, commands, mx):
    """The real command he most likely heard, or what he wrote down if none of them fit."""
    own = text.strip()[:160]
    tries = {lead + c if lead else c: c for lead in leads(own) for c in commands}
    tries = {s[:1].upper() + s[1:] + ".": c for s, c in tries.items()}
    tries.setdefault(own, None)
    scores = rank(audio, model, tokenizer, prompt, list(tries), mx)
    mine = next((v for v, s in scores if s == own), None)
    real = [(v, tries[s]) for v, s in scores if tries[s]]
    if not real:
        return command
    fit, best = real[0]
    second = next((v for v, c in real if c != best), -99)
    room = STRICT if CAREFUL.match(best) else MARGIN
    return best if fit >= FLOOR and fit - second >= GAP and (mine is None or fit >= mine - room) else command
