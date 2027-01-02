// Keeps the page usable offline; always tries the network first for fresh schedule data.
const C = "f40-v46";
self.addEventListener("install", e => { e.waitUntil(caches.open(C).then(c => c.addAll(["./", "index.html", "family.html", "manifest.webmanifest", "icon-192.png", "mark-96.png", "favicon-32.png", "ivy.js", "wren.webp", "nest.webp"]))); self.skipWaiting(); });
self.addEventListener("activate", e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== C).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener("fetch", e => {
  if (e.request.method !== "GET" || new URL(e.request.url).origin !== location.origin) return;
  const fresh = e.request.mode === "navigate" || /\/(index\.html)?$/.test(new URL(e.request.url).pathname);
  e.respondWith(fetch(e.request, fresh ? { cache: "no-store" } : {}).then(r => { const copy = r.clone(); caches.open(C).then(c => c.put(e.request, copy)); return r; }).catch(() => caches.match(e.request, { ignoreSearch: true })));
});
// Sign-up alerts for Elena and Patrick (sent by push_signups.py).
self.addEventListener("push", e => {
  let d = {}; try { d = e.data.json(); } catch (_) {}
  e.waitUntil(self.registration.showNotification(d.title || "The First 40 Days", { body: d.body || "There's a sign-up update.", icon: "icon-192.png", badge: "icon-192.png", tag: d.tag || "signups" }));
});
self.addEventListener("notificationclick", e => {
  e.notification.close();
  e.waitUntil(self.clients.matchAll({ type: "window", includeUncontrolled: true }).then(ws => {
    const w = ws.find(x => !/family\.html/.test(x.url));
    if (w) { w.postMessage({ open: "signups" }); return w.focus(); }
    return self.clients.openWindow("./#family");
  }));
});
