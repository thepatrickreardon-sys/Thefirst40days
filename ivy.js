// The ivy border, and the ivy that blooms when the app is opened from the Home Screen.
// Only decoration: it never takes a tap, sits behind the cards, and everything works without it.
(()=>{
const NS="http://www.w3.org/2000/svg",SH=["#2c6a50","#37805b","#4a9a6f"],still=matchMedia("(prefers-reduced-motion: reduce)").matches;
const LEAF="M0 0Q-10-12-22-9Q-17-2-17 6Q-26 10-31 19Q-20 20-13 27Q-8 42 0 52Q8 42 13 27Q20 20 31 19Q26 10 17 6Q17-2 22-9Q10-12 0 0Z",VEIN="M0 2V42M0 12L-20 18M0 12L20 18M0 5L-13-4M0 5L13-4";
const css=document.createElement("style");css.textContent=`
.ivy{position:fixed;left:0;top:0;pointer-events:none;overflow:visible;z-index:-1}
.ivy-foot{z-index:31}
.ivy .st{fill:none;stroke:#5d4231;stroke-width:2.2;stroke-linecap:round}
.ivy .vn{fill:none;stroke:#a9d3bc;stroke-width:1.6;opacity:.75}
body.nightmode .ivy,body.gate .ivy-foot{display:none}
#bloom{position:fixed;inset:0;z-index:500;background:#f5f5f5;animation:blOut .55s ease 2s forwards;touch-action:manipulation}
#bloom .ivy{z-index:auto}
#bloom .lf{transform:scale(0);animation:blLeaf .5s cubic-bezier(.3,1.5,.5,1) var(--d) forwards}
#bloom .gr{stroke-dasharray:1;stroke-dashoffset:1;animation:blGrow var(--t) ease-in-out var(--d) forwards}
#bloom img{position:absolute;left:50%;top:50%;width:92px;height:92px;margin:-46px 0 0 -46px;border-radius:22px;box-shadow:0 10px 30px rgba(23,21,23,.18);animation:blIcon 2s ease forwards}
@keyframes blLeaf{to{transform:none}}@keyframes blGrow{to{stroke-dashoffset:0}}@keyframes blOut{to{opacity:0;visibility:hidden}}
@keyframes blIcon{0%{transform:scale(.9)}18%{transform:scale(1.06)}30%,70%{transform:none;opacity:1}100%{transform:scale(1.25);opacity:0}}`;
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
const cx=()=>[innerWidth/2,innerHeight/2];
// both sides and the top, with fuller corners
function border(w,h,t){const e=5,o=t||{},m=w>700?1.35:1;return vine([[w/2,e],[e,e],[e,h]],{seed:11,size:.3*m,gap:21*m,...o})+vine([[w/2,e],[w-e,e],[w-e,h]],{seed:29,size:.3*m,gap:21*m,...o})
 +vine([[e,58],[10,16],[58,e]],{seed:5,size:.42*m,gap:15,berries:false,...o})+vine([[w-e,58],[w-10,16],[w-58,e]],{seed:17,size:.42*m,gap:15,berries:false,...o})}
const navEl=()=>{const n=document.querySelector("nav.tabs,nav.nav");if(!n)return null;const s=getComputedStyle(n),b=n.getBoundingClientRect();return s.position==="fixed"&&b.height?b:null};
const foot=(w,y,t)=>vine([[0,y],[w,y]],{seed:41,size:.24,gap:19,amp:1.5,...t});
let was="";
function draw(){const w=document.documentElement.clientWidth,h=innerHeight,n=navEl(),key=[w,h,n&&Math.round(n.top)].join();if(key===was)return;was=key;
 document.querySelectorAll("body>.ivy").forEach(x=>x.remove());document.body.append(svg(w,h,"ivy-edge",border(w,h)));
 if(n)document.body.append(svg(w,h,"ivy-foot",foot(w,n.top-1)))}
function bloom(){const b=document.createElement("div");b.id="bloom";b.setAttribute("aria-hidden","true");
 const w=document.documentElement.clientWidth,h=innerHeight,[x,y]=cx(),arm=(tx,ty,k,s)=>{const pts=[];for(let i=0;i<=24;i++){const t=i/24,c=Math.sin(t*Math.PI)*k;pts.push([x+(tx-x)*t+c*(ty>y?-1:1),y+(ty-y)*t+c*.6*(tx>x?1:-1)])}return vine(pts,{seed:s,size:.36,gap:17,amp:3,t0:.15,t1:.95})};
 const n=navEl();b.append(svg(w,h,"",arm(0,0,70,3)+arm(w,0,70,13)+arm(0,h,70,23)+arm(w,h,70,31)+border(w,h,{t0:.75,t1:1.75})+foot(w,n?n.top:h-4,{t0:1,t1:1.7})));
 const i=document.createElement("img");i.src=window.IVY_ICON||"icon-192.png";i.alt="";b.append(i);document.body.append(b);
 const done=()=>b.remove();b.addEventListener("click",done);setTimeout(done,2650)}
const flag=k=>{try{return localStorage.getItem(k)==="1"}catch(e){return false}};
function shouldBloom(){if(still||window.parent!==window)return false;if(window.IVY_ALWAYS)return true;
 const app=matchMedia("(display-mode: standalone)").matches||navigator.standalone===true,hr=new Date().getHours();
 if(!app||(flag("f40-owner")&&(hr>=21||hr<6)))return false; // no bright screen for a night feed
 try{if(sessionStorage.getItem("f40-bloom"))return false;sessionStorage.setItem("f40-bloom","1")}catch(e){}return true}
const safe=f=>{try{f()}catch(e){console.warn("ivy",e)}};
let t;addEventListener("resize",()=>{clearTimeout(t);t=setTimeout(()=>safe(draw),150)});
const go=()=>{safe(draw);setTimeout(()=>safe(draw),600);if(shouldBloom())safe(bloom)}; // once more after the tabs have drawn
document.readyState==="loading"?document.addEventListener("DOMContentLoaded",go):go();
window.Ivy={bloom,draw};
})();
