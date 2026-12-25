// The little moon. He's a real 3D model: a ball with craters, 25 faces, and arms with joints (the parts are in moon3d.js).
// This file is his brain and his muscles. If the computer can't do 3D, he's drawn flat instead, with the same moves.
// Used by the window, the tab that slides down, and the hello screen. makeMoon(canvas) -> {mood(name, seconds), rest(name), level(n), poke(), stop()}
const WHO="01101110 01101111 01111000 00100000 01100011 01101000 01101001 01101101 01100101 01110010 01100001 00101101 01100100 01100101 01110110 00110001 00110001".split(" ").map(b=>String.fromCharCode(parseInt(b,2))).join("");      // who he is. The same words are in nox.py, in Morse
const makeMoon=(()=>{       // opt: {face: true} is just the ball and his face, no arms or feet
const INK="#23204a",PLUM="#5a2547",CORAL="#f2808a",LIMB="#f6e5b0",EDGE="#c79f6c",GOLD="#ffd84d",HAZE="#8f95d8";
const {sin,cos,PI,hypot,abs,min,max,random,sign}=Math,R=PI/180,TAU=PI*2,still=matchMedia("(prefers-reduced-motion:reduce)");
const ell=(x,y,a,b,rot=0,n=28)=>{const o=[],r=rot*R;for(let i=0;i<=n;i++){const t=TAU*i/n,u=a*cos(t),v=b*sin(t);o.push([x+u*cos(r)-v*sin(r),y+u*sin(r)+v*cos(r)])}return o};
const quad=(a,b,c,n=16)=>Array.from({length:n+1},(_,i)=>{const t=i/n,q=1-t;return a.map((_,k)=>q*q*a[k]+2*t*q*b[k]+t*t*c[k])});
const heart=(x,y,s)=>Array.from({length:41},(_,i)=>{const t=TAU*i/40;return[x+s*16*sin(t)**3/17,y-s*(13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t))/17]});
const star=(x,y,s,rot=0)=>Array.from({length:11},(_,i)=>{const k=i%2?.5:1,a=PI*i/5+rot;return[x+s*k*sin(a),y-s*k*cos(a)]});
const CRATERS=[[-34,-36,.21],[36,-40,.17],[-62,17,.12],[60,8,.15],[17,54,.15],[-20,60,.10],[4,-62,.09],[105,-28,.2],[118,24,.13],[150,-8,.23],[178,36,.16],[-160,-38,.17],[-140,6,.12],[-112,-22,.2],[-108,32,.16],[160,-52,.1],[-172,-4,.08]];
// a spot on the ball -> [x, y, z], z towards you
const onBall=(u,v,lon=0,lat=0)=>{const a=lon*R,b=lat*R,d=hypot(u,v)||1e-9,k=sin(d)/d,c=cos(d);return[sin(a)*cos(b)*c+(cos(a)*u-sin(a)*sin(b)*v)*k,sin(b)*c+cos(b)*v*k,cos(a)*cos(b)*c+(-sin(a)*u-cos(a)*sin(b)*v)*k]};
const HOLES=CRATERS.map(([lon,lat,r])=>[["#fffbe2",.75,ell(.018,.022,r*1.07,r,0,32)],["#cfae78",1,ell(0,0,r,r*.93,0,32)],["#e2c890",1,ell(r*.1,r*.12,r*.86,r*.78,0,32)]].map(([c,o,p])=>[c,o,p.map(q=>onBall(...q,lon,lat))]));
// arms: shoulder, elbow, hand as [x, y, z]. Mirrored for the other side
const A={down:[[86,40,0],[98,53,6],[110,66,12]],up:[[84,4,0],[118,-10,4],[126,-56,6]],yay:[[84,24,0],[116,14,4],[118,-16,6]],fling:[[84,30,0],[112,20,4],[118,-8,6]],fists:[[84,40,0],[118,46,4],[112,14,6]],
 droop:[[86,48,0],[93,63,4],[100,78,8]],shrug:[[86,40,0],[112,40,4],[120,18,6]],shy:[[62,72,58],[34,74,62],[8,64,66]],hug:[[88,52,48],[66,58,60],[44,46,66]],cross:[[88,50,48],[40,84,62],[-14,72,66]],cross2:[[88,50,48],[40,82,60],[-22,62,64]],
 chin:[[84,66,50],[64,78,60],[38,58,66]],lean:[[74,-25,4],[103,-48,4],[104,-107,4]],sleepy:[[84,56,0],[90,68,4],[96,80,8]]};
const open={yaw:0,pitch:0,roll:0,arms:["down","down"],eyes:["open","open"],size:1,brows:null,cheeks:.55,cheekR:.115,mouth:["smile",.13,.12,.2]};
const M={
 idle:{},
 staring:{size:1.38,cheeks:.35,mouth:["smile",.05,.03,.29]},
 squinting:{yaw:8,pitch:4,roll:-4,eyes:["squint","squint"],brows:[[.10,.03]],cheeks:.35,mouth:["smile",.07,-.03,.27]},
 leaning:{yaw:-14,roll:15,arms:["down","lean"],eyes:["half","half"],brows:[[-.03,-.05]],mouth:["smile",.14,.06,.23]},
 hi:{yaw:6,pitch:-3,roll:-6,arms:["down","up"],brows:[[-.06,-.05]],mouth:["grin",.17,.23,.18]},
 happy:{eyes:["happy","happy"]},
 laughing:{pitch:-8,roll:7,arms:["fling","fling"],eyes:["tight","tight"],cheeks:.6,mouth:["grin",.22,.30,.15]},
 winking:{yaw:-8,roll:-7,eyes:["open","happy"],brows:[[-.05,-.05]],mouth:["grin",.12,.15,.2]},
 cheeky:{yaw:-6,roll:-9,eyes:["tight","open"],mouth:["tongue",.16,.08,.2]},
 cool:{yaw:-10,pitch:-3,roll:5,cool:1,cheeks:.4,mouth:["smile",.13,.06,.27]},
 love:{pitch:-3,roll:-5,eyes:["heart","heart"],cheeks:.7,mouth:["grin",.15,.19,.18]},
 amazed:{pitch:-6,arms:["yay","yay"],eyes:["star","star"],brows:[[-.06,-.04]],mouth:["grin",.17,.24,.2]},
 shy:{yaw:-16,pitch:12,roll:5,arms:["shy","shy"],eyes:["closed","closed"],cheeks:.95,cheekR:.15,mouth:["wavy",.07,.25,.012]},
 surprised:{pitch:-5,arms:["yay","yay"],size:1.15,brows:[[-.12,-.09]],cheeks:0,mouth:["oh",.08,.115,.33]},
 peeking:{pitch:-2,size:1.1,brows:[[-.09,-.07]],cheeks:0,peek:1},
 sad:{yaw:-6,pitch:12,arms:["droop","droop"],eyes:["wet","wet"],brows:[[-.05,.06]],cheeks:0,mouth:["smile",.1,-.08,.32]},
 crying:{pitch:-4,arms:["shrug","shrug"],eyes:["closed","closed"],brows:[[-.04,.07]],cheeks:0,tears:1,mouth:["grin",.15,.2,.22]},
 scared:{pitch:4,arms:["hug","hug"],eyes:["tiny","tiny"],brows:[[-.08,.02]],cheeks:0,mouth:["wavy",.17,.30,.028]},
 grumpy:{yaw:10,pitch:5,arms:["cross2","cross"],eyes:["half","half"],brows:[[.10,-.02]],browW:7,cheeks:0,mouth:["smile",.11,-.08,.31]},
 furious:{pitch:3,arms:["fists","fists"],brows:[[.15,-.05]],browW:8,cheeks:0,red:.3,mouth:["teeth"]},
 thinking:{yaw:16,pitch:-14,roll:4,arms:["down","chin"],brows:[[-.03,-.06]],cheeks:0,mouth:["line",.08,.26]},
 confused:{yaw:8,roll:-13,brows:[[.03,.03],[-.04,-.05]],cheeks:0,mouth:["squiggle"]},
 dizzy:{roll:10,eyes:["spiral","spiral"],cheeks:0,mouth:["wavy",.13,.29,.03]},
 sleepy:{yaw:-6,pitch:6,roll:8,eyes:["half","half"],brows:[[-.02,.01]],cheeks:.35,mouth:["oh",.09,.115,.32]},
 asleep:{yaw:-10,pitch:14,roll:16,arms:["sleepy","sleepy"],eyes:["closed","closed"],mouth:["oh",.035,.035,.27]},
 listening:{pitch:-4,roll:-8,size:1.2,brows:[[-.09,-.07]],mouth:["oh",.05,.06,.3]},
 asking:{yaw:-6,roll:-10,size:1.1,brows:[[-.06,-.05]],mouth:["smile",.1,.08,.22]},
 dancing:{arms:["fling","fling"],eyes:["happy","happy"],mouth:["grin",.17,.22,.18]},
 jumping:{arms:["yay","yay"],eyes:["happy","happy"],mouth:["grin",.17,.22,.18]},
 eclipse:{size:1.1,mouth:["smile",.1,.08,.22]}};
for(const k in M)M[k]={...open,...M[k]};
const NAMES=Object.keys(M);
const SPAN={winking:2.2,cheeky:2.6,hi:2.8,surprised:1.8,laughing:2.8,dizzy:3.6,jumping:1.8,eclipse:3.6};

// ---- his suit, for when he's the boss. Made here from a few curved sheets: [x, y, z, normal, 0, color], and the triangles
const CLOTH="#343a55",tint=(a,b,k)=>"#"+[1,3,5].map(i=>Math.round(parseInt(a.slice(i,i+2),16)*(1-k)+parseInt(b.slice(i,i+2),16)*k).toString(16).padStart(2,"0")).join("");
const sheets=()=>{const V=[],F=[];return{V,F,sheet(at,nu,nv,color,out=1){const base=V.length/10,rgb=[1,3,5].map(i=>parseInt(color.slice(i,i+2),16)/255);
  for(let i=0;i<=nu;i++)for(let j=0;j<=nv;j++){const u=i/nu,v=j/nv,p=at(u,v),h=.004,a=at(u+h,v),b=at(u-h,v),c=at(u,v+h),d=at(u,v-h),x=a.map((q,k)=>q-b[k]),y=c.map((q,k)=>q-d[k]);let n=[x[1]*y[2]-x[2]*y[1],x[2]*y[0]-x[0]*y[2],x[0]*y[1]-x[1]*y[0]];const l=hypot(...n)||1;n=n.map(q=>q/l*out);V.push(...p,...n,0,...rgb)}
  for(let i=0;i<nu;i++)for(let j=0;j<nv;j++){const a=base+i*(nv+1)+j,b=a+nv+1;F.push(a,b,a+1,a+1,b,b+1)}}}};
const suit=()=>{const m=sheets(),on=(r,a,b)=>[r*sin(a)*cos(b),r*sin(b),r*cos(a)*cos(b)],ease=x=>{x=max(0,min(1,x));return x*x*(3-2*x)};
 const top=a=>.66-.34*ease((abs(a)-.45)/.7),gap=v=>.46*Math.pow(max(0,1-v),.8)+.012;             // where the jacket starts, and how open it is
 m.sheet((u,v)=>on(1.03,(u-.5)*1.1,.63+v*.87),10,10,"#f3f4fa");
 for(const f of[-1,1]){const side=(u,v)=>{const a=gap(v)+u*(PI-gap(v)),t=top(a);return[f*a,t+v*(1.53-t)]};
  m.sheet((u,v)=>on(1.045,...side(u,v)),34,14,CLOTH,-f);
  for(let i=0;i<10;i++){const a=.62+i*.26;m.sheet((u,v)=>on(1.05,f*(a+(u-.5)*.016),top(a)+.02+v*(1.45-top(a))),1,12,"#7a82a8",-f)}
  m.sheet((u,v)=>{const a=gap(v*.8)-.012+u*(.30*Math.pow(1-v,.7)+.015)*(v>.2&&v<.27?.72:1),b=top(a)-.02+v*.8*(1.53-top(a));return on(1.068,f*a,b)},5,22,"#4a5278",-f);
  m.sheet((u,v)=>on(1.075,f*(.03+u*(.30-.12*v)),.60+u*.02+v*(.17-.05*u)),4,4,"#ffffff",-f)}
 m.sheet((u,v)=>on(1.085,(u-.5)*2*(.105-.035*v),.655+v*.12),4,4,"#d23345",-1);
 m.sheet((u,v)=>on(1.066,(u-.5)*2*(.062+.12*v)*(v>.93?1-(v-.93)*9:1),.765+v*.5),6,16,"#b3202e",-1);
 for(const k of[.25,.5,.75])m.sheet((u,v)=>on(1.07,(u-.5)*2*(.06+.12*k),.765+k*.5+(u-.5)*.07+v*.03),4,1,"#f0c659",-1);
 m.sheet((u,v)=>on(1.056,-.86+u*.2,.66+v*.06-(u<.5?u:1-u)*.09),6,2,"#ffffff",-1);return m};
const fedora=()=>{const m=sheets(),lean=p=>{const[x,y,z]=p,a=-.13,b=.07,X=x*cos(a)-y*sin(a),Y=x*sin(a)+y*cos(a);return[X,Y*cos(b)-z*sin(b),Y*sin(b)+z*cos(b)]};
 const crown=(t,h,out=0)=>{const r=h<.86?.735-.13*h:.623*Math.sqrt(max(0,1-Math.pow((h-.86)/.14,2))),front=max(0,cos(t)),x=r*sin(t)*(1-.30*h*h*front),z=r*cos(t)*1.06;
  return[x*(1+out),-.64-.60*min(1,h/.93)-(h>.6?.05*(h-.6)*2:0)+(h>.7?.15*Math.exp(-(x*x)/.03)*(h-.7)/.3:0)-.05*h*front,z*(1+out)]};
 m.sheet((u,v)=>lean(crown(u*TAU,v)),40,22,"#2f3450",1);
 m.sheet((u,v)=>lean(crown(u*TAU,.02+v*.2,.018)),40,3,"#c4283a",1);
 const brim=(u,v,dy)=>{const t=u*TAU,r=.66+v*.48,s=sin(t);return lean([r*s,-.645+dy+v*v*(.09*max(0,cos(t))-.13*s*s-.05*max(0,-cos(t))),r*cos(t)*1.02])};
 m.sheet((u,v)=>brim(u,v,-.018),44,7,"#343a58",1);m.sheet((u,v)=>brim(u,v,.014),44,7,"#232741",-1);
 m.sheet((u,v)=>{const t=u*TAU,p=brim(u,1,-.018),q=brim(u,1,.014);return p.map((x,i)=>x+(q[i]-x)*v)},44,1,"#5a6390",-1);return m};
// ---- 3D: one hidden picture all the moons share. Each one draws there, then copies it to its own spot on the page
const G3=(()=>{const me={ready:false,failed:false};if(typeof MOON_DATA==="undefined"){me.failed=true;return me}
 const VS=`attribute vec3 P,N;attribute vec4 C;attribute vec2 U;uniform mat3 R,Q;uniform vec3 S,T,O;uniform vec4 V;uniform vec4 E;uniform vec4 L;uniform float ps,K,face,t;varying vec3 n,c;varying vec2 u;varying float h;
 void main(){vec3 p=P*ps;float part=floor(C.x*255.+.5);c=C.yzw;h=0.;
  if(face>.5){float r=length(p);vec3 d=p/r;
   if(part<2.5){if(part>1.5)d.xy+=E.yz;d.y=.03+(d.y-.03)*E.x;}
   else if(part<3.5)d.y+=E.w;
   else if(part<4.5){d.y=.26+(d.y-.26)*L.x;d.x*=L.y;}
   else if(part>6.5)d.y-=L.z;
   else if(part>5.5)h=.5+.5*sin(p.y*22.-t*9.);
   p=normalize(d)*r;}
  vec3 w=R*(p*S);n=R*(N/S);w+=T;n=Q*n;w=Q*w;w.y=1.+(w.y-1.)*K;w.xz*=2.-K;w+=O;
  float D=8.,z=D-w.z;gl_Position=vec4(w.x*V.x*D+V.z*z,-w.y*V.y*D+V.w*z,(z*(D+3.+D-3.)-2.*(D+3.)*(D-3.))/6.,z);u=U;}`;
 const FS=`precision mediump float;varying vec3 n,c;varying vec2 u;varying float h;uniform sampler2D skin;uniform float tex;uniform vec4 tint;
 vec3 lin(vec3 a){return pow(a,vec3(2.2));}
 void main(){vec3 N=normalize(n);N.y=-N.y;vec3 a=lin(tex>.5?texture2D(skin,u).rgb:c);a=tex>.5?a*lin(tint.rgb):mix(a,lin(tint.rgb),tint.a);a=mix(a,vec3(.86,.95,1.),h*.45);
  float k=max(dot(N,normalize(vec3(-3.,5.,5.))),0.),b=max(dot(N,normalize(vec3(4.,1.,-4.))),0.);
  vec3 light=mix(vec3(.145,.102,.392),vec3(1.,.922,.745),.5+.5*N.y)*.62+vec3(1.,.887,.686)*.70*k+vec3(.275,.301,1.)*.55*b;
  float dark=1.-smoothstep(.02,.12,max(a.r,max(a.g,a.b)));float gl=pow(max(dot(N,normalize(vec3(-.35,.5,1.))),0.),48.);
  gl_FragColor=vec4(pow(a*light+gl*(dark*.3+(1.-tex)*.04),vec3(1./2.2)),1.);}`;
 const build=(data,img)=>{const cv=document.createElement("canvas"),gl=cv.getContext("webgl",{alpha:true,antialias:true,premultipliedAlpha:true});if(!gl)throw Error("no 3D here");
  const sh=(k,src)=>{const o=gl.createShader(k);gl.shaderSource(o,src);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(o));return o},pr=gl.createProgram();gl.attachShader(pr,sh(gl.VERTEX_SHADER,VS));gl.attachShader(pr,sh(gl.FRAGMENT_SHADER,FS));["P","N","C","U"].forEach((k,i)=>gl.bindAttribLocation(pr,i,k));gl.linkProgram(pr);if(!gl.getProgramParameter(pr,gl.LINK_STATUS))throw Error("link");gl.useProgram(pr);
  const at={};["R","Q","S","T","O","V","E","L","ps","K","face","t","skin","tex","tint"].forEach(k=>at[k]=gl.getUniformLocation(pr,k));
  const all=gl.createBuffer(),idx=gl.createBuffer(),soft=gl.createBuffer(),softI=gl.createBuffer(),ball=gl.createBuffer(),ballI=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,all);gl.bufferData(gl.ARRAY_BUFFER,data,gl.STATIC_DRAW);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,idx);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,data,gl.STATIC_DRAW);
  const v=[],f=[];for(let i=0;i<=14;i++)for(let j=0;j<=22;j++){const a=PI*i/14,b=TAU*j/22;v.push(sin(a)*cos(b),cos(a),sin(a)*sin(b))}for(let i=0;i<14;i++)for(let j=0;j<22;j++){const a=i*23+j;f.push(a,a+23,a+1,a+1,a+23,a+24)}
  gl.bindBuffer(gl.ARRAY_BUFFER,ball);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(v),gl.STATIC_DRAW);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ballI);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(f),gl.STATIC_DRAW);
  const RING=12,LONG=17,ti=[];for(let i=0;i<LONG-1;i++)for(let j=0;j<RING;j++){const a=i*RING+j,b=i*RING+(j+1)%RING;ti.push(a,b,a+RING,b,b+RING,a+RING)}gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,softI);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(ti),gl.STATIC_DRAW);
  gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,img);gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);gl.uniform1i(at.skin,0);
  gl.enable(gl.DEPTH_TEST);gl.clearColor(0,0,0,0);cv.addEventListener("webglcontextlost",()=>{me.ready=false;me.failed=true});
  const I=[1,0,0,0,1,0,0,0,1],hex=c=>[1,3,5].map(i=>parseInt(c.slice(i,i+2),16)/255);let now=null;
  const use=m=>{if(now===m)return;now=m;gl.bindBuffer(gl.ARRAY_BUFFER,all);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,idx);gl.enableVertexAttribArray(0);gl.enableVertexAttribArray(1);gl.vertexAttribPointer(0,3,gl.SHORT,false,6,m.p);gl.vertexAttribPointer(1,3,gl.BYTE,true,3,m.m);gl.uniform1f(at.ps,1/16000);
   if(m.c!==undefined){gl.enableVertexAttribArray(2);gl.vertexAttribPointer(2,4,gl.UNSIGNED_BYTE,true,4,m.c)}else gl.disableVertexAttribArray(2);if(m.u!==undefined){gl.enableVertexAttribArray(3);gl.vertexAttribPointer(3,2,gl.UNSIGNED_SHORT,true,4,m.u)}else gl.disableVertexAttribArray(3)};
  const flat=(buf,ib,c)=>{now=null;gl.bindBuffer(gl.ARRAY_BUFFER,buf);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.enableVertexAttribArray(0);gl.enableVertexAttribArray(1);gl.disableVertexAttribArray(2);gl.disableVertexAttribArray(3);gl.vertexAttrib4f(2,0,...hex(c));gl.uniform1f(at.ps,1)};
  const spot=(R,S,T,O)=>{gl.uniformMatrix3fv(at.R,false,R);gl.uniform3f(at.S,...S);gl.uniform3f(at.T,...T);gl.uniform3f(at.O,...O)};
  Object.assign(me,{I,cv,gl,
   start(w,h,d,k,down,time){const pw=Math.ceil(w*d),ph=Math.ceil(h*d);if(cv.width<pw||cv.height<ph){cv.width=max(cv.width,pw);cv.height=max(cv.height,ph)}me.pw=pw;me.ph=ph;gl.viewport(0,0,pw,ph);gl.enable(gl.SCISSOR_TEST);gl.scissor(0,0,pw,ph);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);gl.uniform4f(at.V,200*k/w,200*k/h,0,-2*down/h);gl.uniform1f(at.t,time%1000);gl.uniform1f(at.face,0);gl.uniform1f(at.tex,0);gl.uniform4f(at.tint,1,1,1,0);gl.uniform1f(at.K,1);gl.uniformMatrix3fv(at.Q,false,I)},
   squash(k){gl.uniform1f(at.K,k)},
   body(R,O,red){use(MOON_PARTS.body);gl.uniform1f(at.tex,1);const m=min(1,red/.3);gl.uniform4f(at.tint,1,1-.28*m,1-.35*m,1);spot(R,[1,1,1],[0,0,0],O);gl.drawElements(gl.TRIANGLES,MOON_PARTS.body.k,gl.UNSIGNED_SHORT,MOON_PARTS.body.i);gl.uniform1f(at.tex,0);gl.uniform4f(at.tint,1,1,1,0)},
   face(R,O,from,e,l){gl.uniform1f(at.face,1);gl.uniform4f(at.E,...e);gl.uniform4f(at.L,...l);spot(R,[1,1,1],[0,0,0],O);for(const[parts,name]of from){const m=MOON_PARTS.faces[name];if(!m)continue;use(m);for(const q of parts)if(m.s[q])gl.drawElements(gl.TRIANGLES,m.s[q][1],gl.UNSIGNED_SHORT,m.i+m.s[q][0]*2)}gl.uniform1f(at.face,0)},
   ball(c,x,y,z,a,b,d,R,O){flat(ball,ballI,c);spot(R||I,[a,b??a,d??a],[x,y,z],O||[0,0,0]);gl.drawElements(gl.TRIANGLES,f.length,gl.UNSIGNED_SHORT,0)},
   thing(name,x,y,z,s,rz=0,ry=0,color){const m=MOON_PARTS.props[name];if(!m||s<=.01)return;use(m);const a=cos(rz),b=sin(rz),c=cos(ry),d=sin(ry);if(color)gl.uniform4f(at.tint,...hex(color),1);spot([a*c,b*c,-d,-b,a,0,a*d,b*d,c],Array.isArray(s)?s:[s,s,s],[x,y,z],[0,0,0]);gl.drawElements(gl.TRIANGLES,m.s[0][1],gl.UNSIGNED_SHORT,m.i);if(color)gl.uniform4f(at.tint,1,1,1,0)},
   arm(pts,O,boss=0,thin=.095,hand=.115){const cloth=boss>.03?tint(LIMB,CLOTH,min(1,boss)):LIMB;const P=pts.slice(0,LONG),o=new Float32Array(LONG*RING*6);let n=[0,0,1];
    for(let i=0;i<LONG;i++){const a=P[max(0,i-1)],b=P[min(LONG-1,i+1)];let d=[b[0]-a[0],b[1]-a[1],b[2]-a[2]],l=hypot(...d)||1;d=d.map(q=>q/l);let k=n[0]*d[0]+n[1]*d[1]+n[2]*d[2];n=n.map((q,j)=>q-d[j]*k);l=hypot(...n);if(l<.05){n=[d[1],-d[0],0];l=hypot(...n)||1}n=n.map(q=>q/l);const m=[d[1]*n[2]-d[2]*n[1],d[2]*n[0]-d[0]*n[2],d[0]*n[1]-d[1]*n[0]];
     for(let j=0;j<RING;j++){const q=TAU*j/RING,c=cos(q),s=sin(q),x=(i*RING+j)*6;for(let e=0;e<3;e++){const u=n[e]*c+m[e]*s;o[x+e]=P[i][e]+u*thin;o[x+3+e]=u}}}
    flat(soft,softI,cloth);gl.bufferData(gl.ARRAY_BUFFER,o,gl.DYNAMIC_DRAW);gl.vertexAttribPointer(0,3,gl.FLOAT,false,24,0);gl.vertexAttribPointer(1,3,gl.FLOAT,false,24,12);spot(I,[1,1,1],[0,0,0],O);gl.drawElements(gl.TRIANGLES,ti.length,gl.UNSIGNED_SHORT,0);me.ball(cloth,...P[0],thin,thin,thin,I,O);if(boss>.5)me.ball("#f3f4fa",...P[LONG-3],thin*1.16,thin*1.16,thin*1.16,I,O);me.ball(LIMB,...P[LONG-1],hand,hand,hand,I,O)}});
  const clothes={};me.wear=(kind,R,O,s,up)=>{let c=clothes[kind];if(!c){const m=kind==="hat"?fedora():suit();c=clothes[kind]={v:gl.createBuffer(),i:gl.createBuffer(),n:m.F.length};gl.bindBuffer(gl.ARRAY_BUFFER,c.v);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(m.V),gl.STATIC_DRAW);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,c.i);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(m.F),gl.STATIC_DRAW)}
   now=null;gl.bindBuffer(gl.ARRAY_BUFFER,c.v);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,c.i);[[0,3,0],[1,3,12],[2,4,24]].forEach(([k,n,at])=>{gl.enableVertexAttribArray(k);gl.vertexAttribPointer(k,n,gl.FLOAT,false,40,at)});gl.disableVertexAttribArray(3);gl.uniform1f(at.ps,1);spot(R,[s,s,s],[0,up,0],O);gl.drawElements(gl.TRIANGLES,c.n,gl.UNSIGNED_SHORT,0)};
  const flat0=flat;me.ball=(c,x,y,z,a,b,d,Rm,O)=>{flat0(ball,ballI,c);gl.vertexAttribPointer(0,3,gl.FLOAT,false,12,0);gl.vertexAttribPointer(1,3,gl.FLOAT,false,12,0);spot(Rm||I,[a,b??a,d??a],[x,y,z],O||[0,0,0]);gl.drawElements(gl.TRIANGLES,f.length,gl.UNSIGNED_SHORT,0)};
  me.ready=true};
 const bytes=b=>Uint8Array.from(atob(b),c=>c.charCodeAt(0));
 me.load=()=>me.wait||(me.wait=(async()=>{try{const s=new Blob([bytes(MOON_DATA)]).stream().pipeThrough(new DecompressionStream("deflate")),data=new Uint8Array(await new Response(s).arrayBuffer()),img=await createImageBitmap(new Blob([bytes(MOON_SKIN.split(",")[1])],{type:"image/jpeg"}));build(data,img)}catch(e){console.warn("moon:",e.message);me.failed=true}})());
 return me})();
