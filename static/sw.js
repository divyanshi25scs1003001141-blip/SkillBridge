/*
  SkillBridge Service Worker - caches static assets only so private
  student pages and session state always come fresh from the server.
*/
const CACHE_NAME = "skillbridge-static-v2";
const STATIC_ASSETS = [
  "/static/css/style.css",
  "/static/css/forms.css",
  "/static/css/auth.css",
  "/static/css/dashboard.css",
  "/static/css/tokens.css",
  "/static/css/app.css",
  "/static/js/main.js",
  "/static/js/theme.js",
  "/static/js/charts.js",
  "/static/js/dashboard.js",
  "/static/images/favicon.svg",
  "/static/images/icon-192.png",
  "/static/images/icon-512.png",
  "/static/images/icon-maskable-512.png",
  "/static/images/apple-touch-icon.png"
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(STATIC_ASSETS)).catch(() => {})
  );
  self.skipWaiting();
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k)))
    )
  );
  self.clients.claim();
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  // Only cache static files; never cache dynamic HTML/API responses.
  if (url.pathname.startsWith("/static/")) {
    event.respondWith(
      caches.match(req).then((cached) => {
        const networkFetch = fetch(req).then((res) => {
          if (res && res.ok) {
            const copy = res.clone();
            caches.open(CACHE_NAME).then((cache) => cache.put(req, copy));
          }
          return res;
        });
        return cached || networkFetch;
      })
    );
  }
});
