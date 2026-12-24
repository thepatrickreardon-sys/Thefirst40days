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
# helper can't get in
h=H(B); T("Helper has no Family or Elena tab",h.p.locator('[data-tab=family],[data-tab=elena]').count()==0); h.p.evaluate("openFamily()"); T("Helper can't force it open",h.p.evaluate("document.querySelector('#familyWrap').hidden")); h.p.goto(B+'family.html'); h.run(800); T("Opening family.html directly shows a locked page",'just for Elena and Patrick' in h.p.inner_text('body')); h.close()
