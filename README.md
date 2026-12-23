<div align="center">

<img src="docs/fireplace.gif" width="236" alt="The Nox fireplace: moon and fire when it's on, rain when you stop it, sun when it's off">

# Nox

**Say "hey Nox" and your Mac just does it.**

[![Tests](https://github.com/Chimera-Dev11/nox-assistant/actions/workflows/test.yml/badge.svg)](https://github.com/Chimera-Dev11/nox-assistant/actions/workflows/test.yml)
[![Installer](https://github.com/Chimera-Dev11/nox-assistant/actions/workflows/installer.yml/badge.svg)](https://github.com/Chimera-Dev11/nox-assistant/actions/workflows/installer.yml)

[Install](#install) | [What it does](#what-it-does) | [Pictures](#pictures) | [Privacy](#privacy-and-safety) | [Version log](CHANGELOG.md)

</div>

![The Nox dashboard with a sunset wallpaper](docs/dashboard.png)

Nox is a voice assistant that runs on your own Mac. No account, no subscription, and what you say never leaves the computer.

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
| "Hey Nox, study mode" | Runs a sequence of steps you made |
| "Hey Nox, remind me in 10 minutes to stretch" | Reminders, timers and alarms |
| "Hey Nox, add a chess widget" | Changes your dashboard |
| "Hey Nox, heavy mode" | Answers questions out loud |
| "Hey Nox, lock my computer" | Covers every screen until you type a code |
| "Hey Nox, connect my iPad" | Shows a QR code so an iPad or phone can control it |
| "Hey Nox, mine 20 iron" | Plays Minecraft for you with the [Baritone](https://github.com/cabaletta/baritone) mod |
| Tap Option twice | Talk without saying "hey Nox" |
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

Speech recognition is Whisper small through MLX. The language model is Qwen3 4B through Ollama. Together they need about 4 GB of RAM while Nox is on.

Every change is tested on a real Mac by GitHub Actions: the window, glow, rain, lock, speech recognition and installer. A real microphone, Bluetooth headsets and the Minecraft autopilot still need people to try them.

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
