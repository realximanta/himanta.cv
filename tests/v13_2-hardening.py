"""Regression checks for the actual configured CSP and readable project text."""
from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
import argparse, base64, hashlib, json, os, re, subprocess, time, urllib.request
ROOT=Path(__file__).resolve().parents[1]
DIST=ROOT/'dist'
HEADERS={h['key']:h['value'] for h in json.loads((ROOT/'vercel.json').read_text())['headers'][0]['headers']}
CSP=HEADERS['Content-Security-Policy']

def digest(s):return "'sha256-"+base64.b64encode(hashlib.sha256(s.encode()).digest()).decode()+"'"
script_src=next(x for x in CSP.split(';') if x.strip().startswith('script-src '))
assert "'unsafe-inline'" not in script_src and "'unsafe-eval'" not in script_src
assert HEADERS['X-Frame-Options']=='DENY' and HEADERS['X-Content-Type-Options']=='nosniff'
assert HEADERS['Referrer-Policy']=='strict-origin-when-cross-origin'
assert 'camera=()' in HEADERS['Permissions-Policy'] and "frame-ancestors 'none'" in CSP
for f in DIST.rglob('*.html'):
    s=BeautifulSoup(f.read_text(),'html.parser')
    for script in s.find_all('script'):
        if not script.get('src'):assert digest(script.string or '') in script_src,(f,'missing script hash')
        else:assert script['src'].startswith('/assets/'),(f,script['src'])
    for a in s.select('.project-links a'):
        if a.find_parent(class_='project-info'):
            assert a.get('aria-label') and a.find_parent(class_='project-info').h3.get_text() in a['aria-label'],(f,a)
    for img in s.select('img[src^="https://"]'):
        from urllib.parse import urlsplit
        assert 'https://'+urlsplit(img['src']).netloc in CSP,(f,img['src'])
for path in ['index.html','hi/index.html']:
    portrait=BeautifulSoup((DIST/path).read_text(),'html.parser').select_one('.mast-photo img')
    assert portrait['width']=='661' and portrait['height']=='1021'
    assert '/assets/portrait-320.webp 320w' in portrait['srcset'] and '/assets/portrait.webp 661w' in portrait['srcset']
    assert portrait.get('sizes') and portrait['fetchpriority']=='high'
assert 0<(DIST/'assets/portrait-320.webp').stat().st_size<(DIST/'assets/portrait.webp').stat().st_size
assert "background:url('/assets/portrait-320.webp')" in (DIST/'assets/style.css').read_text()
print('PASS static CSP hashes, header policy, external image allowlist and contextual link labels',flush=True)

contrast_check=r'''() => {
  const parse=c=>c.match(/[\d.]+/g).slice(0,3).map(Number);
  const luminance=c=>parse(c).map(x=>x/255).map(x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4).reduce((s,v,i)=>s+v*[.2126,.7152,.0722][i],0);
  const bg=luminance(getComputedStyle(document.querySelector('.exhibition')).backgroundColor);
  const failures=[];
  document.querySelectorAll('.exhibition .showcase').forEach(card=>{
    card.classList.remove('entered');card.classList.add('waiting');
    const info=card.querySelector('.project-info');
    const verify=()=>{for(const t of info.querySelectorAll('h3,p,a')){
      const fg=luminance(getComputedStyle(t).color),ratio=(Math.max(fg,bg)+.05)/(Math.min(fg,bg)+.05);
      if(ratio<4.5||getComputedStyle(info).opacity!=='1'||getComputedStyle(t).opacity!=='1')failures.push([t.textContent,ratio,getComputedStyle(info).opacity]);
    }};
    verify();card.classList.remove('waiting');card.classList.add('entered');
    for(const a of info.getAnimations()){a.pause();a.currentTime=0;}verify();
    for(const a of info.getAnimations())a.finish();verify();
  });return failures;
}'''

