# The ivy and wrens are only decoration. Made-up data only.
from f import *
APP="Object.defineProperty(navigator,'standalone',{value:true})"
def opened(now,admin=False):
  h=H(B,admin=admin,now=now,stay=True); p=h.p; p.add_init_script(APP); p.evaluate("sessionStorage.clear()"); p.reload(); p.wait_for_timeout(200); return h
for w,hh in((320,640),(390,844),(1280,900)):
  h=H(B,w=w,h=hh); p=h.p; h.run(900); T(f"Ivy {w}px: border is there and nothing is wider than the screen",p.locator('body>.ivy-edge').count()==1 and p.evaluate("document.documentElement.scrollWidth-innerWidth")<=0)
  T(f"Ivy {w}px: never takes a tap",p.evaluate("(()=>{for(let x=2;x<innerWidth;x+=7)for(let y=2;y<innerHeight;y+=7){const e=document.elementFromPoint(x,y);if(e&&e.closest('.ivy,.perch'))return false}return true})()"))
  T(f"Ivy {w}px: no opening animation in a browser",p.locator('#bloom').count()==0); p.set_viewport_size({"width":hh,"height":w}); h.run(900); T(f"Ivy {w}px: one border after turning the phone",p.locator('body>.ivy-edge').count()==1); T(f"Ivy {w}px: no errors",not h.err,h.err); h.close()
h=opened("2026-12-24T10:00:00-05:00"); p=h.p; T("Home Screen app: ivy blooms on opening",p.locator('#bloom').count()==1); h.run(3000); T("And clears away",p.locator('#bloom').count()==0); p.reload(); p.wait_for_timeout(200); T("Only once per opening",p.locator('#bloom').count()==0); h.close()
h=opened("2026-12-24T10:00:00-05:00"); h.p.click('#bloom',force=True); h.p.wait_for_timeout(100); T("A tap skips it",h.p.locator('#bloom').count()==0); h.close()
h=opened("2026-12-24T03:00:00-05:00",admin=True); T("No bright bloom for the parents at night",h.p.locator('#bloom').count()==0); h.close()
