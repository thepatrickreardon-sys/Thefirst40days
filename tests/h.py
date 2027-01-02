import json, os
from playwright.sync_api import sync_playwright
SETT={"startDate":"2026-12-20","born":True,"family":"Test family","meals":{"enabled":True,"types":["dinner"],"every":1}}
def ppl(): return {"people/u2":{"name":"Aunt Test","items":[{"id":"a1","kind":"help","cat":"talulah","title":"Park","date":"2026-12-26","start":"10:00","dur":120},{"id":"a2","kind":"meal","mealType":"dinner","dish":"Soup","date":"2026-12-27","start":"17:00","dur":30}]},
 "needs/n1":{"cat":"laundry","title":"Fold towels","date":"2026-12-28","start":"10:00","dur":60,"spots":1,"priority":True,"note":"Basket; upstairs, left"}}
class H:
  def __init__(s,base,admin=False,data=None,w=390,h=844,now="2026-12-24T10:00:00-05:00",path="index.html",stay=False):
    s.pw=sync_playwright().start(); s.b=s.pw.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    s.c=s.b.new_context(viewport={"width":w,"height":h},timezone_id="America/New_York",has_touch=w<700,service_workers="block")
    d={"settings/main":SETT,**ppl()} if data is None else data
    s.c.add_init_script("if(window.parent===window)window.__CFG=%s;"%json.dumps({"admin":admin,"data":d})); s.c.add_init_script(path=__import__("os").path.dirname(__import__("os").path.abspath(__file__))+"/stub.js")
    s.c.route("**/*",lambda r:r.continue_() if "127.0.0.1" in r.request.url or r.request.url.startswith(("data:","blob:","about:")) else r.abort())
    s.p=s.c.new_page(); s.p.set_default_timeout(6000); s.err=[]; s.p.on("pageerror",lambda e:s.err.append(str(e)[:300]))
    if now: s.p.clock.install(time=now)
    s.p.goto(base+path); s.run(600)
    if admin and not stay: s.p.evaluate("F40.close()"); s.run(100)  # Family opens first for Elena and Patrick
  def run(s,ms):
    s.p.clock.run_for(ms); s.p.wait_for_timeout(60)
  def close(s): s.b.close(); s.pw.stop()
