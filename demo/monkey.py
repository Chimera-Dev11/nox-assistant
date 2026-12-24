# taps and types at random in the demo, and stops at the first error. python3 demo/monkey.py [taps] [seed]
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
N, SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 1500, int(sys.argv[2]) if len(sys.argv) > 2 else 1
TAP = """async ([n,seed])=>{let x=seed;const rnd=k=>{x=(x*1103515245+12345)&0x7fffffff;return (x>>8)%k},said=['open Spotify','schedule right now','when I get home, open Discord','easy mode','easy mode off','panic mode','read this to me','the second one','','<b>x</b>','is dlscord.com a scam','stop','ten minute timer','yes','add volume 40 to my schedule'],did=[];
 window.open=()=>null;window.print=()=>{};HTMLAnchorElement.prototype.click=()=>{};document.addEventListener('click',e=>{const a=e.target.closest&&e.target.closest('a');if(a)e.preventDefault()},true);
 for(let i=0;i<n;i++){const root=document.querySelector('dialog[open]')||(document.getElementById('hello').hidden?document:document.getElementById('hello'));const all=[...root.querySelectorAll('button,input,select,textarea')].filter(b=>b.offsetParent&&!b.disabled);if(!all.length){await new Promise(r=>setTimeout(r,60));if(document.querySelector('dialog[open]'))document.querySelector('dialog[open]').close();continue}
  const b=all[rnd(all.length)];did.push((b.textContent||b.placeholder||b.getAttribute('aria-label')||b.tagName).trim().slice(0,40));window.lastTaps=did.slice(-8);
  if(b.tagName==='SELECT'){b.selectedIndex=rnd(b.options.length);b.dispatchEvent(new Event('change',{bubbles:true}))}else if(b.tagName!=='BUTTON'&&!['checkbox','radio','range','file'].includes(b.type)){b.value=said[rnd(said.length)];b.dispatchEvent(new Event('input',{bubbles:true}));if(b.form&&rnd(2))b.form.requestSubmit()}else if(b.type!=='file')b.click();
  if(i%4===0)await new Promise(r=>setTimeout(r,rnd(60)))
  const t=document.body.innerText.match(/.{0,30}\\b(undefined|NaN|\\[object Object\\])\\b.{0,30}/)||[...document.querySelectorAll('main *,#hello *')].find(e=>[...e.childNodes].some(c=>c.nodeType===3&&c.data==='null'));if(t)throw new Error('odd words on the screen: '+(t[0]||'null'))}
 return did.length}"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    for w, h in ((1240, 820), (390, 844)):
        g, bad = b.new_page(viewport={"width": w, "height": h}), []
        g.on("pageerror", lambda e: bad.append(f"{e} | {(e.stack or '')[:260]} | after {g_last()}"))
        g_last = lambda: ""
        g.on("dialog", lambda d: d.dismiss())
        g.goto((Path(__file__).parent / "index.html").resolve().as_uri())
        g.wait_for_timeout(1200)
        try:
            print(w, "taps", g.evaluate(TAP, [N, SEED]))
        except Exception as e:
            bad.append(str(e)[:400])
        print("errors", len(bad), *dict.fromkeys(bad), sep="\n  ")
        print("  last taps", g.evaluate("window.lastTaps"))
        g.close()
