/* Resonance analytics: one small Google Analytics 4 loader.
   Dave's Measurement ID goes on the next line. Keep it empty to turn analytics off.
   No personal data is sent. Events queue safely if Google's script is blocked. */
var GA_MEASUREMENT_ID = "";
(function () {
  "use strict";
  var EVENTS = {
    homeView: "home_view",
    demoStart: "demo_start",
    demoFinish: "demo_finish",
    dailyBandSeen: "daily_band_seen",
    shareClicked: "share_clicked",
    bundleCardSeen: "bundle_card_seen",
    orderPageOpen: "order_page_open",
    orderFormSubmitted: "order_form_submitted",
    itchLinkClicked: "itch_link_clicked"
  };
  var BLOCKED_KEYS = {
    email: true,
    name: true,
    address: true,
    phone: true,
    notes: true,
    text: true,
    message: true,
    subject: true,
    body: true,
    query: true
  };
  var id = typeof GA_MEASUREMENT_ID === "string" ? GA_MEASUREMENT_ID.trim() : "";
  var enabled = /^G-[A-Z0-9]{6,}$/i.test(id);
  var loaded = false;
  var valid = {};
  for (var key in EVENTS) {
    if (Object.prototype.hasOwnProperty.call(EVENTS, key)) valid[EVENTS[key]] = true;
  }

  window.dataLayer = window.dataLayer || [];
  window.gtag = window.gtag || function () { window.dataLayer.push(arguments); };
  if (enabled) {
    window.gtag("js", new Date());
    window.gtag("config", id, {
      send_page_view: false,
      anonymize_ip: true,
      allow_google_signals: false,
      allow_ad_personalization_signals: false
    });
  }

  function loadGoogleTag() {
    if (!enabled || loaded) return;
    loaded = true;
    var s = document.createElement("script");
    s.async = true;
    s.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(id);
    s.onerror = function () {};
    (document.head || document.documentElement).appendChild(s);
  }

  function scheduleLoad() {
    if (!enabled) return;
    if (typeof window.requestIdleCallback === "function") {
      window.requestIdleCallback(loadGoogleTag, { timeout: 3000 });
    } else {
      window.setTimeout(loadGoogleTag, 1);
    }
  }

  function track(name, params) {
    if (!enabled) return false;
    var eventName = typeof name === "string" ? name : "";
    if (!valid[eventName]) return false;
    var clean = {};
    if (params && typeof params === "object") {
      for (var k in params) {
        if (!Object.prototype.hasOwnProperty.call(params, k)) continue;
        if (BLOCKED_KEYS[String(k).toLowerCase()]) continue;
        var v = params[k];
        if (typeof v === "string" || typeof v === "number" || typeof v === "boolean") clean[k] = v;
      }
    }
    try {
      window.gtag("event", eventName, clean);
      return true;
    } catch (e) {
      return false;
    }
  }

  if (typeof document !== "undefined" && document.addEventListener) {
    document.addEventListener("click", function (ev) {
      var node = ev.target;
      while (node && node.nodeType !== 1) node = node.parentNode;
      while (node && node.nodeType === 1) {
        if (node.tagName === "A" && node.href) {
          try {
            var host = new URL(node.href, window.location.href).hostname.toLowerCase();
            if (host === "itch.io" || /(^|\.)itch\.io$/.test(host)) track("itch_link_clicked", {});
          } catch (e) {}
          return;
        }
        node = node.parentNode;
      }
    }, true);
  }

  if (document.readyState === "complete") scheduleLoad();
  else window.addEventListener("load", scheduleLoad);

  window.ResonanceAnalytics = {
    id: id,
    enabled: enabled,
    events: EVENTS,
    track: track
  };
})();
