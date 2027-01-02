# Tapping a day opens it over the calendar; sign-ups and requests can be edited or deleted there. Made-up data only.
from f import *
P2={"name":"Aunt Test","items":[{"id":"a1","kind":"help","cat":"talulah","title":"Park","date":"2026-12-26","start":"10:00","dur":120},{"id":"a2","kind":"meal","mealType":"dinner","dish":"Soup","date":"2026-12-26","start":"17:00","dur":30},{"id":"a3","kind":"help","cat":"laundry","title":"Towels","date":"2026-12-27","start":"09:00","dur":60}]}
data={**FD,"people/u2":P2,"needs/n2":{"cat":"laundry","title":"Fold towels","date":"2026-12-26","start":"13:00","dur":60,"spots":1,"priority":True},
 R+"misc/seen_adm":{"ty":"seen","at":1,"items":{"a1":["Aunt Test","Park","2026-12-26","10:00",120],"a2":["Aunt Test","Dinner: Soup","2026-12-26","17:00",30],"a3":["Aunt Test","Towels","2026-12-27","09:00",60]}}}
for w,hh in((390,844),(320,640),(1280,900)):
  h=openfam(w,hh,data=data); p=h.p; f=h.f; tap=lambda q:(p.click(q),h.run(700)); items=lambda:{i['id']:i for i in p.evaluate("window.__D['people/u2'].items")}
  row=lambda t:(f.click(f'.sh .row:has-text("{t}")'),h.run(300)); go(f,'week'); h.run(300)
  f.locator('[data-calendar=pick][data-date="2026-12-26"]').scroll_into_view_if_needed(); f.evaluate("scrollBy(0,140)"); h.run(200); y=f.evaluate("scrollY"); f.click('[data-calendar=pick][data-date="2026-12-26"]'); h.run(400)
  box=f.evaluate("(()=>{const r=document.querySelector('.sh').getBoundingClientRect(),s=document.querySelector('.sh .row').getBoundingClientRect(),b=document.querySelector('.dayacts .save').getBoundingClientRect();return[r.left>=0&&r.right<=innerWidth,s.top>=0&&s.bottom<=innerHeight,b.top>=0&&b.bottom<=innerHeight,document.querySelector('.sh').scrollWidth<=document.querySelector('.sh').clientWidth]})()")
  T(f"{w}px day opens on screen, no scrolling",all(box) and abs(f.evaluate("scrollY")-y)<2 and all(x in f.inner_text('.sh') for x in('Park','Soup','Fold towels')),(box,y,f.evaluate("scrollY"))); p.wait_for_timeout(300); p.screenshot(path=f"/tmp/shots/day-{w}.png")
  row('Park'); p.wait_for_timeout(300); p.screenshot(path=f"/tmp/shots/day-item-{w}.png"); f.click('[data-help=change]'); h.run(300)
  T(f"{w}px edit opens filled in, name locked",p.input_value('#sheet [name=title]')=='Park' and p.input_value('#sheet [name=pname]')=='Aunt Test' and p.locator('#sheet [name=pname][readonly]').count()==1)
  p.select_option('#sheet [name=start]','14:30'); tap('#sheet [type=submit]'); I=items()
  T(f"{w}px edit changes only that one",I['a1']['start']=='14:30' and len(I)==3 and {k:I[k] for k in('a2','a3')}=={i['id']:i for i in P2['items'][1:]},I); tap('#sheet [data-act=close]')
  T(f"{w}px back on the day, updated",'2:30' in f.inner_text('.sh')); T(f"{w}px your own edit isn't news",not p.evaluate("F40.news()"))
  row('Soup'); f.click('[data-help=change]'); h.run(300); p.fill('#sheet [name=dish]','Chili'); tap('#sheet [type=submit]'); I=items(); T(f"{w}px meal edits too",I['a2']['dish']=='Chili' and len(I)==3,I); tap('#sheet [data-act=close]')
  row('Park'); f.click('[data-help=remove]'); h.run(300); T(f"{w}px delete asks first",'Park' in p.inner_text('#sheet') and len(items())==3); tap('#sheet [data-act=close]'); T(f"{w}px Keep keeps it",len(items())==3)
  row('Park'); f.click('[data-help=remove]'); h.run(300); tap('#sheet [data-act=dormitem]'); T(f"{w}px delete removes only that one",set(items())=={'a2','a3'}); h.run(500); T(f"{w}px gone from the day",'Park' not in f.inner_text('.sh')); T(f"{w}px your own delete isn't news",not p.evaluate("F40.news()"),p.evaluate("F40.news()"))
  row('Fold towels'); f.click('[data-help=changeneed]'); h.run(300); p.fill('#sheet [name=title]','Fold sheets'); tap('#sheet [type=submit]'); n=p.evaluate("window.__D['needs/n2']"); T(f"{w}px request edits, star kept",n['title']=='Fold sheets' and n['priority'] and n['spots']==1,n); h.run(300)
  row('Fold sheets'); f.click('[data-help=removeneed]'); h.run(300); tap('#sheet [data-act=dodelneed]'); T(f"{w}px request deletes",not p.evaluate("'needs/n2' in window.__D"))
  # a plan from Family, added and deleted from the day
  f.click('.dayacts [data-act=newev]'); h.run(200); T(f"{w}px Add plan uses that day",f.input_value('[data-form=ev] [name=date]')=='2026-12-26'); f.click('.scrim:last-child [data-act=close]'); h.run(200)
  f.click('.sh [data-act=close]'); h.run(300); T(f"{w}px closes back to the calendar",f.locator('.sh').count()==0 and f.locator('.month-grid').count()==1)
  # removed on another phone while the form is open
  f.click('[data-calendar=pick][data-date="2026-12-27"]'); h.run(300); row('Towels'); f.click('[data-help=change]'); h.run(200)
  p.evaluate("()=>{const d=window.__D['people/u2'];d.items=d.items.filter(i=>i.id!=='a3')}"); tap('#sheet [type=submit]'); T(f"{w}px won't bring back a removed one",'already removed' in p.inner_text('#toast') and set(items())=={'a2'},items())
  T(f"{w}px day pop-up: no errors",not h.err,h.err); h.close()
# offline, a delete is never claimed
h=openfam(data=data); p=h.p; f=h.f; go(f,'week'); h.run(300); f.click('[data-calendar=pick][data-date="2026-12-26"]'); h.run(300); f.click('.sh .row:has-text("Park")'); h.run(300); f.click('[data-help=remove]'); h.run(300); p.evaluate("window.__offline=true"); p.click('#sheet [data-act=dormitem]'); h.run(13000)
T("Offline: delete isn't confirmed",'Not saved yet' in p.inner_text('#toast') and p.locator('#sheet [data-act=dormitem]:enabled').count()==1); h.close()
