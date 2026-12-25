"""The idea widgets: thousands each, they all fit, and your own list stays yours."""
from pathlib import Path
from playwright.sync_api import sync_playwright
D=str(Path(__file__).resolve().parent)+"/"; A=["--no-sandbox","--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"]
bad=[]
def check(n,ok,more=""):
    if not ok: bad.append(n)
    print("ok   " if ok else "FAIL ",n,more)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=A)
    for tag,k in (("d",dict(viewport={"width":1280,"height":900})),("s",dict(viewport={"width":600,"height":900})),("t",dict(viewport={"width":780,"height":1100})),("i",dict(viewport={"width":1024,"height":1300})),("p",dict(viewport={"width":360,"height":800},is_mobile=True,has_touch=True))):
        g=b.new_context(**k).new_page(); g.on("pageerror",lambda e:check("no errors",False,str(e))); g.goto("file://"+D+"index.html"); g.wait_for_timeout(1500); g.evaluate("document.querySelector('#hello .foot .quiet').click()"); g.wait_for_timeout(500)
        if tag=="d":
            n=g.evaluate("Object.fromEntries(Object.keys(BLEND).map(id=>[id,BLEND[id][0].reduce((a,p)=>a+manyOf(id,p),0)]))"); check("thousands in each",len(n)==14 and min(n.values())>=5000,str(n))
            check("every part is filled in",g.evaluate("Object.keys(BLEND).every(id=>PREMADE.some(p=>p.id===id)&&Array.from({length:500},()=>blend(id)).every(t=>!/[{}|]|undefined/.test(t)))"))
            check("hardly any twice",g.evaluate("Object.keys(BLEND).every(id=>new Set(Array.from({length:300},()=>blend(id))).size>270)"))
        r=g.evaluate("""async()=>{const out={};dash=Object.keys(BLEND).map((id,i)=>({id:"w"+i,...fromPremade(PREMADE.find(p=>p.id===id))}));await saveDash();open("Home");drawHome();await new Promise(r=>setTimeout(r,1500));
          for(const w of dash){const id=JSON.parse(w.config.spec).id,n=document.querySelector(`#grid [data-id='${w.id}']`),t=n.querySelector(".cbig"),l=Array.from({length:700},()=>blend(id)).sort((a,b)=>b.length-a.length).slice(0,25);const h=n.querySelector('.cus');for(const x of l){t.textContent=x;sized(t);if(h.scrollHeight>h.clientHeight+1||t.scrollWidth>t.clientWidth+2)out[id]=(out[id]||0)+1}}return out}"""); check("the longest ones fit",not r,str(r))
        g.evaluate("drawHome()"); g.wait_for_timeout(300); g.screenshot(path=f"/tmp/ideas-{tag}.png",full_page=False)
        s=g.evaluate("""async()=>{const seen={};for(const[id,how]of[["project-ideas",".hot"],["would-you-rather",".say"]]){const i=Object.keys(BLEND).indexOf(id),n=()=>document.querySelector(`#grid [data-id='w${i}']`);seen[id]=[];for(let k=0;k<4;k++){n().querySelector(how).click();await new Promise(r=>setTimeout(r,700));seen[id].push(n().querySelector(".cbig").textContent)}drawHome();seen[id].push(n().querySelector(".cbig").textContent)}return seen}"""); check("a new one each tap, and it's kept",all(len(set(v[:4]))==4 and v[4]==v[3] for v in s.values()),str(s))
        o=g.evaluate("""async()=>{const w={id:"mine",...fromPremade(PREMADE.find(p=>p.id==="project-ideas"))},s=JSON.parse(w.config.spec);s.blocks[0].items=["one","two"];w.config.spec=JSON.stringify(s);dash=[w];await saveDash();drawHome();const l=[];for(let k=0;k<6;k++){document.querySelector("#grid .hot").click();await new Promise(r=>setTimeout(r,650));l.push(document.querySelector("#grid .cbig").textContent)}return l}"""); check("your own list stays yours",set(o)=={"one","two"},str(o))
print("all fine" if not bad else bad)
