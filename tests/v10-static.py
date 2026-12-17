from pathlib import Path
from bs4 import BeautifulSoup
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]/'dist'
files=list(ROOT.rglob('*.html'));assert len(files)==63,len(files)
indexed=set();canonicals=set();cases=0
for f in files:
 s=BeautifulSoup(f.read_text(),'html.parser');assert s.title and len(s.find_all('h1'))==1,f
 ids=[e['id'] for e in s.find_all(id=True)];assert len(ids)==len(set(ids)),f
 for tag,key in [('a','href'),('img','src'),('link','href'),('script','src')]:
  for el in s.find_all(tag):
   v=el.get(key,'').split('#')[0].split('?')[0]
   if v.startswith('/') and not v.startswith('//'):assert (ROOT/v.lstrip('/')).exists(),(f,v)
 for img in s.find_all('img'):assert img.has_attr('alt'),f
 if f.name=='offline.html':continue
 c=s.find('link',rel='canonical')['href'];assert c not in canonicals;canonicals.add(c)
 assert s.find('meta',attrs={'name':'description'})['content']
 if not s.find('meta',attrs={'name':'robots'})['content'].startswith('noindex'):indexed.add(c)
 if f.name!='404.html' and 'doomsday' not in f.relative_to(ROOT).parts:assert len(s.find_all('link',rel='alternate'))==3
 if s.select_one('.owner-story'):cases+=1
 if f.parent.name=='about':assert len(s.select('[data-poster]'))==7 and len(s.select('.culture-note'))==7
urls={e.text for e in ET.parse(ROOT/'sitemap.xml').findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')};assert urls==indexed and len(urls)==40;assert cases==22
assert '2009' not in (ROOT/'assets/main.js').read_text()
print(f'PASS: {len(files)} HTML files; {len(urls)} indexed URLs; {cases} case studies; links, metadata, privacy.')
# V11 location and credits regression checks, in both locales.
for lang, hometown, school in [('', 'Kaziranga, Assam, IN', 'JDSG College in Bokakhat'), ('hi/', 'काज़ीरंगा, असम, भारत', 'बोकाखात के JDSG कॉलेज')]:
 s=BeautifulSoup((ROOT/lang/'about/index.html').read_text(),'html.parser')
 where=next(el for el in s.select('section') if el.select_one('p.eyebrow') and el.select_one('p.eyebrow').get_text().startswith('04 / '))
 assert hometown in where.h2.get_text() and school in where.get_text(),lang
 credits=s.select_one('.culture-sources').get_text()
 assert 'Breaking Bad' not in credits and 'Better Call Saul' not in credits,lang
 assert s.select_one('[data-poster="breaking-bad"] img') and s.select_one('[data-poster="better-call-saul"] img'),lang
print('PASS: V11 bilingual hometown and study location, two credit rows removed, seven posters preserved.')

# Standalone, English-only film page must not affect the portfolio sitemap.
film=BeautifulSoup((ROOT/'doomsday/index.html').read_text(),'html.parser')
assert film.select_one('h1') and film.select_one('figure img')['src']==film.select_one('meta[property="og:image"]')['content']
assert film.select_one('meta[name="twitter:image"]')['content']==film.select_one('meta[property="og:image"]')['content']
assert film.select_one('a.download')['href']=='https://movies.disney.com/avengers-doomsday'
assert film.select_one('meta[name="robots"]')['content'].startswith('noindex')
assert 'https://himanta.cv/doomsday/' not in urls
assert 'All rights reserved' in film.get_text()
assert not film.find_all('script')
print('PASS standalone film page, official preview, outbound link, rights and noindex.')

# Standalone film legal pages remain out of the CV sitemap.
for slug in ['privacy','terms']:
    path='/doomsday/'+slug+'/'
    doc=BeautifulSoup((ROOT/path.lstrip('/')/'index.html').read_text(),'html.parser')
    assert film.select_one('a[href="'+path+'"]')
    assert doc.select_one('a[href="/doomsday/"]')
    assert doc.select_one('meta[name="robots"]')['content'].startswith('noindex')
    assert 'https://himanta.cv'+path not in urls
    assert not doc.find_all('script')
    assert doc.select_one('a[href="/contact/"]')
for doc in [film]+[BeautifulSoup((ROOT/'doomsday'/slug/'index.html').read_text(),'html.parser') for slug in ['privacy','terms']]:
    assert not any('watchdoomsdaybot' in a.get('href','') for a in doc.find_all('a'))
print('PASS Doomsday legal pages and authorized film destination.')
