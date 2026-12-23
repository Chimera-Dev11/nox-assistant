# the moving picture at the top of the GitHub page, one exact frame at a time
from pathlib import Path
from playwright.sync_api import sync_playwright
import shutil, subprocess, time, sys
D=Path(__file__).resolve().parent; R=D.parent; F=Path("/tmp/hero"); FPS=15; W,H=1200,440
A=["--no-sandbox","--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"]
js=(R/"moon3d.js").read_text()+(R/"moon.js").read_text()
Path("/tmp/hero.html").write_text('''<meta charset=utf-8><style>*{box-sizing:border-box;margin:0}body{width:1200px;height:440px;background:transparent;font-family:ui-rounded,"SF Pro Rounded",Nunito,Inter,system-ui,sans-serif;color:#fff;overflow:hidden}
#s{position:absolute;inset:0;border-radius:32px;overflow:hidden;background:linear-gradient(#12163a,#2b3577 62%,#4a4a97)}svg{position:absolute;inset:0}
#c{position:absolute;left:34px;top:8px;width:480px;height:432px}h1{position:absolute;left:560px;top:52px;font-size:112px;line-height:1;font-weight:800;letter-spacing:-4px}
p{position:absolute;left:566px;top:172px;font-size:30px;line-height:1.3;font-weight:600;color:#d9dcff}.b{position:absolute;border-radius:24px;padding:15px 24px;font-size:26px;font-weight:700;white-space:nowrap;opacity:0;transform:translateY(12px)}
#q{left:566px;top:258px;background:#ffffff26;border-bottom-left-radius:7px}#a{left:614px;top:336px;background:#f6e7b4;color:#23204a;border-bottom-right-radius:7px}</style>
<div id=s><svg viewBox="0 0 1200 440"><g fill="#fff">'''+"".join(f'<circle cx="{(i*337)%1200}" cy="{(i*191)%300}" r="{1+i%3*.5}" opacity="{.3+i%4*.17:.2f}"/>' for i in range(70))+'''</g><path d="M0 372C140 300 260 330 380 356S640 420 800 366s260-60 400-14v88H0z" fill="#1c2355"/><path d="M0 410c180-50 330-30 480-8s330 22 460-10 180-26 260-14v62H0z" fill="#141a42"/></svg>
<canvas id=c></canvas><h1>Nox</h1><p>Say “hey Nox” and your Mac<br>just does it.</p><div class=b id=q></div><div class=b id=a></div></div><script>'''+js+'''
const m=makeMoon(c,{play:false}),TALK=[["Hey Nox, pull up Spotify","Opened Spotify","happy"],["What’s the capital of Japan?","Tokyo","happy","thinking"],["Be cool","Deal with it","cool"]],ONE=3.5;
let said=-1;const ease=x=>1-(1-Math.min(1,Math.max(0,x)))**3;
function at(t){const i=Math.floor(t/ONE)%3,x=t%ONE,[h,r,mood,mid]=TALK[i];if(said!==i*10&&x<.2){said=i*10;q.textContent="“";m.mood("listening",9)}
 const n=Math.floor(Math.max(0,x-.25)*34);q.textContent="“"+h.slice(0,n)+(n>=h.length?"”":"");if(mid&&x>1.1&&said===i*10){said++;m.mood(mid,9)}if(x>1.65&&said<i*10+2){said=i*10+2;m.mood(mood,9)}a.textContent=r;
 const out=1-ease((x-3.2)/.3),iq=ease(x/.25)*out,ia=ease((x-1.65)/.3)*out;q.style.cssText=`opacity:${iq};transform:translateY(${(1-iq)*12}px)`;a.style.cssText=`opacity:${ia};transform:translateY(${(1-ia)*12}px)`}
at(0)</script>''')
shutil.rmtree(F,ignore_errors=True); F.mkdir()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=A); g=b.new_page(viewport={"width":W,"height":H}); g.on("pageerror",lambda e:print("ERR",e)); g.clock.install(); g.goto("file:///tmp/hero.html")
    for _ in range(10): g.clock.run_for(60); time.sleep(.15)
    N=round(3*3.5*FPS)
    for i in range(N): g.evaluate("t=>at(t)",i/FPS); g.clock.run_for(round(1000/FPS)); g.screenshot(path=str(F/f"{i:03}.png"),omit_background=True)
subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate",str(FPS),"-i",str(F/"%03d.png"),"-c:v","libwebp_anim","-pix_fmt","yuva420p","-quality","78","-compression_level","5","-loop","0",str(R/"docs/hero.webp")],check=True)
print((R/"docs/hero.webp").stat().st_size//1000,"KB")
