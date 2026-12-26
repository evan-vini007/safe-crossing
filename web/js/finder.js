(function () {
  var D = window.SC_DATA, S = SC.loadSettings();
  var SOURCES = {
    adult: "Speed: 15th percentile walking speed, ages 14-64 (Knoblauch et al., 1996). Delay: our assumption.",
    child: "Speed: our assumption, between the adult value and 0.88 m/s reported for preschool children. Delay: HCM default 3 s.",
    elderly: "Speed: 15th percentile walking speed, age 65+ (Knoblauch et al., 1996). Delay: HCM default 3 s."
  };
  var near = +(localStorage_get("sc_near") || D.near_m);
  var DEMO_STOP = 3259612618;  // Pattipulam Kaavamaram: the page opens on this stop
  var selected = +(new URLSearchParams(location.search).get("stop") || DEMO_STOP);
  var filter = "all";
  // Satellite result: colour, shape and words together, so meaning never depends on colour alone.
  var SAT = {
    "none visible": { fill: "#B92D1B", shape: "circle", word: "None visible" },
    "unclear": { fill: "#F5B700", shape: "diamond", word: "Unclear" },
    "crossing visible": { fill: "#0B5D3B", shape: "square", word: "Crossing visible" }
  };
  function satGroup(s) { return s.imagery_check ? s.imagery_check.result : "unclear"; }

  function localStorage_get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function localStorage_set(k, v) { try { localStorage.setItem(k, v); } catch (e) { } }
  function fmt(x, d) { return x === null || x === undefined ? "" : (+x).toFixed(d || 0); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }

  function need(stop, key) {
    var w = S.walkers[key], width = SC.stageWidth(stop, S.laneWidth);
    var t = SC.crossingTime(width, w.speed, w.delay);
    return { width: width, time: t, clear: SC.clearDistance(S.vehicleKmh, t), stages: stop.divided ? 2 : 1 };
  }

  // Corrected ranking: satellite image result first, then the map rule.
  function imageGroup(s) {
    if (s.nearest_m !== null && s.nearest_m <= near) return 2;
    var r = s.imagery_check ? s.imagery_check.result : "unclear";
    return r === "none visible" ? 0 : (r === "unclear" ? 1 : 2);
  }

  function ranked() {
    var m = mapRanked(), pos = {};
    m.forEach(function (s, i) { pos[s.id] = i + 1; });
    return m.slice().sort(function (a, b) {
      return (imageGroup(a) - imageGroup(b)) || (pos[a.id] - pos[b.id]);
    }).map(function (s) { return { s: s, mapRank: pos[s.id] }; });
  }

  function mapRanked() {
    var big = 1e9;
    return D.stops.slice().sort(function (a, b) {
      var da = a.nearest_m === null ? big : a.nearest_m, db = b.nearest_m === null ? big : b.nearest_m;
      var ga = da > near ? 0 : 1, gb = db > near ? 0 : 1;
      if (ga !== gb) return ga - gb;
      if (da !== db) return db - da;
      var ea = need(a, "elderly"), eb = need(b, "elderly");
      return (eb.time * eb.stages - ea.time * ea.stages) || (a.map_rank - b.map_rank);  // ties keep the order from build_stops.py
    });
  }

  function distText(m) { return m === null ? "none within 2 km" : m; }

  function renderAssumptions() {
    var tb = document.querySelector("#assume tbody");
    tb.innerHTML = "";
    Object.keys(S.walkers).forEach(function (k) {
      var w = S.walkers[k], tr = document.createElement("tr");
      tr.innerHTML = "<td>" + w.label + "</td>" +
        '<td><input type="number" step="0.05" min="0.3" max="2" data-k="' + k + '" data-f="speed" value="' + w.speed + '"></td>' +
        '<td><input type="number" step="0.5" min="0" max="10" data-k="' + k + '" data-f="delay" value="' + w.delay + '"></td>' +
        '<td class="small">' + SOURCES[k] + "</td>";
      tb.appendChild(tr);
    });
    tb.querySelectorAll("input").forEach(function (inp) {
      inp.addEventListener("change", function () {
        var v = parseFloat(inp.value);
        if (v > 0 || (inp.dataset.f === "delay" && v >= 0)) { S.walkers[inp.dataset.k][inp.dataset.f] = v; SC.saveSettings(S); render(); }
      });
    });
    document.getElementById("veh").value = S.vehicleKmh;
    document.getElementById("lane").value = S.laneWidth;
    document.getElementById("near").value = near;
  }

  function renderDetail() {
    var s = D.stops.filter(function (x) { return x.id === selected; })[0], box = document.getElementById("detail");
    if (!s) { box.innerHTML = "<p>Select a stop on the map or in the table.</p>"; return; }
    var rows = Object.keys(S.walkers).map(function (k) {
      var n = need(s, k);
      return "<tr><td>" + S.walkers[k].label + '</td><td class="num">' + fmt(n.time, 1) + '</td><td class="num">' + fmt(n.clear) +
        '</td><td class="num">' + n.stages + "</td></tr>";
    }).join("");
    var w = need(s, "elderly").width;
    var ver = s.imagery_check ? "<b>" + s.imagery_check.result + "</b> (" + esc(s.imagery_check.says) + "; checked " + s.imagery_check.date + ")" : "not checked";
    var whatIf = Object.keys(S.walkers).map(function (k) {
      var t = need(s, k).time;
      return "<tr><td>" + S.walkers[k].label + '</td><td class="num">' + fmt(t, 1) + "</td>" +
        SC.WHAT_IF_KMH.map(function (v) { return '<td class="num">' + fmt(SC.clearDistance(v, t)) + "</td>"; }).join("") + "</tr>";
    }).join("");
    var el_ = need(s, "elderly"), sat = SAT[satGroup(s)];
    var noMap = s.nearest_m === null || s.nearest_m > near;
    box.innerHTML =
      "<h2>" + esc(s.name) + "</h2>" +
      '<div class="btn-row"><button class="go" onclick="location.href=\'gaps.html?stop=' + s.id + '\'">Measure gaps at this stop</button> ' +
      '<button onclick="location.href=\'letter.html?stop=' + s.id + '\'">Make request letter</button></div>' +
      '<div class="figs">' +
      '<div class="fig"><span class="v">' + fmt(el_.time, 1) + ' s</span><span class="l">gap an elderly person needs for each ' + (s.divided ? "half" : "crossing") + "</span></div>" +
      '<div class="fig"><span class="v">' + fmt(el_.clear) + ' m</span><span class="l">clear road needed at ' + S.vehicleKmh + " km/h</span></div>" +
      '<div class="fig' + (noMap ? " alert" : "") + '"><span class="v">' + (s.nearest_m === null ? "over 2 km" : s.nearest_m + " m") +
      '</span><span class="l">to the nearest mapped crossing' + (s.nearest_m === null ? " (no mapped crossing within 2 km)" : "") + "</span></div></div>" +
      "<p>" + dotSvg(satGroup(s)) + " <b>Satellite image check: " + sat.word + ".</b> " + (s.imagery_check ? esc(s.imagery_check.says) + "; checked " + s.imagery_check.date + "." : "Not checked.") + "</p>" +
      '<p>Location: ' + s.lat + ", " + s.lon + ' (<a href="https://www.openstreetmap.org/' + s.osm + '" target="_blank" rel="noopener">OSM ' + s.osm + "</a>). " +
      s.part + " part of ECR.</p>" +
      "<p>Road: " + (s.divided ? "divided road (two carriageways with a median), so a person crosses in <b>two halves</b> and waits at the median. " : "single carriageway. ") +
      "Each half: " + s.lanes + " lanes" + (s.lanes_source === "assumed" ? " (assumed, not in map)" : "") + ", width used " + fmt(w, 1) + " m. " +
      "Nearest mapped crossing: <b>" + (s.nearest_m === null ? "no mapped crossing within 2 km" : s.nearest_m + " m (" + s.nearest_kind + ")") + "</b>. " +
      "Nearest mapped traffic signal: " + (s.nearest_signal_m === null ? "none within 2 km" : s.nearest_signal_m + " m") + ".</p>" +
      (s.nearest_m !== null ? "<p>An elderly person who walks to the nearest mapped crossing and back walks an extra " +
        fmt(2 * s.nearest_m / S.walkers.elderly.speed / 60, 1) + " minutes.</p>" : "") +
      "<div class='table-wrap'><table><thead><tr><th>Person</th><th class='num'>Gap needed for each half (s)</th><th class='num'>Clear distance needed at " +
      S.vehicleKmh + " km/h (m)</th><th class='num'>Halves</th></tr></thead><tbody>" + rows + "</tbody></table></div>" +
      "<h3>What if traffic is faster or slower?</h3><p class='small'>Clear road needed (m) for each half at each vehicle speed. Same crossing times as above.</p>" +
      "<div class='table-wrap'><table id='whatif'><thead><tr><th>Person</th><th class='num'>Gap needed (s)</th>" +
      SC.WHAT_IF_KMH.map(function (v) { return "<th class='num'>" + v + " km/h</th>"; }).join("") + "</tr></thead><tbody>" + whatIf + "</tbody></table></div>";
    if (window.RoadDemo) RoadDemo.setWidth(w);
    document.getElementById("nav-gaps").href = "gaps.html?stop=" + s.id;
    document.getElementById("nav-letter").href = "letter.html?stop=" + s.id;
  }

  function renderTable(list) {
    var tb = document.querySelector("#stops tbody");
    tb.innerHTML = "";
    list.forEach(function (x, i) { x.rank = i + 1; });
    list.filter(function (x) { return filter === "all" || satGroup(x.s) === filter; }).forEach(function (x) {
      var s = x.s, tr = document.createElement("tr"), n = need(s, "elderly");
      tr.className = "click" + (s.id === selected ? " sel" : "");
      tr.innerHTML = '<td class="num">' + x.rank + '</td><td class="num">' + x.mapRank + "</td><td>" + esc(s.name) + '</td><td class="hide-sm">' + s.part + '</td><td class="hide-sm">' +
        (s.divided ? "divided, " : "") + s.lanes + " lanes" + (s.divided ? " each way" : "") + '</td><td class="num">' + distText(s.nearest_m) +
        '</td><td class="num hide-sm">' + distText(s.nearest_signal_m) + '</td><td class="num hide-sm">' + fmt(n.time, 1) + "</td><td>" +
        dotSvg(satGroup(s)) + " " + (s.imagery_check ? s.imagery_check.result : "not checked") + "</td>";
      tr.addEventListener("click", function () { select(s.id, true); });
      tb.appendChild(tr);
    });
  }

  function dotSvg(g) {
    var st = SAT[g], shape = st.shape === "circle" ? '<circle cx="8" cy="8" r="6"' : st.shape === "diamond" ? '<path d="M8 1 L15 8 L8 15 L1 8 Z"' : '<rect x="2" y="2" width="12" height="12"';
    return '<svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true" style="vertical-align:-2px">' + shape + ' fill="' + st.fill + '" stroke="#1b1f22" stroke-width="1.5"/></svg>';
  }

  // satellite bar (to scale), its key, the map key and the filter buttons
  function renderSat() {
    var sm = D.summary, parts = [["vis", sm.checked_no_mapped_but_crossing_visible, "crossing visible"], ["none", sm.checked_no_mapped_none_visible, "none visible"], ["unc", sm.checked_no_mapped_unclear, "unclear"]];
    var tot = parts.reduce(function (a, p) { return a + p[1]; }, 0), bar = document.getElementById("satbar");
    bar.innerHTML = parts.map(function (p) { return '<div class="' + p[0] + '" style="width:' + (100 * p[1] / tot) + '%">' + p[1] + "</div>"; }).join("");
    bar.setAttribute("aria-label", parts.map(function (p) { return p[1] + " " + p[2]; }).join(", "));
    document.getElementById("satkey").innerHTML = parts.map(function (p) { return "<span>" + dotSvg(p[2]) + " <b>" + p[1] + "</b> " + p[2] + "</span>"; }).join("");
    document.getElementById("map-key").innerHTML = ["none visible", "unclear", "crossing visible"].map(function (g) { return "<li>" + dotSvg(g) + " Stop: satellite " + g + "</li>"; }).join("") +
      '<li><svg width="16" height="16" aria-hidden="true"><path d="M3 8H13M8 3V13" stroke="#1b1f22" stroke-width="2"/></svg> Mapped crossing</li>' +
      '<li><svg width="16" height="16" aria-hidden="true"><rect x="4" y="4" width="8" height="8" fill="#fff" stroke="#1b1f22"/></svg> Mapped traffic signal</li>' +
      '<li><svg width="16" height="16" aria-hidden="true"><path d="M1 8H15" stroke="#1b1f22" stroke-dasharray="3 2"/></svg> South end of Chennai city (approx.)</li>';
    var counts = { all: D.stops.length };
    D.stops.forEach(function (s) { var g = satGroup(s); counts[g] = (counts[g] || 0) + 1; });
    var fl = [["all", "All stops"], ["none visible", "None visible"], ["unclear", "Unclear"], ["crossing visible", "Crossing visible"]];
    var fb = document.getElementById("filters");
    fb.innerHTML = fl.map(function (f) { return '<button type="button" data-f="' + f[0] + '" aria-pressed="' + (filter === f[0]) + '">' + f[1] + " (" + (counts[f[0]] || 0) + ")</button>"; }).join("");
    fb.querySelectorAll("button").forEach(function (b) { b.onclick = function () { filter = b.dataset.f; renderSat(); renderTable(ranked()); }; });
  }

  function render() {
    var list = ranked();
    var noNear = D.stops.filter(function (s) { return s.nearest_m === null || s.nearest_m > near; }).length;
    document.getElementById("summary").textContent = D.stops.length + " stops within 30 m of the ECR. " + noNear +
      " have no mapped crossing within " + near + " m. " + D.summary.crossing_features + " mapped crossings and " + D.summary.footbridges_or_underpasses + " mapped footbridges or underpasses on this road.";
    document.querySelectorAll(".near-m").forEach(function (e) { e.textContent = near; });
    drawMap(document.getElementById("map"), D, {
      box: [D.summary.lat_range[0] - 0.005, 80.17, D.summary.lat_range[1] + 0.005, 80.275], width: 280,
      stops: D.stops, selectedId: selected, near: near, onSelect: function (id) { select(id, false); }, scaleM: 5000, cityLat: 12.885,
      stopStyle: function (s) { return SAT[satGroup(s)]; }, dot: 4.5
    });
    renderTable(list);
    renderDetail();
  }

  function select(id, scroll) {
    selected = id;
    localStorage_set("sc_stop", id);
    history.replaceState(null, "", "?stop=" + id);
    render();
    if (scroll) document.getElementById("detail").scrollIntoView({ behavior: "smooth" });
  }

  document.getElementById("osm-date").textContent = (D.summary.osm_downloaded_utc || "").slice(0, 10);
  document.getElementById("maxsp").textContent = D.summary.ecr_segments_with_maxspeed;
  document.getElementById("nseg").textContent = D.summary.ecr_way_segments;
  document.getElementById("ver-zebra").textContent = D.summary.checked_no_mapped_but_crossing_visible;
  document.getElementById("ver-n").textContent = D.summary.checked_no_mapped_within_300m;
  document.getElementById("ver-none").textContent = D.summary.checked_no_mapped_none_visible;
  document.getElementById("ver-unc").textContent = D.summary.checked_no_mapped_unclear;
  document.getElementById("veh").addEventListener("change", function (e) { var v = +e.target.value; if (v > 0) { S.vehicleKmh = v; SC.saveSettings(S); render(); } });
  document.getElementById("lane").addEventListener("change", function (e) { var v = +e.target.value; if (v > 0) { S.laneWidth = v; SC.saveSettings(S); render(); } });
  document.getElementById("near").addEventListener("change", function (e) { var v = +e.target.value; if (v > 0) { near = v; localStorage_set("sc_near", v); render(); } });
  document.getElementById("reset").addEventListener("click", function () {
    S = { walkers: JSON.parse(JSON.stringify(SC.WALKERS)), vehicleKmh: 80, laneWidth: 3.5 }; near = D.near_m;
    SC.saveSettings(S); localStorage_set("sc_near", near); renderAssumptions(); render();
  });
  renderAssumptions();
  renderSat();
  render();
})();
