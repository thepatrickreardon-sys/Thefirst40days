import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from h import *
B=sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:8741/"
def T(n,ok,x=""): print(("PASS " if ok else "FAIL ")+n,x)
bump="()=>{window.__D['people/u9']={name:'Other',items:[]};window.__fire('people/u9')}"
# 1 typed text survives someone else's sign-up
h=H(B,admin=True); p=h.p; p.click('[data-tab="elena"]'); h.run(100)
p.fill('form[data-form="need"] input[name=title]','Typing this now'); p.check('form[data-form="need"] input[name=priority]',force=True); p.fill('form[data-form="settings"] textarea[name=welcome]','hello all')
p.evaluate(bump); h.run(200)
T("Elena's half-typed request survives an update",p.input_value('form[data-form="need"] input[name=title]')=='Typing this now' and p.is_checked('form[data-form="need"] input[name=priority]'))
T("Elena's settings text survives an update",p.input_value('form[data-form="settings"] textarea[name=welcome]')=='hello all')
print(h.err); h.close()
h=H(B); p=h.p; p.click('[data-tab="mine"]'); h.run(100); p.fill('form[data-form="pw"] input[name=email]','a@b.co'); p.focus('form[data-form="pw"] input[name=pw]'); p.keyboard.type('secret9'); p.evaluate(bump); h.run(200)
T("Sign-in text and cursor survive an update",p.input_value('form[data-form="pw"] input[name=pw]')=='secret9' and p.evaluate("document.activeElement.name")=='pw'); h.close()
# 2 full helper flow, double tap
h=H(B); p=h.p; p.click('.cta [data-act=help]'); h.run(100); p.check('input[name=cat][value=laundry]',force=True); p.fill('#sheet input[name=pname]','  '); p.click('#sheet [type=submit]'); h.run(400); T("Blank name is refused",p.evaluate("!window.__D['people/me1']"))
p.fill('#sheet input[name=pname]','Bob <b>X</b>'); p.evaluate("()=>{const b=document.querySelector('#sheet [type=submit]');b.click();b.click()}"); h.run(500)
its=p.evaluate("window.__D['people/me1'].items"); T("Double tap saves once",len(its)==1); T("Name shown as plain text",p.evaluate("!document.querySelector('#main .who b, #main b.x')")); T("Success shown",'schedule' in p.inner_text('#sheet'))
p.click('#sheet [data-act=close] >> nth=-1'); p.click('[data-tab="mine"]'); h.run(100)
p.click('[data-act=cancel] >> nth=0'); h.run(50); p.click('[data-act=docancel]'); h.run(300); T("Cancel removes it",len(p.evaluate("window.__D['people/me1'].items"))==0); print(h.err); h.close()
# 3 offline never confirms
h=H(B); p=h.p; p.evaluate("window.__offline=true"); p.click('[data-act=claim] >> nth=0'); h.run(100); p.fill('#sheet input[name=pname]','Bob'); p.click('#sheet [type=submit]'); h.run(13000)
T("Offline sign-up is not confirmed","Not saved yet" in p.inner_text('#toast') and 'success' not in p.inner_html('#sheet')); h.close()
# 4 two people take the same meal / request within the same second
h=H(B); p=h.p; p.click('[data-tab=meals]'); h.run(100); p.click('[data-act=mealday][data-date="2026-12-29"]'); h.run(100); p.click('#sheet [data-act=meal]'); h.run(100)
p.fill('#sheet input[name=dish]','Chili'); p.fill('#sheet input[name=pname]','Bob')
p.evaluate("()=>{window.__D['people/u5']={name:'Zed',items:[{id:'z',kind:'meal',mealType:'dinner',dish:'Lasagna',date:'2026-12-29',start:'17:00',dur:30}]}}") # on server, not yet seen on this phone
p.click('#sheet [type=submit]'); h.run(600)
txt=p.inner_text('#sheet'); p.evaluate("document.querySelector('#sheet [data-act=close]').click()"); p.evaluate("document.querySelector('[data-act=mealday][data-date=\"2026-12-29\"]').click()"); h.run(100); s=p.inner_text('#sheet')
T("Two meals same night: both visible",'Lasagna' in s and 'Chili' in s,repr(s[:200])); h.close()
# 5 semicolon in calendar file
h=H(B); p=h.p; T("Calendar file escapes semicolons",p.evaluate(r"icsEsc('a;b')==='a\\;b'")); h.close()
# 6 arrival date not set: yesterday
h=H(B,data={"settings/main":{**SETT,"startDate":"","born":False},**ppl()}); p=h.p; T("Helpers don't see the date reminder",'arrival' not in p.inner_text('#banners')); h.close()
h=H(B,admin=True,data={"settings/main":{**SETT,"startDate":"","born":False},**ppl()}); p=h.p; T("Parents are reminded to set the date",'arrival' in p.inner_text('#banners')); p.click('[data-act=setdate]'); h.run(300); T("Reminder jumps to the date box",p.evaluate("document.activeElement.name")=='startDate')
p.check('form[data-form=settings] [name=born]',force=True); p.click('form[data-form=settings] [type=submit]'); h.run(300); T("Arrived without a birthday is caught",not p.evaluate("window.__D['settings/main'].born"))
p.fill('[name=startDate]','2026-12-22'); p.click('form[data-form=settings] [type=submit]'); h.run(400); T("Date saves, reminder goes",p.evaluate("window.__D['settings/main'].startDate")=='2026-12-22' and 'arrival' not in p.inner_text('#banners'))
p.fill('form[data-form=need] input[name=title]','Dishes'); p.select_option('form[data-form=need] select[name=repeat]','daily'); p.select_option('form[data-form=need] select[name=date]','2026-12-24'); p.select_option('form[data-form=need] select[name=until]','2026-12-30')
p.evaluate("()=>{window.__lag=60;document.querySelector('form[data-form=need] [type=submit]').click()}"); h.run(150); dis=p.evaluate("document.querySelector('form[data-form=need] [type=submit]').disabled"); p.evaluate("document.querySelector('form[data-form=need] [type=submit]').click()"); h.run(1500)
n=p.evaluate("Object.keys(window.__D).filter(k=>k.startsWith('needs/')).length"); T("Repeating request posts once each (7)",n==8 and dis,n); T("Request form clears after posting",p.input_value('form[data-form=need] input[name=title]')==''and not p.evaluate("document.querySelector('form[data-form=need] [type=submit]').disabled")); print(h.err); h.close()
# 7 bad date / meals off / past midnight
h=H(B,now="2026-12-24T23:59:30-05:00"); p=h.p; a=p.inner_text('.num b'); h.p.clock.run_for(120000); h.run(100); T("Day count rolls over at midnight",p.inner_text('.num b')!=a,a+'>'+p.inner_text('.num b')); h.close()
# 8 overflow + screens
import os; os.makedirs('/tmp/shots',exist_ok=True)
for w,hh in((320,640),(390,844),(1280,900)):
  h=H(B,admin=True,w=w,h=hh); p=h.p
  for t in("home","schedule","meals","mine","elena"):
    p.click(f'[data-tab={t}]'); h.run(400); o=p.evaluate("document.documentElement.scrollWidth-innerWidth"); T(f"{w}px {t} fits",o<=0,o); p.screenshot(path=f"/tmp/shots/{w}-{t}.jpg",type="jpeg",quality=60,full_page=(w==390))
  print(h.err); h.close()
