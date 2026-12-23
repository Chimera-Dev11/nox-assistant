<div align="center">

<img src="docs/fireplace.gif" width="236" alt="The Nox fireplace: moon and fire when it's on, rain when you stop it, sun when it's off">

# Nox

**Say "hey Nox" and your Mac just does it.**

[![Tests](https://github.com/Chimera-Dev11/nox-assistant/actions/workflows/test.yml/badge.svg)](https://github.com/Chimera-Dev11/nox-assistant/actions/workflows/test.yml)
[![Installer](https://github.com/Chimera-Dev11/nox-assistant/actions/workflows/installer.yml/badge.svg)](https://github.com/Chimera-Dev11/nox-assistant/actions/workflows/installer.yml)

[Install](#install) | [What it does](#what-it-does) | [Pictures](#pictures) | [Privacy](#privacy-and-safety) | [Version log](CHANGELOG.md)

</div>

![The Nox dashboard with a sunset wallpaper](docs/dashboard.png)

Nox is a voice assistant that runs on your own Mac. No account and no subscription. It opens apps while you're still talking, handles 20 steps in one breath, and what you say stays on the computer unless you ask for something online.

> "Hey Nox, open Discord and remind me in 20 minutes to check the print."

## Install

You need an Apple silicon Mac, [Homebrew](https://brew.sh), a microphone, and about 5 GB of space.

```sh
git clone https://github.com/Chimera-Dev11/nox-assistant.git
cd nox-assistant
./install.sh
```

Allow the microphone when it asks. To update, run `git pull` and `./install.sh` again. Your settings stay, because Nox keeps its own things in `~/Nox`.

## What it does

| Say or do | What happens |
| --- | --- |
| "Hey Nox, open Discord and Spotify" | Opens apps, websites, files and folders |
| "Close that", "open it again", "the other one" | Remembers what you just did |
| "Hey Nox, tell Leo on Discord I'll be late" | Writes it, shows you, and sends it when you say "send it" |
| "Hey Nox, click share in Notes" | Presses buttons in your apps |
| "Hey Nox, make me an essay about sharks" | Asks your Claude app and catches the file in a Nox Files folder |
| "Hey Nox, mining trip" | Runs a sequence of steps. Make your own in Sequences |
| "Remember that my locker number is 214" | Keeps it in Knowledge. Ask "what's my locker number?" any time |
| "My Roblox password is…" | A panel slides down so you can type it. What you said isn't kept |
| Click a password box | Slides down: "Want your Roblox password?" Only on the real site, and it warns you about copies. Turn it on in Passwords |
| "Copy my Roblox password" | Copies it from the locked Passwords tab, never says it, and clears it after 30 seconds |
| "Whisper mode" | You talk, it writes, in any app. Say "done" and the words go where your cursor is. It never presses send |
| "Save this video to my USB" | Shows the title, asks, then saves it. Only for videos you made or are allowed to keep |
| "Abre Discord y pon música" | Spanish and English at the same time. Pick it in Settings |
| "What do you know about me?" | What you told it and what it noticed. See it and delete it in Memory |
| "Let's do my homework" | School mode, an extra you can add: opens Schoology, shows what's due, and helps when you're stuck. You do the work |
| "Convert 5 feet to centimeters", "spell necessary" | Answers right away |
| "Volume 30", "dark mode", "take a screenshot" | Controls the Mac |
| "Hey Nox, open YouTube on Chrome" | Does it, and uses Chrome for YouTube from then on |
| "No, I meant open YouTube on Chrome" | Fixes a mistake and learns it, so next time it's right and instant |
| Tap an app folder | Shows the apps you picked for it. You tap the one you want |
| Hold a widget, then "Emoji and name" | Makes it yours, with about 1,850 emojis |
| "Hey Nox, remind me in 10 minutes to stretch" | Reminders, timers and alarms |
| "Hey Nox, add a chess widget" | Changes your dashboard |
| "Hey Nox, heavy mode" | Answers questions out loud |
| "Hey Nox, lock my computer" | Covers every screen until you type a code |
| "Hey Nox, connect my iPad" | Shows a QR code so an iPad or phone can control it |
| "Hey Nox, mine 20 iron" | Plays Minecraft for you with the [Baritone](https://github.com/cabaletta/baritone) mod |
| Tap Command twice | A small tab slides down and listens, no "hey Nox" needed. Tap twice again to cancel. Change the key in Settings |
| "What can I say?" | Shows over 1,000 commands that work without the AI: websites, Mac settings, shortcuts, school facts |
| "New tab", "zoom in", "search red filament on Amazon" | Uses the app or site for you |
| Press Escape twice | Emergency stop |
| Click the moon | Turns Nox off and frees its RAM |

## Pictures

### 39 widgets

![Nearly all the widgets](docs/widgets.png)

### Press and hold for the menu

![Holding a widget shows pin, size, color and more](docs/hold-menu.png)

### The widget shop

![Adding a widget from the shop](docs/shop.png)

### It glows while it works

![A glow around the screen while study mode runs](docs/working.png)

### It asks before it sends anything

![Nox showing a Discord message with Send and Cancel buttons](docs/ask-first.png)

### Its memory shrinks into notes

![The Memory tab with a note for yesterday, last week and last month](docs/memory.png)

### Emergency stop makes it rain

![Rain over the screen after pressing stop](docs/rain.png)

### Build your own sequences

![The sequence builder](docs/sequences.png)

### On a phone

![Nox on a phone: home, widget shop, Minecraft and the lock](docs/phone.png)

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
- Privacy mode keeps siblings out, but a restart gets past it. Use the Mac's own lock for real security. If you forget the code, restart and delete `~/Nox/lock.json`.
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
