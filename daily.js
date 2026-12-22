/* Resonance daily starter mission and device streak.
   Pure logic, no DOM, no network. Works in the browser (window.ResonanceDaily)
   and in Node for the checker tests. A date seed only selects from the small
   fixed starter-mission allowlist; it never adds cards, packs or paid content. */
(function (root, factory) {
  "use strict";
  var api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  if (root) root.ResonanceDaily = api;
})(typeof window !== "undefined" ? window : null, function () {
  "use strict";

  var STREAK_KEY = "resonance-streak";
  var STARTER_MISSIONS = [
    {
      id: "crew-watch",
      title: "Helmsman Watch",
      task: "Win as CREW (Helmsman) with 70 Harmony.",
      starter: true,
      family: "crew",
      finalAttune: null
    },
    {
      id: "architect-watch",
      title: "Astronomer Watch",
      task: "Win as ARCHITECT (Astronomer) with 70 Harmony.",
      starter: true,
      family: "architect",
      finalAttune: null
    },
    {
      id: "signal-finish",
      title: "Signal Finish",
      task: "Win after choosing Attune Signal on the final round.",
      starter: true,
      family: null,
      finalAttune: "signal"
    },
    {
      id: "harmony-finish",
      title: "Harmony Finish",
      task: "Win after choosing Attune Harmony on the final round.",
      starter: true,
      family: null,
      finalAttune: "harmony"
    }
  ];
  var STARTER_MISSION_IDS = ["crew-watch", "architect-watch", "signal-finish", "harmony-finish"];
  var DEMO_FAMILIES = ["crew", "architect"];
  // The 23 cards already shipped in play.html demo-data. No paid card codes.
  var FREE_DEMO_CARD_CODES = [
    "A1", "A2", "B01", "B02", "H1", "H2",
    "S03", "S05", "S06", "S07", "S09", "S11", "S12", "S13", "S14", "S15", "S17", "S19", "S22",
    "S32", "S33", "S34", "S36"
  ];
  var PAID_ONLY_MARKERS = ["broadcast", "deepsky", "deep sky", "campaign", "maker guide", "template", "unlock", "paid"];
  var MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

  if (Object.freeze) {
    for (var fmi = 0; fmi < STARTER_MISSIONS.length; fmi++) Object.freeze(STARTER_MISSIONS[fmi]);
    Object.freeze(STARTER_MISSIONS);
    Object.freeze(STARTER_MISSION_IDS);
    Object.freeze(DEMO_FAMILIES);
    Object.freeze(FREE_DEMO_CARD_CODES);
  }

  function pad2(n) { return (n < 10 ? "0" : "") + n; }

  function isPlainObject(value) {
    return value !== null && typeof value === "object" && !Array.isArray(value);
  }

  function isValidDateKey(key) {
    if (typeof key !== "string" || !/^\d{4}-\d{2}-\d{2}$/.test(key)) return false;
    var parts = key.split("-");
    var y = Number(parts[0]), m = Number(parts[1]), d = Number(parts[2]);
    if (m < 1 || m > 12 || d < 1 || d > 31) return false;
    var dt = new Date(Date.UTC(y, m - 1, d));
    return dt.getUTCFullYear() === y && dt.getUTCMonth() === m - 1 && dt.getUTCDate() === d;
  }

  function dateKeyFromDate(date) {
    if (!(date instanceof Date) || isNaN(date.getTime())) return "";
    return date.getFullYear() + "-" + pad2(date.getMonth() + 1) + "-" + pad2(date.getDate());
  }

  function dayNumber(dateKey) {
    if (!isValidDateKey(dateKey)) return NaN;
    var parts = dateKey.split("-");
    return Math.floor(Date.UTC(Number(parts[0]), Number(parts[1]) - 1, Number(parts[2])) / 86400000);
  }

  // FNV-1a over the local calendar date. No random value, no player id, no URL input.
  function dateSeed(dateKey) {
    if (!isValidDateKey(dateKey)) return 0;
    var hash = 2166136261;
    for (var i = 0; i < dateKey.length; i++) {
      hash ^= dateKey.charCodeAt(i);
      hash = Math.imul(hash, 16777619);
    }
    return hash >>> 0;
  }

  function hasPaidMarker(text) {
    var lower = String(text || "").toLowerCase();
    for (var i = 0; i < PAID_ONLY_MARKERS.length; i++) {
      if (lower.indexOf(PAID_ONLY_MARKERS[i]) !== -1) return true;
    }
    return false;
  }

  function missionUsesPaidContent(mission) {
    if (!isPlainObject(mission)) return true;
    if (mission.starter !== true || mission.paid === true) return true;
    var forbidden = ["cards", "card", "deck", "pack", "packs", "reward", "unlock", "paid"];
    for (var i = 0; i < forbidden.length; i++) {
      if (Object.prototype.hasOwnProperty.call(mission, forbidden[i])) return true;
    }
    if (hasPaidMarker(mission.id) || hasPaidMarker(mission.title) || hasPaidMarker(mission.task)) return true;
    if (mission.family !== null && DEMO_FAMILIES.indexOf(mission.family) === -1) return true;
    if (mission.finalAttune !== null && mission.finalAttune !== "signal" && mission.finalAttune !== "harmony") return true;
    return false;
  }

  // Only an allowlisted, free starter mission can come back from a seed.
  function guardStarterMission(candidate) {
    if (isPlainObject(candidate) && missionUsesPaidContent(candidate)) return null;
    var id = isPlainObject(candidate) ? candidate.id : candidate;
    if (typeof id !== "string" || STARTER_MISSION_IDS.indexOf(id) === -1) return null;
    for (var i = 0; i < STARTER_MISSIONS.length; i++) {
      var mission = STARTER_MISSIONS[i];
      if (mission.id === id) return missionUsesPaidContent(mission) ? null : mission;
    }
    return null;
  }

  function missionForDate(dateKey) {
    if (!isValidDateKey(dateKey)) return null;
    var mission = STARTER_MISSIONS[dateSeed(dateKey) % STARTER_MISSION_IDS.length];
    return guardStarterMission(mission);
  }

  function copyMission(mission) {
    return {
      id: mission.id,
      title: mission.title,
      task: mission.task,
      starter: true,
      family: mission.family,
      finalAttune: mission.finalAttune
    };
  }

  function formatDateLabel(dateKey) {
    if (!isValidDateKey(dateKey)) return "";
    var parts = dateKey.split("-");
    return Number(parts[2]) + " " + MONTHS[Number(parts[1]) - 1] + " " + parts[0];
  }

  function evaluateMission(mission, result) {
    var m = guardStarterMission(mission);
    if (!m || !isPlainObject(result) || result.win !== true) return false;
    if (typeof result.harmony !== "number" || result.harmony < 70) return false;
    if (m.family && result.family !== m.family) return false;
    if (m.finalAttune && result.finalAttune !== m.finalAttune) return false;
    return true;
  }

  function countdownText(now) {
    if (!(now instanceof Date) || isNaN(now.getTime())) return "Next daily mission in 00:00:00";
    var next = new Date(now.getFullYear(), now.getMonth(), now.getDate() + 1, 0, 0, 0, 0);
    var seconds = Math.floor((next.getTime() - now.getTime()) / 1000);
    if (seconds < 0 || seconds > 86399) seconds = Math.max(0, Math.min(86399, seconds));
    var h = Math.floor(seconds / 3600);
    var m = Math.floor((seconds % 3600) / 60);
    var s = seconds % 60;
    return "Next daily mission in " + pad2(h) + ":" + pad2(m) + ":" + pad2(s);
  }

  function freshStreak() {
    return { lastPlayed: null, current: 0, best: 0 };
  }

  function cleanCount(value) {
    var n = Math.floor(Number(value));
    if (!isFinite(n) || n < 0) return 0;
    return Math.min(n, 99999);
  }

  function sanitizeStreak(raw) {
    if (!isPlainObject(raw)) return freshStreak();
    var best = cleanCount(raw.best);
    var current = cleanCount(raw.current);
    var lastPlayed = typeof raw.lastPlayed === "string" && isValidDateKey(raw.lastPlayed) ? raw.lastPlayed : null;
    if (!lastPlayed) return { lastPlayed: null, current: 0, best: best };
    if (current < 1) current = 1;
    if (current > best) best = current;
    return { lastPlayed: lastPlayed, current: current, best: best };
  }

  function readStreak(storage) {
    try {
      if (!storage || typeof storage.getItem !== "function") return freshStreak();
      var raw = storage.getItem(STREAK_KEY);
      if (!raw) return freshStreak();
      return sanitizeStreak(JSON.parse(raw));
    } catch (e) {
      return freshStreak();
    }
  }

  function writeStreak(storage, record) {
    var clean = sanitizeStreak(record);
    try {
      if (storage && typeof storage.setItem === "function") {
        storage.setItem(STREAK_KEY, JSON.stringify(clean));
      }
    } catch (e) {}
    return clean;
  }

  // A streak is alive today when the last play was today or yesterday.
  function displayStreak(record, todayKey) {
    var s = sanitizeStreak(record);
    var today = dayNumber(todayKey);
    var current = 0;
    if (s.lastPlayed && !isNaN(today)) {
      var diff = today - dayNumber(s.lastPlayed);
      if (diff === 0 || diff === 1) current = s.current;
    }
    return { lastPlayed: s.lastPlayed, current: current, best: Math.max(s.best, current) };
  }

  // Same day: no change. Next day: +1. A missed day or a future saved date: reset to 1.
  function recordPlay(record, runDateKey) {
    var s = sanitizeStreak(record);
    if (!isValidDateKey(runDateKey)) return s;
    var best = s.best;
    if (!s.lastPlayed) {
      return { lastPlayed: runDateKey, current: 1, best: Math.max(best, 1) };
    }
    var diff = dayNumber(runDateKey) - dayNumber(s.lastPlayed);
    if (diff === 0) {
      var same = Math.max(1, s.current);
      return { lastPlayed: s.lastPlayed, current: same, best: Math.max(best, same) };
    }
    if (diff === 1) {
      var next = s.current + 1;
      return { lastPlayed: runDateKey, current: next, best: Math.max(best, next) };
    }
    return { lastPlayed: runDateKey, current: 1, best: Math.max(best, 1) };
  }

  function streakText(record, todayKey) {
    var d = displayStreak(record, todayKey);
    return "Days played in a row: " + d.current + " · Best streak: " + d.best + (d.best === 1 ? " day" : " days");
  }

  return {
    STREAK_KEY: STREAK_KEY,
    STARTER_MISSIONS: STARTER_MISSIONS,
    STARTER_MISSION_IDS: STARTER_MISSION_IDS,
    DEMO_FAMILIES: DEMO_FAMILIES,
    FREE_DEMO_CARD_CODES: FREE_DEMO_CARD_CODES,
    isValidDateKey: isValidDateKey,
    dateKeyFromDate: dateKeyFromDate,
    dayNumber: dayNumber,
    dateSeed: dateSeed,
    guardStarterMission: guardStarterMission,
    missionUsesPaidContent: missionUsesPaidContent,
    missionForDate: missionForDate,
    copyMission: copyMission,
    formatDateLabel: formatDateLabel,
    evaluateMission: evaluateMission,
    countdownText: countdownText,
    freshStreak: freshStreak,
    sanitizeStreak: sanitizeStreak,
    displayStreak: displayStreak,
    recordPlay: recordPlay,
    streakText: streakText,
    readStreak: readStreak,
    writeStreak: writeStreak
  };
});
