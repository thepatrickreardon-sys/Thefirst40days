# The home address appears once someone signs up, never before. Made-up address only.
from f import *
A="1 Test Lane, Sampletown, New York"; S2={**SETT,"address":A,"meals":{**SETT["meals"],"instructions":"Leave it by the door."}}
def meal(h):
  p=h.p; p.click('[data-tab=meals]'); h.run(100); p.click('[data-act=mealday][data-date="2026-12-29"]'); h.run(100); p.click('#sheet [data-act=meal]'); h.run(100)
  p.fill('#sheet [name=pname]','Zoe'); p.fill('#sheet [name=dish]','Chili'); before=A in p.inner_text('body'); p.click('#sheet button[type=submit]'); h.run(900); return before
for w in (390,320):
  h=H(B,w=w,data={"settings/main":S2,**ppl()}); p=h.p; T(f"{w}px browsing doesn't show the address",A not in p.inner_text('body') and not meal(h))
  s=p.inner_text('#sheet'); T(f"{w}px meal sign-up shows address and drop-off",A in s and 'Leave it by the door.' in s,s[:300])
  T(f"{w}px calendar button carries it",p.evaluate("a=>[...document.querySelectorAll('#sheet a')].some(x=>decodeURIComponent(x.href.replace(/\\+/g,' ')).includes(a)&&/calendar|outlook/.test(x.href))",A))
  T(f"{w}px thank-you fits",p.evaluate("document.documentElement.scrollWidth-innerWidth")<=0); p.screenshot(path=f"/tmp/shots/address-{w}.png")
  p.evaluate("closeSheet()"); p.click('[data-tab=home]'); h.run(200); T(f"{w}px Home shows it after signing up",A in p.inner_text('#main')); T(f"{w}px text message includes it",A in p.evaluate("mealText('Zoe',{mealType:'dinner',date:'2026-12-29',start:'17:00'})")); T(f"{w}px address: no errors",not h.err,h.err); h.close()
h=H(B); meal(h); T("No address entered: nothing odd shows",'Address' not in h.p.inner_text('#sheet') and 'undefined' not in h.p.inner_text('#sheet')); h.close()
