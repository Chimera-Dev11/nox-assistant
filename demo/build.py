from pathlib import Path
D=str(Path(__file__).resolve().parent)+"/"; R=str(Path(__file__).resolve().parent.parent)+"/"
import re

s=open(R+"ui.html").read().replace("/*MOON*/",open(R+"moon3d.js").read()+open(R+"moon.js").read()).replace("/*WIDGETS*/",open(R+"widgets.js").read()+"\nconst PREMADE="+open(R+"premade.json").read().replace("</","<\\/")+";\nwindow.PREMADE_=PREMADE;\n"+open(R+"extra.js").read())
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
s=re.sub(r'<meta http-equiv="Content-Security-Policy"[^>]*>\n?',"",s)
s=re.sub(r'<meta name="apple-mobile[^>]*>|<link rel="apple-touch-icon"[^>]*>',"",s)
r("<title>Nox</title>",'<title>Nox demo</title><meta name="claude:search" content="A touch demo of Nox, a voice assistant app for the Mac. Tap the moon to turn it off and watch the fireplace go out, press Stop everything to make it rain, hold a widget for its menu, add from dozens of widgets including chess and small games, change the wallpaper, build sequences, type commands and try the keypad lock. Everything is pretend and runs in the page.">')
r("</style></head>",'''html{color-scheme:dark}#d-note{padding:4px 36px 0;color:var(--soft);font-size:13px}
#d-try{display:flex;flex-wrap:wrap;height:44px;overflow:hidden;gap:0 4px;padding:8px 24px 0;flex:none}#d-try button{flex:none;height:36px;border-radius:9px;padding:0 12px;font-weight:500;color:var(--soft);white-space:nowrap}#d-try button:hover{background:#eef0f512;color:var(--text)}body:not(.home) #d-try,body:not(.home) #d-note{display:none}
#d-bubble{position:fixed;z-index:60;top:max(14px,env(safe-area-inset-top));left:50%;transform:translate(-50%,-90px);background:#14161fee;color:#fff;border-radius:22px;padding:11px 22px;font:600 16px/1.35 var(--round);max-width:min(88vw,520px);text-align:center;transition:transform .25s;pointer-events:none;visibility:hidden}#d-bubble.up{transform:translate(-50%,0);visibility:visible}
#d-glow{position:fixed;inset:0;z-index:55;pointer-events:none;border:4px solid #f6e7b4;box-shadow:inset 0 0 34px #f6e7b4;opacity:0;transition:opacity .3s}#d-glow.up{opacity:1;animation:breathe .9s ease-in-out infinite alternate}@keyframes breathe{to{opacity:.5}}
#d-glow span{position:absolute;bottom:max(18px,env(safe-area-inset-bottom));left:50%;transform:translateX(-50%);background:#161b40;border-radius:16px;padding:7px 16px 7px 36px;font:600 14px var(--round);white-space:nowrap;max-width:88vw;overflow:hidden;text-overflow:ellipsis}#d-glow span::before{content:"";position:absolute;left:8px;top:50%;width:20px;height:20px;margin-top:-10px;border-radius:50%;background:#f6e7b4}
#d-rain{position:fixed;inset:0;z-index:70;pointer-events:none;display:none}
#d-lock{position:fixed;inset:0;z-index:80;background:#161b40;display:grid;place-content:center;justify-items:center;gap:20px;font-family:var(--round);user-select:none;-webkit-user-select:none;overflow:hidden}#d-lock[hidden]{display:none}#d-lock>*{position:relative}#d-lock::before{content:"";position:absolute;width:130vmax;height:130vmax;border-radius:50%;background:#1d2450;top:44%;left:50%;transform:translateX(-50%)}
#d-lock .time{font-size:min(14vh,104px);font-weight:700;line-height:1}#d-lock .msg{font-size:18px;color:var(--soft);height:1.4em}#d-lock .dots{display:flex;gap:15px;height:18px}#d-lock .dots i{width:18px;height:18px;border-radius:50%;border:2px solid var(--moon)}#d-lock .dots .in{background:var(--moon)}#d-lock .dots.no{animation:no .4s}@keyframes no{25%{transform:translateX(-14px)}50%{transform:translateX(12px)}75%{transform:translateX(-7px)}}
#d-lock .pad{display:grid;grid-template-columns:repeat(3,min(10.5vh,82px));gap:min(1.8vh,15px)}#d-lock .pad button{height:min(10.5vh,82px);border-radius:50%;background:#2a3269;font:600 min(4vh,32px) var(--round)}#d-lock .pad button:active{background:var(--moon);color:#2a2410}#d-lock .pad .wide{grid-column:span 2;border-radius:44px}#d-lock .pad .back{font-size:16px}#d-lock .out{color:var(--soft);padding:12px;font-size:15px}
@media(max-width:760px){#d-note{padding:6px 28px 0}#d-try{padding:8px 16px 0}body:not(.home) #d-try,body:not(.home) #d-note{display:none}}</style></head>''')
r(' <nav role="tablist">',' <div id="d-try" aria-label="Things to try"></div>\n <p id="d-note">This is a demo. It isn\'t connected to a Mac, and the numbers are made up.</p>\n <nav role="tablist">')
r("<script>\n\"use strict\";\nconst $=",'''<div id="d-glow" aria-hidden="true"><span></span></div><div id="d-bubble" role="status"></div><canvas id="d-rain" aria-hidden="true"></canvas>
<div id="d-lock" hidden><div class="time"></div><div class="msg" role="status"></div><div class="dots"></div><div class="pad"></div><button class="out">Forgot it? Leave the demo lock</button></div>
<script>
'''+open(D+"demo.js").read()+'''</script>
<script>
"use strict";
const $=''')
s=re.sub(r'const REMOTE=!\(.*?\);if\(REMOTE\)[^\n]*',"const REMOTE=false;",s,count=1)
r("const HERE=false;","const HERE=true;")
r("window.webkit.messageHandlers.nox.postMessage(text)","DEMO(id,method,args)")
r('Say “hey "+called()+"”, or tap "+S.settings.hotkey[0].toUpperCase()+S.settings.hotkey.slice(1)+" twice"','Tap Talk now to try it"')
r('off:"Tap the sun','off:"Tap the sun')
DROP=open(R+"drop.html").read()
import json
css=re.search(r"<style>(.*?)</style>",DROP,re.S)[1]; fn=re.search(r'"use strict";\n(.*?)</script>',DROP,re.S)[1]
s=s.replace('<div id="d-lock" hidden>','<div id="d-drop"></div><div id="d-lock" hidden>',1)
s=s.replace("#d-rain{","#d-drop{position:fixed;inset:0 0 auto;z-index:72;pointer-events:none}#d-rain{",1)
import sys; sys.path.insert(0,R); import nox
TAB=open(R+"tab.html").read()
tcss=re.search(r"<style>(.*?)</style>",TAB,re.S)[1].replace("html,body{margin:0;height:100%;background:transparent;overflow:hidden}","")
tfn=re.search(r"(function makeTab.*?\n)window\.tab=null",TAB,re.S)[1]
words=json.loads(open(R+"words.json").read()); words.pop("emoji")
J=lambda x:json.dumps(x,ensure_ascii=False,separators=(",",":")).replace("</","<\\/")
fn+="\nconst TAB_CSS="+J(tcss)+";\n"+tfn+"\nconst WORDS="+J(words)+",GETS="+J({**nox.GET_APPS,**{a:nox.GET_APPS[b] for a,b in nox.GET_ALSO.items()}})+",SAYS="+J({"same":[[p.pattern,re.sub(r"\\(\d)",r"$\1",t)] for p,t in nox.SAME_AS],"small":[[p.pattern,m,a] for p,m,a in nox.SMALL_TALK],"yours":nox.YOURS.pattern,"start":nox.FILLER_AT_START.pattern,"end":nox.FILLER_AT_END.pattern,"want":nox.I_WANT.pattern,"open":nox.OPENERS.pattern,"close":nox.CLOSERS.pattern})+",VERSION="+J(nox.VERSION)+",VERSES="+J(open(R+"verses.txt").read())+",COMMANDS="+J(nox.Nox.ui_commands(None))+";\n"
s=s.replace('<div id="d-drop"></div>','<div id="d-drop"></div><div id="d-tab"></div>',1)
s=s.replace("#d-rain{","#d-tab{position:fixed;inset:0 0 auto;z-index:71;pointer-events:none}#d-rain{",1)
s=s.replace("// The pretend Mac:","const DROP_CSS="+json.dumps(css)+";\n"+fn+"\n// The pretend Mac:",1)
r("window.noxReply=r=>{","window.noxReply=r=>{if(window.dropReply&&dropReply(r))return;")
r("One lock for all your passwords. ","This is a demo, so don't use a real password or PIN here. ")
r("Pick how to open it. If you forget","Don't use real ones in this demo. Pick how to open it. If you forget")
r('Promise.all([loadSeqs(),loadApps()]).then(home);poll();','Promise.all([loadSeqs(),loadApps()]).then(home);poll();\n$("d-try").append(...["What\'s the capital of Japan?","Get surprised","Put the volume up","Make me a widget that counts my push-ups","Read me the verse","Set a pizza timer for 10 minutes","Get furious","Tell me a joke","Open FL Studio","Mining trip","Put the screen on 144 hertz"].map(t=>el("button",{textContent:t,onclick:()=>nox("command",t.replace("?","")).catch(()=>{})})));')
assert "webkit.messageHandlers" not in s
if not s.lower().startswith("<!doctype html"): raise SystemExit("doctype")
open(D+"index.html","w").write(s)
