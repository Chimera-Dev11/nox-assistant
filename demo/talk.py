# says a lot of everyday things to the demo and shows what it answers
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
SAY=(sys.argv[1:] or """yo open up discord for me|spotify|i need roblox|kill discord|take me to youtube|thank you|hello|how are you|louder|it's too loud|10 minute timer|cancel the timer|what time is it bro|tell me a joke|flip a coin|google cute cats|youtube how to solder|stop|pause the music|what's 7 times 8|what's the capital of peru|what is the date|you're cool|read me the verse|make me a widget that counts my wins|remind me in 10 minutes to stretch|open fl studio|lock|open discord and spotify|get surprised|turn off wifi|good night|who are you|be quiet|mute|dark mode|take a picture of my screen|mine 20 iron|tell Leo I'll be late|spell necessary|convert 5 feet to cm""".split("|"))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"]); g=b.new_page(); g.on("pageerror",lambda e:print("ERR",e)); g.goto((Path(__file__).parent/"index.html").resolve().as_uri()); g.wait_for_timeout(1200); g.evaluate('document.querySelector("#hello .foot .quiet").click()')
    for t in SAY:
        g.evaluate("t=>nox('command',t).catch(()=>{})",t)
        for _ in range(60):
            g.wait_for_timeout(120); r=g.evaluate("(async()=>(await nox('history')).rows.find(r=>r.how==='typed')||{did:'?'})()")
            if r["did"]!="Working on it": break
        print(f"{t:42}{r['did'][:80]}"); g.evaluate("nox('stop')")
