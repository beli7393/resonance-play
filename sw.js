/* Resonance offline cache for the home and play pages.
   No external dependency: one local service worker and the browser Cache API. */
"use strict";

var CACHE = "resonance-offline-v9";
var CORE = [
  "./",
  "a11y.js",
  "daily.js",
  "analytics.js",
  "index.html",
  "payment-config.js",
  "play.html",
  "site.css",
  "fonts/unbounded-latin.woff2",
  "fonts/instrument-sans-latin.woff2",
  "art/card-crew-240.webp",
  "art/card-signal-drum-240.webp",
  "art/card-echo-chamber-240.webp",
  "art/card-phase-tuner-240.webp",
  "art/card-crew-320.webp",
  "art/card-signal-drum-320.webp",
  "art/card-echo-chamber-320.webp",
  "art/card-phase-tuner-320.webp",
  "previews/first-signal-cards-640.webp"
];

self.addEventListener("install", function (event) {
  event.waitUntil(
    caches.open(CACHE).then(function (cache) {
      return cache.addAll(CORE);
    }).then(function () {
      return self.skipWaiting();
    })
  );
});

self.addEventListener("activate", function (event) {
  event.waitUntil(
    caches.keys().then(function (keys) {
      return Promise.all(keys.map(function (key) {
        if (key !== CACHE) return caches.delete(key);
      }));
    }).then(function () {
      return self.clients.claim();
    })
  );
});

function cacheResponse(request, response) {
  if (response && response.ok) {
    var copy = response.clone();
    caches.open(CACHE).then(function (cache) {
      cache.put(request, copy);
    });
  }
  return response;
}

function offlineFallback(request) {
  return caches.match(request, { ignoreSearch: true }).then(function (cached) {
    if (cached) return cached;
    if (request.mode === "navigate") {
      var url = new URL(request.url);
      if (url.pathname.slice(-10) === "play.html") return caches.match("play.html");
      return caches.match("index.html");
    }
    return Response.error();
  });
}

self.addEventListener("fetch", function (event) {
  var request = event.request;
  if (request.method !== "GET") return;
  var url = new URL(request.url);
  if (url.origin !== self.location.origin) return;
  event.respondWith(
    fetch(request).then(function (response) {
      return cacheResponse(request, response);
    }).catch(function () {
      return offlineFallback(request);
    })
  );
});