def assertions(pg,theme):
    assert pg.locator('html').get_attribute('data-theme')==theme
    assert pg.locator('.portrait-motion').evaluate('e=>getComputedStyle(e).animationDuration')=='1.25s'
    assert pg.locator('.portrait-motion').evaluate('e=>getComputedStyle(e).animationName')=='cinema-flight'
    assert not pg.evaluate(contrast_check),'project text contrast regression'
    assert pg.evaluate("sessionStorage.getItem('hc-intro-seen')")=='1'
    pg.locator('#theme').select_option('dark' if theme=='light' else 'light')
    assert pg.locator('html').get_attribute('data-theme')==('dark' if theme=='light' else 'light')

parser=argparse.ArgumentParser();parser.add_argument('--offline',action='store_true');args=parser.parse_args()
server=None
try:
    if not args.offline:
        server=subprocess.Popen(['node','scripts/serve.mjs'],cwd=ROOT,env={**os.environ,'PORT':'4198'},stdout=subprocess.DEVNULL)
        for _ in range(50):
            try:
                with urllib.request.urlopen('http://127.0.0.1:4198/',timeout=.3) as response:
                    assert all(response.headers.get(k)==v for k,v in HEADERS.items());break
            except OSError:time.sleep(.1)
        else:raise RuntimeError('Preview server unavailable')
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path=os.getenv('CHROMIUM') or ('/usr/bin/chromium' if Path('/usr/bin/chromium').exists() else None),args=['--no-sandbox','--disable-dev-shm-usage'])
        for width,height in [(1440,900),(390,844),(320,740)]:
            for theme in ['light','dark']:
                ctx=b.new_context(viewport={'width':width,'height':height},color_scheme=theme,service_workers='block',reduced_motion='no-preference')
                ctx.route('https://**/*',lambda r:r.abort());pg=ctx.new_page();errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
                if args.offline:
                    # Only for the sandbox: inline the compiled external JS with an extra test hash.
                    # The original executable inline scripts use their unchanged production hashes.
                    s=BeautifulSoup((DIST/'index.html').read_text(),'html.parser');css=s.new_tag('style');css.string=(DIST/'assets/style.css').read_text();s.find('link',href='/assets/style.css').replace_with(css)
                    js=s.find('script',src='/assets/main.js');js.attrs={};js.string=(DIST/'assets/main.js').read_text();js.extract();s.body.append(js)
                    policy=CSP.replace(script_src,script_src+' '+digest(js.string));meta=s.new_tag('meta',attrs={'http-equiv':'Content-Security-Policy','content':policy});s.head.insert(0,meta)
                    pg.evaluate('''theme=>{for(const key of ['localStorage','sessionStorage']){const store=new Map();if(key==='localStorage')store.set('hc-theme',theme);Object.defineProperty(window,key,{configurable:true,value:{getItem:k=>store.get(k)||null,setItem:(k,v)=>store.set(k,v)}})}}''',theme)
                    pg.set_content(str(s),wait_until='domcontentloaded')
                else:
                    ctx.add_init_script(f"localStorage.setItem('hc-theme',{json.dumps(theme)})")
                    pg.goto('http://127.0.0.1:4198/',wait_until='domcontentloaded')
                assertions(pg,theme)
                # Check the browser blocks an inline script that lacks a matching hash.
                pg.evaluate("() => {const s=document.createElement('script');s.textContent='window.unauthorizedScriptRan=true';document.body.append(s)}")
                assert pg.evaluate('window.unauthorizedScriptRan!==true')
                if not args.offline:
                    pg.reload(wait_until='domcontentloaded');assert pg.locator('html').get_attribute('data-intro-seen')=='true'
                    assert pg.locator('.portrait-motion').evaluate('e=>getComputedStyle(e).animationName')=='none'
                    pg.goto('http://127.0.0.1:4198/about/');pg.locator('[data-poster]').first.click();assert pg.locator('#culture-dialog').evaluate('e=>e.open')
                    pg.keyboard.press('Escape');assert not pg.locator('#culture-dialog').evaluate('e=>e.open')
                assert not errors,errors;ctx.close();print('PASS',width,theme,'CSP, storage, animation, contrast, unauthorized script blocked',flush=True)
        b.close()
finally:
    if server:server.terminate();server.wait(timeout=5)
