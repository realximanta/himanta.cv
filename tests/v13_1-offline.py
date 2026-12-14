"""Offline browser checks; storage is simulated because about:blank has no origin storage."""
from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
import os
ROOT=Path(__file__).resolve().parents[1]/'dist'
def load(pg,path,seen=False,blocked=False):
 s=BeautifulSoup((ROOT/path/'index.html').read_text(),'html.parser')
 style=s.new_tag('style');style.string=(ROOT/'assets/style.css').read_text();s.find('link',href='/assets/style.css').replace_with(style)
 script=s.new_tag('script');script.string="window.fakeSession="+('"1"' if seen else 'null')+";Object.defineProperty(window,'sessionStorage',{configurable:true,value:{getItem(){"+('throw Error("blocked");' if blocked else 'return window.fakeSession;')+"},setItem(k,v){window.fakeSession=v;}}});";s.head.insert(0,script)
 js=s.find('script',src='/assets/main.js');js.attrs={};js.string='(()=>{'+(ROOT/'assets/main.js').read_text()+'})()';js.extract();s.body.append(js)
 for i in s.find_all('img'):i['src']='data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7'
 pg.set_content(str(s),wait_until='load');pg.evaluate("document.querySelectorAll('.waiting').forEach(e=>e.classList.remove('waiting'))")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740)]:
  ctx=b.new_context(viewport={'width':w,'height':h},color_scheme='dark');pg=ctx.new_page()
  load(pg,Path(''));assert pg.evaluate('fakeSession')=='1';assert pg.locator('.portrait-motion').evaluate('e=>getComputedStyle(e).animationDuration')=='1.25s'
  assert pg.locator('.portrait-motion').evaluate('e=>getComputedStyle(e).animationName')=='cinema-flight';pg.close();pg=ctx.new_page()
  load(pg,Path(''),seen=True);assert pg.locator('html').get_attribute('data-intro-seen')=='true';assert pg.locator('.portrait-motion').evaluate('e=>getComputedStyle(e).animationName')=='none';pg.close()
  for lang in ['','hi/']:
   for path in ['privacy','terms']:
    pg=ctx.new_page();load(pg,Path(lang+path));assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(w,lang,path,pg.evaluate('document.documentElement.scrollWidth'))
    assert pg.locator('.legal-section').count()==8
    if w==1440 and lang=='' and path=='privacy' and os.getenv('SCREENSHOTS'):pg.screenshot(path=str(Path(os.environ['SCREENSHOTS'])/'privacy.png'))
    pg.close()
  pg=ctx.new_page();load(pg,Path(''),blocked=True);assert pg.locator('.portrait-motion').evaluate('e=>getComputedStyle(e).animationName')=='cinema-flight';ctx.close();print('PASS',w,'legal layout and simulated sessionStorage first, repeat and blocked storage',flush=True)
 pg=b.new_page(reduced_motion='reduce');load(pg,Path(''));assert pg.evaluate('fakeSession') is None;assert pg.locator('.portrait-motion').evaluate('e=>getComputedStyle(e).animationName')=='none';b.close();print('PASS reduced motion',flush=True)
