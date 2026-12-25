"""The quiz with sliders, the lock step in the hello, and holding a widget to drag it."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
D=str(Path(__file__).resolve().parent)+"/"; A=["--no-sandbox","--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"]
bad=[]
def check(n,ok,more=""):
    if not ok: bad.append(n)
    print("ok   " if ok else "FAIL ",n,more)
SLIDE="v=>{const r=document.querySelector('.quiz input[type=range]');r.value=v;r.oninput()}"
ORDER="dash.map(w=>w.id)"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=A)
    for tag,k in (("d",dict(viewport={"width":1280,"height":800})),("p",dict(viewport={"width":390,"height":844},is_mobile=True,has_touch=True))):
        c=b.new_context(**k); g=c.new_page(); g.on("pageerror",lambda e:check("no errors",False,str(e))); g.goto("file://"+D+"index.html"); g.wait_for_timeout(1500)
        g.fill("#hello input","Sam"); g.click("#hello .foot .main"); g.wait_for_timeout(900)
        def rate(v): g.evaluate(SLIDE,v); g.wait_for_timeout(60); t=g.inner_text(".qsay"); g.click(".quiz >> text=Next"); g.wait_for_timeout(60); return t
        g.evaluate(SLIDE,9); g.wait_for_timeout(700); g.screenshot(path=f"/tmp/quiz-{tag}1.png"); check("he says something back","help you a lot" in g.inner_text(".qsay"))
        g.evaluate(SLIDE,2); check("and something else when it's low","That's okay" in g.inner_text(".qsay"))
        q=g.locator(".quiz input").bounding_box(); g.mouse.click(q["x"]+q["width"]-8,q["y"]+22); check("the slider works by hand",g.input_value(".quiz input")=="10",g.inner_text(".qnum"))
        rate(9); check("moves on","Question 2" in g.inner_text(".quiz")); g.click("text=Back one"); check("your number is still there",g.input_value(".quiz input")=="9"); g.click(".quiz >> text=Next")
        g.click("text=Skip this one"); check("skips just one","Question 3" in g.inner_text(".quiz"))
        for v in (3,2,4,5): rate(v)
        g.wait_for_timeout(1500); t=g.inner_text(".quiz"); check("tech fan wins","tech fan" in t,t.replace("\n"," | ")[:200]); g.screenshot(path=f"/tmp/quiz-{tag}2.png"); check("it's saved",g.evaluate("S.settings.kind")=="tech fan")
        g.click("text=Take it again")
        for _ in range(6): g.click("text=Skip this one")
        g.wait_for_timeout(1200); check("all skipped is fine","one of a kind" in g.inner_text(".quiz")); check("and nothing is saved",g.evaluate("S.settings.kind")=="")
        check("not moving much makes a chiller",g.evaluate("whoAreYou([5,5,5,5,5,1])[0][0]")=="chiller"); check("all in the middle is nobody",g.evaluate("whoAreYou([5,5,5,5,5,5])[0][1]")<=60)
        check("every type has its widgets",g.evaluate("Object.keys(PEOPLE).filter(k=>PEOPLE[k][4].some(x=>!PREMADE.find(p=>p.id===x))).length")==0)
        # the lock
        g.evaluate("hello(10)"); g.wait_for_timeout(700); check("the lock is a choice",g.locator(".lockset").is_hidden() and "privacy lock" in g.inner_text("#hello h1")); g.click("#hello .speakers >> text=Set a code"); g.wait_for_timeout(600)
        g.fill(".lockset input >> nth=0","1234"); g.fill(".lockset input >> nth=1","1235"); g.click("#hello .foot .main"); check("a typo is caught","don't match" in g.inner_text("#hello .err")); g.screenshot(path=f"/tmp/quiz-{tag}3.png")
        g.fill(".lockset input >> nth=1","1234"); g.click("#hello .foot .main"); g.wait_for_timeout(600); check("then it moves on","How should I look" in g.inner_text("#hello h1"))
        g.evaluate("hello(10,true)"); g.wait_for_timeout(500); check("it isn't asked twice","privacy lock" not in g.inner_text("#hello h1"),g.inner_text("#hello h1"))
        # hold and drag
        g.evaluate("[...document.querySelectorAll('#hello .quiet')].pop().click()"); g.wait_for_timeout(1500); s=c.new_cdp_session(g); before=g.evaluate(ORDER)
        at=lambda i:(lambda r:(r["x"]+r["width"]/2,r["y"]+18))(g.locator("#grid .w").nth(i).bounding_box())
        def finger(kind,x=0,y=0): s.send("Input.dispatchTouchEvent",{"type":kind,"touchPoints":[] if kind=="touchEnd" else [{"x":x,"y":y}]})
        down,move,up=(lambda x,y:(g.mouse.move(x,y),g.mouse.down()),lambda x,y:g.mouse.move(x,y),g.mouse.up) if tag=="d" else (lambda x,y:finger("touchStart",x,y),lambda x,y:finger("touchMove",x,y),lambda:finger("touchEnd"))
        def drag(i,j,hold):
            x,y=at(i); X,Y=at(j); down(x,y); g.wait_for_timeout(hold)
            for n in range(1,13): move(x+(X-x)*n/12,y+(Y-y+20)*n/12); g.wait_for_timeout(35)
            g.wait_for_timeout(350)
        g.evaluate("document.querySelector('#grid .w').scrollIntoView({block:'center'})"); g.wait_for_timeout(300)
        x,y=at(0); down(x,y); g.wait_for_timeout(650); check("holding opens the menu",g.locator("#menu").is_visible()); up(); g.wait_for_timeout(200); check("letting go keeps it",g.locator("#menu").is_visible()); g.keyboard.press("Escape")
        drag(0,2,650); check("pulling away picks it up",g.locator(".ghost").count()==1 and not g.locator("#menu").is_visible()); g.screenshot(path=f"/tmp/quiz-{tag}4.png"); up(); g.wait_for_timeout(1000)
        now=g.evaluate(ORDER); check("it lands in the new spot",now!=before and sorted(now)==sorted(before) and now.index(before[0])>0,str(now.index(before[0]))); check("the rest still wiggle",g.evaluate("editing")); check("nothing left behind",g.locator(".ghost").count()==0)
        g.evaluate("document.querySelector('#grid .w').scrollIntoView({block:'center'})"); g.wait_for_timeout(300); first=now[0]; drag(0,1,300); up(); g.wait_for_timeout(1000); check("then you just drag the next one",g.evaluate(ORDER)[0]!=first)
        def size(dx,dy,want,what):
            r=g.evaluate("(()=>{const w=dash.find(w=>fits(w.type).length===3),n=document.querySelector(`#grid [data-id='${w.id}']`);w.size='s';drawHome();const m=document.querySelector(`#grid [data-id='${w.id}']`);m.scrollIntoView({block:'center'});const q=m.querySelector('.rz').getBoundingClientRect(),b=m.getBoundingClientRect();window._w=w;return[q.x+q.width-12,q.y+q.height-12,b.width]})()"); g.wait_for_timeout(500); x,y,c=r; down(x,y)
            for n in range(1,11): move(x+dx*c*n/10,y+dy*c*n/10); g.wait_for_timeout(35)
            g.screenshot(path=f"/tmp/quiz-{tag}5.png"); up(); g.wait_for_timeout(700); check(what,g.evaluate("_w.size")==want,g.evaluate("_w.size"))
        size(1.1,0,"m","the corner makes it wide"); size(1.1,1.1,"l","and big"); size(.2,.1,"s","a small pull springs back"); check("still only one of it",g.evaluate("new Set(dash.map(w=>w.id)).size===dash.length&&document.querySelectorAll('#grid .w').length>=dash.length"))
        g.evaluate("document.querySelector(`#grid [data-id='${_w.id}'] .rz`).click()"); g.wait_for_timeout(300); check("a tap on the corner changes it too",g.evaluate("_w.size")!="s")
        if tag=="p":
            o,sc=g.evaluate(ORDER),"document.scrollingElement.scrollTop+document.querySelector('#Home').scrollTop"; t0=g.evaluate(sc); down(200,600)
            for n in range(12): move(200,600-n*25); g.wait_for_timeout(16)
            up(); g.wait_for_timeout(400); check("a quick swipe still scrolls",g.evaluate(sc)>t0 and g.evaluate(ORDER)==o,f"{t0} {g.evaluate(sc)}")
        g.click("text=Done"); g.wait_for_timeout(300); check("Done stops it",not g.evaluate("editing"))
        if tag=="d": size(1.1,1.1,"l","the corner works without Edit too"); check("and nothing was opened",not g.locator("#menu").is_visible() and not g.evaluate("editing")); g.screenshot(path="/tmp/quiz-d6.png")
print("all fine" if not bad else bad)
