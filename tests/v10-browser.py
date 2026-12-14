from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
import os,base64,mimetypes
ROOT=Path(__file__).resolve().parents[1]/'dist';OUT=Path(os.getenv('SCREENSHOTS','/tmp/v10-screens'));OUT.mkdir(parents=True,exist_ok=True)
def load(pg,path):
 s=BeautifulSoup((ROOT/path/'index.html').read_text(),'html.parser');style=s.new_tag('style');style.string=(ROOT/'assets/style.css').read_text();s.find('link',href='/assets/style.css').replace_with(style)
 for img in s.find_all('img'):
  if img['src'].startswith('/'):
   f=ROOT/img['src'].lstrip('/');img['src']='data:'+mimetypes.guess_type(f)[0]+';base64,'+base64.b64encode(f.read_bytes()).decode()
  img['loading']='eager'
 script=s.find('script',src='/assets/main.js');script.attrs={};script.string='(()=>{'+(ROOT/'assets/main.js').read_text()+'})()';script.extract();s.body.append(script)
 pg.set_content(str(s),wait_until='load');pg.evaluate("document.querySelectorAll('.waiting').forEach(e=>e.classList.remove('waiting'))")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage'])
 for w,h,motion in [(1440,900,'no-preference'),(390,844,'no-preference'),(320,740,'reduce')]:
  pg=b.new_page(viewport={'width':w,'height':h},reduced_motion=motion,color_scheme='dark');pg.set_default_timeout(4000);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.route('https://**/*',lambda r:r.abort())
  for lang in ['','hi/']:
   for path in ['','about','work','journey','journal','cv','contact','work/daymark']:
    load(pg,lang+path);assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(w,lang,path,pg.evaluate('document.documentElement.scrollWidth'))
    if path=='':
     pg.wait_for_timeout(1250 if motion=='no-preference' else 20)
     if not lang and w in (1440,390):pg.screenshot(path=str(OUT/f'home-{w}.png'))
     if w<700:
      pg.locator('#menu-toggle').click();assert pg.locator('#menu-toggle').get_attribute('aria-expanded')=='true';pg.keyboard.press('Escape');assert pg.locator('#menu-toggle').get_attribute('aria-expanded')=='false'
    if path=='about':
     for i in range(7):
      trigger=pg.locator('[data-poster]').nth(i);trigger.focus();pg.keyboard.press('Enter');assert pg.locator('#culture-dialog').evaluate('e=>e.open');assert pg.locator('.dialog-notes').inner_text().strip()
      if i==0 and not lang and w in (1440,390):pg.wait_for_timeout(350);pg.screenshot(path=str(OUT/f'culture-dialog-{w}.png'))
      pg.keyboard.press('Escape');pg.wait_for_function('!document.querySelector("#culture-dialog").open');pg.wait_for_timeout(30);assert trigger.evaluate('e=>document.activeElement===e')
     pg.evaluate('window.scrollTo(0,document.body.scrollHeight/2)');pg.wait_for_timeout(450);pg.locator('.section-toggle').click();assert pg.locator('.section-toggle').get_attribute('aria-expanded')=='true';assert pg.locator('#section-links a[aria-current=location]').count()==1;pg.keyboard.press('Escape')
    if path=='work':pg.locator('[data-filter]').nth(1).click();assert pg.locator('[data-filter]').nth(1).get_attribute('aria-pressed')=='true'
    if path=='work/daymark':pg.locator('#view-art').click();assert pg.locator('#art-dialog').evaluate('e=>e.open');pg.keyboard.press('Escape');assert not pg.locator('#art-dialog').evaluate('e=>e.open')
    if path=='contact':pg.locator('#theme').select_option('light');assert pg.locator('meta[name=theme-color]').get_attribute('content')=='#f7f6f2';pg.locator('#theme').select_option('dark')
   assert not errors,errors
  pg.close();print('PASS',w,motion,'both languages; eight routes; seven keyboard dialogs; navigator, filters, lightbox, themes',flush=True)
 b.close()
