from pathlib import Path
D=str(Path(__file__).resolve().parent)+"/"; R=str(Path(__file__).resolve().parent.parent)+"/"
from playwright.sync_api import sync_playwright
import time,subprocess,json
O="/tmp/pics/"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox","--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"])
    def page(w,h,name="Alex",**k):
        g=b.new_context(viewport={"width":w,"height":h},**k).new_page(); g.goto("file://"+D+"index.html"); g.wait_for_timeout(1500); g.fill("#hello input",name); g.evaluate("nox('settings',{person:'"+name+"',welcomed:true})"); g.click("#hello .foot .quiet"); g.wait_for_timeout(900); g.evaluate("for(const i of['d-note','d-try'])document.getElementById(i).style.display='none';0"); g.wait_for_timeout(1500); return g
    def ask(g,t): g.fill("#askbox",t); g.keyboard.press("Enter")
    g=page(1280,800); g.evaluate("setPaper('sunset');setTimer(272,'Pizza');setTimer(1440,'3D print')"); g.wait_for_timeout(1800); g.screenshot(path=O+"dashboard.png")
    g.evaluate("gallery()"); g.wait_for_timeout(900); g.screenshot(path=O+"shop.png"); g.evaluate("shut()"); g.wait_for_timeout(200)
    q=g.locator("#grid .w.timer").bounding_box(); g.mouse.click(q["x"]+30,q["y"]+20,button="right"); g.wait_for_timeout(600); g.screenshot(path=O+"hold-menu.png"); g.keyboard.press("Escape")
    
    ask(g,"tell Leo on discord I'll be ten minutes late"); g.wait_for_timeout(3600); g.screenshot(path=O+"ask-first.png"); g.evaluate("nox('confirm',false)"); g.wait_for_timeout(2500)
    g.evaluate("open('Memory')"); g.wait_for_timeout(5500); g.screenshot(path=O+"memory.png"); g.evaluate("open('Sequences')"); g.wait_for_timeout(600); g.screenshot(path=O+"sequences.png"); g.evaluate("open('Home')")
    ask(g,"mining trip"); g.wait_for_timeout(1500); g.screenshot(path=O+"working.png")
    h=page(1290,900)
    def many(js,name,height):
        h.set_viewport_size({"width":1290,"height":900}); h.evaluate("async()=>{dash="+js+";await saveDash();setPaper('plain');drawHome()}"); h.set_viewport_size({"width":1290,"height":height}); h.wait_for_timeout(2500); q=h.locator("#grid").bounding_box(); H=h.evaluate("Math.max(...[...document.querySelectorAll('#grid>.w:not(.addw)')].map(x=>x.getBoundingClientRect().bottom))"); h.screenshot(path=O+name,clip={"x":q["x"]-14,"y":q["y"]-14,"width":q["width"]+28,"height":H-q["y"]+28})
    many("['water','spanish-word','tip','morning-list','ore-levels','what-to-eat','car-wash-money','print-cost','git-commands','big-word','mac-buttons','christmas','nether-math','ports','sleep','would-you-rather','scoreboard','song-idea'].map((k,i)=>({id:'m'+i,...fromPremade(PREMADE.find(p=>p.id===k))}))","premade.png",3000)
    many("['mines','four','hop','simon','guess','bricks','lights','tiles','whack','life','pixels','typing','quiz','drums','colors','morse','fact','joke'].map((t,i)=>({id:'g'+i,type:t,size:W[t][5],config:{}}))","games.png",3000)
    k=page(1100,760); k.evaluate("makerDialog()"); k.fill(".maker textarea","counts how many tacos I eat every day, goal of 6"); k.evaluate("[...document.querySelectorAll('.maker .main')][0].click()"); k.wait_for_timeout(600); k.screenshot(path=O+"maker.png")
    m=page(390,844,is_mobile=True,has_touch=True,device_scale_factor=2); m.screenshot(path=O+"ph1.png"); m.evaluate("document.querySelector('.w.verse').scrollIntoView({block:'center'})"); m.wait_for_timeout(1500); m.screenshot(path=O+"ph2.png"); m.evaluate("scrollTo(0,0)"); ask(m,"what is the capital of japan"); m.wait_for_timeout(1700); m.screenshot(path=O+"ph3.png"); m.evaluate("gallery()"); m.wait_for_timeout(800); m.screenshot(path=O+"ph4.png")
    s=b.new_page(viewport={"width":1520,"height":770}); s.goto("file:///tmp/sheet.html"); s.wait_for_timeout(4500); s.screenshot(path=O+"faces.png")
    ip=page(1180,820,is_mobile=True,has_touch=True); ip.screenshot(path=O+"ipad1.png"); iq=page(820,1180,is_mobile=True,has_touch=True); iq.screenshot(path=O+"ipad2.png")
