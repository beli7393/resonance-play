/* Resonance daily starter mission, device streak and device mission bests.
   Pure logic, no DOM, no network. Works in the browser (window.ResonanceDaily)
   and in Node for the checker tests. A local calendar date only selects from the
   small fixed starter-mission allowlist; it never adds cards, packs or paid content. */
(function (root, factory) {
  "use strict";
  var api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  if (root) root.ResonanceDaily = api;
})(typeof window !== "undefined" ? window : null, function () {
  "use strict";

  // Pool version 2 adds 8 starter missions. The streak key and its shape do not change.
  // Mission bests live in their own key, so a pool version change never rewrites a streak.
  var POOL_VERSION = 2;
  var STREAK_KEY = "resonance-streak";
  var MISSION_BEST_KEY = "resonance-mission-bests";
  var THEMES = [
    { id: "speed", label: "Speed", blurb: "Fast finishes with a strong final turn." },
    { id: "defence", label: "Defence", blurb: "Hold Harmony and keep Dissonance low." },
    { id: "combo", label: "Combo", blurb: "Build Chains through the deck." },
    { id: "risk", label: "Risk", blurb: "Take the tight final line." }
  ];
  var THEME_IDS = ["speed", "defence", "combo", "risk"];
  var STARTER_MISSIONS = [
    {
      id: "flash-finish",
      title: "Flash Finish",
      task: "Win with at least 10 cards in the final turn.",
      theme: "speed",
      starter: true,
      family: null,
      finalAttune: null,
      minFinalTurnCards: 10
    },
    {
      id: "signal-finish",
      title: "Signal Finish",
      task: "Win after choosing Attune Signal on the final round.",
      theme: "speed",
      starter: true,
      family: null,
      finalAttune: "signal"
    },
    {
      id: "helmsman-dash",
      title: "Helmsman Dash",
      task: "Win as CREW with at least 26 Harmony in the final turn.",
      theme: "speed",
      starter: true,
      family: "crew",
      finalAttune: null,
      minFinalTurnHarmony: 26
    },
    {
      id: "architect-watch",
      title: "Astronomer Watch",
      task: "Win as ARCHITECT (Astronomer) with 70 Harmony.",
      theme: "defence",
      starter: true,
      family: "architect",
      finalAttune: null
    },
    {
      id: "crew-watch",
      title: "Helmsman Watch",
      task: "Win as CREW (Helmsman) with 70 Harmony.",
      theme: "defence",
      starter: true,
      family: "crew",
      finalAttune: null
    },
    {
      id: "hold-line",
      title: "Hold the Line",
      task: "Win with 6 or less Dissonance.",
      theme: "defence",
      starter: true,
      family: null,
      finalAttune: null,
      maxDissonance: 6
    },
    {
      id: "twin-current",
      title: "Twin Current",
      task: "Win as CREW with 21 or more Chains.",
      theme: "combo",
      starter: true,
      family: "crew",
      finalAttune: null,
      minChains: 21
    },
    {
      id: "star-lattice",
      title: "Star Lattice",
      task: "Win as ARCHITECT with 24 or more Chains.",
      theme: "combo",
      starter: true,
      family: "architect",
      finalAttune: null,
      minChains: 24
    },
    {
      id: "deep-chain",
      title: "Deep Chain",
      task: "Win with 22 or more Chains.",
      theme: "combo",
      starter: true,
      family: null,
      finalAttune: null,
      minChains: 22
    },
    {
      id: "harmony-finish",
      title: "Harmony Finish",
      task: "Win after choosing Attune Harmony on the final round.",
      theme: "risk",
      starter: true,
      family: null,
      finalAttune: "harmony"
    },
    {
      id: "calm-nerves",
      title: "Calm Nerves",
      task: "Win as CREW after choosing Attune Harmony on the final round.",
      theme: "risk",
      starter: true,
      family: "crew",
      finalAttune: "harmony"
    },
    {
      id: "narrow-edge",
      title: "Narrow Edge",
      task: "Win as ARCHITECT after choosing Attune Signal on the final round, with 6 or less Dissonance.",
      theme: "risk",
      starter: true,
      family: "architect",
      finalAttune: "signal",
      maxDissonance: 6
    }
  ];
  var STARTER_MISSION_IDS = [
    "flash-finish", "signal-finish", "helmsman-dash",
    "architect-watch", "crew-watch", "hold-line",
    "twin-current", "star-lattice", "deep-chain",
    "harmony-finish", "calm-nerves", "narrow-edge"
  ];
  var DEMO_FAMILIES = ["crew", "architect"];
  // The 23 cards already shipped in play.html demo-data. No paid card codes.
  var FREE_DEMO_CARD_CODES = [
    "A1", "A2", "B01", "B02", "H1", "H2",
    "S03", "S05", "S06", "S07", "S09", "S11", "S12", "S13", "S14", "S15", "S17", "S19", "S22",
    "S32", "S33", "S34", "S36"
  ];
  // Only data fields on the starter-mission schema. A new key must be added here on purpose.
  var ALLOWED_MISSION_KEYS = [
    "id", "title", "task", "starter", "theme", "family", "finalAttune",
    "minFinalTurnCards", "minFinalTurnHarmony", "minChains", "maxDissonance"
  ];
  var PAID_ONLY_MARKERS = ["broadcast", "deepsky", "deep sky", "campaign", "maker guide", "template", "unlock", "paid"];
  var MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

  if (Object.freeze) {
    for (var fmi = 0; fmi < STARTER_MISSIONS.length; fmi++) Object.freeze(STARTER_MISSIONS[fmi]);
    Object.freeze(STARTER_MISSIONS);
    Object.freeze(STARTER_MISSION_IDS);
    for (var fti = 0; fti < THEMES.length; fti++) Object.freeze(THEMES[fti]);
    Object.freeze(THEMES);
    Object.freeze(THEME_IDS);
    Object.freeze(DEMO_FAMILIES);
    Object.freeze(FREE_DEMO_CARD_CODES);
    Object.freeze(ALLOWED_MISSION_KEYS);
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
    var keys = Object.keys(mission);
    for (var k = 0; k < keys.length; k++) {
      if (ALLOWED_MISSION_KEYS.indexOf(keys[k]) === -1) return true;
    }
    var forbidden = ["cards", "card", "deck", "pack", "packs", "reward", "unlock", "paid"];
    for (var i = 0; i < forbidden.length; i++) {
      if (Object.prototype.hasOwnProperty.call(mission, forbidden[i])) return true;
    }
    if (hasPaidMarker(mission.id) || hasPaidMarker(mission.title) || hasPaidMarker(mission.task)) return true;
    if (typeof mission.theme !== "string" || THEME_IDS.indexOf(mission.theme) === -1) return true;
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

  function weekIndexForDate(dateKey) {
    if (!isValidDateKey(dateKey)) return NaN;
    // Monday starts the week.
    return Math.floor((dayNumber(dateKey) + 3) / 7);
  }

  function themeForDate(dateKey) {
    if (!isValidDateKey(dateKey)) return null;
    var week = weekIndexForDate(dateKey);
    var index = ((week % THEMES.length) + THEMES.length) % THEMES.length;
    return THEMES[index];
  }

  function missionForDate(dateKey) {
    if (!isValidDateKey(dateKey)) return null;
    var day = dayNumber(dateKey);
    var shifted = day + 3;
    var week = Math.floor(shifted / 7);
    var weekday = ((shifted % 7) + 7) % 7; // Monday = 0
    var theme = themeForDate(dateKey);
    if (!theme) return null;
    var pool = [];
    for (var i = 0; i < STARTER_MISSIONS.length; i++) {
      if (STARTER_MISSIONS[i].theme === theme.id) pool.push(STARTER_MISSIONS[i]);
    }
    if (!pool.length) return null;
    var index = ((weekday + week) % pool.length + pool.length) % pool.length;
    return guardStarterMission(pool[index]);
  }

  function copyMission(mission) {
    var out = {
      id: mission.id,
      title: mission.title,
      task: mission.task,
      theme: mission.theme,
      starter: true,
      family: mission.family,
      finalAttune: mission.finalAttune
    };
    var criteria = ["minFinalTurnCards", "minFinalTurnHarmony", "minChains", "maxDissonance"];
    for (var i = 0; i < criteria.length; i++) {
      if (typeof mission[criteria[i]] === "number") out[criteria[i]] = mission[criteria[i]];
    }
    return out;
  }

  function formatDateLabel(dateKey) {
    if (!isValidDateKey(dateKey)) return "";
    var parts = dateKey.split("-");
    return Number(parts[2]) + " " + MONTHS[Number(parts[1]) - 1] + " " + parts[0];
  }

  function numberAtLeast(value, minimum) {
    return typeof value === "number" && isFinite(value) && value >= minimum;
  }

  function numberAtMost(value, maximum) {
    return typeof value === "number" && isFinite(value) && value <= maximum;
  }

  function evaluateMission(mission, result) {
    var m = guardStarterMission(mission);
    if (!m || !isPlainObject(result) || result.win !== true) return false;
    if (typeof result.harmony !== "number" || result.harmony < 70) return false;
    if (m.family && result.family !== m.family) return false;
    if (m.finalAttune && result.finalAttune !== m.finalAttune) return false;
    if (typeof m.maxDissonance === "number" && !numberAtMost(result.dissonance, m.maxDissonance)) return false;
    if (typeof m.minChains === "number" && !numberAtLeast(result.chains, m.minChains)) return false;
    if (typeof m.minFinalTurnCards === "number" && !numberAtLeast(result.finalTurnCards, m.minFinalTurnCards)) return false;
    if (typeof m.minFinalTurnHarmony === "number" && !numberAtLeast(result.finalTurnHarmony, m.minFinalTurnHarmony)) return false;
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

  // Personal best per starter mission. Kept in a separate device key from the streak.
  function sanitizeMissionBests(raw) {
    var clean = {};
    if (!isPlainObject(raw)) return clean;
    for (var i = 0; i < STARTER_MISSION_IDS.length; i++) {
      var id = STARTER_MISSION_IDS[i];
      if (!Object.prototype.hasOwnProperty.call(raw, id)) continue;
      var item = raw[id];
      if (!isPlainObject(item)) continue;
      var score = Math.floor(Number(item.score));
      var turns = Math.floor(Number(item.turns));
      if (!isFinite(score) || !isFinite(turns) || score < 0 || score > 9 || turns < 1 || turns > 99) continue;
      clean[id] = { score: score, turns: turns };
    }
    return clean;
  }

  function readMissionBests(storage) {
    try {
      if (!storage || typeof storage.getItem !== "function") return {};
      var raw = storage.getItem(MISSION_BEST_KEY);
      if (!raw) return {};
      return sanitizeMissionBests(JSON.parse(raw));
    } catch (e) {
      return {};
    }
  }

  function writeMissionBests(storage, record) {
    var clean = sanitizeMissionBests(record);
    try {
      if (storage && typeof storage.setItem === "function") {
        storage.setItem(MISSION_BEST_KEY, JSON.stringify(clean));
      }
    } catch (e) {}
    return clean;
  }

  // Best score and fewest turns update independently for the same mission.
  function recordMissionBest(record, missionId, result) {
    var clean = sanitizeMissionBests(record);
    if (typeof missionId !== "string" || STARTER_MISSION_IDS.indexOf(missionId) === -1) return clean;
    if (!isPlainObject(result)) return clean;
    var rawScore = result.score;
    var rawTurns = result.rounds !== undefined ? result.rounds : result.turns;
    var score = Math.floor(Number(rawScore));
    var turns = Math.floor(Number(rawTurns));
    if (!isFinite(score) || !isFinite(turns) || score < 0 || score > 9 || turns < 1 || turns > 99) return clean;
    var prev = clean[missionId];
    var nextScore = prev ? Math.max(prev.score, score) : score;
    var nextTurns = prev ? Math.min(prev.turns, turns) : turns;
    clean[missionId] = { score: nextScore, turns: nextTurns };
    return clean;
  }

  function formatMissionBest(best, scoreBase) {
    var base = Math.floor(Number(scoreBase));
    if (!isFinite(base) || base < 1 || base > 99) base = 9;
    if (!isPlainObject(best)) return "Personal best: none yet.";
    var score = Math.floor(Number(best.score));
    var turns = Math.floor(Number(best.turns));
    if (!isFinite(score) || !isFinite(turns) || score < 0 || score > base || turns < 1) return "Personal best: none yet.";
    return "Personal best: " + score + "/" + base + " score · " + turns + (turns === 1 ? " turn" : " turns");
  }

  function cleanShareLabel(value, maxLength) {
    var s = typeof value === "string" ? value.replace(/\s+/g, " ").trim() : "";
    if (s.length > maxLength) s = s.slice(0, maxLength).trim();
    return s;
  }

  function shareNumber(value, minimum, maximum) {
    if (typeof value !== "number" || !isFinite(value)) return null;
    var n = Math.floor(value);
    if (n < minimum || n > maximum) return null;
    return n;
  }

  function safeShareUrl(url) {
    var s = typeof url === "string" ? url.trim() : "";
    if (!/^https:\/\/[^\s]+$/.test(s) || s.length > 300) return "";
    return s;
  }

  function normalizeShareFacts(result) {
    if (!isPlainObject(result)) return null;
    var score = shareNumber(result.score, 0, 99);
    var scoreMax = shareNumber(result.scoreMax, 1, 99);
    var harmony = shareNumber(result.harmony, 0, 999);
    var harmonyGoal = shareNumber(result.harmonyGoal, 1, 999);
    var dissonance = shareNumber(result.dissonance, 0, 999);
    var dissonanceLimit = shareNumber(result.dissonanceLimit, 1, 999);
    var rounds = shareNumber(result.rounds, 1, 999);
    var crewName = cleanShareLabel(result.crewName, 40);
    var familyLabel = cleanShareLabel(result.familyLabel, 20);
    if (score === null || scoreMax === null || harmony === null || harmonyGoal === null || dissonance === null || dissonanceLimit === null || rounds === null || !crewName || !familyLabel) return null;
    var missionTitle = cleanShareLabel(result.missionTitle, 80);
    var dateLabel = cleanShareLabel(result.dateLabel, 30);
    var hasMission = !!missionTitle && typeof result.missionPassed === "boolean";
    var streakCurrent = shareNumber(result.streakCurrent, 0, 99999);
    var streakBest = shareNumber(result.streakBest, 0, 99999);
    if (streakCurrent === null || streakBest === null) { streakCurrent = null; streakBest = null; }
    return {
      score: score,
      scoreMax: scoreMax,
      crewName: crewName,
      familyLabel: familyLabel,
      harmony: harmony,
      harmonyGoal: harmonyGoal,
      dissonance: dissonance,
      dissonanceLimit: dissonanceLimit,
      rounds: rounds,
      missionTitle: missionTitle,
      dateLabel: dateLabel,
      hasMission: hasMission,
      missionPassed: result.missionPassed === true,
      streakCurrent: streakCurrent,
      streakBest: streakBest
    };
  }

  // Plain text for the Bluesky compose window. Max 300 characters, real result only.
  function blueskyShareText(result, url) {
    var f = normalizeShareFacts(result);
    var link = safeShareUrl(url);
    if (!f || !link) return "";
    var core = "I scored " + f.score + "/" + f.scoreMax + " in the Resonance free solo demo as " + f.crewName + " (" + f.familyLabel + "): " + f.harmony + " Harmony, " + f.dissonance + " Dissonance, " + f.rounds + " rounds.";
    var mission = "";
    if (f.hasMission) {
      mission = " Daily starter mission" + (f.dateLabel ? " (" + f.dateLabel + ")" : "") + ": " + f.missionTitle + " - " + (f.missionPassed ? "PASSED" : "NOT PASSED") + ".";
    }
    var streak = "";
    if (f.streakCurrent !== null && f.streakBest !== null) {
      streak = " Streak: " + f.streakCurrent + (f.streakCurrent === 1 ? " day" : " days") + " in a row, best " + f.streakBest + ".";
    }
    var linkPart = " Play the free demo: " + link;
    var candidates = [core + mission + streak + linkPart, core + mission + linkPart, core + linkPart];
    for (var i = 0; i < candidates.length; i++) {
      if (candidates[i].length <= 300) return candidates[i];
    }
    var room = 300 - linkPart.length - 1;
    if (room < 1) return "";
    return core.slice(0, room - 1).trim() + "…" + linkPart;
  }

  // Markdown block for Discord. Same real result, no urgency and no extra claims.
  function discordShareText(result, url) {
    var f = normalizeShareFacts(result);
    var link = safeShareUrl(url);
    if (!f || !link) return "";
    var lines = [
      "**Resonance free solo demo** - " + f.crewName + " (" + f.familyLabel + ")",
      "Score: **" + f.score + "/" + f.scoreMax + "** | Harmony " + f.harmony + "/" + f.harmonyGoal + " | Dissonance " + f.dissonance + "/" + f.dissonanceLimit + " | Rounds " + f.rounds
    ];
    if (f.hasMission) {
      lines.push("Daily starter mission" + (f.dateLabel ? " (" + f.dateLabel + ")" : "") + ": **" + f.missionTitle + " - " + (f.missionPassed ? "PASSED" : "NOT PASSED") + "**");
    }
    if (f.streakCurrent !== null && f.streakBest !== null) {
      lines.push("Streak: " + f.streakCurrent + (f.streakCurrent === 1 ? " day" : " days") + " in a row (best " + f.streakBest + ")");
    }
    lines.push("Play the free demo: " + link);
    return lines.join("\n");
  }

  return {
    POOL_VERSION: POOL_VERSION,
    STREAK_KEY: STREAK_KEY,
    MISSION_BEST_KEY: MISSION_BEST_KEY,
    THEMES: THEMES,
    THEME_IDS: THEME_IDS,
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
    themeForDate: themeForDate,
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
    writeStreak: writeStreak,
    sanitizeMissionBests: sanitizeMissionBests,
    readMissionBests: readMissionBests,
    writeMissionBests: writeMissionBests,
    recordMissionBest: recordMissionBest,
    formatMissionBest: formatMissionBest,
    blueskyShareText: blueskyShareText,
    discordShareText: discordShareText
  };
});
