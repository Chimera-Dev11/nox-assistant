from pathlib import Path
D=str(Path(__file__).resolve().parent)+"/"; R=str(Path(__file__).resolve().parent.parent)+"/"
from playwright.sync_api import sync_playwright
js=open(R+"moon3d.js").read()+open(R+"moon.js").read()
open("/tmp/sheet.html","w").write('<!doctype html><body style="margin:0;background:#171b3d;display:grid;grid-template-columns:repeat(8,190px);color:#d9dbff;font:600 14px sans-serif;text-align:center"><script>'+js+'''
window.ms=[];const p=document.createElement("canvas");p.style.cssText="width:190px;height:172px";document.body.append(p);const names=makeMoon(p,{play:false}).names;p.remove();
names.forEach(n=>{const d=document.createElement("div"),c=document.createElement("canvas");c.style.cssText="width:190px;height:172px;display:block";d.append(c,n);document.body.append(d);ms.push(makeMoon(c,{play:false,rest:n}))})</script>''')
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox","--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"]); g=b.new_page(viewport={"width":1520,"height":800}); g.on("console",lambda m:print(m.text)); g.on("pageerror",lambda e:print("ERR",e,e.stack[:400])); g.goto("file:///tmp/sheet.html"); g.wait_for_timeout(3500); g.screenshot(path="/tmp/sheet1.png"); g.wait_for_timeout(470); g.screenshot(path="/tmp/sheet2.png")
