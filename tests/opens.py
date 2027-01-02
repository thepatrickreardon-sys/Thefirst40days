# Elena and Patrick land on Family. Everyone else lands on the helper page.
from f import *
hid=lambda h: h.p.evaluate("document.querySelector('#familyWrap').hidden")
away=lambda h,m: (h.p.evaluate("()=>{Object.defineProperty(document,'hidden',{value:true,configurable:true});document.dispatchEvent(new Event('visibilitychange'))}"),h.p.clock.run_for(1000),h.p.clock.fast_forward(m*60000),h.p.evaluate("()=>{Object.defineProperty(document,'hidden',{value:false,configurable:true});document.dispatchEvent(new Event('visibilitychange'))}"),h.run(300))
h=H(B,admin=True,data=FD,stay=True); p=h.p; h.run(1500); p.wait_for_timeout(500); h.run(1500)
T("Opens right to Family",not hid(h)); f=[x for x in p.frames if 'family.html' in x.url][0]; T("Family is loaded",'Up next' in f.inner_text('#view') or 'UP NEXT' in f.inner_text('#view'))
f.click('[data-help=back]'); h.run(600); T("Helper page button works",hid(h) and 'Opening Family' not in p.inner_text('#main'))
p.evaluate("onUser(FB.auth.current())"); h.run(600); T("Doesn't jump back while you're using the helper page",hid(h))
away(h,5); T("Short break: stays put",hid(h)); p.click('[data-tab=meals]'); h.run(200); p.evaluate("openSheet('<p>x</p>')"); away(h,45); T("Never interrupts an open form",hid(h)); p.evaluate("closeSheet()"); away(h,45); T("Back after a long break: Family",not hid(h))
p.reload(); h.run(1500); T("Next launch opens Family again",not hid(h)); T("Opening: no errors",not h.err,h.err); h.close()
h=H(B); T("Helpers land on the helper page",hid(h) and 'Opening Family' not in h.p.inner_text('#main') and h.p.evaluate("localStorage.getItem('f40-owner')") is None)
h.p.evaluate("localStorage.setItem('f40-owner','1')"); h.p.reload(); h.run(1500); T("Signed-out phone still gets the helper page",hid(h) and 'Opening Family' not in h.p.inner_text('#main')); h.close()
