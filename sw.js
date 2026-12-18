const CACHE_NAME = 'mn-meat-raffle-v1';
const urlsToCache = [
  '/',
  '/index.html',
  '/data.json',
  '/app-logo.jpg',
  '/hilltop-logo.jpg',
  '/lodge-logo.jpg',
  '/daves-logo.jpg'
];

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(cache => cache.addAll(urlsToCache))
  );
});

self.addEventListener('fetch', event => {
  event.respondWith(
    caches.match(event.request)
      .then(response => response || fetch(event.request))
  );
});
