const CACHE = 'pexegouva-news-digest-v31';
const APP_SHELL = [
  './',
  './home.html',
  './index.html',
  './metrics.html',
  './games-workshop.html',
  './world-news.html',
  './videogames.html',
  './content/index.json',
  './content/metrics.json',
  './content/games-workshop.json',
  './content/world-news.json',
  './content/videogames.json',
  './assets/site.css',
  './assets/pexegouva-logo.svg',
  './assets/pexegouva-favicon.svg',
  './assets/pexegouva-p.svg',
  './assets/site.js',
  './assets/videogames.js',
  './assets/wow-media.js',
  './assets/metrics.js',
  './assets/games-workshop.js',
  './data/wahapedia.js?v=2',
  './data/bosses.js',
  './assets/gw/warhammer-40000.svg',
  './assets/gw/warhammer-age-of-sigmar.svg',
  './assets/gw/warhammer-the-old-world.svg',
  './assets/gw/blood-bowl.svg',
  './manifest.json',
  './icons/pexegouva-app-192.png',
  './icons/pexegouva-app-512.png'
];

const NETWORK_FIRST = (request, url) =>
  request.mode === 'navigate' || /\.(?:html|css|js|json)$/i.test(url.pathname);

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE)
      .then((cache) => cache.addAll(APP_SHELL))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((key) => key !== CACHE).map((key) => caches.delete(key))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  const request = event.request;
  if (request.method !== 'GET') return;

  const url = new URL(request.url);
  if (url.origin !== self.location.origin) return;

  if (NETWORK_FIRST(request, url)) {
    event.respondWith(
      fetch(request, { cache: 'no-cache' })
        .then((response) => {
          if (response.ok) {
            const copy = response.clone();
            caches.open(CACHE).then((cache) => cache.put(request, copy));
          }
          return response;
        })
        .catch(() => caches.match(request).then((cached) => cached || (url.pathname.endsWith('.html') ? caches.match('./index.html') : undefined)))
    );
    return;
  }

  event.respondWith(
    caches.match(request).then((cached) => {
      if (cached) return cached;
      return fetch(request).then((response) => {
        if (response.ok) {
          const copy = response.clone();
          caches.open(CACHE).then((cache) => cache.put(request, copy));
        }
        return response;
      });
    })
  );
});
