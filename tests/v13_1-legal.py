"""Legal navigation and introduction storage regression checks using local build responses."""
from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright
import os, mimetypes
ROOT=Path(__file__).resolve().parents[1]/'dist'
BASE='https://himanta.test'
for file in ROOT.rglob('*.html'):
    if file.name=='offline.html' or 'doomsday' in file.relative_to(ROOT).parts: continue
    s=BeautifulSoup(file.read_text(),'html.parser'); prefix='/hi' if s.html['lang']=='hi' else ''
    links={a['href'] for a in s.select('.footer-legal a')}
    assert links=={prefix+'/privacy/',prefix+'/terms/',prefix+'/about/#artwork-credits'},file
    assert len(s.select('#nav a'))==7,file
for prefix in ['','hi/']:
    for page in ['privacy','terms']:
        s=BeautifulSoup((ROOT/prefix/page/'index.html').read_text(),'html.parser')
        assert len(s.select('.legal-section'))==8
        assert s.select_one('.footer-legal a[aria-current=page]')
        assert s.select_one('.lang-switch')['href']==('/' if prefix else '/hi/')+page+'/'
        if page=='privacy':assert all(k in s.main.get_text() for k in ['hc-theme','hc-intro-seen','sessionStorage','localStorage','Vercel'])
print('PASS: localized legal pages, footer links, main navigation, language switch, storage disclosures',flush=True)
def respond(route):
    url=urlsplit(route.request.url)
    if url.netloc!='himanta.test':return route.abort()
    file=ROOT/url.path.lstrip('/')
    if file.is_dir():file=file/'index.html'
    if not file.is_file():return route.fulfill(status=404,body='Not found')
    route.fulfill(status=200,content_type=mimetypes.guess_type(file)[0] or 'application/octet-stream',body=file.read_bytes())
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage'])
    for width,height in [(1440,900),(390,844),(320,740)]:
        ctx=b.new_context(viewport={'width':width,'height':height},service_workers='block',reduced_motion='no-preference')
        ctx.route('**/*',respond)
        pg=ctx.new_page();pg.set_default_timeout(5000)
        errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
        pg.goto(BASE+'/');assert pg.locator('html').get_attribute('data-intro-seen') is None
        assert pg.evaluate("sessionStorage.getItem('hc-intro-seen')")=='1'
        duration=pg.locator('.portrait-motion').evaluate("e=>getComputedStyle(e).animationDuration")
        assert duration=='1.25s',duration
        assert pg.locator('.portrait-motion').evaluate("e=>getComputedStyle(e).animationName")=='cinema-flight'
        pg.reload();assert pg.locator('html').get_attribute('data-intro-seen')=='true'
        assert pg.locator('.portrait-motion').evaluate("e=>getComputedStyle(e).animationName")=='none'
        for lang in ['','hi/']:
            for page in ['privacy','terms']:
                pg.goto(BASE+'/'+lang+page+'/');pg.wait_for_timeout(700)
                assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(width,lang,page,pg.evaluate('document.documentElement.scrollWidth'))
                assert pg.locator('.footer-legal a[aria-current=page]').count()==1
                assert pg.locator('.legal-section').count()==8
                if width==1440 and not lang and page=='privacy' and os.getenv('SCREENSHOTS'):pg.screenshot(path=str(Path(os.environ['SCREENSHOTS'])/'privacy.png'))
                pg.locator('#theme').select_option('dark');assert pg.locator('html').get_attribute('data-theme')=='dark'
        pg.goto(BASE+'/hi/');assert pg.locator('html').get_attribute('data-intro-seen')=='true'
        pg.evaluate("sessionStorage.removeItem('hc-intro-seen')");pg.reload();assert pg.locator('html').get_attribute('data-intro-seen') is None
        assert not errors,errors
        ctx.close();print('PASS',width,'legal layout, first visit, refresh, return, reset, theme',flush=True)
    ctx=b.new_context(reduced_motion='reduce',service_workers='block');ctx.route('**/*',respond);pg=ctx.new_page();pg.goto(BASE+'/');assert pg.locator('.portrait-motion').evaluate("e=>getComputedStyle(e).animationName")=='none';assert pg.evaluate("sessionStorage.getItem('hc-intro-seen')") is None;ctx.close();b.close()
    print('PASS reduced motion',flush=True)
