# Sign-up updates for Elena and Patrick. Made-up data only.
from f import *
sys.path.insert(0,__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..'))
SEEN=R+'misc/seen_adm'; NOW=1798124400000  # Dec 24, 2026, 10:00 am
def I(i,d,**k): return {"id":i,"kind":"help","cat":"laundry","title":"Laundry","date":d,"start":"10:00","dur":60,"at":NOW-3600000,**k}
def setp(h,u,name,items): h.p.evaluate("([k,v])=>{window.__D[k]=v;window.__fire(k)}",["people/"+u,{"name":name,"items":items}]); h.run(700)
long="Grandma Bartholomew-Featherstonehaugh"
data={**FD,"people/u3":{"name":long,"items":[I("b1","2026-12-27"),I("b2","2026-12-28",at=NOW-9*864e5)]},"people/adm":{"name":"Elena","items":[I("mine","2026-12-29")]}}
for w in (390,320):
  h=openfam(w,data=data); f=h.f; p=h.p; news=lambda: f.inner_text('#news') if f.locator('#news').count() else ''
  T(f"{w}px new sign-up shows who, what and when",long+' signed up' in news() and 'Laundry · Sun, Dec 27 at 10am' in news(),news())
  T(f"{w}px old and own sign-ups aren't called new",news().count('signed up')==1); T(f"{w}px pinned list stays first",f.evaluate("document.querySelector('#view').firstElementChild.matches('.ptodo')"))
  T(f"{w}px home fits",f.evaluate("document.documentElement.scrollWidth-innerWidth")<=0); T(f"{w}px title isn't squeezed out",f.evaluate("document.querySelector('#ttl').getBoundingClientRect().width")>70,f.evaluate("document.querySelector('#ttl').getBoundingClientRect().width"))
  p.screenshot(path=f"/tmp/shots/news-{w}.png")
  setp(h,'u9','Uncle Test',[I("c1","2026-12-26",kind="meal",mealType="dinner",dish="Chili",start="17:00",at=NOW)])
  T(f"{w}px pop-up while Family is open",'Uncle Test signed up: Dinner: Chili' in f.inner_text('.toast'),f.inner_text('.toast')); T(f"{w}px bell counts",f.inner_text('#bell i')=='2')
  f.click('#bell'); h.run(400); T(f"{w}px sign-ups screen lists everyone",'Uncle Test signed up' in news() and 'Aunt Test' in f.inner_text('#view')); T(f"{w}px sign-ups screen fits",f.evaluate("document.documentElement.scrollWidth-innerWidth")<=0); p.screenshot(path=f"/tmp/shots/alerts-{w}.png")
  f.click('[data-news=ok]'); h.run(700); T(f"{w}px Got it clears",news()=='' and f.locator('#bell i').is_hidden()); T(f"{w}px Got it is saved",'c1' in p.evaluate("k=>window.__D[k].items",SEEN))
  setp(h,'u9','Uncle Test',[I("c1","2026-12-26",kind="meal",mealType="dinner",dish="Chili",start="18:30",at=NOW)]); T(f"{w}px change shows old time",'changed their sign-up' in news() and 'at 6:30pm (was Sat, Dec 26 at 5pm)' in news(),news())
  setp(h,'u9','Uncle Test',[]); T(f"{w}px cancellation shows",'Uncle Test cancelled' in news(),news())
  p.evaluate("()=>{window.__deny=true}"); f.click('[data-news=ok]'); h.run(700); T(f"{w}px failed Got it keeps the update",'Uncle Test cancelled' in news() and 'Couldn' in f.inner_text('.toast')); p.evaluate("()=>{window.__deny=false}")
  p.evaluate("F40.close()"); h.run(500); T(f"{w}px Family tab shows a number",p.inner_text('[data-tab=family] .nbadge')=='1'); p.screenshot(path=f"/tmp/shots/badge-{w}.png")
  T(f"{w}px helper page fits",p.evaluate("document.documentElement.scrollWidth-innerWidth")<=0)
  setp(h,'u8','Cousin Test',[I("d1","2026-12-30")]); T(f"{w}px pop-up on the helper page",'Cousin Test signed up: Laundry' in p.inner_text('#toast')); T(f"{w}px alerts: no errors",not h.err,h.err); h.close()
# turning phone alerts on and off, with a stand-in for the phone's own alert service
h=openfam(data={**data,R+'misc/pushkey':{"pub":"BAAA"}}); f=h.f; p=h.p
p.evaluate("""()=>{let s=null;const sub={endpoint:'https://push.test/1',toJSON(){return{endpoint:this.endpoint,keys:{p256dh:'x',auth:'y'}}},unsubscribe:async()=>{s=null}},reg={pushManager:{subscribe:async()=>s=sub,getSubscription:async()=>s}};
 window.Notification={permission:'default',requestPermission:async()=>window.Notification.permission='granted'};Object.defineProperty(navigator,'serviceWorker',{value:{ready:Promise.resolve(reg),getRegistration:async()=>reg},configurable:true})}""")
go(f,'alerts'); h.run(300); f.click('[data-news=on]'); h.run(900); ph=lambda: [k for k in p.evaluate("()=>Object.keys(window.__D)") if '/push_' in k]
T("Phone alerts turn on",len(ph())==1 and 'Alerts are on' in f.inner_text('#view'),ph()); f.click('[data-news=off]'); h.run(900); T("Phone alerts turn off",not ph() and f.locator('[data-news=on]').count()==1); T("Phone alerts: no errors",not h.err,h.err); h.close()
h=H(B); T("Helpers get no updates",h.p.evaluate("F40.news().length")==0 and h.p.locator('.nbadge').count()==0); h.close()
# the sender
import push_signups as ps
class Db:
  def __init__(s): s.d={}
  def get(s,p): return s.d.get(p)
  def set(s,p,v): s.d[p]=dict(v)
  def delete(s,p): s.d.pop(p,None)
  def phones(s): return [(k.split('/')[-1],v) for k,v in s.d.items() if '/push_' in k]
d=Db(); out=[]; ok=[True]
def dl(sub,m,k):
  if ok[0] is None: raise ps.Quiet('x')
  out.append(m); return ok[0]
P=lambda *i: [{"id":"u1","data":{"name":"Aunt Test","items":list(i)}}]
a,b=I("a","2026-12-27"),I("b","2026-12-28",kind="meal",mealType="dinner",dish="Soup",start="17:30"); go_=lambda *i: ps.run(d,P(*i),"2026-12-24",dl)
go_(a); d.d['family/main/misc/push_1']={"uid":"adm","sub":"{}"}; T("Sender: first run sends nothing",not out and 'pub' in d.d['family/main/misc/pushkey'] and 'private' not in d.d['family/main/misc/pushkey'])
go_(a,b); T("Sender: new sign-up",out==[{"title":"Aunt Test signed up","body":"Dinner: Soup · Mon, Dec 28 at 5:30 pm","tag":"signup-b"}],out); go_(a,b); T("Sender: never repeats",len(out)==1)
ok[0]=None; go_(a); ok[0]=True; go_(a); T("Sender: tries again after a failure",len(out)==2 and out[1]["title"]=="Aunt Test cancelled",out)
d.d['family/main/misc/push_1']["uid"]="u1"; go_(a,b); T("Sender: skips your own sign-up",len(out)==2); d.d['family/main/misc/push_1']["uid"]="adm"; ok[0]=False; go_(a); T("Sender: forgets a phone that's gone",not d.phones())
