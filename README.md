<div align="center">

<img src="docs/hero.webp" width="100%" alt="Nox, a little 3D moon, answering out loud">

# Nox, with your own AI model

The same Nox, plus one box where you put in any AI you want.

[Back to the normal Nox](https://github.com/Chimera-Dev11/nox-assistant)

</div>

<br>

**Not sure which one to get?** Get the [normal one](https://github.com/Chimera-Dev11/nox-assistant). It's the one that's tested the most. This one is for people who already have an AI they like, or want to try different ones.

## Install

You need a Mac with an Apple chip (M1 or newer) and [Homebrew](https://brew.sh).

```sh
git clone -b your-own-model https://github.com/Chimera-Dev11/nox-assistant.git nox-own-model
cd nox-own-model
./install.sh
```

It goes in the same place as the normal Nox, so it replaces him and keeps your settings. To go back, run `./install.sh` from the normal one.

## Put in your model

Open **Settings**, find **How smart Nox is**, and scroll to **Use your own AI**.

| You have | What to do |
| :-- | :-- |
| A name from [Ollama's library](https://ollama.com/library) | Type it, like `llama3.2:3b` |
| A GGUF model on [Hugging Face](https://huggingface.co/models?library=gguf) | Paste its link |
| A `.gguf` file on your Mac | Press **Pick a file** |
| One you already got with Ollama | It's listed under the box. Press it |

Nox downloads it, checks that it fits, and tries five commands with it. Then he tells you how many it got right.

## What fits

| Your Mac's memory | Biggest download to try |
| :-- | :-- |
| 8 GB | About 2.5 GB |
| 16 GB | About 7 GB |
| 24 GB or more | About 11 GB. Nox never uses more than 16 GB |

## Good to know

- **It stays on your Mac.** Models that run on somebody else's computer, like the ones ending in `-cloud`, don't work here.
- **Nox was made for Qwen3.** Another AI can get more commands wrong. If his score is under 4 out of 5, try a bigger one.
- **He's still Nox.** He keeps his name with any AI, and if you ask which model he runs on, he tells you.
- **Each model has its own license.** Check it on the page where you found the model.
- He still asks before he deletes, sends or buys anything, whichever AI you pick.

## Copyright

Copyright © 2026 Chimera-Dev11. All rights reserved. You can use this at home with any model you like. Please don't share a copy under another name. The details are in [COPYRIGHT.md](COPYRIGHT.md).
