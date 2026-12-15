const $=<T extends HTMLElement=HTMLElement>(q:string)=>document.querySelector<T>(q);
const hi=document.documentElement.lang==='hi';
document.documentElement.classList.add('js-enabled');
const menu=$<HTMLButtonElement>('#menu-toggle'),nav=$('#nav');
menu?.addEventListener('click',()=>{const open=menu.getAttribute('aria-expanded')==='true';menu.setAttribute('aria-expanded',String(!open));nav?.classList.toggle('open',!open);});
const theme=$<HTMLSelectElement>('#theme');
function updateThemeColor(){const dark=document.documentElement.dataset.theme==='dark'||(!document.documentElement.dataset.theme&&matchMedia('(prefers-color-scheme: dark)').matches);document.querySelector('meta[name=theme-color]')?.setAttribute('content',dark?'#15191e':'#f7f6f2');}
function applyTheme(value:string){if(value==='light'||value==='dark')document.documentElement.dataset.theme=value;else delete document.documentElement.dataset.theme;try{localStorage.setItem('hc-theme',value)}catch{}updateThemeColor();}
updateThemeColor();matchMedia('(prefers-color-scheme: dark)').addEventListener('change',updateThemeColor);
if(theme){theme.value=document.documentElement.dataset.theme||'system';theme.addEventListener('change',()=>applyTheme(theme.value));}
$('#print-cv')?.addEventListener('click',()=>window.print());
$('#copy-email')?.addEventListener('click',async()=>{const status=$('#copy-status');try{await navigator.clipboard.writeText('iximanta@gmail.com');if(status)status.textContent=hi?'ईमेल कॉपी हुआ।':'Email copied.';}catch{if(status)status.textContent='iximanta@gmail.com';}});
const filters=[...document.querySelectorAll<HTMLButtonElement>('[data-filter]')];
filters.forEach(b=>b.addEventListener('click',()=>{filters.forEach(x=>{x.classList.toggle('active',x===b);x.setAttribute('aria-pressed',String(x===b));});let count=0;document.querySelectorAll<HTMLElement>('#projects .project').forEach(x=>{x.hidden=b.dataset.filter!=='All'&&x.dataset.category!==b.dataset.filter;if(!x.hidden)count++});const label=$('#filter-count');if(label)label.textContent=`${String(count).padStart(2,'0')} ${hi?'प्रोजेक्ट':'PROJECTS'}`;}));
const reduced=matchMedia('(prefers-reduced-motion: reduce)');
// Content is visible by default. Animate only on entry, never trap scroll or hide focused controls.
if(!reduced.matches&&'IntersectionObserver' in window){const observer=new IntersectionObserver(entries=>{for(const e of entries){if(e.isIntersecting){const el=e.target as HTMLElement;el.classList.remove('waiting');el.classList.add('entered');observer.unobserve(el);}}},{threshold:.12,rootMargin:'0px 0px -4% 0px'});const revealElements=[...document.querySelectorAll<HTMLElement>('[data-reveal]')];const viewportHeight=innerHeight;const belowFold=revealElements.map(el=>el.getBoundingClientRect().top>=viewportHeight);revealElements.forEach((el,i)=>{if(belowFold[i])el.classList.add('waiting');observer.observe(el);el.addEventListener('focusin',()=>{el.classList.remove('waiting');el.classList.add('entered');observer.unobserve(el);},{once:true});});}
let pending=false;const progress=$('.progress');function tick(){pending=false;if(progress)progress.style.transform=`scaleX(${Math.min(1,Math.max(0,scrollY/Math.max(1,document.documentElement.scrollHeight-innerHeight)))})`;}
addEventListener('scroll',()=>{if(!pending){pending=true;requestAnimationFrame(tick)}},{passive:true});tick();
const now=new Date();const year=$('#year');if(year)year.textContent=String(now.getFullYear());

// Native navigation and scroll remain available with or without JS.
if(!reduced.matches){document.documentElement.classList.add('motion-ok');}
// Never display a broken image or replace a failed genuine image with AI artwork.
document.querySelectorAll<HTMLImageElement>('[data-culture-image]').forEach(img=>{const fail=()=>{img.hidden=true;img.style.display='none';img.closest('.poster-frame')?.classList.add('asset-unavailable');};img.addEventListener('error',fail,{once:true});if(img.complete&&img.naturalWidth===0)fail();});