// moods made by mixing the parts of others: [parts, whose]. 1 eyes, 2 shine, 3 brows, 4 mouth, 5 cheeks, 6 tears, 7 glasses
const MIX={listening:[[[1,2],"staring"],[[3,4],"surprised"],[[5],"idle"]],asking:[[[1,2,4,5],"idle"],[[3],"hi"]],dancing:[[[1,2,5],"happy"],[[4],"hi"]],jumping:[[[1,2,5],"happy"],[[4],"hi"]],eclipse:[[[1,2,4,5],"staring"]]};
const I3=[1,0,0,0,1,0,0,0,1],WRAP={shy:1.07,hug:1.07,cross2:1.07,cross:1.24,chin:1.07};       // arms that lie on his tummy, and how far out

return function makeMoon(cv,opt={}){G3.load();
 const g=cv.getContext("2d"),say=opt.say||(()=>{}),talk=(...l)=>say(l[Math.floor(random()*l.length)]);
 let W=0,H=0,K=1,dead=false,raf=0,t=0,then=0,shown="idle",worn="idle",rest=opt.rest||"idle",until=0,since=0,face=M.idle,swap=-1,next=null,wink=0,blinkAt=2.5,level=0,lvl=0,lastTouch=0,actAt=5,idle=null;
 let spin=0,spinV=0,home=true,drag=null,look={x:0,y:0},moved=0,pets=0,petDir=0,pokes=[],hopV=0,hop=0,sq=0,sqV=0,trick=0;
 const s={},v={};                                         // springs: where it is, how fast it's going
 const to=(k,x,dt,stiff=150,damp=17)=>{if(!(k in s)){s[k]=x;v[k]=0}if(still.matches){s[k]=x;return x}v[k]+=((x-s[k])*stiff-v[k]*damp)*dt;return s[k]+=v[k]*dt};
 const size=()=>{const r=cv.getBoundingClientRect(),d=min(devicePixelRatio||1,2);W=cv.clientWidth||r.width||100;H=cv.clientHeight||r.height||90;cv.width=W*d;cv.height=H*d;g.setTransform(d,0,0,d,0,0);K=min(W/(opt.wide||318),H/(opt.tall||286))};
 // ---- drawing on the ball
 let cy=1,sy=0,cp=1,sp=0,cr=1,sr=0,lid=1;
 const aim=(yaw,pitch,roll)=>{cy=cos(yaw);sy=sin(yaw);cp=cos(pitch);sp=sin(pitch);cr=cos(roll);sr=sin(roll)};
 const turn=([x,y,z])=>{const a=x*cy+z*sy,b=-x*sy+z*cy,c=y*cp+b*sp,d=-y*sp+b*cp;return[a*cr-c*sr,a*sr+c*cr,d]};
 const patch=(q,color,op=1)=>{let seen=false;for(const p of q)if(p[2]>0){seen=true;break}if(!seen||op<=.01)return;g.globalAlpha=op;g.fillStyle=color;g.beginPath();for(let[x,y,z]of q){if(z<0){const h=hypot(x,y)||1;x/=h;y/=h}g.lineTo(x*100,y*100)}g.fill();g.globalAlpha=1};
 const fill=(pts,c,op)=>patch(pts.map(p=>turn(onBall(p[0],p[1]))),c,op);
 const line=(pts,w=5,c=INK,op=1)=>{g.globalAlpha=op;g.strokeStyle=c;g.lineWidth=w;g.beginPath();let on=false;for(const p of pts){const[x,y,z]=turn(onBall(p[0],p[1]));if(z>.03){on?g.lineTo(x*100,y*100):g.moveTo(x*100,y*100);on=true}else on=false}g.stroke();g.globalAlpha=1};
 const path=(pts,c,op=1)=>{g.globalAlpha=op;g.fillStyle=c;g.beginPath();pts.forEach(p=>g.lineTo(p[0],p[1]));g.fill();g.globalAlpha=1};
 const word=(x,y,c,px,color,rot,op)=>{g.save();g.globalAlpha=max(0,op);g.translate(x,y);g.rotate(rot);g.fillStyle=color;g.font="700 "+px+'px ui-rounded,"SF Pro Rounded","Fredoka","Nunito",system-ui,sans-serif';g.textAlign="center";g.fillText(c,0,px*.35);g.restore()};
 const drop=(x,y,r,op=1)=>{g.globalAlpha=op;g.fillStyle="#9bd6ff";g.beginPath();g.moveTo(x,y-r*1.9);g.bezierCurveTo(x+r*.5,y-r,x+r,y-r*.4,x+r,y+r*.1);g.arc(x,y+r*.1,r,0,PI);g.bezierCurveTo(x-r,y-r*.4,x-r*.5,y-r,x,y-r*1.9);g.fill();g.globalAlpha=1};
 const limb=pts=>{for(const[c,w]of[[EDGE,23],[LIMB,19]]){g.strokeStyle=c;g.lineWidth=w;g.beginPath();pts.forEach(p=>g.lineTo(p[0],p[1]));g.stroke()}};
 const eye=(k,kind,size,now)=>{const x=k*.33,y=.03,rx=.118*size,ry=.158*size,sh=q=>q.map(([a,b])=>[a,y+(b-y)*lid]),gx=look.x*.022,gy=look.y*.02;
  if(kind==="open"||kind==="wet"){fill(sh(ell(x,y,rx,ry)),INK);fill(sh(ell(x+gx,y+ry*.42+gy,rx*.72,ry*.42)),"#6a62b8",.85);fill(sh(ell(x-rx*.28+gx,y-ry*.38+gy,rx*.42,ry*.34)),"#fff");fill(sh(ell(x+rx*.36+gx,y+ry*.3+gy,rx*.2,ry*.16)),"#fff");if(kind==="wet")fill(sh(ell(x,y+ry*(.72+.04*sin(now*3)),rx*.8,ry*.24)),"#bfe6ff",.95)}
  else if(kind==="squint"||kind==="half"){const q=kind==="squint",top=y-(q?.035:.02),bot=y+(q?.045:ry),c=p=>sh(p.map(([a,b])=>[a,min(max(b,top),bot)]));fill(c(ell(x,y,rx,ry)),INK);fill(c(ell(x+gx,y+ry*.42,rx*.7,ry*.4)),"#6a62b8",.85);fill(c(ell(x-rx*.3+gx,y+.01,rx*.3,.03)),"#fff");line([[x-.15,top],[x+.15,top]],5.5);if(q)line(quad([x-.12,bot+.012],[x,bot+.035],[x+.12,bot+.012]),4)}
  else if(kind==="happy")line(sh(quad([x-.12,y+.05],[x,y-.16],[x+.12,y+.05])),6.5);
  else if(kind==="closed")line(quad([x-.12,y],[x,y+.13],[x+.12,y]),6);
  else if(kind==="tight")line(sh([[x+k*.10,y-.09],[x-k*.09,y],[x+k*.10,y+.09]]),6.5);
  else if(kind==="tiny"){fill(sh(ell(x,y,.14,.165)),"#fff");line(sh(ell(x,y,.14,.165)),3.5);fill(sh(ell(x+sin(now*31)*.012,y,.04,.048)),INK)}
  else if(kind==="heart"){const b=.19*(1+.1*sin(now*7));fill(sh(heart(x,y,b)),"#ee4f72");fill(sh(ell(x-.075,y-.075,.032,.024,-30)),"#fff",.9)}
  else if(kind==="star"){fill(sh(ell(x,y,.15,.18)),INK);fill(sh(star(x,y,.135*(1+.08*sin(now*6)),sin(now*2)*.3)),GOLD)}
  else if(kind==="spiral")line(sh(Array.from({length:64},(_,i)=>{const a=i*.2;return[x+.0105*a*cos(a+now*5)*k,y+.0105*a*sin(a+now*5)]})),4)};
 const mouth=(m,now)=>{const[kind,a,b,c]=m,o=lid;
  if(kind==="smile")line(quad([-a,c],[0,c+b*1.6],[a,c]),5.5);
  else if(kind==="grin"||kind==="oh"&&lvl>.12){const w=kind==="oh"?.13:a,d=(kind==="oh"?.08+lvl*.16:b*(1+.1*sin(now*9)*(shown==="laughing")))*max(.25,o),y=kind==="oh"?.24:c,top=quad([-w,y],[0,y+.035],[w,y]),bot=Array.from({length:25},(_,i)=>{const t=PI*i/24;return[w*cos(t),y+d*sin(t)**.8]});fill([...top,...bot],PLUM);fill([...bot.map(([x,yy])=>[x*.62,y+d*.7+(yy-y)*.27]),[-w*.4,y+d*.62],[0,y+d*.54],[w*.4,y+d*.62]],CORAL);line(top,4)}
  else if(kind==="oh"){const k=shown==="asleep"?1+.5*sin(now*1.7):shown==="sleepy"?max(.25,sin(now*1.4)):1;fill(ell(0,c,a*(.6+.4*k),b*max(.3,o)*k),PLUM);fill(ell(0,c+b*.5*k,a*.6,b*.35*k),CORAL)}
  else if(kind==="wavy")line(Array.from({length:41},(_,i)=>[-a+a*i/20,b+c*sin(i/10*PI+now*(shown==="scared"?16:2))]),5.5);
  else if(kind==="line")line([[-.05,.27],[.1,.25]],5.5);
  else if(kind==="squiggle")line(quad([-.1,.29],[.02,.22],[.13,.28]),5.5);
  else if(kind==="tongue"){const w=.02*sin(now*10);fill([[.01,.24],...quad([.01,.24],[w,.46],[.09+w,.45]),...quad([.09+w,.45],[.18+w,.44],[.15,.22])],CORAL);line([[.085,.27],[.09+w,.37]],3,"#cf5f70");line(quad([-.15,.2],[.02,.31],[.19,.18]),5.5)}
  else if(kind==="teeth"){fill([[-.17,.24],[.17,.24],[.19,.36],[-.19,.36]],PLUM);fill([[-.15,.26],[.15,.26],[.165,.34],[-.165,.34]],"#fff");line([[-.17,.3],[.17,.3]],3,PLUM);for(const x of[-.08,0,.08])line([[x,.25],[x,.35]],3,PLUM)}};
 // ---- how each mood moves: x, y, tilt, turn, squash
 const move=(m,e)=>{const o={x:0,y:sin(t*2)*1.6,r:0,yaw:0,p:0,k:1+.012*sin(t*2)};if(still.matches)return{x:0,y:0,r:0,yaw:0,p:0,k:1};
  if(m==="happy"){o.y=-abs(sin(t*4))*9;o.k=1+.03*cos(t*8)}else if(m==="laughing"){o.y=sin(t*24)*2.6;o.r=sin(t*5)*4}else if(m==="hi")o.r=sin(t*4)*3;else if(m==="cool")o.p=sin(t*3)*4;else if(m==="love"){o.r=sin(t*2.4)*5;o.y=-abs(sin(t*2.4))*4}
  else if(m==="amazed")o.y=-abs(sin(t*5))*7;else if(m==="shy")o.r=sin(t*1.8)*4;else if(m==="surprised")o.y=-26*sin(min(1,e/.45)*PI);else if(m==="sad"){o.y=2+sin(t*1.2)*1.5;o.p=sin(t*1.2)*2}else if(m==="crying"){o.y=sin(t*11)*1.8;o.p=sin(t*2)*4}
  else if(m==="scared")o.x=sin(t*52)*2;else if(m==="grumpy")o.r=sin(t*1.5)*1.5;else if(m==="furious"){o.x=sin(t*46)*1.8;o.k=1+.02*sin(t*9)}else if(m==="thinking")o.yaw=sin(t*1.3)*9;else if(m==="confused")o.r=sin(t*2)*6;
  else if(m==="dizzy"){o.x=sin(t*3)*9;o.r=sin(t*3+1)*9}else if(m==="sleepy"){const n=(t*.45)%1;o.p=n<.75?n*22:16*(1-n)*4-0}else if(m==="asleep"){o.k=1+.03*sin(t*1.7);o.y=1}else if(m==="listening"){o.y=-lvl*9;o.k=1+lvl*.05}
  else if(m==="dancing"){o.x=sin(t*7)*12;o.r=sin(t*7)*13;o.y=-abs(cos(t*7))*10;o.yaw=sin(t*3.5)*25}else if(m==="jumping"){const n=(e%.6)/.6;o.y=-38*sin(n*PI);o.k=n<.12||n>.9?.9:1.04}else if(m==="leaning")o.y=sin(t*1.6);else if(m==="squinting"){o.yaw=sin(t*.9)*10}else if(m==="cheeky")o.r=sin(t*5)*4;else if(m==="winking")o.y=-4*sin(min(1,e)*PI);
  return o};
 const fx=(m,e,a)=>{                                       // things floating around him. a: fades in
  if(m==="love")for(const[x,y,z,c,d]of[[112,-60,19,"#ee4f72",0],[-116,-40,13,"#f58fa5",.4],[86,-96,10,"#f58fa5",.7]]){const n=(t*.5+d)%1;path(heart(x+sin(t*3+d*9)*5,y-n*34,z*(.7+.3*sin(n*PI))),c,a*sin(n*PI))}
  if(m==="amazed")for(const[x,y,z,d]of[[112,-74,16,0],[-114,-66,11,2],[122,-20,8,4]])path(star(x,y,z*(.75+.3*sin(t*5+d)),sin(t*2+d)*.4),GOLD,a);
  if(m==="surprised")word(108,-92,"!",62,GOLD,.24+sin(t*20)*.06*max(0,1-e),a);
  if(m==="confused")word(110,-78,"?",60,GOLD,.24+sin(t*3)*.2,a);
  if(m==="thinking")[[92,-74,5],[108,-90,8],[130,-108,12]].forEach(([x,y,r],i)=>{const n=max(0,min(1,(e*1.4%2.6)*2-i*.8));g.globalAlpha=a*n;g.fillStyle=LIMB;g.beginPath();g.arc(x,y+sin(t*2+i)*2,r*n,0,TAU);g.fill();g.globalAlpha=1});
  if(m==="asleep")for(let i=0;i<3;i++){const n=(t*.32+i/3)%1;word(88+n*58+sin(n*9)*5,-66-n*62,n<.4?"z":"Z",26+n*34,LIMB,sin(n*7)*.2,a*sin(n*PI)*1.2)}
  if(m==="dizzy"){g.globalAlpha=a;g.strokeStyle=HAZE;g.lineWidth=3;g.setLineDash([4,9]);g.beginPath();g.ellipse(6,-106,66,15,0,0,TAU);g.stroke();g.setLineDash([]);g.globalAlpha=1;for(let i=0;i<3;i++){const q=t*3.4+i*TAU/3;path(star(6+66*cos(q),-106+15*sin(q),12+3*sin(q),q),GOLD,a)}}
  if(m==="scared"){drop(102,-62+((t*30)%26),9,a*(1-((t*30)%26)/30));g.strokeStyle=HAZE;g.lineWidth=5;g.globalAlpha=a;for(const k of[-1,1]){g.beginPath();for(let i=0;i<=12;i++)g.lineTo(k*124+sin(i*.9+t*14)*5,-28+i*4);g.stroke()}g.globalAlpha=1}
  if(m==="crying")for(const k of[-1,1])for(let i=0;i<2;i++){const n=(t*1.1+i/2+(k>0?.25:0))%1;drop(k*(104+n*34),-24-sin(n*PI)*26+n*46,8,a*(1-n))}
  if(m==="sad"){const n=(t*.45)%1;drop(-38,28+n*70,6,a*sin(n*PI))}
  if(m==="sleepy")drop(-60,16,5.5,a*max(0,sin(t*1.4)));
  if(m==="furious")for(const k of[-1,1])for(let i=0;i<3;i++){const n=(t*.9+i/3)%1;g.globalAlpha=a*.85*(1-n);g.fillStyle="#dfe2ff";g.beginPath();g.arc(k*(84+n*40),-80-n*36,8+n*13,0,TAU);g.fill();g.globalAlpha=1}
  if(m==="dancing")for(let i=0;i<3;i++){const n=(t*.6+i/3)%1;word((i%2?-1:1)*(108+n*20),-40-n*70,i%2?"♫":"♪",32,[LIMB,"#93dcbc","#9ecbf7"][i],sin(t*4+i)*.3,a*sin(n*PI))}
  if(m==="jumping")for(let i=0;i<16;i++){const n=(e*.7+i*.37)%1,q=i*2.4;g.save();g.globalAlpha=a*(1-n);g.translate(cos(q)*(60+n*95),sin(q)*(50+n*50)-40+n*n*90);g.rotate(q+t*6);g.fillStyle=[LIMB,"#ff8d7d","#93dcbc","#9ecbf7","#c9b5f5"][i%5];g.fillRect(-5,-4,10,8);g.restore()}
  if(m==="hi"){g.strokeStyle=LIMB;g.lineWidth=5;g.globalAlpha=a*(.5+.5*sin(t*9));for(const q of[[150,-84,164,-70,162,-50],[112,-100,126,-108,140,-102]]){g.beginPath();g.moveTo(q[0]-8,q[1]);g.quadraticCurveTo(q[2]-8,q[3],q[4]-8,q[5]);g.stroke()}g.globalAlpha=1}};

 const three=(m,e,px,py,k,peek,red,fade,yaw,pitch,roll,dt)=>{const d=cv.width/W,O=[px/100,py/100,0],q=still.matches?0:1;const boss=to("boss",makeMoon.boss?1:0,dt,95,12),fit=opt.face?1-.17*min(1,max(0,boss)):1-.03*min(1,max(0,boss));G3.start(W,H,d,K*fit,((opt.drop??9)+(opt.face?20:5)*min(1,max(0,boss)))*K,t);
  aim(yaw,pitch,roll);const X=turn([1,0,0]),Y=turn([0,1,0]),Z=turn([0,0,1]),A3=[...X,...Y,...Z];
  const bob=m.peek?abs(sin(t*1.1))*.24*q-.02:0,B=[O[0],O[1]+peek*bob,0];
  if(!opt.face)for(const f of[-1,1]){const p=turn([f*.36,1,.1]),tap=q&&shown==="grumpy"&&f>0?max(0,sin(t*9))*.08:0,step=q&&shown==="dancing"?max(0,sin(t*7+(f>0?PI:0)))*.1:0;G3.ball(boss>.5?"#1b1d2c":"#eed59a",p[0],p[1]-min(0,py)*.0018-tap-step,p[2],.22,.135,.27,A3,B)}
  G3.squash(k);G3.body(A3,B,red);
  const gl=to("cool",m.cool||0,dt,110,15),talk=shown==="listening"?lvl*.9:shown==="laughing"?.18*sin(t*22)*q:shown==="asleep"?.5*sin(t*1.7)*q:shown==="sleepy"?-.35+.45*sin(t*1.4)*q:shown==="crying"?.15*sin(t*12)*q:0,shut=swap>=0?max(.05,abs(swap-.08)/.09):1;
  const from=MIX[worn]||[[[1,2,3,4,5,6,7],worn]];G3.face(A3,B,from,[lid,look.x*.022,look.y*.02,q&&["surprised","amazed","thinking"].includes(shown)?-.02+.02*sin(t*3):0],[max(.05,shut*(1+talk)),1-max(0,talk)*.15,(1-gl)*(m.cool?1.1:0),0]);
  if(boss>.02&&!m.peek){const s=.9+.1*min(1.04,boss);G3.wear("suit",A3,B,s,0);const on=(r,a,b)=>turn([r*sin(a)*cos(b),r*sin(b),r*cos(a)*cos(b)]);if(boss>.6){const z=min(1,(boss-.6)*2.5);[[.60,.74,.062,"#d8263c"],[.66,.70,.045,"#f0485c"],[.55,.70,.045,"#e63a50"],[.61,.80,.045,"#b81c30"]].forEach(([a,b,r,c])=>G3.ball(c,...on(1.1,a,b),r*z,r*z,r*z,I3,B))}}
  if(boss>.02)G3.wear("hat",A3,B,1,-(1-boss)*1.9);
  if(!opt.face){aim(spin,0,0);[-1,1].forEach((f,i)=>{const name=m.peek?"wall":m.arms[i],p=(m.peek?[[62,24,106],[62,17,122],[62,36,133]]:A[name]).map((c,j)=>c.map((n,a)=>to("a"+i+j+a,n,dt,130,15))),on=to("w"+i,WRAP[name]?1:0,dt,120,16),far=to("r"+i,WRAP[name]||1.07,dt);let hand=0,lift=0;
   if(q){if(shown==="hi"&&f>0)hand=sin(t*11)*17;if(shown==="dancing"||shown==="laughing")lift=sin(t*(shown==="dancing"?14:20)+i*PI)*9;if(shown==="idle"||shown==="happy")lift=sin(t*2+i)*2.5;if(shown==="furious")lift=sin(t*30+i*2)*3;if(shown==="amazed"||shown==="jumping")lift=sin(t*10+i)*6}
   const pts=quad(...p.map((c,j)=>[(f*c[0]+hand*j/2)/100,(c[1]+lift*j/2)/100,c[2]/100])).map(([x,y,z])=>[x,y,z+(Math.sqrt(max(.0004,far*far-x*x-y*y))-z)*on]).map(turn).map(([x,y,z])=>m.peek?[x,y,z]:[x*cos(roll)-y*sin(roll),x*sin(roll)+y*cos(roll),z]);G3.arm(pts,m.peek?[0,(1-peek)*1.4,0]:B,boss)})}
  if(shown==="eclipse"){const n=min(1,e/3.4),x=n<.42?2.3*(1-n/.42):n<.56?0:-2.3*((n-.56)/.44);G3.ball("#10142e",x,-.02,.9,1.03,1.03,.2)}
  G3.squash(1);const T=G3.thing,a=fade,up=(n,h=.12)=>min(1,n/h,(1-n)/h);
  const lean=to("lean",shown==="leaning"?1:0,dt,120,16);if(lean>.02&&!opt.face)T("post",0,(1-lean)*2.6,0,1);
  if(peek>.02&&!opt.face)T("wall",0,(1-peek)*1.4-.13,0,[1,1.6,1]);
  const s=shown;
  if(s==="love")for(const[x,y,z,c,w]of[[1.12,-.55,.36,0,0],[-1.16,-.36,.25,"#f58fa5",.4],[.86,-.92,.2,"#f58fa5",.7]]){const n=(t*.5+w)%1;T("heart",x+sin(t*3+w*9)*.05,y-n*.36,.1,z*up(n,.25)*a,sin(t*2+w)*.2,sin(t*2.4+w*5)*.6,c||undefined)}
  if(s==="amazed")for(const[x,y,z,w]of[[1.16,-.74,.32,0],[-1.16,-.66,.23,2],[1.24,-.16,.17,4]])T("star",x,y+sin(t*3+w)*.04,.1,z*a*(.85+.2*sin(t*5+w)),0,t*2.4+w);
  if(s==="surprised")T("bang",1.1,-.98+.05*sin(t*18)*max(0,1-e),.1,.44*a,0,sin(t*3)*.3);
  if(s==="confused")T("what",1.12,-.86+.03*sin(t*2),.1,.44*a,sin(t*3)*.16,sin(t*2)*.5);
  if(s==="thinking")(opt.face?[[.8,-.7,.05],[.92,-.8,.07],[1.03,-.92,.1]]:[[.92,-.74,.05],[1.08,-.9,.08],[1.3,-1.06,.12]]).forEach(([x,y,b],i)=>{const n=max(0,min(1,(e*1.4%2.6)*2-i*.8));if(n)G3.ball(LIMB,x,y+sin(t*2+i)*.02,.1,b*n*a)});
  if(s==="asleep")for(let i=0;i<3;i++){const n=(t*.32+i/3)%1;T("zed",.86+n*.52+sin(n*9)*.05,-.62-n*.58,.25,(.2+.2*n)*up(n,.2)*a,sin(n*7)*.25,sin(t*2+i)*.5)}
  if(s==="dizzy"){T("ring",px/100,py/100,0,a);for(let i=0;i<5;i++){const w=t*3.4+i*TAU/5;T("star",px/100+.1+.66*cos(w),py/100-1.16+.05*cos(w),.66*sin(w),.3*a,0,-w)}}
  if(s==="scared"){const n=(t*1.1)%1;T("drop",1.02,-.7+n*.3,.1,.27*up(n)*a);T("shake",sin(t*30)*.03,0,0,a)}
  if(s==="crying")for(const f of[-1,1])for(let i=0;i<2;i++){const n=(t*1.1+i/2+(f>0?.25:0))%1;T("drop",f*(1.02+n*.32),-.24-sin(n*PI)*.28+n*.5,.15,.22*up(n)*a,-f*.5)}
  if(s==="sad"){const n=(t*.45)%1,x=-.36,y=.22+n*.62;T("drop",x+px/100,y+py/100,Math.sqrt(max(.02,1.1-x*x-y*y)),.17*up(n)*a)}
  if(s==="sleepy")T("drop",-.6,.12,.86,.16*max(0,sin(t*1.4))*a);
  if(s==="furious")for(const f of[-1,1])for(let i=0;i<3;i++){const n=(t*.9+i/3)%1;G3.ball("#dfe2ff",f*(.84+n*.4),-.82-n*.34,.05,(.07+n*.11)*up(n,.2)*a)}
  if(s==="hi"&&(!q||sin(t*9)>-.3)&&fade>.9)T("hello",0,0,0,1);
  if(s==="dancing")for(let i=0;i<3;i++){const n=(t*.6+i/3)%1,x=(i%2?-1:1)*(1.1+n*.18),y=-.4-n*.7,z=up(n,.2)*a,c=[LIMB,"#93dcbc","#9ecbf7"][i],w=sin(t*4+i)*.06;if(z>.05){G3.ball(c,x+w,y,.1,.085*z,.065*z,.05*z);G3.ball(c,x+w+.075*z,y-.15*z,.1,.018*z,.17*z,.018*z);G3.ball(c,x+w+.125*z,y-.27*z,.1,.07*z,.035*z,.02*z)}}
  if(s==="jumping")for(let i=0;i<16;i++){const n=(e*.7+i*.37)%1,w=i*2.4;T("star",cos(w)*(.6+n),sin(w)*(.5+n*.5)-.4+n*n*.9,sin(i*5)*.6,.13*up(n)*a,w+t*6,t*5+i,[LIMB,"#ff8d7d","#93dcbc","#9ecbf7","#c9b5f5"][i%5])}
  g.setTransform(1,0,0,1,0,0);g.drawImage(G3.cv,0,G3.cv.height-G3.ph,G3.pw,G3.ph,0,0,G3.pw,G3.ph)};

 const draw=dt=>{if(!G3.ready&&!G3.failed)return;const m=M[shown],e=t-since;g.save();g.clearRect(0,0,W,H);g.translate(W/2,H/2+(opt.drop??9)*K);g.scale(K,K);g.lineCap=g.lineJoin="round";
  if(swap>=0){swap+=dt;if(swap>.08&&next){face=next;worn=shown;next=null}if(swap>.17)swap=-1}
  blinkAt-=dt;if(blinkAt<0){wink=.16;blinkAt=random()<.2?.28:2+random()*4}wink=max(0,wink-dt);
  lid=swap>=0?max(.08,abs(swap-.08)/.09):wink>0?max(.08,abs(wink-.08)/.08):1;if(still.matches)lid=1;
  lvl+=(level-lvl)*min(1,dt*14);
  const q=move(shown,e),L=home&&!["asleep","shy","thinking"].includes(shown)?1:.25,yaw=to("yaw",m.yaw+q.yaw+look.x*24*L,dt)*R+spin,pitch=to("pitch",m.pitch+q.p+look.y*15*L,dt)*R,roll=to("roll",m.roll+q.r,dt)*R;
  hopV+=(-hop*210-hopV*12)*dt;hop+=hopV*dt;sqV+=(-sq*260-sqV*14)*dt;sq+=sqV*dt;
  const peek=to("peek",m.peek?1:0,dt,90,15),px=q.x,py=q.y+hop,k=q.k+sq,red=to("red",m.red||0,dt,40,12),fade=min(1,e*4);
  const glow=g.createRadialGradient(0,0,82,0,0,150);glow.addColorStop(0,"#f6e5b033");glow.addColorStop(1,"#f6e5b000");if(opt.glow!==false){g.fillStyle=glow;g.beginPath();g.arc(px,py,150,0,TAU);g.fill()}
  if(peek<.5&&!opt.face){g.globalAlpha=.5*(1-peek*2);g.fillStyle="#0b0d26";g.beginPath();g.ellipse(px*.6,118,70*(1+min(0,py)/160),9*(1+min(0,py)/160),0,0,TAU);g.fill();g.globalAlpha=1}
  if(G3.ready){three(m,e,px,py,k,peek,red,fade,yaw,pitch,roll,dt);g.restore();return}
  g.save();if(peek>.02){g.beginPath();g.rect(-200,-220,400,298);g.clip()}
  const lean=to("lean",shown==="leaning"?1:0,dt,120,16);if(lean>.02&&!opt.face){g.globalAlpha=min(1,lean);g.fillStyle="#3a3f7d";g.beginPath();g.roundRect(102,-62+(1-lean)*150,46,172,12);g.fill();g.fillStyle="#4c5299";g.beginPath();g.roundRect(94,-74+(1-lean)*150,62,24,10);g.fill();g.globalAlpha=1}
  g.translate(px,py+peek*(52+(m.peek?abs(sin(t*1.1))*22-8:0)));
  aim(yaw,pitch,roll);
  // feet stay on the floor
  if(peek<.9&&!opt.face)for(const f of[-1,1].map(d=>[d,...turn([d*.36,.98,.1])]).sort((a,b)=>a[3]-b[3])){const tap=!still.matches&&shown==="grumpy"&&f[0]>0?max(0,sin(t*9))*7:0,air=min(0,py)*-.18;g.fillStyle="#eed59a";g.strokeStyle=EDGE;g.lineWidth=2;g.beginPath();g.ellipse(f[1]*100,f[2]*100+4+air-tap,21,13,tap?-.2:0,0,TAU);g.fill();g.stroke()}
  g.translate(0,100);g.scale(2-k,k);g.translate(0,-100);
  // arms turn with him and go behind his back
  const swing=n=>still.matches?0:n;aim(spin,0,0);const arms=[-1,1].map((d,i)=>{const p=A[m.arms[i]].map((c,j)=>c.map((n,a)=>to("a"+i+j+a,n,dt,130,15)));let hand=0,lift=0;if(shown==="hi"&&d>0)hand=swing(sin(t*11)*17);if(shown==="dancing"||shown==="laughing")lift=swing(sin(t*(shown==="dancing"?14:20)+i*PI)*9);if(shown==="idle"||shown==="happy")lift=swing(sin(t*2+i)*2.5);if(shown==="furious")lift=swing(sin(t*30+i*2)*3);
    const pts=quad(...p.map((c,j)=>[d*c[0]+hand*j/2,c[1]+lift*j/2,c[2]])).map(turn).map(([x,y,z])=>[x*cos(roll)-y*sin(roll),x*sin(roll)+y*cos(roll),z]);return{pts,z:pts[8][2]}});
  if(peek<.5&&!opt.face)arms.filter(a=>a.z<=27).forEach(a=>limb(a.pts));
  aim(yaw,pitch,roll);
  const body=g.createRadialGradient(-28,-40,0,-28,-40,156);[[0,"#fffbe3"],[.45,"#f9ebbb"],[.8,"#edd395"],[1,"#d9b57a"]].forEach(c=>body.addColorStop(...c));g.fillStyle=body;g.beginPath();g.arc(0,0,100,0,TAU);g.fill();
  for(const h of HOLES)for(const[c,o,p]of h)patch(p.map(turn),c,o);
  if(red>.01){g.globalAlpha=red;g.fillStyle="#f0533f";g.beginPath();g.arc(0,0,100,0,TAU);g.fill();g.globalAlpha=1}
  const shade=g.createRadialGradient(-28,-36,0,-28,-36,152);[[0,"#6b4a9400"],[.55,"#6b4a9400"],[.8,"#6b4a9433"],[1,"#54398a7a"]].forEach(c=>shade.addColorStop(...c));g.fillStyle=shade;g.beginPath();g.arc(0,0,100,0,TAU);g.fill();
  g.globalAlpha=.38;g.fillStyle="#fff";g.beginPath();g.ellipse(-45,-62,26,13,-38*R,0,TAU);g.fill();g.globalAlpha=1;
  // face
  const ch=to("cheeks",face.cheeks,dt),chr=to("cheekR",face.cheekR,dt),sz=to("size",face.size,dt);
  for(const d of[-1,1])fill(ell(d*.57,.23,chr,chr*.68),"#f58f8f",max(0,min(1,ch)));
  const gl=to("cool",m.cool||0,dt,110,15);
  if(gl<.75){eye(-1,face.eyes[0],sz,t);eye(1,face.eyes[1],sz,t)}
  if(face.tears)for(const d of[-1,1]){fill([[d*.25,.09],[d*.41,.09],...quad([d*.41,.09],[d*.5,.45],[d*.52,.85],10),...quad([d*.32,.9],[d*.29,.5],[d*.25,.09],10)],"#8fd0ff",.92);for(let i=0;i<3;i++){const n=(t*1.3+i/3)%1,y=.14+n*.6;line([[d*(.33+n*.07),y],[d*(.34+n*.08),y+.1]],4,"#e4f5ff",sin(n*PI))}}
  const bw=to("brow",face.brows?1:0,dt);if(bw>.05)for(const[i,d]of[[0,-1],[1,1]]){const b=face.brows||[[-.05,-.05]],[inn,out]=b[i]||b[0],a=to("bi"+i,inn,dt),z=to("bo"+i,out,dt),y=-.2;line(quad([d*.2,y+a],[d*.33,y+(a+z)/2-.02],[d*.45,y+z]),face.browW||5.5,INK,min(1,bw))}
  mouth(face.mouth,t);
  if(gl>.02){const up=(1-gl)*-1.1,f=p=>p.map(([x,y])=>[x,y+up]);for(const d of[-1,1]){const l=[[d*.09,-.08],[d*.53,-.10],...quad([d*.53,-.10],[d*.53,.20],[d*.32,.19],8),...quad([d*.32,.19],[d*.13,.18],[d*.09,-.08],8)];fill(f(l),"#15132f");line(f([...l,l[0]]),3,"#15132f");const s=((t*.35)%1)*.5-.25;fill(f([[d*.33-.10+s*.3,-.05],[d*.33-.04+s*.3,-.05],[d*.33-.09+s*.3,.10],[d*.33-.13+s*.3,.06]]),"#7f86e0",.8)}line(f(Array.from({length:23},(_,i)=>{const x=-1.1+i*.1;return[x,-.09-.05*max(0,abs(x)-.53)]})),7,"#15132f")}
  const boss=to("boss",makeMoon.boss?1:0,dt,95,12);if(boss>.02){const k=min(1,max(0,boss));g.save();g.globalAlpha=k;g.beginPath();g.arc(0,0,102,0,TAU);g.clip();path([[-45,58],[45,58],[0,110]],"#f3f4fa",k);path([[-110,30],[-46,56],[0,104],[0,120],[-110,120]],CLOTH,k);path([[110,30],[46,56],[0,104],[0,120],[110,120]],CLOTH,k);path([[-8,60],[8,60],[5,70],[12,96],[0,106],[-12,96],[-5,70]],"#b3202e",k);g.restore();
   g.save();g.translate(0,-(1-boss)*190);g.rotate(-.13);path([[-66,-66],[-56,-128],[-26,-138],[0,-126],[26,-138],[56,-128],[66,-66]],"#2f3450");path([[-66,-66],[-63,-84],[63,-84],[66,-66]],"#c4283a");g.fillStyle="#343a58";g.beginPath();g.ellipse(0,-66,112,13,0,0,TAU);g.fill();g.restore()}
  if(shown==="eclipse"){g.save();g.beginPath();g.arc(0,0,101,0,TAU);g.clip();const n=min(1,e/3.4),x=n<.42?205*(1-n/.42):n<.56?0:-205*((n-.56)/.44);g.fillStyle="#141938";g.beginPath();g.arc(x,0,102,0,TAU);g.fill();g.restore()}
  if(peek<.5&&!opt.face)arms.filter(a=>a.z>27).forEach(a=>limb(a.pts));
  g.restore();
  if(peek>.02){g.globalAlpha=min(1,peek*1.4);g.strokeStyle="#4c5299";g.lineWidth=12;g.beginPath();g.moveTo(-132,78);g.lineTo(132,78);g.stroke();for(const d of[-1,1])limb([[d*66,70+(1-peek)*30],[d*66,82]]);g.globalAlpha=1}
  g.save();g.translate(px*.5,py*.4);if(!still.matches||e>=0)fx(shown,e,fade);g.restore();g.restore()};

 // ---- what he feels
 const set=(name,secs=0)=>{if(!M[name])return;until=secs?t+secs:0;if(name===shown)return;shown=name;since=t;next=M[name];swap=0;if(still.matches){face=next;worn=name;next=null}opt.onMood&&opt.onMood(name);nudge()};
 const feel=(name,secs)=>set(name,secs||SPAN[name]||3);
 const awake=()=>{const was=shown;lastTouch=t;if(was==="asleep"||was==="sleepy"&&rest!=="asleep"){feel("surprised");talk("Huh? I'm up!","I wasn't sleeping");return true}};
 const whirl=(d=1)=>{home=false;spinV=d*13;sqV-=.5};
 const poke=(x=0,y=0)=>{lastTouch=t;actAt=t+5;pokes=[...pokes.filter(p=>t-p<2.6),t];sqV-=2.6;hopV-=60;const n=pokes.length;
  if(rest==="asleep"){feel("sleepy",2);talk("Five more minutes","Zzz. What?");return}if(awake())return;
  if(n>=9){pokes=[];whirl(1);spinV=26;feel("dizzy",4);talk("Whoa whoa whoa")}else if(n>=7){feel("furious",3);talk("STOP POKING ME")}else if(n>=5){feel("grumpy",3);talk("Hey. Quit it","I'm a moon, not a button")}
  else if(y>45){feel("laughing");talk("That tickles!","Hehehe","Not the feet!")}else if(abs(x)>70){feel("hi");talk("Hi!","High five!","Hello!")}else if(y<-45){feel("happy",2.4);talk("That's my crater","Hehe")}
  else{const l=["winking","cheeky","surprised","happy","cool","shy","amazed"].filter(k=>k!==shown),k=l[floor(random()*l.length)];feel(k);talk(...{winking:["You found me","Hey you"],cheeky:["Bleh!","Can't catch me"],surprised:["Boop!","Oh!"],happy:["Yay!","Hehe"],cool:["Too cool","Deal with it"],shy:["Oh, stop it","Hi…"],amazed:["Wow!","Do it again!"]}[k])}};
 const {floor}=Math;
 // ---- one frame
 const tick=now=>{raf=0;if(dead)return;if(!cv.isConnected&&t>1){stop();return}const dt=max(0,min(.05,(now-then)/1000||.016));then=now;t+=dt;
  if(cv.clientWidth!==W||cv.clientHeight!==H)size();
  if(until&&t>until){until=0;set(rest)}
  if(!drag){if(home){const f=((spin+PI)%TAU+TAU)%TAU-PI;spin=f+(0-f)*min(1,dt*7)}else{spin+=spinV*dt;spinV*=exp(-dt*1.15);if(abs(spinV)<3.4){home=true;if(trick){trick=0}}}}
  if(opt.play!==false&&rest==="idle"&&!still.matches&&!drag){const quiet=t-lastTouch;
   if(shown==="idle"&&quiet>70)set("sleepy",6);else if(shown==="idle"&&quiet>64&&quiet<70&&idle!=="yawn"){idle="yawn"}
   if(shown==="idle"&&quiet>76)set("asleep");if(shown==="idle"&&t>actAt){actAt=t+6+random()*7;const n=random();if(n<.2)feel("happy",2);else if(n<.35)feel("winking");else if(n<.5)feel("squinting",2.4);else if(n<.62)whirl(random()<.5?-1:1);else if(n<.72)feel("leaning",4);else if(n<.82)feel("thinking",3.4);else if(n<.9)feel("peeking",4);else look={x:random()*2-1,y:random()-.5}}}
  draw(dt);nudge()};
 const {exp}=Math;let seen=true;
 const nudge=()=>{if(!raf&&!dead&&seen&&!document.hidden){if(still.matches&&t>1&&swap<0&&!until&&!drag){then=performance.now();setTimeout(()=>nudge2(),400);return}raf=requestAnimationFrame(tick)}};
 const nudge2=()=>{if(!raf&&!dead)raf=requestAnimationFrame(tick)};
 const eyeOn=new IntersectionObserver(l=>{seen=l[l.length-1].isIntersecting;if(seen){then=performance.now();nudge()}});eyeOn.observe(cv);
 const vis=()=>{if(!document.hidden){then=performance.now();nudge()}};document.addEventListener("visibilitychange",vis);
 // ---- your mouse and fingers
 const at=e=>{const r=cv.getBoundingClientRect();return[(e.clientX-r.left-r.width/2)/K,(e.clientY-r.top-r.height/2)/K-9]};
 const watch=e=>{if(!cv.isConnected)return stop();if(drag||e.pointerType==="touch"&&e.type==="pointermove")return;const[x,y]=at(e),d=hypot(x,y)||1,n=min(1,d/420);look={x:x/d*n,y:y/d*n};if(d<900&&shown!=="asleep")lastTouch=max(lastTouch,t-30)};
 const down=e=>{if(e.button)return;const[x,y]=at(e);if(hypot(x,y)>135)return;drag={x:e.clientX,y:e.clientY,px:e.clientX,at:t,moved:0,v:0,ox:x,oy:y};try{cv.setPointerCapture(e.pointerId)}catch(_){}};
 const go=e=>{if(!drag){if(e.pointerType==="mouse"){const[x,y]=at(e);if(hypot(x,y)<100){const d=sign(e.movementX);if(d&&d!==petDir){petDir=d;pets++;moved=t}if(t-moved>.8)pets=0;if(pets>7&&!["love","asleep"].includes(shown)){pets=0;lastTouch=t;feel("love",3.4);talk("That's nice","Aww","More pets please")}}}return}
  const d=(e.clientX-drag.px)/K;drag.px=e.clientX;drag.moved+=abs(d);if(drag.moved>7){home=false;spin+=d/100;drag.v=d/100*60;if(drag.moved>40&&!["dizzy","surprised"].includes(shown)&&abs(drag.v)>14)feel("surprised",1.2)}};
 const up=e=>{if(!drag)return;const d=drag;drag=null;if(e.type==="pointercancel"){home=true;return}lastTouch=t;if(d.moved<=7){home=true;if(t-d.at<.45)poke(d.ox,d.oy);return}if(shown==="asleep")awake();spinV=max(-34,min(34,d.v));if(abs(spinV)>10){feel("dizzy",4.2);talk("Everything's spinning","Whoaaa")}else home=abs(spinV)<3.4};
 if(opt.play!==false){addEventListener("pointermove",watch,{passive:true});cv.addEventListener("pointerdown",down);cv.addEventListener("pointermove",go);cv.addEventListener("pointerup",up);cv.addEventListener("pointercancel",up);cv.style.touchAction="pan-y";cv.style.cursor="grab"}
 function stop(){dead=true;cancelAnimationFrame(raf);eyeOn.disconnect();removeEventListener("pointermove",watch);document.removeEventListener("visibilitychange",vis)}
 size();if(rest!=="idle"){shown=worn=rest;face=M[rest]}draw(.016);then=performance.now();nudge();
 // the suit goes on with a spin, and the glasses for a moment
 let dressed=!!makeMoon.boss;if(dressed){s.boss=1;v.boss=0}const change=()=>{if(dead)return makeMoon.on.delete(change);if(dressed===!!makeMoon.boss)return;dressed=!dressed;if(!still.matches){whirl(1);spinV=17}lastTouch=t;feel(dressed?"cool":"happy",dressed?3.4:2);nudge()};makeMoon.on.add(change);
 return{whole:on=>{if(!!opt.face===!on)return;opt.face=!on;opt.wide=on?318:270;opt.tall=on?286:250;opt.drop=on?9:0;size()},mood:(n,secs)=>{if(n==="spin"){whirl(1);spinV=20;feel("happy",3);return}feel(n,secs);lastTouch=t},rest:n=>{if(!M[n]||n===rest)return;const was=rest;rest=n;if(!until||shown===was){until=0;set(n)}},level:x=>{level=x},poke,stop,names:NAMES,get now(){return shown}}}
})();
makeMoon.on=new Set();makeMoon.boss=false;                                  // everybody changes clothes together
makeMoon.suit=on=>{if(makeMoon.boss===!!on)return;makeMoon.boss=!!on;makeMoon.on.forEach(f=>f())};
