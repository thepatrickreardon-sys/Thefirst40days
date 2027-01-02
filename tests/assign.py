# Elena or Patrick signs someone up for a day, then texts them. Made-up data only.
from f import *
from urllib.parse import unquote
S2={**SETT,"address":"1 Test Lane, Sampletown"}
data={**FD,"settings/main":S2,"contacts/u2":{"phone":"(516) 555-0111"},"needs/n2":{"cat":"laundry","title":"Fold towels","date":"2026-12-26","start":"13:00","dur":60,"spots":1}}
DUMP="()=>Object.fromEntries(Object.entries(window.__D).filter(([k])=>k.startsWith('people/txt-')))"
def sms(p): return unquote(p.get_attribute('#smsGo','href'))
def day(f,h,d): go(f,'week'); h.run(300); f.click(f'[data-calendar=pick][data-date="{d}"]'); h.run(300)
for w in (390,320):
  h=openfam(w,data=data); p=h.p; f=h.f; tap=lambda q: (p.click(q),h.run(150))
  day(f,h,"2026-12-25"); f.click('[data-help=assign]'); h.run(400)
  T(f"{w}px opens over Family for that day",'Friday, December 25' in p.inner_text('#sheet') and p.input_value('#sheet [name=date]')=='2026-12-25' and p.evaluate("(()=>{const r=document.querySelector('#sheet').getBoundingClientRect();return !!document.elementFromPoint(r.left+r.width/2,r.top+40).closest('#sheet')})()"))
  T(f"{w}px form fits",p.evaluate("(()=>{const s=document.querySelector('#sheet');return s.scrollWidth<=s.clientWidth})()")); p.wait_for_timeout(300); p.screenshot(path=f"/tmp/shots/assign-{w}.png")
  tap('#sheet [type=submit]'); T(f"{w}px name is needed",not p.evaluate(DUMP) and 'their name' in p.inner_text('#toast'))
  p.fill('#sheet [name=pname]','Mel <b>T</b>'); p.select_option('#sheet [name=start]','14:00'); p.fill('#sheet [name=title]','Hanging out with Talulah')
  p.evaluate("()=>{const b=document.querySelector('#sheet [type=submit]');b.click();b.click()}"); h.run(700); D=p.evaluate(DUMP)
  T(f"{w}px saves once",len(D)==1 and [D[k]['items'][0][x] for k in D for x in('cat','date','start','dur')]==['talulah','2026-12-25','14:00',120],D); T(f"{w}px only fields the rules allow",set(list(D.values())[0])=={'name','items','updatedAt'})
  m=sms(p); T(f"{w}px text has who, what, when, where and link",all(x in m for x in('Mel <b>T</b>','Hanging out with Talulah','Friday, December 25, 2 pm','4 pm','1 Test Lane','https://')),m)
  p.fill('#smsTo','+1 516 555 0123'); T(f"{w}px typed number is used",sms(p).startswith('sms:+15165550123?&body=')); T(f"{w}px number isn't saved",'5550123' not in p.evaluate("JSON.stringify(window.__D)").replace(' ',''))
  p.wait_for_timeout(300); p.screenshot(path=f"/tmp/shots/assign-text-{w}.png")
  tap('#sheet [data-act=close]'); h.run(300); T(f"{w}px back on Family, and it's there",not p.evaluate("document.querySelector('#familyWrap').hidden") and 'Hanging out with Talulah' in f.inner_text('#view')); T(f"{w}px no alert about your own change",'Mel' not in str(p.evaluate("F40.news()")))
  f.click('.row:has-text("Hanging out")'); h.run(300); f.click('[data-help=text]'); h.run(300); T(f"{w}px text again from the day",'Hanging out with Talulah' in sms(p))
  tap('#sheet [data-act=mealfor]'); T(f"{w}px Change keeps details",p.input_value('#sheet [name=start]')=='14:00'); p.select_option('#sheet [name=start]','15:00'); tap('#sheet [type=submit]'); h.run(600); D=p.evaluate(DUMP); T(f"{w}px change updates, no copy",len(D)==1 and list(D.values())[0]['items'][0]['start']=='15:00',D); tap('#sheet [data-act=close]')
  T(f"{w}px assign: no errors",not h.err,h.err); h.close()
# someone who already signed up, a double booking, and a posted request
h=openfam(data=data); p=h.p; f=h.f; tap=lambda q: (p.click(q),h.run(150)); day(f,h,"2026-12-26")
f.click('.row:has-text("Park")'); h.run(300); f.click('[data-help=text]'); h.run(300); m=sms(p); T("Already signed up: text uses their number",m.startswith('sms:5165550111?') and 'Park' in m and 'Saturday, December 26, 10 am' in m,m); tap('#sheet [data-act=close]')
f.click('#view > button[data-help=assign]'); h.run(300); p.click('#sheet [data-act=fillname]:has-text("Aunt Test")'); p.fill('#sheet [name=pname]','Someone Else'); tap('#sheet [type=submit]'); T("Double booking is warned",p.locator('#sheet [name=okclash]').count()==1 and not p.evaluate(DUMP)); p.fill('#sheet [name=pname]','Aunt Test')
tap('#sheet [type=submit]'); h.run(500); T("Same person, same thing: no second copy, offers the text",'already signed up' in p.inner_text('#sheet') and not p.evaluate(DUMP) and sms(p).startswith('sms:5165550111?')); tap('#sheet [data-act=close]')
f.click('#view > button[data-help=assign]'); h.run(300); p.click('#sheet .catopt:has-text("Fold towels")'); h.run(100); T("Posted request fills in the time",p.input_value('#sheet [name=start]')=='13:00'); p.fill('#sheet [name=pname]','Zoe'); tap('#sheet [type=submit]'); h.run(600)
T("Posted request is filled",list(p.evaluate(DUMP).values())[0]['items'][0].get('needId')=='n2'); tap('#sheet [data-act=close]'); h.run(300); T("And stops asking",'Needs a helper: Fold towels' not in f.inner_text('#view'))
p.evaluate("window.__offline=true"); f.click('#view > button[data-help=assign]'); h.run(300); p.fill('#sheet [name=pname]','Jo'); p.select_option('#sheet [name=start]','18:00'); tap('#sheet [type=submit]'); h.run(13000); T("Offline: not confirmed, typing kept",'Not saved yet' in p.inner_text('#toast') and p.input_value('#sheet [name=pname]')=='Jo'); T("Assign: no errors",not h.err,h.err); h.close()
# helper page schedule, as a parent and as a helper
for w in (390,1280):
  h=H(B,admin=True,data=data,w=w); p=h.p; p.click('[data-tab=schedule]'); h.run(200); p.click('[data-act=selday][data-date="2026-12-26"]'); h.run(300); T(f"Helper page {w}px: parents can text",p.locator('[data-act=textfor]:visible').count()==1); p.click('[data-act=assign]:visible'); h.run(300); T(f"Helper page {w}px: and sign someone up",p.input_value('#sheet [name=date]')=='2026-12-26'); h.close()
h=H(B,data=data); p=h.p; p.click('[data-tab=schedule]'); h.run(200); p.click('[data-act=selday][data-date="2026-12-26"]'); h.run(300); T("Helpers can't sign others up or text",p.locator('[data-act=assign],[data-act=textfor]').count()==0); p.evaluate("F40.assign('2026-12-26')"); h.run(100); T("Helpers can't force it",p.locator('form[data-form=assign]').count()==0); h.close()
