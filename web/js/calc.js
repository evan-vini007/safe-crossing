// Same formulas as safecrossing/calc.py. tests/test_calc.py runs both and compares.
(function (root) {
  var WALKERS = {
    adult: { label: "Adult", speed: 1.25, delay: 2.0 },
    child: { label: "Child", speed: 1.0, delay: 3.0 },
    elderly: { label: "Elderly person", speed: 0.97, delay: 3.0 }
  };

  function crossingTime(widthM, speedMs, delayS) {
    if (!(widthM > 0) || !(speedMs > 0) || !(delayS >= 0)) throw new Error("bad input");
    return widthM / speedMs + delayS;
  }

  function clearDistance(vehicleKmh, crossTimeS) {
    return (vehicleKmh / 3.6) * crossTimeS;
  }

  function gapsFromTimes(times) {
    var t = times.slice().sort(function (a, b) { return a - b; });
    var g = [];
    for (var i = 1; i < t.length; i++) g.push(t[i] - t[i - 1]);
    return g;
  }

  // See mean_wait() in calc.py for the explanation.
  function meanWait(times, needed) {
    var ts = times.slice().sort(function (a, b) { return a - b; });
    if (ts.length < 2) return { wait: null, unresolved: 1 };
    var gaps = gapsFromTimes(ts), n = gaps.length;
    var nextLong = new Array(n + 1).fill(null);
    for (var i = n - 1; i >= 0; i--) nextLong[i] = gaps[i] >= needed ? ts[i] : nextLong[i + 1];
    var total = 0, resolved = 0;
    for (i = 0; i < n; i++) {
      var g = gaps[i], a0 = ts[i], a1 = ts[i + 1], later = nextLong[i + 1];
      if (g >= needed) {
        resolved += g - needed;
        if (later !== null) {
          var lo = a1 - needed, w = needed;
          total += (later - lo) * w - (w * w) / 2;
          resolved += w;
        }
      } else if (later !== null) {
        total += (later - a0) * g - (g * g) / 2;
        resolved += g;
      }
    }
    var span = ts[ts.length - 1] - ts[0];
    var unresolved = span > 0 ? Math.max(0, 1 - resolved / span) : 1;
    return { wait: resolved > 0 ? total / resolved : null, unresolved: unresolved };
  }

  function gapSummary(times, neededByWalker) {
    var gaps = gapsFromTimes(times);
    var out = {
      vehicles: times.length,
      gaps: gaps.length,
      longest_gap_s: gaps.length ? Math.max.apply(null, gaps) : null,
      duration_s: times.length > 1 ? Math.max.apply(null, times) - Math.min.apply(null, times) : 0,
      by_walker: {}
    };
    Object.keys(neededByWalker).forEach(function (k) {
      var need = neededByWalker[k];
      var ok = gaps.filter(function (g) { return g >= need; }).length;
      var mw = meanWait(times, need);
      out.by_walker[k] = {
        needed_s: need, long_enough: ok, share: gaps.length ? ok / gaps.length : null,
        mean_wait_s: mw.wait, unresolved_share: mw.unresolved
      };
    });
    return out;
  }

  // Calculated estimate, not a field count. See expected_wait_random() in calc.py.
  // Assumes vehicles arrive at random: average wait = (e^(qT) - qT - 1) / q.
  function expectedWaitRandom(vehiclesPerHour, neededS) {
    if (!(vehiclesPerHour > 0) || !(neededS > 0)) throw new Error("bad input");
    var q = vehiclesPerHour / 3600;
    return (Math.exp(q * neededS) - q * neededS - 1) / q;
  }

  // Reads walker settings saved by the stop finder page, if any.
  function loadSettings() {
    var s = { walkers: JSON.parse(JSON.stringify(WALKERS)), vehicleKmh: 80, laneWidth: 3.5 };
    try {
      var saved = JSON.parse(localStorage.getItem("sc_settings") || "null");
      if (saved && saved.walkers) s = saved;
    } catch (e) { /* storage blocked: use defaults */ }
    return s;
  }

  function saveSettings(s) {
    try { localStorage.setItem("sc_settings", JSON.stringify(s)); } catch (e) { }
  }

  // Width of one crossing stage for a stop, using the current lane width.
  function stageWidth(stop, laneWidth) {
    return stop.width_source === "map" ? stop.width_m : stop.lanes * laneWidth;
  }

  root.SC = {
    WALKERS: WALKERS, crossingTime: crossingTime, clearDistance: clearDistance,
    gapsFromTimes: gapsFromTimes, meanWait: meanWait, gapSummary: gapSummary,
    expectedWaitRandom: expectedWaitRandom, WHAT_IF_KMH: [40, 60, 80, 100],
    loadSettings: loadSettings, saveSettings: saveSettings, stageWidth: stageWidth
  };
  if (typeof module !== "undefined") module.exports = root.SC;
})(typeof window !== "undefined" ? window : globalThis);
