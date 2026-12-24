// In-memory stand-in for Firebase. Made-up data only.
(()=>{ if(window.parent!==window) return;
const D=window.__D={}, L=[]; const cl=o=>o===undefined?undefined:JSON.parse(JSON.stringify(o));
const cfg=window.__CFG||{}; Object.assign(D,cl(cfg.data||{}));
const mk=(p)=>({id:p.split('/').pop(),exists:p in D,data:()=>cl(D[p]),metadata:{hasPendingWrites:false}});
const q=c=>({docs:Object.keys(D).filter(k=>k.startsWith(c+'/')&&k.slice(c.length+1).indexOf('/')<0).map(mk),metadata:{hasPendingWrites:false}});
const fire=p=>L.slice().forEach(f=>{if(!p||f.k===p||p.slice(0,p.lastIndexOf('/'))===f.k)setTimeout(f,0)}); window.__fire=fire; window.__writes=[];
const wr=async(p,v)=>{ if(window.__offline) return new Promise(()=>{}); if(window.__deny){const e=new Error('x');e.code='permission-denied';throw e}
  await new Promise(r=>setTimeout(r,window.__lag||20)); if(v===null)delete D[p]; else D[p]=cl(v); window.__writes.push([p,cl(v)]); fire(p)};
const db={doc:p=>({set:v=>wr(p,v),update:v=>wr(p,{...D[p],...v}),delete:()=>wr(p,null),get:async()=>mk(p),onSnapshot:(n)=>{const f=()=>n(mk(p));f.k=p;L.push(f);setTimeout(f,10);return()=>{const i=L.indexOf(f);if(i>=0)L.splice(i,1)}}}),
 collection:c=>({onSnapshot:(n)=>{const f=()=>n(q(c));f.k=c;L.push(f);setTimeout(f,10);return()=>{const i=L.indexOf(f);if(i>=0)L.splice(i,1)}}}),
 transact:async(p,fn)=>{const v=fn(p in D?cl(D[p]):null);await wr(p,v);return v}};
const user=cfg.admin?{uid:'adm',isAnonymous:false,email:'elenabox@me.com',emailVerified:true,providerData:[],displayName:'Elena',reload(){},getIdToken(){}}:{uid:'me1',isAnonymous:true,providerData:[],email:null};
let cb;const auth={current:()=>user,onChange:f=>{cb=f;setTimeout(()=>f(user),15)},guest:async()=>cb(user),finishLink:async()=>false,password:async()=>({created:true}),reset:async()=>{},verify:async()=>{},signOut:async()=>{},setPassword:async()=>{},sendLink:async()=>{}};
window.FB={db,auth};
})();
