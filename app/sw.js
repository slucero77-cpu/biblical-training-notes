const CACHE='study-notes-v79';
// The Bible text never changes between app updates, so it has its own cache that updates leave alone. Raise the number only if bsb/ is rebuilt.
const BIBLE='bible-bsb-1';
const ASSETS=['./','index.html','data.js','manifest.webmanifest','icon-v3-192.png','icon-v3-512.png','apple-touch-icon-v3.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(ASSETS)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE&&k!==BIBLE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
// Network first (newest notes when online), cache as the offline fallback.
self.addEventListener('fetch',e=>{
  if(e.request.method!=='GET'||new URL(e.request.url).origin!==location.origin)return;
  if(/\/bsb\/[\w-]+\.json$/.test(new URL(e.request.url).pathname)){e.respondWith(caches.open(BIBLE).then(c=>c.match(e.request).then(h=>h||fetch(e.request).then(r=>{if(r.ok)c.put(e.request,r.clone());return r}))));return}
  e.respondWith(fetch(e.request,{cache:'no-cache'}).then(r=>{
    if(r&&r.ok){const copy=r.clone();caches.open(CACHE).then(c=>c.put(e.request,copy))}
    return r;
  }).catch(()=>caches.match(e.request,{ignoreSearch:true})));
});
// The page sends the list of books once it is idle; fetch the ones not saved yet, a few at a time.
self.addEventListener('message',e=>{const L=e.data&&e.data.bible;if(!Array.isArray(L))return;
  e.waitUntil(caches.open(BIBLE).then(async c=>{for(let i=0;i<L.length;i+=6)await Promise.all(L.slice(i,i+6).map(async u=>{if(!await c.match(u))await c.add(u)}))}).catch(()=>{}));
});
