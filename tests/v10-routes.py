"""Real HTTP cross-document navigation, no inlined document or mock router."""
from pathlib import Path
import subprocess, os, time, urllib.request
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
BASE='http://127.0.0.1:4193'
server=subprocess.Popen(['node','scripts/serve.mjs'],cwd=ROOT,env={**os.environ,'PORT':'4193'},stdout=subprocess.DEVNULL)
try:
 for _ in range(40):
  try: urllib.request.urlopen(BASE,timeout=.3);break
  except OSError: time.sleep(.1)
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path=os.getenv('CHROMIUM') or ('/usr/bin/chromium' if Path('/usr/bin/chromium').exists() else None),args=['--no-sandbox','--disable-dev-shm-usage'])
  for width,height,motion in [(1440,900,'no-preference'),(390,844,'no-preference'),(320,740,'reduce')]:
   ctx=b.new_context(viewport={'width':width,'height':height},reduced_motion=motion)
   ctx.route('https://**/*',lambda r:r.abort())
   ctx.add_init_script('''window.routeEvents=[]; addEventListener('pagereveal',e=>{window.routeEvents.push(!!e.viewTransition);});''')
   pg=ctx.new_page();errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
   pg.goto(BASE);pg.wait_for_timeout(1400 if motion=='no-preference' else 50)
   if width<700: pg.locator('#menu-toggle').click()
   pg.locator('#nav a[href="/work/"]').click();pg.wait_for_url('**/work/');pg.wait_for_function('routeEvents.length>0')
   print(width,motion,'native events',pg.evaluate('routeEvents'), 'root',pg.locator('html').get_attribute('data-route-native'),flush=True)
   if motion=='no-preference':
    assert pg.evaluate('routeEvents.includes(true)'),'cross-document transition not activated'
    assert pg.locator('html').get_attribute('data-route-arrival')=='true'
    # On supported Chromium the named pseudo-element animation is genuinely running.
    names=pg.evaluate('document.getAnimations().map(a=>a.animationName)')
    print('animations',names,flush=True)
    assert 'route-arrive' in names,names
    pg.wait_for_function('!document.documentElement.hasAttribute("data-route-native")')
   else: assert pg.locator('html').get_attribute('data-route-arrival') is None
   assert pg.locator('#nav a[aria-current=page]').get_attribute('href')=='/work/'
   pg.locator('[data-filter]').nth(1).click();assert pg.locator('[data-filter]').nth(1).get_attribute('aria-pressed')=='true'
   pg.go_back();pg.wait_for_url(BASE+'/');pg.wait_for_timeout(900 if motion=='no-preference' else 50)
   pg.go_forward();pg.wait_for_url('**/work/');pg.wait_for_timeout(900 if motion=='no-preference' else 50)
   pg.locator('.lang-switch').click();pg.wait_for_url('**/hi/work/');pg.wait_for_timeout(900 if motion=='no-preference' else 50)
   assert pg.locator('html').get_attribute('lang')=='hi'
   assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
   pg.locator('#theme').select_option('dark');assert pg.locator('html').get_attribute('data-theme')=='dark'
   assert not errors,errors
   ctx.close();print('PASS',width,motion,flush=True)
  # Native CSS disabled: exercise the WAAPI arrival fallback on actual navigation.
  ctx=b.new_context();ctx.route('https://**/*',lambda r:r.abort())
  def css_without_native(route):
   css=(ROOT/'dist/assets/style.css').read_text().replace('@view-transition { navigation: auto; }','@view-transition { navigation: none; }')
   route.fulfill(status=200,content_type='text/css',body=css)
  ctx.route('**/assets/style.css',css_without_native)
  pg=ctx.new_page();pg.goto(BASE);pg.locator('#nav a[href="/work/"]').click();pg.wait_for_url('**/work/')
  pg.wait_for_function('document.documentElement.hasAttribute("data-route-fallback")');assert pg.locator('main').evaluate('e=>e.getAnimations().length')>0
  pg.wait_for_function('!document.documentElement.hasAttribute("data-route-fallback")');assert pg.locator('main').evaluate('e=>getComputedStyle(e).transform')=='none';ctx.close();print('PASS WAAPI fallback',flush=True)
  b.close()
finally:
 server.terminate();server.wait(timeout=5)
