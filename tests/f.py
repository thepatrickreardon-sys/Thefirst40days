import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from h import *
B=sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:8741/"
def T(n,ok,x=""): print(("PASS " if ok else "FAIL ")+n,x)
R='family/main/'
FD={"settings/main":SETT,**ppl(),
 R+"people/p_patrick":{"name":"Patrick","kind":"adult","color":"#5A82A0","order":1},R+"people/p_elena":{"name":"Elena","kind":"adult","color":"#B0705A","order":2,"uid":"adm"},
 R+"people/p_lu":{"name":"Talulah","nick":"Lu","kind":"kid","color":"#C99532","order":3,"track":False},R+"people/p_baby":{"name":"Baby","kind":"kid","color":"#6C8C73","order":4,"born":"2026-12-20"},
 R+"events/e1":{"title":"Checkup with a fairly long title for the office","date":"2026-12-24","start":"14:00","end":"15:00","kind":"timed","who":["p_baby"],"owner":None,"cat":"appt","prep":[]},
 R+"tasks/t1":{"t":"Order wipes","owner":None,"due":"2026-12-23","done":False}}
TABS="today week train care notes tasks house setup baby hub rhythm search bags night sounds shifts milk gear doctor milestones lu chores pantry visitors outings date leave recap handoff export".split()
def openfam(w=390,hh=844,now="2026-12-24T10:00:00-05:00",data=None):
  h=H(B,admin=True,w=w,h=hh,data=data or FD,now=now); h.p.click('[data-tab=family]'); h.run(1500); h.p.wait_for_timeout(500); h.run(1500)
  h.f=[x for x in h.p.frames if 'family.html' in x.url][0]; return h
def go(f,t):
  f.evaluate("t=>{const b=document.createElement('button');b.dataset.act='tab';b.dataset.tab=t;document.body.append(b);b.click();b.remove()}",t)
if __name__=="__main__":
  for w,hh in((320,640),(390,844),(1280,900)):
    h=openfam(w,hh); f=h.f
    if w==390: print(f.inner_text('body')[:500])
    bad=[]
    for t in TABS:
      n=len(h.err)
      try: go(f,t)
      except Exception as e: bad.append((t,str(e)[:200])); continue
      h.run(300); o=f.evaluate("document.documentElement.scrollWidth-innerWidth")
      emp=len(f.inner_text('#view').strip())
      if o>0 or emp<15 or len(h.err)>n: bad.append((t,o,emp,h.err[n:]))
      if w==390: h.p.screenshot(path=f"/tmp/shots/f-{t}.jpg",type="jpeg",quality=55)
    T(f"Family {w}px: {len(TABS)} screens",not bad,bad); 
    h.close()
