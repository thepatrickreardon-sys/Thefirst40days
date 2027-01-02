// The ivy along the top, the ivy that grows over the screen when the app is opened from the Home Screen,
// and the wren that flies when you change pages.
// Only decoration: it never takes a tap, sits behind the cards, and everything works without it.
(()=>{
const NS="http://www.w3.org/2000/svg",SH=["#2c6a50","#37805b","#4a9a6f"],still=matchMedia("(prefers-reduced-motion: reduce)").matches;
const LEAF="M0 0Q-10-12-22-9Q-17-2-17 6Q-26 10-31 19Q-20 20-13 27Q-8 42 0 52Q8 42 13 27Q20 20 31 19Q26 10 17 6Q17-2 22-9Q10-12 0 0Z",VEIN="M0 2V42M0 12L-20 18M0 12L20 18M0 5L-13-4M0 5L13-4";
const css=document.createElement("style");css.textContent=`
.ivy{position:fixed;left:0;top:0;pointer-events:none;overflow:visible;z-index:-1}
.ivy .st{fill:none;stroke:#5d4231;stroke-width:2.2;stroke-linecap:round}
.ivy .vn{fill:none;stroke:#a9d3bc;stroke-width:1.6;opacity:.75}
body.nightmode .ivy,body.nightmode .wrenfly{display:none}
#bloom{position:fixed;inset:0;z-index:500;overflow:hidden;touch-action:manipulation}
#bloom canvas{position:absolute;inset:0;width:100%;height:100%}
.wrenfly{position:fixed;left:0;top:0;width:84px;height:66px;z-index:400;pointer-events:none;overflow:visible;will-change:transform}
.wrenfly .w1,.wrenfly .w2{transform-box:view-box;transform-origin:66px 46px;animation:wrFlap .11s ease-in-out infinite alternate}
.wrenfly .w2{transform-origin:72px 44px;animation-delay:-.03s}
@keyframes wrFlap{from{transform:scaleY(1) rotate(4deg)}to{transform:scaleY(-.62) rotate(-8deg)}}`;
document.head.append(css);
const rnd=s=>()=>(s=(s*16807)%2147483647)/2147483647;
// a wandering line through the given points, as evenly spaced spots with a direction
function walk(pts,step){const out=[];let left=0;for(let i=1;i<pts.length;i++){const[ax,ay]=pts[i-1],[bx,by]=pts[i],L=Math.hypot(bx-ax,by-ay);if(!L)continue;let t=left;for(;t<L;t+=step)out.push([ax+(bx-ax)*t/L,ay+(by-ay)*t/L,Math.atan2(by-ay,bx-ax)]);left=t-L}return out}
function wave(p,amp,len){return p.map(([x,y,a],i)=>{const o=Math.sin(i/len)*amp;return[x-Math.sin(a)*o,y+Math.cos(a)*o,a]})}
const line=p=>p.map(([x,y],i)=>(i?"L":"M")+x.toFixed(1)+" "+y.toFixed(1)).join("");
// t0..t1: when the first and last leaf open, in seconds (only used while blooming)
function vine(pts,{size=.3,gap=21,seed=7,amp=2.5,berries=true,t0=0,t1=0,every=1}={}){const r=rnd(seed),fine=wave(walk(pts,5),amp,9);let h=`<path class="st gr" pathLength="1" style="--d:${t0}s;--t:${(t1-t0).toFixed(2)}s" d="${line(fine)}"/>`;
 const n=Math.floor(fine.length*5/gap);for(let i=0;i<n;i++){const[x,y,a]=fine[Math.min(fine.length-1,Math.round((i+.5)*gap/5))],up=i%2?1:-1,s=size*(.78+r()*.5),rot=a*57.3+(up>0?0:180)+(r()-.5)*56,d=(t0+(t1-t0)*i/n).toFixed(2);
  if(berries&&i%13===6)h+=`<g transform="translate(${x.toFixed(1)} ${y.toFixed(1)})"><g class="lf" style="--d:${d}s" fill="#cf3a54"><circle cx="-4" cy="3" r="3.1"/><circle cx="2.500" cy="5" r="3.1"/><circle cx="3.500" cy="-1.500" r="3.1"/></g></g>`;
  else h+=`<g transform="translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${rot.toFixed(0)}) scale(${s.toFixed(2)})"><g class="lf" style="--d:${d}s"><path d="${LEAF}" fill="${SH[Math.floor(r()*3)]}"/><path class="vn" d="${VEIN}"/></g></g>`}
 return h}
function svg(w,h,cls,inner){const e=document.createElementNS(NS,"svg");e.setAttribute("class","ivy "+cls);e.setAttribute("width",w);e.setAttribute("height",h);e.setAttribute("aria-hidden","true");e.innerHTML=inner;return e}
// one strand along the top, a little fuller at both corners
function border(w){const m=w>700?1.3:1,c=Math.min(150,w*.24);return vine([[0,6],[w,6]],{seed:11,size:.31*m,gap:19*m})+vine([[0,13],[c,5]],{seed:5,size:.4*m,gap:16,berries:false})+vine([[w,13],[w-c,5]],{seed:17,size:.4*m,gap:16,berries:false})}
let was="";
function draw(){const w=document.documentElement.clientWidth,key=String(w);if(key===was)return;was=key;
 document.querySelectorAll("body>.ivy").forEach(x=>x.remove());document.body.append(svg(w,60,"ivy-top",border(w)))}
/* the wren, wings open, facing right */
const BIRD='<g class="w2"><path d="M76 46C74 26 62 10 42 4C42 16 46 22 50 27C48 32 54 40 60 44Z" fill="#5a3019"/></g><path d="M34 50L6 36Q2 35 2 40L3 47Q4 51 8 52L36 60Z" fill="#6f3d21"/><path d="M12 39L10 52M20 43L18 55M27 47L26 57" stroke="#4a2614" stroke-width="2" fill="none"/><path d="M28 54C36 38 58 30 78 30C86 20 104 20 109 33C113 46 104 62 88 70C66 80 38 74 28 54Z" fill="#8a4f2b"/><path d="M36 62C52 62 74 60 86 48C92 42 104 40 109.500 38C110 50 101 63 88 70C70 78 46 76 36 62Z" fill="#f3dfb9"/><path d="M84 31C92 25 100 26 106 30" stroke="#fbf0da" stroke-width="3.400" fill="none" stroke-linecap="round"/><path d="M108 33L121 37L109 40Z" fill="#3c2a20"/><circle cx="99" cy="35" r="3.300" fill="#1d1512"/><circle cx="100.200" cy="33.900" r="1" fill="#fff"/><g class="w1"><path d="M76 48C70 22 46 2 14 2C17 13 23 20 31 24C26 28 32 36 40 37C38 43 48 50 58 52Z" fill="#70401f"/><path d="M62 42C52 28 40 18 26 11M60 46C52 38 46 33 38 30" stroke="#4a2614" stroke-width="2.200" fill="none" stroke-linecap="round"/></g>';
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
function wren(){const e=document.createElementNS(NS,"svg");e.setAttribute("class","wrenfly");e.setAttribute("viewBox","0 0 124 97");e.setAttribute("aria-hidden","true");e.innerHTML=BIRD;return e}
// spots along a soft curve from a to b, lifted in the middle, as animation frames
function path(a,b,lift,s0,s1,o0=1){const K=[],dir=b[0]<a[0]?-1:1,at=t=>[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t-Math.sin(t*Math.PI)*lift+Math.sin(t*15)*5];
 for(let i=0;i<=20;i++){const t=i/20,[x,y]=at(t),[x2,y2]=at(t+.05),r=clamp(Math.atan2(y2-y,Math.abs(x2-x))*57.3,-38,30),s=s0+(s1-s0)*t;K.push({transform:`translate(${(x-42).toFixed(1)}px,${(y-33).toFixed(1)}px) scale(${(s*dir).toFixed(3)},${s.toFixed(3)}) rotate(${r.toFixed(1)}deg)`,opacity:i?1:o0})}return K}
// from the tab that was tapped, up across the page and out over the ivy
let flying=null;
function fly(from){if(still||flying||!document.body.animate||document.body.classList.contains("nightmode"))return;
 const w=document.documentElement.clientWidth,h=innerHeight,[x,y]=from||[w*.2,h*.8],right=x<w/2,low=y>h/2,e=flying=wren();document.body.append(e);
 e.animate(path([x,y-(low?24:-24)],[right?w+70:-70,low?h*.12:h*.3],low?h*.1:-h*.08,.55,1.05,0),{duration:1250,easing:"cubic-bezier(.35,.1,.6,1)",fill:"both"});
 setTimeout(()=>{e.remove();if(flying===e)flying=null},1270)}
document.addEventListener("click",e=>{const b=e.target.closest&&e.target.closest("[data-tab],[data-help=back]");if(!b||b.dataset.tab==="night"||b.classList.contains("on")||b.getAttribute("aria-current")==="page")return;
 const r=b.getBoundingClientRect(),at=r.width?[r.left+r.width/2,r.top+r.height/2]:null;let I=window.Ivy;if(b.dataset.help)try{I=parent.Ivy||I}catch(_){}
 safe(()=>I.fly(at))},true);
/* opening: ivy grows from the middle until it covers the screen, flowers open, the wren flies out, and the ivy parts from the middle */
const GROW=1.2,PART=1.95,DONE=2.85;
function grown(w,h){ // every sprig hangs on the nearest one closer to the middle, so it branches outward like a real plant
 const r=rnd(77),g=Math.max(36,Math.sqrt(w*h/330)),N=[{x:w/2,y:h/2,len:0,p:null,d:0}];
 for(let j=-1,y=-g/2;y<h+g;y+=g*.87,j++)for(let x=(j%2?0:-g/2);x<w+g;x+=g){const q={x:x+(r()-.5)*g*.6,y:y+(r()-.5)*g*.6};q.d=Math.hypot(q.x-w/2,q.y-h/2);if(q.d>g*.5)N.push(q)}
 N.sort((a,b)=>a.d-b.d);let max=1;
 for(let i=1;i<N.length;i++){const n=N[i];let best=1e9;for(let k=0;k<i;k++){const m=N[k],c=Math.hypot(n.x-m.x,n.y-m.y);if(c+m.len*.12<best){best=c+m.len*.12;n.p=m;n.seg=c}}n.len=n.p.len+n.seg;max=Math.max(max,n.len)}
 N.forEach((n,i)=>{n.t=GROW*n.len/max;const a=n.p?Math.atan2(n.y-n.p.y,n.x-n.p.x):0;n.bend=(r()-.5)*g*.5;n.a=a;n.leaves=[0,1,2].map(k=>({a:a-Math.PI/2+(k-1)*1.5+(r()-.5)*.8,s:g/52*(.95+r()*.4),c:Math.floor(r()*3),d:k*.06}));n.fl=i%7===3?(r()<.6?1:2):0});return N}
function bloom(){const b=document.createElement("div");b.id="bloom";b.setAttribute("aria-hidden","true");const w=innerWidth,h=innerHeight,c=document.createElement("canvas"),q=Math.min(2,devicePixelRatio||1),g=c.getContext("2d");c.width=w*q;c.height=h*q;b.append(c);document.body.append(b);
 const N=grown(w,h),far=Math.hypot(w,h)/2+60,leafP=new Path2D(LEAF),veinP=new Path2D(VEIN),back=x=>{x=clamp(x);return x?1+2.2*Math.pow(x-1,3)+1.2*Math.pow(x-1,2):0},z=q*Math.max(1,N[1].leaves[0].s*1.4);
 const art=SH.map(f=>{const o=document.createElement("canvas");o.width=66*z;o.height=70*z;const k=o.getContext("2d");k.scale(z,z);k.translate(33,14);k.fillStyle=f;k.fill(leafP);k.strokeStyle="#a9d3bcb0";k.lineWidth=1.6;k.stroke(veinP);return o});
 const t0=performance.now();let over=false;
 function frame(){if(over)return;const t=(performance.now()-t0)/1000,e=clamp((t-PART)/(DONE-PART-.1)),R=e*e*(3-2*e)*(far+70);g.setTransform(q,0,0,q,0,0);g.clearRect(0,0,w,h);
  g.save();if(R){g.beginPath();g.rect(0,0,w,h);g.moveTo(w/2+R,h/2);g.arc(w/2,h/2,R,0,7,true);g.clip()}g.fillStyle="#f5f5f5";g.fillRect(0,0,w,h);g.strokeStyle="#5d4231";g.lineCap="round";
  for(const n of N){if(!n.p||n.d<R-40)continue;const k=clamp((t-n.p.t)/Math.max(.05,n.t-n.p.t));if(!k)continue;const mx=(n.x+n.p.x)/2-Math.sin(n.a)*n.bend*.4,my=(n.y+n.p.y)/2+Math.cos(n.a)*n.bend*.4,ax=n.p.x+(mx-n.p.x)*k,ay=n.p.y+(my-n.p.y)*k,bx=mx+(n.x-mx)*k,by=my+(n.y-my)*k;g.lineWidth=1.6+2.6*(1-n.len/(far*1.4));g.beginPath();g.moveTo(n.p.x,n.p.y);g.quadraticCurveTo(ax,ay,ax+(bx-ax)*k,ay+(by-ay)*k);g.stroke()}
  g.restore();
  for(const n of N){const keep=R?clamp((n.d-R+30)/80):1;if(!keep)continue;const push=(1-keep)*46,x=n.x+(n.d?(n.x-w/2)/n.d:0)*push,y=n.y+(n.d?(n.y-h/2)/n.d:0)*push;
   for(const l of n.leaves){const s=back((t-n.t-l.d)/.38)*keep*l.s;if(s<=0)continue;const u=Math.cos(l.a)*s*q/z,v=Math.sin(l.a)*s*q/z;g.setTransform(u,v,-v,u,x*q,y*q);g.drawImage(art[l.c],-33*z,-14*z)}}
  for(const n of N){if(!n.fl)continue;const keep=R?clamp((n.d-R+30)/80):1,s=back((t-.35-n.t*.95)/.4)*keep*n.leaves[0].s*1.15;if(s<=0)continue;g.setTransform(q*s,0,0,q*s,n.x*q,n.y*q);
   if(n.fl===1){g.fillStyle=n.leaves[0].c?"#f4ecff":"#d8c6ee";for(let k=0;k<5;k++){g.beginPath();g.ellipse(Math.cos(k*1.257+n.a)*8,Math.sin(k*1.257+n.a)*8,7.5,5.4,k*1.257+n.a,0,7);g.fill()}g.fillStyle="#e8b84a";g.beginPath();g.arc(0,0,3.6,0,7);g.fill()}
   else{g.fillStyle="#cf3a54";for(const[a,o]of[[-5,3],[4,6],[3,-4]]){g.beginPath();g.arc(a,o,4.6,0,7);g.fill()}}}
  if(t<DONE)requestAnimationFrame(frame)}
 frame();
 const e=wren(),mid=[w/2,h/2],big=Math.min(1.9,w/250);b.append(e);
 if(e.animate){const at=(s,y)=>`translate(${mid[0]-42}px,${mid[1]-33+y}px) scale(${s})`;
  e.animate([{transform:at(0,10),opacity:0},{transform:at(big*1.1,0),opacity:1,offset:.45},{transform:at(big,-7),opacity:1,offset:.75},{transform:at(big,0),opacity:1}],{duration:620,delay:1150,fill:"both",easing:"ease-out"});
  e.animate(path(mid,[w+120,h*.1],h*.05,big,big*.75),{duration:950,delay:1770,fill:"forwards",easing:"cubic-bezier(.45,.05,.7,.9)"})}
 const done=()=>{over=true;b.remove()};b.addEventListener("click",done);setTimeout(()=>{b.style.pointerEvents="none"},PART*1000);setTimeout(done,DONE*1000)}
const flag=k=>{try{return localStorage.getItem(k)==="1"}catch(e){return false}};
function shouldBloom(){if(still||window.parent!==window)return false;if(window.IVY_ALWAYS)return true;
 const app=matchMedia("(display-mode: standalone)").matches||navigator.standalone===true,hr=new Date().getHours();
 if(!app||(flag("f40-owner")&&(hr>=21||hr<6)))return false; // no bright screen for a night feed
 try{if(sessionStorage.getItem("f40-bloom"))return false;sessionStorage.setItem("f40-bloom","1")}catch(e){}return true}
const safe=f=>{try{f()}catch(e){console.warn("ivy",e)}};
let t;addEventListener("resize",()=>{clearTimeout(t);t=setTimeout(()=>safe(draw),150)});
const go=()=>{safe(draw);if(shouldBloom())safe(bloom)}; 
document.readyState==="loading"?document.addEventListener("DOMContentLoaded",go):go();
window.Ivy={bloom,draw,fly};
})();
