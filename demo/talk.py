# says a lot of everyday things to the demo and shows what it answers
from pathlib import Path
from playwright.sync_api import sync_playwright
import re, sys
bad=[]
SAY=(sys.argv[1:] or """yo open up discord for me|spotify|i need roblox|kill discord|take me to youtube|thank you|hello|how are you|louder|it's too loud|10 minute timer|cancel the timer|what time is it bro|tell me a joke|flip a coin|google cute cats|youtube how to solder|stop|pause the music|what's 7 times 8|what's the capital of peru|what is the date|you're cool|read me the verse|make me a widget that counts my wins|remind me in 10 minutes to stretch|open fl studio|lock|open discord and spotify|get surprised|turn off wifi|good night|who are you|be quiet|mute|dark mode|take a picture of my screen|mine 20 iron|tell Leo I'll be late|spell necessary|convert 5 feet to cm|who is json?|who is Jason|remember that Jason is my cousin|who's Jason|who is Marco|what is json|why is the sky blue|yo, open discord and mute|who invented the telephone|yes|what is skibidi toilet|who is the president of mexico|why is the sky blue|how deep is the ocean|who is json|what does 67 mean|who is jimothy|what does cap mean|tell me a meme|what memes are big right now|there's a new meme called Zorp, where a duck runs for president|what is zorp|how much aura do i have|la peace|chicken jockey|am i cooked|check my screen|read this to me|say this in spanish|show numbers|in 2 minutes open spotify|cancel my plans|remind me in 2 minutes to stretch|put spotify and discord side by side|minimize spotify|rainfall|stop the rain|make it rain|open, close, bad, bad, oh sorry, open discord|set a timer for 5, no, 10 minutes|open spotify, no wait, open notes|open Dis Discord|close, um, open, no, sorry, open spotify|turn it up no down|open spotify, never mind|tell Leo sorry I'm late|what's the capital of peru, no, chile""".split("|"))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"]); g=b.new_page(); g.on("pageerror",lambda e:print("ERR",e)); g.goto((Path(__file__).parent/"index.html").resolve().as_uri()); g.wait_for_timeout(1200); g.evaluate('document.querySelector("#hello .foot .quiet").click()')
    for t in SAY:
        g.evaluate("t=>nox('command',t).catch(()=>{})",t)
        for _ in range(60):
            g.wait_for_timeout(120); r=g.evaluate("(async()=>(await nox('history')).rows.find(r=>r.how==='typed')||{did:'?'})()")
            if r["did"]!="Working on it": break
        if re.search(r'constant variable|undefined|not a function|not defined|cannot (read|set)|null',r['did'],re.I): bad.append(t)
        print(f"{t:42}{r['did'][:80]}"); g.evaluate("nox('stop')")
print("BROKEN: "+", ".join(bad) if bad else "all fine"); sys.exit(bool(bad))
