// A pretend Discord for testing on a Mac: same shape as the real one, but nothing leaves the window.
import Cocoa
import WebKit

let page = """
<!doctype html><title>Friends</title><body style="font:16px sans-serif">
<button aria-label="Friends">Friends</button><button aria-label="Mute" onclick="this.setAttribute('aria-label','Unmute')">m</button>
<button aria-label="Send Friend Request" onclick="document.title='requested'">+</button><div id=chat></div>
<dialog id=d><input id=q aria-label="Quick switcher"></dialog>
<script>
const chats={marco:["Marco","yo how is the new app going?","did you finish it?"],ana:["Ana","see you at practice"]};
function show(n){const N=n[0].toUpperCase()+n.slice(1);chat.innerHTML=`<ol role=list aria-label="Messages in ${N}">${chats[n].map(t=>`<li>${t}</li>`).join('')}</ol><div role=textbox aria-multiline=true contenteditable aria-label="Message @${N}"></div>`;
const b=chat.lastChild;b.focus();b.onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();const l=document.createElement('li');l.textContent='SENT '+b.textContent;chat.firstChild.append(l);b.textContent=''}}}
addEventListener('keydown',e=>{if(e.metaKey&&e.key==='k'){e.preventDefault();q.value='';d.showModal();q.focus()}});
q.onkeydown=e=>{if(e.key==='Enter'){const n=q.value.replace('@','').toLowerCase();d.close();if(chats[n])show(n)}};
</script>
"""
let app = NSApplication.shared
app.setActivationPolicy(.regular)
let window = NSWindow(contentRect: NSRect(x: 80, y: 80, width: 640, height: 420),
                      styleMask: [.titled, .closable], backing: .buffered, defer: false)
let web = WKWebView(frame: window.contentView!.bounds)
web.loadHTMLString(page, baseURL: nil)
window.contentView = web
window.makeKeyAndOrderFront(nil)
window.makeFirstResponder(web)
app.activate(ignoringOtherApps: true)
app.run()
