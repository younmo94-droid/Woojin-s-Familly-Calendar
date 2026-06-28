// 우진쓰 패밀리 스케쥴 - Service Worker
const CACHE_NAME = 'woojin-v1';
const urlsToCache = [
  '/',
  '/login',
  '/static/style.css',
  '/static/manifest.json',
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(urlsToCache))
  );
});

self.addEventListener('fetch', (event) => {
  event.respondWith(
    caches.match(event.request).then((response) => {
      return response || fetch(event.request);
    })
  );
});
