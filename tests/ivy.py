# The ivy and wrens are only decoration. Made-up data only.
from f import *
APP="Object.defineProperty(navigator,'standalone',{value:true})"
def opened(now,admin=False):
  h=H(B,admin=admin,now=now,stay=True); p=h.p; p.add_init_script(APP); p.evaluate("sessionStorage.clear()"); p.reload(); p.wait_for_timeout(200); return h
for w,hh in((320,640),(390,844),(1280,900)):
  h=H(B,w=w,h=hh); p=h.p; h.run(900); T(f"Ivy {w}px: the top strand is there, only there, and nothing is wider than the screen",p.locator('body>.ivy').count()==1 and p.evaluate("document.querySelector('body>.ivy').getBoundingClientRect().bottom<=60&&document.documentElement.scrollWidth<=innerWidth"))
  T(f"Ivy {w}px: never takes a tap",p.evaluate("(()=>{for(let x=2;x<innerWidth;x+=7)for(let y=2;y<innerHeight;y+=7){const e=document.elementFromPoint(x,y);if(e&&e.closest('.ivy,.perch'))return false}return true})()"))
  T(f"Ivy {w}px: no opening animation in a browser",p.locator('#bloom').count()==0); p.set_viewport_size({"width":hh,"height":w}); h.run(900); T(f"Ivy {w}px: one strand after turning the phone",p.locator('body>.ivy-top').count()==1); T(f"Ivy {w}px: no errors",not h.err,h.err); h.close()
h=opened("2026-12-24T10:00:00-05:00"); p=h.p; T("Home Screen app: ivy blooms on opening",p.locator('#bloom').count()==1); h.run(3000); T("And clears away",p.locator('#bloom').count()==0); p.reload(); p.wait_for_timeout(200); T("Only once per opening",p.locator('#bloom').count()==0); h.close()
h=opened("2026-12-24T10:00:00-05:00"); h.p.click('#bloom',force=True); h.p.wait_for_timeout(100); T("A tap skips it",h.p.locator('#bloom').count()==0); h.close()
h=opened("2026-12-24T03:00:00-05:00",admin=True); T("No bright bloom for the parents at night",h.p.locator('#bloom').count()==0); h.close()

# the wren flies when you change pages, and never gets in the way
h=openfam(); p=h.p; f=h.f; n=lambda x:x.locator('.wrenfly').count(); h.run(1500)
f.click('.nav [data-tab=week]'); T("Wren flies between Family pages",n(f)==1 and f.evaluate("getComputedStyle(document.querySelector('.wrenfly')).pointerEvents")=='none'); f.click('.nav [data-tab=train]'); T("A quick second tap still changes the page, one wren",n(f)==1 and f.evaluate("document.querySelector('.nav [data-tab=train]').getAttribute('aria-current')")=='page'); h.run(1400); T("And it's gone again",n(f)==0)
f.click('.nav [data-tab=train]'); T("No wren when you're already there",n(f)==0); f.click('#demobar [data-help=back]'); T("Wren flies to the helper page",n(p)==1); h.run(1400); p.click('[data-tab=meals]'); T("Wren flies between helper pages",n(p)==1); h.run(1400)
go(f,'night'); h.run(1400); T("No wren in night mode",n(f)==0); T("Wren: no errors",not h.err,h.err); h.close()
