const CACHE='prep-plate-v8-shell';
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(['/','/index.html','/app.js','/manifest.json','/icon.svg'])));self.skipWaiting()});
self.addEventListener('activate',e=>{e.waitUntil(self.clients.claim())});
self.addEventListener('fetch',e=>{
 const u=new URL(e.request.url);
 if(u.pathname==='/share-target'&&e.request.method==='POST'){
  e.respondWith((async()=>{
   try{
    const fd=await e.request.formData(),media=fd.get('media'),payload={title:String(fd.get('title')||'').slice(0,400),text:String(fd.get('text')||'').slice(0,10000),url:String(fd.get('url')||'').slice(0,2000)};
    const cache=await caches.open('prep-plate-v8-share');
    await cache.put('/pending-text',new Response(JSON.stringify(payload),{headers:{'Content-Type':'application/json'}}));
    if(media instanceof File&&media.size&&media.size<=150*1024*1024&&/^video\//.test(media.type))await cache.put('/pending-video',new Response(media,{headers:{'Content-Type':media.type,'X-File-Name':encodeURIComponent(media.name)}}));
    else await cache.delete('/pending-video');
   }catch(err){await (await caches.open('prep-plate-v8-share')).put('/pending-error',new Response('Could not receive the shared content.'))}
   return Response.redirect('/?incoming=1',303);
  })());return;
 }
 if(e.request.method==='GET'&&u.origin===self.location.origin&&!u.pathname.startsWith('/api/'))e.respondWith(fetch(e.request).catch(()=>caches.match(e.request)));
});
