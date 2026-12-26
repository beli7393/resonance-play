/* Resonance offline cache for the free demo only: play.html and the files
   it needs. No external dependency: one local service worker and the
   browser Cache API. Paid files and download pages are never cached or
   served from the cache. Change CACHE to clear old caches on deploy. */
"use strict";

var CACHE = "resonance-offline-v26";
var CORE = [
  "play.html",
  "site.css",
  "daily.js",
  "a11y.js",
  "analytics.js",
  "play-order.js",
  "manifest.webmanifest",
  "fonts/unbounded-latin.woff2",
  "fonts/instrument-sans-latin.woff2",
  "icon-192.png",
  "icon-512.png",
  "audio/station-loop.ogg",
  "audio/station-loop.mp3",
  "audio/card-click.ogg",
  "audio/card-click.mp3",
  "audio/dissonance-rise.ogg",
  "audio/dissonance-rise.mp3",
  "art/card-crew-240.webp",
  "art/card-signal-drum-240.webp",
  "art/card-echo-chamber-240.webp",
  "art/card-phase-tuner-240.webp",
  "art/web-01-first-signal-card.webp",
  "art/web-02-deep-sky-960.webp",
  "art/web-03-crew-deck-960.webp",
  "art/web-04-ring-damage-960.webp",
  "art/panel-vesper-station.svg",
  "art/panel-first-signal.svg",
  "art/panel-dissonance-wave.svg",
  "art/panel-station-table.svg",
  "art/panel-crew-listening.svg",
  "art/panel-wave-hull.svg",
  "art/panel-card-harmony.svg",
  "art/panel-vesper-exterior.svg",
  "art/panel-empty-sky.svg",
  "art/panel-crew-silhouette.svg",
  "art/panel-harmony-moment.svg"
];

function isDemoPath(rel) {
  return CORE.indexOf(rel) !== -1;
}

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

self.addEventListener("fetch", function (event) {
  var request = event.request;
  if (request.method !== "GET") return;
  var url = new URL(request.url);
  if (url.origin !== self.location.origin) return;
  var scope = new URL(self.registration.scope).pathname;
  var rel = url.pathname.indexOf(scope) === 0 ? url.pathname.slice(scope.length) : "";
  if (rel === "") {
    event.respondWith(
      fetch(request).catch(function () {
        return caches.match("play.html");
      })
    );
    return;
  }
  if (!isDemoPath(rel)) return;
  event.respondWith(
    caches.open(CACHE).then(function (cache) {
      return cache.match(rel, { ignoreSearch: true }).then(function (cached) {
        var network = fetch(request).then(function (response) {
          if (response && response.ok) {
            cache.put(rel, response.clone());
          }
          return response;
        }).catch(function () {
          if (cached) return cached;
          if (request.mode === "navigate") return cache.match("play.html");
          return Response.error();
        });
        return cached || network;
      });
    })
  );
});
