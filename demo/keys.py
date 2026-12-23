# the emergency keys, in the demo's lock
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"]); g=b.new_page(viewport={"width":1280,"height":800}); g.on("pageerror",lambda e:print("ERR",e)); g.goto((Path(__file__).parent/"index.html").resolve().as_uri()); g.wait_for_timeout(1200); g.evaluate('document.querySelector("#hello .foot .quiet").click()')
    on=lambda:g.evaluate("!document.getElementById('d-lock').hidden")
    def tryit(keys):
        g.evaluate("nox('privacy').catch(()=>{})"); g.wait_for_timeout(200); was=on()
        for k in keys: g.keyboard.press(k)
        g.wait_for_timeout(150); return was,on()
    g.evaluate("nox('set_code','2468','')"); g.wait_for_timeout(200)
    W=["Control"]*2+["Escape"]*3+["Enter"]
    print("right keys (locked before, after):",tryit(W)); print("missing one:",tryit(W[1:])); print("then the code:",tryit(list("2468")))
    g.evaluate("nox('settings',{lock_keys:false})"); g.wait_for_timeout(100); print("switched off:",tryit(W))
