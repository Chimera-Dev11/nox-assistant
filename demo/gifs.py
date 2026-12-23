from pathlib import Path
D=str(Path(__file__).resolve().parent)+"/"; R=str(Path(__file__).resolve().parent.parent)+"/"
# the moving pictures, one exact frame at a time
from playwright.sync_api import sync_playwright
import json,os,shutil,subprocess
O="/tmp/pics/"; FPS=15
A=["--no-sandbox","--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"]
js=open(R+"moon3d.js").read()+open(R+"moon.js").read()
open("/tmp/one.html","w").write('<body style="margin:0;background:#1d2450"><canvas id=c style="width:260px;height:232px;display:block"></canvas><script>'+js+';window.m=makeMoon(c,{play:false})</script>')
open("/tmp/tab1.html","w").write(open(R+"tab.html").read().replace("/*MOON*/",js).replace("background:transparent","background:linear-gradient(#2b3778,#6a5a9a)"))
T=lambda **k:"tab("+json.dumps(k)+")"
STEP="""ms=>{for(const a of document.getAnimations()){a.pause();a._t=(a._t||0)+ms;const end=a.effect.getComputedTiming().endTime;if(a._t>=end)a.finish();else a.currentTime=a._t}}"""
def film(b,url,w,h,n,dir,acts):
    d=O+dir; shutil.rmtree(d,ignore_errors=True); os.makedirs(d)
    g=b.new_page(viewport={"width":w,"height":h}); g.clock.install(); g.goto(url)
    for _ in range(8): g.clock.run_for(60); subprocess.run(["sleep",".15"])
    for i in range(n):
        if i in acts: g.evaluate(acts[i])
        g.clock.run_for(round(1000/FPS)); g.evaluate(STEP,1000/FPS); g.screenshot(path=f"{d}/{i:03}.png")
    out={"m":"moon","a":"answer","k":"tricks"}[dir]
    subprocess.run(f'ffmpeg -y -loglevel error -framerate {FPS} -i {d}/%03d.png -vf "split[a][b];[a]palettegen=max_colors=80:stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle" {O}{out}.gif',shell=True,check=True); shutil.copy(O+out+".gif",R+"docs/")
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=A)
    film(b,"file:///tmp/one.html",260,232,210,"m",{3:"m.mood('hi',2.4)",40:"m.mood('laughing',2)",70:"m.mood('love',2.2)",103:"m.mood('spin')",132:"m.mood('cool',2)",164:"m.mood('dancing',2.4)"})
    acts={4:T(mode="listen",text="Listening…",level=.01)}
    for i,w in enumerate(["what's","what's the","what's the capital","what's the capital of","what's the capital of Japan"]): acts[20+i*5]=T(mode="listen",text=w,level=.03+.02*(i%3))
    acts[50]=T(mode="work",text="what's the capital of Japan",level=0); acts[66]=T(mode="say",text="Tokyo",mood="happy",hold=5,level=0); acts[112]=T(mode="bye",text="Tokyo",level=0)
    film(b,"file:///tmp/tab1.html",640,150,126,"a",acts)
    ac={3:T(mode="say",text="Whoa!",mood="pose:surprised",hold=5,level=0),38:T(mode="say",text="GRRR!",mood="pose:furious",hold=5,level=0),72:T(mode="bye",text="GRRR!",level=0)}
    for q in range(16): ac[86+q]=T(mode="say",text="",slide=["Volume",round(30+40*q/15)],hold=4,level=0)
    ac[122]=T(mode="bye",text="",level=0); film(b,"file:///tmp/tab1.html",620,200,134,"k",ac)
