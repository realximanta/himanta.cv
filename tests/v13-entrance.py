"""Regression: V8 entrance plays on direct visits, refresh and Home navigation."""
from pathlib import Path
import os, subprocess, urllib.request, time
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
BASE='http://127.0.0.1:4197'
server=subprocess.Popen(['node','scripts/serve.mjs'],cwd=ROOT,env={**os.environ,'PORT':'4197'},stdout=subprocess.DEVNULL)
try:
 for _ in range(40):
  try: urllib.request.urlopen(BASE,timeout=.3);break
  except OSError: time.sleep(.1)
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage'])
  for w,h in [(1440,900),(390,844)]:
   ctx=b.new_context(viewport={'width':w,'height':h},reduced_motion='no-preference');ctx.route('https://**/*',lambda r:r.abort())
   # Simulate an existing V12 session. It must no longer suppress the entrance.
   ctx.add_init_script("try{sessionStorage.setItem('hc-intro-seen','1')}catch{};window.flightStarts=0;document.addEventListener('animationstart',e=>{if(e.animationName==='cinema-flight')window.flightStarts++})")
   pg=ctx.new_page();pg.set_default_timeout(4000)
   pg.goto(BASE,wait_until='domcontentloaded',timeout=5000)
   for phase in ['initial','reload']:
    if phase=='reload':pg.reload(wait_until='domcontentloaded')
    pg.wait_for_function('window.flightStarts>0')
    result=pg.locator('.portrait-motion').evaluate('''e=>{const a=e.getAnimations().find(a=>a.animationName==='cinema-flight');if(!a)return null;a.pause();a.currentTime=0;const start=e.getBoundingClientRect();a.currentTime=1250;const end=e.getBoundingClientRect();const duration=a.effect.getTiming().duration;a.finish();return {duration,dx:end.x-start.x,dy:end.y-start.y}}''')
    assert result and result['duration']==1250 and result['dx']>30 and result['dy']<0,(phase,w,result)
    assert pg.locator('html').get_attribute('data-intro-seen') is None
    print('PASS',w,phase,result,flush=True)
   if w<700: pg.locator('#menu-toggle').click()
   pg.locator('#nav a[href="/work/"]').click();pg.wait_for_url('**/work/');pg.wait_for_timeout(850)
   pg.locator('.brand').click();pg.wait_for_url(BASE+'/');pg.wait_for_function('window.flightStarts>0');pg.wait_for_function('!document.documentElement.hasAttribute("data-route-arrival")')
   print('PASS',w,'return home',flush=True);ctx.close()
  pg=b.new_page(reduced_motion='reduce');pg.goto(BASE,wait_until='domcontentloaded');assert pg.locator('.portrait-motion').evaluate('e=>getComputedStyle(e).animationName')=='none';print('PASS reduced motion',flush=True);b.close()
finally:
 server.terminate();server.wait(timeout=5)
