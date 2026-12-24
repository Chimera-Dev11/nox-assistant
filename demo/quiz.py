"""The quiz: skip one, write your own, skip everything, go back."""
from pathlib import Path
from playwright.sync_api import sync_playwright
D=str(Path(__file__).resolve().parent)+"/"; A=["--no-sandbox","--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"]
bad=[]
def check(n,ok,more=""):
    if not ok: bad.append(n)
    print("ok   " if ok else "FAIL ",n,more)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=A)
    for tag,k in (("d",dict(viewport={"width":1280,"height":800})),("p",dict(viewport={"width":390,"height":844},is_mobile=True,has_touch=True))):
        g=b.new_context(**k).new_page(); g.on("pageerror",lambda e:check("no errors",False,str(e))); g.goto("file://"+D+"index.html"); g.wait_for_timeout(1500)
        g.fill("#hello input","Sam"); g.click("#hello .foot .main"); g.wait_for_timeout(400)
        g.click("#hello >> text=Write my own"); g.fill(".qown input","slack"); g.wait_for_timeout(100); g.screenshot(path=f"/tmp/quiz-{tag}1.png")
        check("ideas show up",g.locator(".qown .chips button").count()>0,g.locator(".qown .chips").inner_text().replace("\n",", "))
        g.fill(".qown input","slacking off with the homies"); g.keyboard.press("Enter"); g.wait_for_timeout(150)
        check("moves on after your own answer","Question 2" in g.inner_text(".quiz"))
        g.click("text=Back one"); check("your words are still there",g.input_value(".qown input").startswith("slacking")); g.keyboard.press("Tab"); g.click(".qown .main")
        g.click("text=Skip this one"); check("skips just one","Question 3" in g.inner_text(".quiz"))
        for _ in range(7): g.click("text=Skip this one")
        g.click("text=Write my own"); g.fill(".qown input","my bed"); g.keyboard.press("Enter"); g.wait_for_timeout(500)
        t=g.inner_text(".quiz"); check("chiller wins","chiller" in t.lower(),t.replace("\n"," | ")[:200]); g.screenshot(path=f"/tmp/quiz-{tag}2.png"); check("it's saved",g.evaluate("S.settings.kind")=="chiller")
        g.click("text=Take it again")
        for _ in range(10): g.click("text=Skip this one")
        g.wait_for_timeout(300); check("all skipped is fine","one of a kind" in g.inner_text(".quiz")); check("and nothing is saved",g.evaluate("S.settings.kind")=="")
        if tag=="d":
            say={"filming tiktoks":"creator","grinding ranked":"gamer","scripting on linux":"coder","making beats":"musician","doodleing":"artist","fixing my bike in the garage":"maker","reading":"brain","shooting hoops":"athlete","bed rotting":"chiller","yapping with my besties":"social","takis and boba":"foodie","my puppy":"animals","sleepping":"chiller","skateing":"athlete"}
            for w,k in say.items(): r=g.evaluate("w=>pointsFor(w)",w); check(w,k in r,str(r))
            for w in ("asdfgh","","I don't like games","not sports"): r=g.evaluate("w=>pointsFor(w)",w); check(repr(w)+" gives nothing",not r,str(r))
            print(g.evaluate("[Object.values(KNOWS).join(' ').split(' ').length,Object.keys(PEOPLE).filter(k=>PEOPLE[k][4].some(x=>!PREMADE.find(p=>p.id===x)))+'',Object.keys(PEOPLE).filter(k=>!DRAWN[PEOPLE[k][1]])+'']"))
            for i in range(8): r=g.evaluate("i=>whoAreYou(QUIZ.map(([,a])=>{const j=a.findIndex(x=>x[1][Object.keys(PEOPLE)[i]]);return j<0?0:j}))[0]",i); check("picks still work "+str(r),r[1]>=60)
print("all fine" if not bad else bad)
