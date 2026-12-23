from pathlib import Path
D=str(Path(__file__).resolve().parent)+"/"; R=str(Path(__file__).resolve().parent.parent)+"/"
# plays the new widgets with real clicks
from playwright.sync_api import sync_playwright
A=["--no-sandbox","--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=A)
    g=b.new_page(viewport={"width":1290,"height":900}); E=[]; g.on("pageerror",lambda e:E.append(str(e)+(e.stack or "")[:200])); g.goto("file://"+D+"index.html"); g.wait_for_timeout(1500); g.evaluate("nox('settings',{person:'Sam',welcomed:true})"); g.evaluate('document.querySelector("#hello .foot .quiet").click()'); g.wait_for_timeout(500)
    def one(t,size=None):
        g.evaluate("async([t,z])=>{await new Promise(r=>setTimeout(r,650));dash=[{id:'x'+t+Math.random(),type:t,size:z||W[t][5],config:{}}];await saveDash();drawHome()}",[t,size]); g.wait_for_timeout(250)
    st=lambda:g.inner_text("#grid .gs")
    one("hop"); q=g.locator("canvas.game").bounding_box(); cx,cy=q["x"]+q["width"]/2,q["y"]+q["height"]/2; g.mouse.click(cx,cy); 
    for _ in range(3): g.wait_for_timeout(330); g.mouse.click(cx,cy)
    g.wait_for_timeout(2500); print("hop",repr(st()))
    one("bricks"); g.mouse.click(cx,cy); g.wait_for_timeout(2500); print("bricks",repr(st()))
    one("mines"); 
    for i in range(64):
        g.evaluate("i=>{const b=document.querySelectorAll('.mine button')[i];if(!b.className){b.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,button:0}));b.dispatchEvent(new PointerEvent('pointerup',{bubbles:true,button:0}))}}",i)
        if "again" in st(): break
    print("mines",st(),i); one("mines"); g.click(".mine button >> nth=27"); g.locator(".mine button:not(.op)").first.click(button="right"); print("  flag:",st())
    one("simon"); g.click(".smid"); g.wait_for_timeout(1200); print("simon",repr(st()),g.inner_text(".smid"))
    one("four"); 
    for c in (3,3,2,4,1,0,5,6): 
        if "again" in st(): break
        g.locator(".four button").nth(c).click(); g.wait_for_timeout(900)
    print("four",st(),g.evaluate("[document.querySelectorAll('.four .me').length,document.querySelectorAll('.four .nx').length]"))
    one("tiles"); g.evaluate("()=>{const l=[...document.querySelectorAll('.sld button')],z=l.findIndex(x=>x.className==='gap');l[z%4?z-1:z+1].click()}"); print("tiles",st(),g.evaluate("[...document.querySelectorAll('.sld button')].map(b=>+b.textContent).sort((a,b)=>a-b).join()"))
    one("whack"); g.click(".whk button >> nth=0"); 
    for _ in range(5): g.evaluate("document.querySelector('.whk .up')?.dispatchEvent(new PointerEvent('pointerdown'))"); g.wait_for_timeout(260)
    print("whack",st())
    one("guess"); g.focus(".w.guess"); g.keyboard.type("moony"); g.keyboard.press("Enter"); g.keyboard.type("apple"); g.keyboard.press("Enter"); print("guess",g.evaluate("[...document.querySelectorAll('.wg i')].slice(0,10).map(i=>i.textContent+i.className[0]).join(' ')"))
    one("lights"); g.click(".lo button >> nth=12"); print("lights",st())
    one("life"); g.click("text=Play"); g.wait_for_timeout(700); print("life",st())
    one("quiz"); g.wait_for_timeout(200); print("quiz",g.inner_text(".w.quiz").replace("\n"," / ")); g.click(".w.quiz .cg button >> nth=0"); g.wait_for_timeout(200); print("  marks:",g.locator(".yes").count())
    one("fact"); g.wait_for_timeout(150); print("fact",g.inner_text(".w.fact").replace("\n"," / ")); one("joke"); g.wait_for_timeout(150); g.click(".w.joke .say"); print("joke",g.inner_text(".w.joke").replace("\n"," / "))
    one("typing"); t=g.inner_text(".tline"); g.click(".w.typing input"); g.keyboard.type(t,delay=8); print("typing",st())
    one("drums"); g.click("text=Kick"); one("colors"); g.evaluate("(()=>{const r=document.querySelector('.cms input');r.value=0;r.oninput({target:r})})()"); print("color",g.inner_text(".cml .b")); one("morse"); g.click(".w.morse >> text=Play"); one("pixels"); q=g.locator(".px").bounding_box(); g.mouse.move(q["x"]+20,q["y"]+20); g.mouse.down(); g.mouse.move(q["x"]+90,q["y"]+90,steps=9); g.mouse.up(); g.wait_for_timeout(700); print("pixels saved:",g.evaluate("(dash[0].config.px||'').replace(/0/g,'').length"))
    # made ones keep what you did
    g.evaluate("async()=>{dash=['water','chores','tip','sleep','mood','what-to-eat','would-you-rather','one-good-thing','my-sites','study-time'].map((k,i)=>({id:'m'+i,...fromPremade(PREMADE.find(p=>p.id===k))}));await saveDash();drawHome()}"); g.wait_for_timeout(300)
    W=lambda i:f'#grid [data-id="m{i}"]'
    for _ in range(3): g.click(W(0)+" [aria-label=More]")
    g.click(W(1)+" .ck >> nth=1"); g.fill(W(2)+" input >> nth=0","100"); g.fill(W(3)+" input","8.5"); g.click(W(4)+" >> text=Good"); g.click(W(5)+" .hot"); g.wait_for_timeout(800); g.click(W(6)+" .say"); g.fill(W(7)+" textarea","I fixed my bike"); g.click(W(9)+" .ct >> nth=1"); g.wait_for_timeout(700)
    g.evaluate("async()=>{dash=await nox('dashboard');drawHome()}"); g.wait_for_timeout(300)
    print("water",g.inner_text(W(0)+" .cn"),"| chores",g.locator(W(1)+" [aria-pressed=true]").count(),"| tip",g.inner_text(W(2)+" .co").replace("\n"," "),"| sleep",g.inner_text(W(3)+" .cw > .dim"),"| food",g.inner_text(W(5)+" .cbig"),"|",g.input_value(W(7)+" textarea"),"| timers",g.evaluate("S.reminders.filter(r=>r.timer).map(r=>r.label)+''"))
    # make one
    g.evaluate("makerDialog()"); g.fill(".maker textarea","counts how many tacos I eat every day, goal of 6"); g.click("text=Make it"); g.wait_for_timeout(400); g.screenshot(path="/tmp/mk1.png"); g.fill(".maker > textarea","make the goal 10"); g.click("text=Change it"); g.wait_for_timeout(300); print("maker",g.inner_text(".mpeek").replace("\n"," ")); g.click("text=Edit it myself"); g.wait_for_timeout(200); g.screenshot(path="/tmp/mk2.png"); g.fill(".medit input >> nth=0","Taco time"); g.click("text=Save"); g.wait_for_timeout(300); g.click("text=Add to my home screen"); g.wait_for_timeout(600); print("added:",g.evaluate("JSON.parse(dash[dash.length-1].config.spec).name"))
    g.fill("#askbox","make me a widget that picks between pizza, tacos and sushi"); g.keyboard.press("Enter"); g.wait_for_timeout(2500); print("by command:",g.evaluate("(async()=>[(await nox('history')).rows[0].did,JSON.parse((await nox('dashboard')).pop().config.spec).name])()"))
    g.evaluate("gallery()"); g.wait_for_timeout(900); g.screenshot(path="/tmp/mk3.png"); print("in the shop:",g.locator(".shelf > button").count()-1); g.fill(".shop input","minecraft"); g.wait_for_timeout(400); print("search minecraft:",g.locator(".shelf > button").count()-1); g.evaluate("shut()")
    g.evaluate("open('Utility')"); g.wait_for_timeout(300); g.screenshot(path="/tmp/mk4.png"); g.click(".utils >> text=Memory"); g.wait_for_timeout(300); print("nav:",g.inner_text("nav").replace("\n"," | "),"/ on:",g.inner_text("nav [aria-selected=true]"),"/ sub:",g.inner_text("#sub2").replace("\n"," ")); g.click("#sub2 .back"); g.wait_for_timeout(200); print("back to",g.evaluate("tab")); print("ERRORS",E[:5])
