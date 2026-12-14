// Network-first navigation. No analytics, no personal content cache.
const CACHE='himanta-offline-v13-1';
self.addEventListener('install',event=>event.waitUntil(caches.open(CACHE).then(cache=>cache.addAll(['/offline.html','/hi/offline.html']))));
self.addEventListener('activate',event=>event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith('himanta-offline-')&&k!==CACHE).map(k=>caches.delete(k))))));
self.addEventListener('fetch',event=>{const request=event.request;if(request.mode!=='navigate'||new URL(request.url).origin!==self.location.origin)return;event.respondWith(fetch(request).catch(async()=>{const page=new URL(request.url).pathname.startsWith('/hi/')?'/hi/offline.html':'/offline.html';return await caches.match(page)||Response.error()}))});
