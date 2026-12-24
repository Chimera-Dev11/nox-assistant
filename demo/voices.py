# the voice you try must stop when you leave the page
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox","--autoplay-policy=no-user-gesture-required"]); g=b.new_page(); g.on("pageerror",lambda e:print("ERR",e)); g.goto((Path(__file__).parent/"index.html").resolve().as_uri()); g.wait_for_timeout(1200)
    on=lambda:g.evaluate("!!window.sample&&!sample.paused&&!sample.ended")
    def at(step): g.evaluate("s=>hello(s)",step); g.wait_for_timeout(500)
    def pick(): g.click(".speakers button >> nth=1")
    for name,leave in (("Next","#hello .foot .main"),("Back","#hello .foot .btn:not(.main)"),("Skip all","#hello .foot .quiet")):
        at(5); pick(); g.wait_for_timeout(500); was=on(); g.click(leave); g.wait_for_timeout(300); print(name,"talking before:",was,"after:",on())
    at(5); g.evaluate("()=>{document.querySelectorAll('.speakers button')[2].click();document.querySelector('#hello .foot .main').click()}")
    seen=[]
    for _ in range(12): g.wait_for_timeout(100); seen.append(on())
    print("tap a voice and Next at the same moment, talking after:",any(seen[2:]))
    at(5); pick(); g.wait_for_timeout(200); g.click(".speakers button >> nth=3"); g.wait_for_timeout(400); print("switching voices still plays:",on())
    g.evaluate("document.querySelector('#hello .foot .quiet').click()"); g.wait_for_timeout(600); g.evaluate("open('Settings')"); g.wait_for_timeout(400); g.select_option("select[aria-label=Voice]",index=2); g.wait_for_timeout(400); was=on(); g.evaluate("open('Home')"); g.wait_for_timeout(300); print("Settings, talking before:",was,"after leaving:",on())
