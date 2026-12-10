// Service Worker: macht die Galerie installierbar und offline nutzbar.
// Seite: zuerst Netz (Updates kommen sofort an), sonst Cache.
// three.js vom CDN und Gemälde von Commons: zuerst Cache — die URLs sind versioniert bzw. unveränderlich.
const CACHE = 'galerie-v6';
const SHELL = ['./', 'manifest.webmanifest', 'icons/icon-192.png', 'icons/icon-512.png'];

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);

  // Vorschauseiten (go/…) leiten nur weiter und dürfen nicht als Museumsseite im Cache landen
  if (req.mode === 'navigate' && url.pathname.includes('/go/')) return;

  if (req.mode === 'navigate') {
    e.respondWith(
      // no-cache: beim Server nachfragen — GitHub Pages erlaubt dem HTTP-Cache 10 Minuten,
      // sonst käme eine neue Version erst so spät an, obwohl die Seite „zuerst Netz“ lädt
      fetch(req, { cache: 'no-cache' })
        .then((res) => { caches.open(CACHE).then((c) => c.put('./', res.clone())); return res; })
        .catch(() => caches.match('./'))
    );
    return;
  }

  // Übersetzungen ändern sich mit der Seite: wie sie zuerst aus dem Netz, offline aus dem Cache
  if (url.origin === self.location.origin && url.pathname.includes('/i18n/')) {
    e.respondWith(
      fetch(req, { cache: 'no-cache' })
        .then((res) => { if (res.ok) { const copy = res.clone(); caches.open(CACHE).then((c) => c.put(req, copy)); } return res; })
        .catch(() => caches.match(req))
    );
    return;
  }

  if (url.hostname === 'cdn.jsdelivr.net' || url.hostname === 'upload.wikimedia.org' || url.origin === self.location.origin) {
    e.respondWith(
      caches.match(req).then((hit) => hit || fetch(req).then((res) => {
        if (res.ok) { const copy = res.clone(); caches.open(CACHE).then((c) => c.put(req, copy)); }
        return res;
      }))
    );
  }
});
