/* Resonance display settings: Reduce motion and High contrast.
   Runs in <head> so the saved choice is set on <html> before first paint.
   Keys: resonance-reduce-motion, resonance-high-contrast ("1" or "0"). */
(function () {
  "use strict";
  var MOTION_KEY = "resonance-reduce-motion";
  var CONTRAST_KEY = "resonance-high-contrast";
  var root = document.documentElement;
  var media = window.matchMedia ? window.matchMedia("(prefers-reduced-motion: reduce)") : null;
  var savedMotion = null;
  var savedContrast = null;
  try { savedMotion = window.localStorage.getItem(MOTION_KEY); } catch (err) {}
  try { savedContrast = window.localStorage.getItem(CONTRAST_KEY); } catch (err) {}
  var motionOn = savedMotion === "1" ? true : savedMotion === "0" ? false : !!(media && media.matches);
  var contrastOn = savedContrast === "1";

  function apply() {
    root.setAttribute("data-reduce-motion", motionOn ? "true" : "false");
    root.setAttribute("data-contrast", contrastOn ? "high" : "normal");
  }

  function emit() {
    try {
      document.dispatchEvent(new CustomEvent("resonance:a11y-change", {
        detail: { reduceMotion: motionOn, highContrast: contrastOn }
      }));
    } catch (err) {}
  }

  function save(key, on) {
    try { window.localStorage.setItem(key, on ? "1" : "0"); } catch (err) {}
  }

  function sync() {
    var nodes = document.querySelectorAll("[data-a11y-switch]");
    for (var i = 0; i < nodes.length; i++) {
      var kind = nodes[i].getAttribute("data-a11y-switch");
      var on = kind === "motion" ? motionOn : contrastOn;
      nodes[i].setAttribute("aria-checked", on ? "true" : "false");
      nodes[i].classList.toggle("is-on", on);
    }
  }

  function setMotion(on, persist) {
    motionOn = !!on;
    if (persist) { savedMotion = motionOn ? "1" : "0"; save(MOTION_KEY, motionOn); }
    apply();
    sync();
    emit();
  }

  function setContrast(on, persist) {
    contrastOn = !!on;
    if (persist) { savedContrast = contrastOn ? "1" : "0"; save(CONTRAST_KEY, contrastOn); }
    apply();
    sync();
    emit();
  }

  function init() {
    sync();
    var nodes = document.querySelectorAll("[data-a11y-switch]");
    for (var i = 0; i < nodes.length; i++) {
      nodes[i].addEventListener("click", function () {
        var kind = this.getAttribute("data-a11y-switch");
        if (kind === "motion") setMotion(!motionOn, true);
        else if (kind === "contrast") setContrast(!contrastOn, true);
      });
    }
  }

  apply();
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }

  if (media) {
    var onMedia = function (ev) {
      if (savedMotion !== "1" && savedMotion !== "0") setMotion(ev.matches, false);
    };
    if (media.addEventListener) media.addEventListener("change", onMedia);
    else if (media.addListener) media.addListener(onMedia);
  }

  window.ResonanceA11y = {
    motionOff: function () { return root.getAttribute("data-reduce-motion") === "true"; },
    contrastOn: function () { return root.getAttribute("data-contrast") === "high"; },
    setReduceMotion: function (on) { setMotion(on, true); },
    setHighContrast: function (on) { setContrast(on, true); }
  };
})();
