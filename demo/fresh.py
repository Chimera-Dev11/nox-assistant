# Start over keeps memory. Clear cache and memory keeps settings
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    for tag,k in (("computer",dict(viewport={"width":1240,"height":820})),("phone",dict(viewport={"width":390,"height":844},is_mobile=True,has_touch=True))):
        g=b.new_context(**k).new_page(); g.on("pageerror",lambda e:print("ERR",e)); g.goto((Path(__file__).parent/"index.html").resolve().as_uri()); g.wait_for_timeout(1200); g.evaluate("nox('settings',{person:'Sam'})"); g.click("#hello .foot .quiet"); g.wait_for_timeout(500); g.evaluate("setPaper('ocean')"); g.wait_for_timeout(200)
        now=lambda:g.evaluate("(async()=>[S.settings.person,S.settings.wallpaper,(await nox('history')).rows.length,(k=>(k.facts||k.items||k).length)(await nox('knowledge')),!document.getElementById('hello').hidden])()")
        def row(t): g.evaluate("open('Settings')"); g.wait_for_timeout(300); g.click(f".set:has(b:text-is('{t}')) button"); g.wait_for_timeout(400)
        print(tag,"start [name, wallpaper, history, facts, hello showing]:",now())
        row("Start over"); g.screenshot(path=f"/tmp/f-{tag}1.png"); g.click("dialog >> text=Cancel"); g.wait_for_timeout(200); print("  cancel:",now())
        row("Start over"); g.click("dialog button:has-text('Start over')"); g.wait_for_timeout(900); print("  started over:",now()); g.screenshot(path=f"/tmp/f-{tag}2.png")
        g.click("#toast button"); g.wait_for_timeout(700); print("  undo:",now())
        row("Clear cache and memory"); g.screenshot(path=f"/tmp/f-{tag}3.png"); g.click("dialog button:text-is('Clear')"); g.wait_for_timeout(500); print("  cleared:",now(),g.inner_text("#toast")); g.evaluate("[...document.querySelectorAll('.setgroup')].pop().scrollIntoView()"); g.wait_for_timeout(200); g.screenshot(path=f"/tmp/f-{tag}4.png")
