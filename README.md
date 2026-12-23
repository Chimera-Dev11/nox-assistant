<div align="center">

<img src="docs/moon.gif" width="260" alt="The little moon waving, laughing, falling in love, spinning around, putting on sunglasses and dancing">

# Nox

**Say "hey Nox" and your Mac just does it.**

[![Tests](https://github.com/Chimera-Dev11/nox-assistant/actions/workflows/test.yml/badge.svg)](https://github.com/Chimera-Dev11/nox-assistant/actions/workflows/test.yml)
[![Installer](https://github.com/Chimera-Dev11/nox-assistant/actions/workflows/installer.yml/badge.svg)](https://github.com/Chimera-Dev11/nox-assistant/actions/workflows/installer.yml)

[Meet Nox](#meet-nox) | [Install](#install) | [What it does](#what-it-does) | [Pictures](#pictures) | [Privacy](#privacy-and-safety) | [Version log](CHANGELOG.md)

</div>

![The Nox home screen: the little moon, a Bible verse, two timers, a converter and a chess.com button](docs/dashboard.png)

Nox is a voice assistant that runs on your own Mac. No account and no subscription. It opens apps while you're still talking, handles 20 steps in one breath, and what you say stays on the computer unless you ask for something that needs the internet.

## Meet Nox

Say "hey Nox" with every window closed, and his face drops down from the top of your screen. He listens, thinks, tells you, and goes back up. Long answers stay longer, so you can finish reading.

![Nox slides down, hears "what's the capital of Japan", thinks, says Tokyo and goes back up](docs/answer.gif)

Say "get surprised" or "be cool" and he does it.

![Nox jumping in surprise, then riding the volume slider up](docs/tricks.gif)

He's a real 3D model, and he lives on your home screen too. Click him, spin him, throw him or pet him. He has 30 moods, watches your cursor, and gets grumpy if you poke him too much.

![All the moods of the little moon](docs/faces.png)

## Install

You need an Apple silicon Mac, [Homebrew](https://brew.sh), a microphone, and about 5 GB of space.

```sh
git clone https://github.com/Chimera-Dev11/nox-assistant.git
cd nox-assistant
./install.sh
```

Allow the microphone when it asks. To update, run `git pull` and `./install.sh` again. To start over, use Start over at the bottom of Settings. It keeps what Nox remembers; Clear cache and memory is the button next to it. Your settings stay, because Nox keeps its own things in `~/Nox`.

## What it does

**Talk to it**

| Say or do | What happens |
| --- | --- |
| "Yo, pull up Spotify", "kill Discord", "it's too loud" | Understands the way you really talk, with no AI. Got one wrong? Add it to `tests/plain_words.txt` |
| "Hey Nox, open Discord and Spotify" | Opens apps, websites, files and folders |
| Tap Command twice | He comes down and listens, no "hey Nox" needed. Tap twice again to cancel |
| "What can I say?" | Shows over 1,000 commands that work without the AI |
| "Close that", "open it again", "the other one" | Remembers what you just did |
| "No, I meant open YouTube on Chrome" | Fixes a mistake and learns it, so next time it's right and instant |
| "Abre Discord y pon música" | Spanish and English at the same time. Pick it in Settings |
| "Heavy mode", "long answers" | Answers questions out loud, short or long |
| Press Escape twice | Emergency stop |

**Get things done**

| Say or do | What happens |
| --- | --- |
| "Whisper mode" | You talk, it writes, in any app. Say "done" and the words go where your cursor is. It never presses send |
| "Screenshot this and send it to Claude" | Pastes your screen in your newest Claude tab. You press send |
| "Set a pizza timer for 10 minutes" | As many timers as you want, each with a name |
| "Remind me in 10 minutes to stretch" | Reminders and alarms |
| "Tell Leo on Discord I'll be late" | Writes it, shows you, and sends it when you say "send it" |
| "Make me an essay about sharks" | Asks your Claude app and catches the file in a Nox Files folder |
| "Make me a widget that picks between pizza and tacos" | Makes it and puts it on your home screen |
| "Mining trip" | Runs a sequence of steps. Make your own in Sequences |
| "Put the volume up", "brightness 70" | He rides a slider, and where he is on it is the real volume or brightness |
| "Put the screen on 144 hertz" | Changes it, or tells you the most your screen can do |
| "Open FL Studio" when you don't have it | Tells you, and offers the app's real download page |
| "New tab", "dark mode", "open wifi settings" | Controls the Mac and presses shortcuts for you |
| "Click share in Notes" | Presses buttons in your apps |
| "Save this video to my USB" | Shows the title, asks, then saves it. Only for videos you made or are allowed to keep |

**Ask it**

| Say or do | What happens |
| --- | --- |
| "What's the capital of Japan?" | Capitals, elements, times around the world and more, right away |
| "Convert 5 feet to centimeters" | 16 kinds of things in the converter, even Minecraft stacks |
| "Remember that my locker number is 214" | Keeps it. Ask "what's my locker number?" any time |
| "What do you know about me?" | What you told it and what it noticed. See it and delete it in Memory |

**Play and learn**

| Say or do | What happens |
| --- | --- |
| Tap Chess.com | Opens chess.com |
| "Read me the verse" | A Bible verse that changes every hour. Say you're Catholic or Christian in About you, or add the widget |
| "Mine 20 iron" | Plays Minecraft for you with the [Baritone](https://github.com/cabaletta/baritone) mod |
| "Add school mode" | An extra: shows what's due and helps when you're stuck. You do the work |
| Say something weird | There are 18 secret commands |

**Keep it safe**

| Say or do | What happens |
| --- | --- |
| "Copy my Roblox password" | Copies it from the locked Passwords tab, never says it, and clears it after 30 seconds |
| Click a password box | Offers your password, only on the real site, and warns you about copies. Turn it on in Passwords |
| "Lock my computer" | Covers every screen until you type a code |
| "Connect my iPad" | Shows a QR code so an iPad or phone can control it |
| Click the moon by the fireplace | Turns Nox off and frees its RAM |

## Pictures

### 145 widgets, and Nox makes more

Say "hey Nox, make me a widget that counts my push-ups" and it's on your home screen. Or tap "Make a new one" to see it first.

![Making a widget by saying what it should do](docs/maker.png)

![Some of the ready-made widgets](docs/premade.png)

![New games and tools](docs/games.png)

### Its own icons

Every icon is drawn for Nox. You can switch to emojis or the Mac's own app icons.

![All of the icons](docs/icons.png)

### Press and hold for the menu

![Holding a widget shows pin, size, color and more](docs/hold-menu.png)

### The widget shop

![Adding a widget from the shop](docs/shop.png)

### It glows while it works

![A glow around the screen while a sequence runs](docs/working.png)

### It asks before it sends anything

![Nox showing a Discord message with Send and Cancel buttons](docs/ask-first.png)

### It gets to know you

![The Memory tab with things Nox noticed and a note for yesterday](docs/memory.png)

### The fireplace

<img src="docs/fireplace.gif" width="236" alt="The fireplace: moon and fire when it's on, rain when you stop it, sun when it's off">

### Build your own sequences

![The sequence builder](docs/sequences.png)

### On a phone

![Nox on a phone: home, the hourly verse, an answer and the widget shop](docs/phone.png)

### On an iPad

Turn on the remote in Settings, scan the code with your iPad, then pick Add to Home Screen.

![Nox on an iPad, sideways and upright](docs/ipad.png)

### Wallpapers

![Ten of the wallpapers](docs/wallpapers.png)

The pictures come from the demo version, so the weather, music and server in them are made up.

## Privacy and safety

- Your voice is turned into text on the Mac. Anything that isn't for Nox is thrown away.
- Nox goes online only for the first download, websites and searches you ask for, and these widgets: weather (sends the city to Open-Meteo), chess (sends your username to Chess.com) and Minecraft server.
- Nox remembers the last 30 things you asked. Each night they become a short note and get deleted, then notes shrink into one per week and one per month. Read or erase them in the Memory tab.
- Big jobs go to your Claude app only after you say yes, unless you change that in Settings. What you asked leaves the Mac then.
- Messages and risky buttons (Send, Delete, Buy) always ask first. Nox won't click or type in password apps, Terminal or System Settings.
- Discord doesn't allow automated accounts. Nox sends one message at a time, only when you approve it. Don't use it for auto-replies or spam, or Discord could close your account.
- The language model can only pick from a fixed list of actions. It can't run commands.
- The remote is off until you connect a device. Each one pairs with a code that lasts five minutes, and you can remove it in Settings. It uses plain HTTP on your home network, so only use it on Wi-Fi you trust.
- Privacy mode keeps siblings out, but a restart gets past it. Use the Mac's own lock for real security. If you forget the code, press Control 2 times, Escape 3 times, then Enter. Anyone who reads this can do that too, so you can turn it off in Settings. With it off, restart and delete `~/Nox/lock.json`.
- The Minecraft autopilot stays locked on servers until you allow it, because many ban bots.

## Minecraft setup

1. For new worlds, make one world named `NoxTemplate`. Nox copies its settings with a new seed.
2. For the autopilot, put the Baritone jar for your version in your mods folder, and allow Nox under Privacy & Security > Accessibility.

## How it's built

| File | What's in it |
| --- | --- |
| `nox.py` | Listening, understanding, doing things, menu bar, lock and remote |
| `ui.html` | The window, the widgets and the phone page |
| `lock.html`, `pair.html` | The privacy screen and the connect page |
| `install.sh` | Sets up `~/Nox` and `Nox.app` |
| `tests/` | Logic tests, plus checks that run on a real Mac |

Speech recognition is Whisper small through MLX. The language model is Qwen3 4B through Ollama. Together they need about 4 GB of RAM while Nox is on. In heavy mode Nox talks with Kokoro, a small voice model that adds about 300 MB while it's speaking.

Every change is tested on a real Mac by GitHub Actions: the window, glow, rain, lock, speech recognition, installer, a pretend Discord, and 55 long commands. A real microphone, the real Discord and Claude apps, and the Minecraft autopilot still need people to try them.

To run the logic tests on any computer:

```sh
pip install pytest nbtlib numpy psutil
pytest
```

## What's next

- Windows version
- Window layouts for modes, such as notes on the left and browser on the right
- Spanish voice commands
- Clip the last 30 seconds of a game

Found a bug? [Open an issue](https://github.com/Chimera-Dev11/nox-assistant/issues) and say what you did and what happened. Take out anything private from `~/Nox/nox.log` before you share it.

## Copyright

Copyright © 2026 Chimera-Dev11. All rights reserved. See [COPYRIGHT.md](COPYRIGHT.md).

## Thanks

The Bible verses come from the [World English Bible](https://ebible.org), which is public domain.
