// Minimal service worker - just enough for install, no caching of data
self.addEventListener('install', e => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', e => {
  // Let everything go to the network
  e.respondWith(fetch(e.request));
});
