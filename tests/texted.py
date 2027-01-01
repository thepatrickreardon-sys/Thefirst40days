import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from h import *
B=sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:8741/"
def T(n,ok,x=""): print(("PASS " if ok else "FAIL ")+n,x)
DUMP="Object.fromEntries(Object.entries(window.__D).filter(([k])=>k.startsWith('people/txt-')))"
day=lambda d:f'.mcal [data-act=mealday][data-date="{d}"]'
# parents add a texted meal
h=H(B,admin=True); p=h.p; p.click('[data-tab=elena]'); h.run(100); p.click('#main [data-act=mealfor]'); h.run(100)
p.screenshot(path="/tmp/shots/texted-form.jpg",type="jpeg")
T("First open night is picked",p.input_value('#sheet [name=date]')=='2026-12-24'); T("Taken nights say who",'Aunt Test' in p.inner_text('#sheet [name=date]'))
p.click('#sheet [type=submit]'); h.run(300); T("Name is needed",not p.evaluate(DUMP) and "who's bringing" in p.inner_text('#toast'))
p.fill('#sheet [name=pname]','Maria <b>R</b>'); p.fill('#sheet [name=tophone]','+1 (516) 555-0100'); p.select_option('#sheet [name=date]','2026-12-29')
p.evaluate("()=>{const b=document.querySelector('#sheet [type=submit]');b.click();b.click()}"); h.run(600)
D=p.evaluate(DUMP); T("Double tap saves one meal",len(D)==1 and list(D.values())[0]['items'][0]['date']=='2026-12-29'); T("Parent's own name untouched",not p.evaluate("window.__D['people/adm']"))
T("Only fields the rules allow",set(list(D.values())[0])=={'name','items','updatedAt'})
T("Says it's on the calendar","on the calendar" in p.inner_text('#sheet'))
from urllib.parse import unquote
u=p.get_attribute('#sheet a[href^="sms:"]','href'); m=unquote(u); print(m)
T("Text is addressed",u.startswith('sms:+15165550100?&body=')); T("Text has day, allergies and link",all(x in m for x in('Maria <b>R</b>','Tuesday, December 29','dinner','cashews','https://')))
T("Phone number is never saved",'555' not in p.evaluate("JSON.stringify(window.__D)"))
p.wait_for_timeout(500); p.screenshot(path="/tmp/shots/texted-send.png")
print(h.err); h.close()
# a helper sees it, with no parent buttons
base={"settings/main":SETT,**ppl(),**D}
g=H(B,data=base); q=g.p; q.click('[data-tab=meals]'); g.run(100); T("Helper sees the day covered",'Maria <b>R</b>' in q.text_content(day('2026-12-29'))); q.click(day('2026-12-29')); g.run(150)
s=q.inner_text('body'); T("Helper sees who, no parent buttons",'Maria <b>R</b>' in s and not q.query_selector('[data-act=mealfor],[data-act=rmitem]'))
q.evaluate("document.querySelector('[data-act=closepop],#sheet [data-act=close]').click()"); q.evaluate("mealSheet()"); g.run(100); T("Helper can't pick the covered night",'2026-12-29|dinner' not in q.inner_html('#sheet')); print(g.err); g.close()
# change it to a lunch on another day, then remove it
h=H(B,admin=True,data=base); p=h.p; p.click('[data-tab=meals]'); h.run(100); p.click(day('2026-12-29')); h.run(150); p.screenshot(path="/tmp/shots/texted-day.jpg",type="jpeg"); p.click('[data-act=mealfor][data-uid]'); h.run(100)
p.select_option('#sheet [name=mealType]','lunch'); T("Time follows the meal",p.input_value('#sheet [name=start]')=='12:00'); p.select_option('#sheet [name=date]','2026-12-30'); p.fill('#sheet [name=dish]','Ziti'); p.click('#sheet [type=submit]'); h.run(500)
D=p.evaluate(DUMP); T("Change moves it, no copy",len(D)==1 and list(D.values())[0]['items'][0]['mealType']=='lunch')
p.click('#sheet [data-act=close]'); t=p.text_content(day('2026-12-30')); T("Lunch shows and dinner is still open",'Ziti' in t and 'Dinner' in t,repr(t)); p.screenshot(path="/tmp/shots/texted-cal.jpg",type="jpeg")
p.click(day('2026-12-30')); h.run(150); p.click('[data-act=rmitem]'); h.run(100); p.click('[data-act=dormitem]'); h.run(400); T("Remove opens it back up",'Ziti' not in p.text_content(day('2026-12-30')))
print(h.err); T("No page errors",not h.err); h.close()
# no connection
h=H(B,admin=True); p=h.p; p.click('[data-tab=meals]'); h.run(100); p.evaluate("window.__offline=true"); p.click('#main [data-act=mealfor]'); h.run(100); p.fill('#sheet [name=pname]','Jo'); p.click('#sheet [type=submit]'); h.run(13000)
T("Offline is not confirmed and keeps the typing","Not saved yet" in p.inner_text('#toast') and p.input_value('#sheet [name=pname]')=='Jo'); h.close()
for w in(320,1280):
  h=H(B,admin=True,w=w); p=h.p; p.click('[data-tab=meals]'); h.run(100); p.click('#main [data-act=mealfor]'); h.run(300); T(f"Form fits {w}px",p.evaluate("(()=>{const s=document.querySelector('#sheet');return s.scrollWidth<=s.clientWidth&&document.documentElement.scrollWidth<=innerWidth})()")); h.close()
