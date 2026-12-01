const CACHE_NAME = "bfp-alert-v2";

const urlsToCache = [
  "/",
  "/index.html",
  "/sos.html"
];

self.addEventListener("install", event => {
  event.waitUntil(
    caches.open(CACHE_NAME).then(cache => {
      return cache.addAll(urlsToCache);
    })
  );
  self.skipWaiting();
});

self.addEventListener("activate", event => {
  event.waitUntil(
    caches.keys().then(keys =>
      Promise.all(
        keys.filter(key => key !== CACHE_NAME)
          .map(key => caches.delete(key))
      )
    )
  );
  self.clients.claim();
});

self.addEventListener("fetch", event => {
  if (event.request.method !== "GET" ||
    event.request.url.includes("firebase") ||
    event.request.url.includes("googleapis") ||
    event.request.url.includes("gstatic")) {
    return;
  }

  const acceptHeader = event.request.headers.get("accept") || "";
  const isHtmlRequest = event.request.mode === "navigate" || acceptHeader.includes("text/html");

  // Network-first for HTML pages so PWA always gets live sos.html / index.html and never serves stale cached UI
  if (isHtmlRequest) {
    event.respondWith(
      fetch(event.request)
        .then(networkRes => {
          if (networkRes && networkRes.ok) {
            const copy = networkRes.clone();
            caches.open(CACHE_NAME).then(cache => cache.put(event.request, copy));
          }
          return networkRes;
        })
        .catch(() => caches.match(event.request).then(cached => cached || caches.match("/sos.html")))
    );
    return;
  }

  event.respondWith(
    caches.match(event.request).then(cached => {
      return cached || fetch(event.request);
    })
  );
});