// V9: cinematic MPA navigation. Keep actual links, document loads and browser history.
// No router interception, artificial loading delay, remote script or persistent overlay.
type RouteActivation = { from?: { url?: string | null; index?: number } | null; entry?: { url?: string | null; index?: number } | null; navigationType?: string };
type RouteTransition = { finished: Promise<unknown>; skipTransition(): void };
type RouteRevealEvent = Event & { viewTransition?: RouteTransition | null; activation?: RouteActivation | null };
const routeOrder = ['home','work','about','journey','journal','cv','contact','privacy','terms'];
const routeParts = (url: string) => new URL(url,location.href).pathname.split('/').filter(Boolean).filter((part,i)=>!(i===0&&part==='hi'));
function routeDirection(from: string, to: string, activation?: RouteActivation | null): number {
  const a=activation?.from?.index,b=activation?.entry?.index;
  if(activation?.navigationType==='traverse'&&typeof a==='number'&&typeof b==='number'&&a>=0&&b>=0&&a!==b)return b<a?-1:1;
  const old=routeParts(from),next=routeParts(to);
  const oi=routeOrder.indexOf(old[0]||'home'),ni=routeOrder.indexOf(next[0]||'home');
  if(oi!==ni&&oi>=0&&ni>=0)return ni<oi?-1:1;
  if(old.length!==next.length)return next.length<old.length?-1:1;
  return 1;
}
function routeSource(activation?: RouteActivation | null): string | null {
  const from=activation?.from?.url||document.referrer;
  if(!from)return null;
  try{const u=new URL(from);return u.origin===location.origin&&u.pathname!==location.pathname?u.href:null;}catch{return null;}
}
const routeRoot=document.documentElement;
let nativeRoute=false, fallbackStarted=false;
let activeRoute:RouteTransition|null=null;
let stopFallback:(()=>void)|null=null;
const isHome=document.body.dataset.page==='home';
function finishHomeArrival(){if(isHome)delete routeRoot.dataset.routeArrival;}
function settleRestoredHome(){
  if(!isHome)return;
  // A restored document should not replay an already-viewed introduction.
  try{if(sessionStorage.getItem('hc-intro-seen')==='1')routeRoot.dataset.introSeen='true'}catch{}
  finishHomeArrival();
}
const routeActivation=()=> (window as Window & {navigation?:{activation?:RouteActivation}}).navigation?.activation;
function prepareArrival(source:string,activation?:RouteActivation|null){
  routeRoot.dataset.routeArrival='true';
  routeRoot.style.setProperty('--route-direction',String(routeDirection(source,location.href,activation)));
}
window.addEventListener('pagereveal',event=>{
  const e=event as RouteRevealEvent,activation=e.activation||routeActivation(),source=routeSource(activation);
  if(!e.viewTransition)return;
  nativeRoute=true;
  const timing=performance.getEntriesByType('navigation')[0] as PerformanceNavigationTiming|undefined;
  if(reduced.matches||!source||timing?.type==='reload'||activation?.navigationType==='reload'){e.viewTransition.skipTransition();return;}
  prepareArrival(source,activation);
  activeRoute=e.viewTransition;
  routeRoot.dataset.routeNative='true';
  const clear=()=>{delete routeRoot.dataset.routeNative;activeRoute=null;finishHomeArrival();};
  void e.viewTransition.finished.then(clear,clear);
});
// Fallback uses the destination document only; it never delays or hijacks a link.
// Web Animations API fallback; no additional dependency.
function fallbackArrival(source:string,activation?:RouteActivation|null){
  if(fallbackStarted||nativeRoute||reduced.matches)return;
  fallbackStarted=true;prepareArrival(source,activation);
  const main=$('main'),header=$('.site-header');
  if(!main||!header)return;
  const direction=routeDirection(source,location.href,activation);
  const finish=()=>{stopFallback=null;delete routeRoot.dataset.routeFallback;finishHomeArrival();};
  routeRoot.dataset.routeFallback='true';
  const mobile=matchMedia('(max-width:700px)').matches;
  if(!main.animate){finish();return;}
  const flight=main.animate([
    {transform:`translate3d(${direction*(mobile?12:25)}vw,0,0) scale(1.12,1.035) skewX(${direction*-5}deg)`,filter:mobile?'none':'blur(3px)',opacity:.82,offset:0,easing:'cubic-bezier(.08,.75,.12,1)'},
    {transform:`translate3d(${direction*.9}vw,0,0) scale(1.008)`,filter:'blur(0px)',opacity:1,offset:.68,easing:'cubic-bezier(.18,.72,.25,1)'},
    {transform:'none',filter:'none',opacity:1,offset:1}
  ],{duration:mobile?420:590,fill:'none'});
  const drift=header.animate([{transform:`translate3d(${direction*8.5}vw,0,0)`,opacity:.9},{transform:'none',opacity:1}],{duration:mobile?340:460,delay:35,easing:'cubic-bezier(.08,.8,.15,1)',fill:'none'});
  stopFallback=()=>{flight.cancel();drift.cancel();finish();};
  void Promise.allSettled([flight.finished,drift.finished]).then(finish);
}
window.addEventListener('pageshow',event=>{
  // Preserve a restored reading position and the once-per-tab introduction preference.
  if(event.persisted){settleRestoredHome();return;}
  const activation=routeActivation(),source=routeSource(activation);
  const timing=performance.getEntriesByType('navigation')[0] as PerformanceNavigationTiming|undefined;
  if(!source||timing?.type==='reload'||timing?.type==='back_forward'||activation?.navigationType==='reload')return;
  // pagereveal is delivered before the first rendering update in supporting browsers.
  requestAnimationFrame(()=>{if(!nativeRoute)fallbackArrival(source,activation);});
});
reduced.addEventListener('change',event=>{if(event.matches){activeRoute?.skipTransition();stopFallback?.();}});
window.addEventListener('pagehide',()=>{stopFallback?.();});

