from pathlib import Path
D=str(Path(__file__).resolve().parent)+"/"; R=str(Path(__file__).resolve().parent.parent)+"/"
from playwright.sync_api import sync_playwright
A=["--no-sandbox","--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=A)
    for tag,k in (("d",dict(viewport={"width":1280,"height":800})),("p",dict(viewport={"width":390,"height":844},is_mobile=True,has_touch=True))):
        g=b.new_context(**k).new_page(); g.on("pageerror",lambda e:print(tag,"ERR",e,e.stack[:300])); g.goto("file://"+D+"index.html"); g.wait_for_timeout(1500)
        g.screenshot(path=f"/tmp/x-{tag}0.png"); g.fill("#hello input","Sam"); g.evaluate("[...document.querySelectorAll('#hello .main')].pop().click()"); g.wait_for_timeout(400); g.click("#hello .main"); g.wait_for_timeout(400)
        g.click("#hello .chips >> text=Boy"); g.click("#hello .chips >> text=Catholic"); g.wait_for_timeout(300); g.click("#hello >> text=13 to 17"); g.screenshot(path=f"/tmp/x-{tag}1.png",full_page=False)
        print(tag,g.evaluate("[S.settings.gender,S.settings.faith,S.settings.age,dash.filter(w=>w.type==='verse').length]")); g.evaluate("[...document.querySelectorAll('#hello .quiet')].pop().click()"); g.wait_for_timeout(500)
        v=g.inner_text(".w.verse .vt"); g.click(".w.verse >> text=Another"); g.wait_for_timeout(200); print(v,"|",g.inner_text(".w.verse .vt"))
        print("longest fits:",g.evaluate("""async()=>{const t=document.querySelector('.w.verse .vt');const l=VERSES?1:0;return t.style.fontSize}""") if 0 else "")
        print("chess link:",g.get_attribute(".w.chess a","href"))
        g.fill("#askbox","open FL Studio"); g.keyboard.press("Enter"); g.wait_for_timeout(1500); g.screenshot(path=f"/tmp/x-{tag}2.png"); print(g.inner_text("#pending") if g.locator("#pending").is_visible() else "no question shown"); g.evaluate("nox('confirm',true)"); g.wait_for_timeout(1200); print(g.evaluate("(async()=>(await nox('history')).rows[0].did)()"))
        g.evaluate("setPaper('ocean')"); g.evaluate("open('Settings')"); g.wait_for_timeout(400); g.click(".set button:has-text('Start over')"); g.wait_for_timeout(300); g.screenshot(path=f"/tmp/x-{tag}3.png"); g.click("dialog button:has-text('Start over')"); g.wait_for_timeout(900); g.screenshot(path=f"/tmp/x-{tag}4.png"); print("after reset",g.evaluate("[S.settings.person,S.settings.wallpaper,dash.map(w=>w.type)+'']"))
        g.click("#toast button"); g.wait_for_timeout(900); print("after undo",g.evaluate("[S.settings.person,S.settings.wallpaper,dash.map(w=>w.type)+'',document.getElementById('hello').hidden]"))
        g.evaluate("open('Settings')"); g.wait_for_timeout(300); g.evaluate("[...document.querySelectorAll('.set button')].find(b=>b.textContent==='Change').click()"); g.wait_for_timeout(300); g.click("dialog >> text=Hindu"); g.wait_for_timeout(300); g.click("dialog >> text=Done"); print("verse gone:",g.evaluate("dash.filter(w=>w.type==='verse').length"))
        bad=g.evaluate("""async()=>{dash=[{id:'v1',type:'verse',size:'m',config:{}},{id:'v3',type:'verse',size:'l',config:{}}];await saveDash();open('Home');drawHome();const bad=[];for(const line of BIBLE()){for(const id of["v1","v3"]){parts[id].live(line)}await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));document.querySelectorAll('.w.verse .vt').forEach(t=>{if(t.scrollHeight>t.clientHeight+2)bad.push(line.where+' '+t.closest('.w').className+' '+t.scrollHeight+'>'+t.clientHeight)})}return[bad.length,bad.slice(0,4)]}""".replace("BIBLE()","(await (async()=>{const o=[];for(let i=0;i<900;i++){const v=await nox('verse');if(!o.some(x=>x.where===v.where))o.push(v)}return o})())")); print("verses that don't fit:",bad)
