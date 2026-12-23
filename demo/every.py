from pathlib import Path
D=str(Path(__file__).resolve().parent)+"/"; R=str(Path(__file__).resolve().parent.parent)+"/"
# every widget in every size, every tab, the shop, every sheet: no errors
from playwright.sync_api import sync_playwright
A=["--no-sandbox","--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=A); g=b.new_page(viewport={"width":1280,"height":900}); E=[]; g.on("pageerror",lambda e:E.append(str(e))); g.goto("file://"+D+"index.html"); g.wait_for_timeout(1500); g.evaluate('document.querySelector("#hello .foot .quiet").click()'); g.wait_for_timeout(500)
    print(g.evaluate("""async()=>{let n=0;const no=[];for(const t of Object.keys(W))for(const z of['s','m','l']){try{dash=[{id:t+z,type:t,size:z,config:{...(PEEKCFG[t]||{})}}];drawHome();const d=(await (async()=>{await saveDash();return nox('widgets')})());data=d;live();n++;options&&W[t]&&options(dash[0]);shut()}catch(e){no.push(t+z+': '+e.message)}}return[n,no]}"""))
    for t in g.eval_on_selector_all("nav button","l=>l.map(b=>b.textContent)"): g.evaluate("t=>open(t)",t); g.wait_for_timeout(300)
    for f in ("gallery()","customize()","timerDialog()","sayList()","startOver()","clearDialog()","quickNote()","lockNow()"):
        try: g.evaluate(f+"&&0"); g.wait_for_timeout(300); g.evaluate("$('dlg').open&&shut()")
        except Exception as e: print(f,str(e)[:200])
    print("errors",E[:6])