// Signature edition: section navigator and cultural notes. Home plays the original V8 entrance once per tab session.
const closeMenu=()=>{menu?.setAttribute('aria-expanded','false');nav?.classList.remove('open')};
nav?.addEventListener('click',e=>{if((e.target as HTMLElement).closest('a'))closeMenu()});
const dock=$<HTMLElement>('.section-dock'),dockToggle=$<HTMLButtonElement>('.section-toggle'),dockLinks=$('#section-links'),dockLabel=$('.section-label');
const sections=[...document.querySelectorAll<HTMLElement>('main > section')].filter(s=>s.querySelector('h1,h2'));
const links:HTMLAnchorElement[]=[];
sections.forEach((s,i)=>{if(!s.id)s.id=`chapter-${i+1}`;const heading=s.querySelector('h1,h2');const label=heading?.textContent?.trim()||`${i+1}`;const a=document.createElement('a');a.href=`#${s.id}`;a.textContent=label;a.addEventListener('click',()=>{dockToggle?.setAttribute('aria-expanded','false');dock?.classList.remove('expanded')});dockLinks?.append(a);links.push(a)});
if(dock&&sections.length>2){dock.hidden=false;dockToggle?.addEventListener('click',()=>{const open=dockToggle.getAttribute('aria-expanded')==='true';dockToggle.setAttribute('aria-expanded',String(!open));dock.classList.toggle('expanded',!open)});let busy=false;const track=()=>{busy=false;let current=0;const viewportHeight=innerHeight;const footerTop=$('footer')?.getBoundingClientRect().top??viewportHeight;sections.forEach((s,i)=>{if(s.getBoundingClientRect().top<=viewportHeight*.38)current=i});links.forEach((a,i)=>{if(i===current)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current')});if(dockLabel)dockLabel.textContent=links[current]?.textContent||'';dock.classList.toggle('visible',scrollY>180&&footerTop>viewportHeight-90)};addEventListener('scroll',()=>{if(!busy){busy=true;requestAnimationFrame(track)}},{passive:true});addEventListener('resize',track,{passive:true});track()}
addEventListener('keydown',e=>{if(e.key==='Escape'){if(menu?.getAttribute('aria-expanded')==='true'){closeMenu();menu.focus()}if(dock?.classList.contains('expanded')){dock.classList.remove('expanded');dockToggle?.setAttribute('aria-expanded','false');dockToggle?.focus()}}});
const cultureDialog=$<HTMLDialogElement>('#culture-dialog');
if(cultureDialog&&typeof cultureDialog.showModal==='function'){
 let origin:HTMLButtonElement|null=null;
 const title=$('#culture-dialog-title'),media=cultureDialog.querySelector('.dialog-media'),notes=cultureDialog.querySelector('.dialog-notes');
 document.querySelectorAll<HTMLButtonElement>('[data-poster]').forEach(button=>{button.addEventListener('click',()=>{const note=document.getElementById(`note-${button.dataset.poster}`);const frame=button.querySelector('.poster-frame');if(!note||!frame||!title||!notes||!media)return;origin=button;title.textContent=note.querySelector('summary')?.textContent||'';media.replaceChildren(frame.cloneNode(true));const cloned=media.querySelector<HTMLImageElement>('img');if(cloned){const fail=()=>{cloned.hidden=true;cloned.style.display='none';cloned.closest('.poster-frame')?.classList.add('asset-unavailable')};cloned.addEventListener('error',fail,{once:true});if(cloned.complete&&cloned.naturalWidth===0)fail()}const content=note.querySelector('.note-content');notes.replaceChildren(...(content?[content.cloneNode(true)]:[]));button.closest('.culture-stage')?.classList.add('has-selection');button.closest('figure')?.classList.add('selected-poster');cultureDialog.showModal();cultureDialog.querySelector<HTMLButtonElement>('.dialog-close')?.focus()})});
 cultureDialog.querySelector('.dialog-close')?.addEventListener('click',()=>cultureDialog.close());cultureDialog.addEventListener('click',e=>{if(e.target===cultureDialog)cultureDialog.close()});cultureDialog.addEventListener('close',()=>{origin?.closest('.culture-stage')?.classList.remove('has-selection');origin?.closest('figure')?.classList.remove('selected-poster');origin?.focus();origin=null});
 document.documentElement.classList.add('culture-enhanced');
}else{document.querySelectorAll<HTMLButtonElement>('[data-poster]').forEach(button=>button.addEventListener('click',()=>{const note=document.getElementById(`note-${button.dataset.poster}`) as HTMLDetailsElement|null;if(note){note.open=true;note.scrollIntoView()}}))}
// Use genuine assets only; movement is decorative and limited to fine-pointer devices.
const fine=matchMedia('(hover:hover) and (pointer:fine)');
const stage=$('.culture-stage');if(stage&&fine.matches&&!reduced.matches){let scheduled=false,x=0;stage.addEventListener('pointermove',e=>{const r=stage.getBoundingClientRect();x=Math.max(-1,Math.min(1,(e.clientX-r.left)/r.width*2-1));if(!scheduled){scheduled=true;requestAnimationFrame(()=>{scheduled=false;stage.style.setProperty('--shelf-pointer',String(x))})}});stage.addEventListener('pointerleave',()=>{x=0;stage.style.setProperty('--shelf-pointer','0')})}
// Preserve native pointer, keyboard and link behavior. Only small visual displacement.
if(fine.matches&&!reduced.matches){document.querySelectorAll<HTMLElement>('.button,.social-card').forEach(el=>{el.addEventListener('pointermove',e=>{if(reduced.matches)return;const r=el.getBoundingClientRect();el.style.setProperty('--mag-x',`${(e.clientX-r.left-r.width/2)*.055}px`);el.style.setProperty('--mag-y',`${(e.clientY-r.top-r.height/2)*.09}px`)});el.addEventListener('pointerleave',()=>{el.style.removeProperty('--mag-x');el.style.removeProperty('--mag-y')})})}
// Progressive lightbox for concept illustrations on case-study pages.
const lightbox=$<HTMLDialogElement>('#art-dialog');if(lightbox&&typeof lightbox.showModal==='function'){$('#view-art')?.addEventListener('click',()=>{lightbox.showModal();lightbox.querySelector<HTMLButtonElement>('button')?.focus()});lightbox.querySelector('button')?.addEventListener('click',()=>lightbox.close());lightbox.addEventListener('click',e=>{if(e.target===lightbox)lightbox.close()});lightbox.addEventListener('close',()=>$('#view-art')?.focus())}
// Native browser history restores scroll; never overwrite it. Offline fallback only on secure contexts.
if('serviceWorker' in navigator&&window.isSecureContext&&location.protocol!=='about:'){navigator.serviceWorker.register('/sw.js').catch(()=>{})}

const hero=$('#hero');if(hero&&!reduced.matches){let queued=false;const settle=()=>{queued=false;const rect=hero.getBoundingClientRect();if(rect.bottom<=0)return;const progress=Math.max(0,Math.min(1,-rect.top/Math.max(1,rect.height)));hero.style.setProperty('--hero-scroll',String(progress))};addEventListener('scroll',()=>{if(!queued){queued=true;requestAnimationFrame(settle)}},{passive:true});settle()}
