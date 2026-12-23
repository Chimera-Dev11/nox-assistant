# the pictures on the GitHub page, taken in the afternoon with the widgets in use
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw
import datetime, io, sys
D=Path(__file__).resolve().parent; R=D.parent; OUT=R/"docs"
A=["--no-sandbox","--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"]
def shot(g,**k): return Image.open(io.BytesIO(g.screenshot(**k))).convert("RGB")
def card(im,r):
    "round corners with nothing behind them, so it looks right on GitHub's light and dark pages"
    m=Image.new("L",(im.width*2,im.height*2),0); ImageDraw.Draw(m).rounded_rectangle((0,0,im.width*2-1,im.height*2-1),r*2,fill=255); im=im.convert("RGBA"); im.putalpha(m.resize(im.size,Image.LANCZOS)); return im
def save(im,name,w=None):
    if w and im.width>w: im=im.resize((w,im.height*w//im.width),Image.LANCZOS)
    im.save(OUT/name,quality=90,method=6)
    print(name,im.size,(OUT/name).stat().st_size//1000,"KB")
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=A)
    def page(w,h,scale=1.5,paper="sunset",**k):
        g=b.new_context(viewport={"width":w,"height":h},device_scale_factor=scale,**k).new_page(); g.on("pageerror",lambda e:print("ERR",e)); g.clock.install(time=datetime.datetime(2026,12,22,16,24)); g.goto((D/"index.html").as_uri()); g.wait_for_timeout(1500); g.evaluate("nox('settings',{person:'Alex',welcomed:true})"); g.evaluate('document.querySelector("#hello .foot .quiet").click()'); g.wait_for_timeout(500)
        g.evaluate("for(const i of['d-note','d-try'])document.getElementById(i).style.display='none'"); g.evaluate("nox('allow','mic');nox('allow','access')"); g.evaluate("n=>setPaper(n)",paper); g.evaluate("async()=>{setTimer(720,'Pizza');setTimer(4980,'3D print')}"); g.wait_for_timeout(1800); return g
    want=sys.argv[1:]
    on=lambda n:not want or n in want
    def pre(*ids): return "["+",".join(f"{{id:'m{i}',...fromPremade(PREMADE.find(p=>p.id==='{k}'))}}" for i,k in enumerate(ids))+"]"
    def fill(g,js): g.evaluate("async()=>{dash="+js+";await saveDash();drawHome()}"); g.wait_for_timeout(700)
    if on("home"):
        g=page(1280,800); g.evaluate("document.activeElement.blur()"); save(card(shot(g),21),"home.webp",1500)
    if on("maker"):
        g=page(1100,760,2); g.evaluate("makerDialog()"); g.fill(".maker textarea","counts how many tacos I eat every day, goal of 6"); g.evaluate("[...document.querySelectorAll('.maker .main')][0].click()"); g.wait_for_timeout(500)
        for _ in range(4): g.evaluate("document.querySelector('.mpeek [aria-label=More]').click()")
        g.evaluate("document.activeElement.blur()"); g.wait_for_timeout(400); q=g.locator("#dlg").bounding_box(); save(card(shot(g,clip=q),36),"maker.webp",900)
    if on("widgets"):
        g=page(1500,1100,1.5,"plain"); fill(g,pre("water","tip","morning-list","what-to-eat","ore-levels","car-wash-money","sleep","mac-buttons","song-idea","christmas","spanish-word"))
        g.evaluate("""()=>{const q=i=>document.querySelector(`#grid [data-id=m${i}]`);for(let i=0;i<5;i++)q(0).querySelector('[aria-label=More]').click();for(let i=0;i<3;i++)q(5).querySelector('[aria-label=More]').click();[0,1,2].forEach(k=>q(2).querySelectorAll('.ck')[k].click());q(3).querySelector('.hot').click();q(8).querySelector('.hot').click();const a={};[7.5,8,6.5,9,7,8.5,8].forEach((v,k)=>{const d=new Date();d.setDate(d.getDate()-6+k);a[d.getFullYear()+'-'+(d.getMonth()+1)+'-'+d.getDate()]=v});const w=dash.find(w=>w.id==='m6');w.config.data=JSON.stringify({0:a})}"""); g.wait_for_timeout(1500); g.evaluate("async()=>{await saveDash()}"); g.wait_for_timeout(300)
        g.evaluate("()=>{const w=dash.find(w=>w.id==='m6'),n=document.querySelector('#grid [data-id=m6]');n.replaceWith(build(w))}"); g.evaluate("document.querySelectorAll('.addw').forEach(x=>x.remove())"); g.wait_for_timeout(500); g.evaluate("document.querySelector('main').style.background='none'")
        g.set_viewport_size({"width":1500,"height":1900}); g.wait_for_timeout(500); q=g.locator("#grid").bounding_box(); H=g.evaluate("Math.max(...[...document.querySelectorAll('#grid>.w')].map(x=>x.getBoundingClientRect().bottom))"); W=g.evaluate("Math.max(...[...document.querySelectorAll('#grid>.w')].map(x=>x.getBoundingClientRect().right))"); save(card(shot(g,clip={"x":q["x"]-18,"y":q["y"]-18,"width":W-q["x"]+36,"height":H-q["y"]+36}),30),"widgets.webp",1500)
    if on("games"):
        g=page(1500,1100,1.5,"plain"); fill(g,"['mines','four','guess','pixels','bricks','tiles'].map((t,i)=>({id:'g'+i,type:t,size:'l',config:t==='pixels'?{px:PIX}:{}}))".replace("PIX","'"+"".join(["000000000000","000aaaaaa000","00a555555a00","0a55555555a0","0a51555515a0","0a51555515a0","0a95555559a0","0a55155155a0","00a511115a00","000aaaaaa000","070000000060","000040008000"]).replace("a","a")+"'"))
        g.evaluate("""async()=>{const wait=ms=>new Promise(r=>setTimeout(r,ms));const cells=()=>document.querySelectorAll('.mine button'),dig=i=>{const c=cells()[i];c.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,button:0}));c.dispatchEvent(new PointerEvent('pointerup',{bubbles:true,button:0}))};dig(27);for(let t=0;t<3;t++){const x=[...cells()].findIndex((c,i)=>i>40+t*5&&!c.className);cells()[x].dispatchEvent(new MouseEvent('contextmenu',{bubbles:true,cancelable:true}))}
          for(const c of [3,2,4,5]){document.querySelectorAll('.four button')[c].click();await wait(700)}}"""); g.focus(".w.guess"); 
        for w in ("night","stars","smile"): g.keyboard.type(w); g.keyboard.press("Enter")
        q=g.locator(".w.bricks canvas").bounding_box(); g.mouse.click(q["x"]+q["width"]/2,q["y"]+20); g.wait_for_timeout(2600);
        g.evaluate("document.querySelectorAll('.addw').forEach(x=>x.remove());document.activeElement.blur()"); g.set_viewport_size({"width":1500,"height":1500}); g.wait_for_timeout(150); q=g.locator("#grid").bounding_box(); H=g.evaluate("Math.max(...[...document.querySelectorAll('#grid>.w')].map(x=>x.getBoundingClientRect().bottom))"); W=g.evaluate("Math.max(...[...document.querySelectorAll('#grid>.w')].map(x=>x.getBoundingClientRect().right))"); save(card(shot(g,clip={"x":q["x"]-18,"y":q["y"]-18,"width":W-q["x"]+36,"height":H-q["y"]+36}),30),"games.webp",1500)
    if on("devices"):
        i=page(1180,820,1.5,"aurora",is_mobile=True,has_touch=True); pad=shot(i); f=page(390,844,1.5,"night",is_mobile=True,has_touch=True); f.evaluate("document.querySelector('main').scrollTop=0;window.scrollTo(0,0)"); f.wait_for_timeout(300); ph=shot(f)
        def dev(im,r,edge):
            o=Image.new("RGB",(im.width+edge*2,im.height+edge*2),"#0b0d1c"); m=Image.new("L",im.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,im.width-1,im.height-1),r,fill=255); o.paste(im,(edge,edge),m); return card(o,r+edge)
        a,c=dev(pad,22,30),dev(ph,60,18); s=a.height*.86/c.height; c=c.resize((int(c.width*s),int(c.height*s)),Image.LANCZOS); o=Image.new("RGBA",(a.width+c.width-190,a.height+20),(0,0,0,0)); o.alpha_composite(a,(0,0)); o.alpha_composite(c,(a.width-190,a.height-c.height+20)); save(o,"devices.webp",1500)
    if on("ask"):
        g=page(1100,700,2); g.evaluate("nox('command','tell Leo I will be ten minutes late')"); g.wait_for_timeout(5000); g.evaluate("document.activeElement.blur()"); q=g.locator("#pending").bounding_box(); save(card(shot(g,clip={"x":q["x"]+1,"y":q["y"]+1,"width":q["width"]-2,"height":q["height"]-2}),26),"ask.webp",1300)
