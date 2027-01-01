from f import *
h=openfam(); f=h.f; p=h.p
def D(c): return p.evaluate("c=>Object.entries(window.__D).filter(([k])=>k.startsWith('family/main/'+c+'/')&&!k.includes('/_')).map(([k,v])=>v)",c)
go(f,'baby'); h.run(500); f.click('text=Wet >> nth=0'); h.run(500); T("Diaper log saves",len(D('blog'))>=1,len(D('blog')))
go(f,'today'); h.run(500); f.locator('text=/I.ll take it/i').first.click(); h.run(800); o=D('occ'); T("Taking a plan saves the owner",any(x.get('owner')=='p_elena' for x in o),o)
go(f,'tasks'); h.run(400); i=f.locator('#view input[type=text],#view input:not([type])').first; i.fill('Half typed task'); f.evaluate("document.activeElement.blur()")
p.evaluate("()=>{window.__D['family/main/tasks/t9']={t:'From the other phone',done:false};window.__fire('family/main/tasks/t9')}"); h.run(600)
T("Half-typed task survives the other phone's update",i.input_value()=='Half typed task')
f.locator('#view button:has-text("Add")').first.click(); h.run(700); T("Task saves",any(x['t']=='Half typed task' for x in D('tasks'))); T("Other phone's task shows after saving",'From the other phone' in f.inner_text('#view')); T("Box clears",f.locator('#view input[type=text],#view input:not([type])').first.input_value()=='')
print(h.err); h.close()
# pinned to-do list on the home screen (made-up items)
N=R+'notes/n1'; note={"title":"To-do list","pinned":True,"folder":"Inbox","links":[],"created":1,"upd":1,"by":"p_elena","body":'<ul class="cl"><li>Wash bottles</li><li data-c="">Order wipes</li><li>Call the pediatrician</li></ul>'}
for w in (390,320):
  h=openfam(w,data={**FD,N:note,R+'notes/n2':{**note,"title":"Private idea","body":"Not a list"}}); f=h.f; p=h.p
  body=lambda: p.evaluate("k=>window.__D[k].body",N)
  T(f"{w}px pinned list is first on home",f.evaluate("document.querySelector('#view').firstElementChild.matches('.ptodo')") and f.locator('.ptodo').count()==1)
  T(f"{w}px home fits",f.evaluate("document.documentElement.scrollWidth-innerWidth")<=0)
  p.screenshot(path=f"/tmp/shots/pinned-{w}.png")
  f.fill('[data-form=qmeal] input','Half typed dinner'); f.click('.ptr:has-text("Wash bottles")'); h.run(500)
  T(f"{w}px tick saves",'<li data-c="">Wash bottles' in body(),body()); T(f"{w}px tick keeps other typing",f.input_value('[data-form=qmeal] input')=='Half typed dinner')
  f.fill('[data-form=qmeal] input',''); f.click('.toast button'); h.run(500); T(f"{w}px undo works",'<li>Wash bottles' in body(),body())
  f.fill('[data-form=ptodo] input','buy milk, fold laundry'); f.click('[data-form=ptodo] button'); h.run(500)
  T(f"{w}px adding splits and saves",'<li>Buy milk</li><li>Fold laundry</li>' in body() and f.locator('.ptr').count()==4,body())
  f.click('text=Show 1 done'); h.run(200); T(f"{w}px done items open",f.locator('.ptr.on').count()==1)
  T(f"{w}px no errors",not h.err,h.err); h.close()
h=openfam(data={**FD,N:{**note,"pinned":False}}); f=h.f; f.click('.ptodo [data-act=npin]'); h.run(500); T("Unpinned list can be pinned from home",h.p.evaluate("k=>window.__D[k].pinned",N) and f.locator('.ptr').count()==2); h.close()
h=openfam(data={**FD,N:{**note,"body":"wash car<br>call mom"}}); f=h.f; T("Plain lines show as to-dos",f.locator('.ptr').count()==2); f.click('.ptr >> nth=0'); h.run(500); T("Plain line ticks",'data-c' in h.p.evaluate("k=>window.__D[k].body",N)); h.close()
# helper can't get in
h=H(B); T("Helper has no Family or Elena tab",h.p.locator('[data-tab=family],[data-tab=elena]').count()==0); h.p.evaluate("openFamily()"); T("Helper can't force it open",h.p.evaluate("document.querySelector('#familyWrap').hidden")); h.p.goto(B+'family.html'); h.run(800); T("Opening family.html directly shows a locked page",'just for Elena and Patrick' in h.p.inner_text('body')); h.close()
