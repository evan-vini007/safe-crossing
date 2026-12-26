(function () {
  var D = window.SC_DATA || { stops: [] }, S = SC.loadSettings();
  var stopId = +(new URLSearchParams(location.search).get("stop") || lsGet("sc_stop") || 0);
  var stop = D.stops.filter(function (s) { return s.id === stopId; })[0] || null;
  var count = null, t0 = null, timer = null, running = false;
  var $ = function (id) { return document.getElementById(id); };

  function lsGet(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function lsSet(k, v) { try { localStorage.setItem(k, v); return true; } catch (e) { return false; } }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function f1(x) { return x === null || x === undefined ? "-" : x.toFixed(1); }
  function mmss(s) { s = Math.floor(s); return Math.floor(s / 60) + ":" + ("0" + (s % 60)).slice(-2); }

  if (stop) {
    $("stop-name").textContent = stop.name;
    $("stop-info").innerHTML = stop.lat + ", " + stop.lon + ". " + (stop.divided ? "Divided road: count each carriageway separately. " : "") +
      '<a href="gaps.html?stop=custom">Counting at a stop that is not in our map data?</a>';
    $("width").value = SC.stageWidth(stop, S.laneWidth);
    $("stream").value = stop.divided ? "near carriageway" : "both directions";
    if ($("nav-finder")) $("nav-finder").href = "index.html?stop=" + stop.id;   // not in the offline copy
    if ($("nav-letter")) $("nav-letter").href = "letter.html?stop=" + stop.id;
  } else {
    // A stop that is not in our map data (for example a bus stop near the user's own village)
    $("width").value = 7;
    $("custom-stop").style.display = "block";
    $("stop-name").textContent = "other stop";
    try {
      var cs = JSON.parse(lsGet("sc_custom_stop") || "null");
      if (cs) { $("c-name").value = cs.name || ""; $("c-lat").value = cs.lat || ""; $("c-lon").value = cs.lon || ""; $("c-road").value = cs.road || ""; }
    } catch (e) { }
  }

  function needed(width) {
    var o = {};
    Object.keys(S.walkers).forEach(function (k) { o[k] = SC.crossingTime(width, S.walkers[k].speed, S.walkers[k].delay); });
    return o;
  }

  function showResults() {
    var box = $("results");
    if (count && !running) {
      $("count").textContent = count.times.length;
      $("clock").textContent = mmss(count.times.length > 1 ? count.times[count.times.length - 1] - count.times[0] : 0);
    }
    $("sample-flag").innerHTML = count && count.sample ?
      '<p class="sample">SAMPLE DATA. These taps are made-up numbers for testing and demonstration. They are not a field count.</p>' : "";
    if (running) {
      // No live "long enough" signal while counting: results appear only after Stop.
      box.innerHTML = '<p class="counting">Counting. Keep tapping. Results appear when you press Stop.</p>';
      return;
    }
    if (!count || count.times.length < 2) { box.innerHTML = "<p>No count yet. At least two taps are needed.</p>"; return; }
    var r = SC.gapSummary(count.times, needed(count.width));
    var rows = Object.keys(r.by_walker).map(function (k) {
      var b = r.by_walker[k];
      return "<tr><td>" + S.walkers[k].label + '</td><td class="num">' + f1(b.needed_s) + '</td><td class="num">' + b.long_enough +
        " of " + r.gaps + " (" + Math.round(100 * b.share) + '%)</td><td class="num">' + (b.mean_wait_s === null ? "no safe gap seen" : f1(b.mean_wait_s)) +
        "</td></tr>";
    }).join("");
    var short = r.duration_s < 900;
    box.innerHTML =
      '<p class="sign" style="font-size:19px">' + mmss(r.duration_s) + " counted (min:s), " + r.vehicles + " vehicles" +
      (short ? ' <b style="color:#B92D1B">Shorter than 15 minutes: results not reliable.</b>' : "") + "</p>" +
      '<div id="gap-chart"></div>' +
      "<div class='table-wrap'><table><thead><tr><th>Person</th><th class='num'>Gap needed (s)</th><th class='num'>Gaps long enough</th><th class='num'>Average wait for a safe gap (s)</th></tr></thead><tbody>" +
      rows + "</tbody></table></div>" +
      '<p class="small">Average wait is for a person who arrives at a random time during the count. It assumes they start the moment a long enough gap begins, and that drivers do not stop for them.' +
      (count.stream !== "both directions" ? " This is for one carriageway only. On a divided road the person must also find a gap on the other carriageway." : "") + "</p>" +
      "<details><summary>Count details</summary><div class='inner'><table><tbody>" +
      "<tr><th>Stop</th><td>" + esc(count.stop_name || "not set") + "</td></tr>" +
      "<tr><th>Counted</th><td>" + esc(count.stream) + ", width " + count.width + " m</td></tr>" +
      "<tr><th>Started</th><td>" + esc(count.started || "") + "</td></tr>" +
      "<tr><th>Length of count</th><td>" + mmss(r.duration_s) + " (min:s)" + (short ? " <b>Shorter than 15 minutes: results not reliable.</b>" : "") + "</td></tr>" +
      "<tr><th>Vehicles</th><td>" + r.vehicles + " (" + Math.round(r.vehicles / Math.max(r.duration_s, 1) * 3600) + " per hour)</td></tr>" +
      "<tr><th>Gaps</th><td>" + r.gaps + "</td></tr>" +
      "<tr><th>Longest gap</th><td>" + f1(r.longest_gap_s) + " s</td></tr>" +
      "</tbody></table></div></details>";
    drawChart(SC.gapsFromTimes(count.times), r.by_walker.elderly.needed_s);
  }

  // One bar per gap, in the order they happened, with a line at the gap an elderly person needs.
  function drawChart(gaps, need) {
    var box = document.getElementById("gap-chart"), narrow = box.clientWidth < 480;
    var NS = "http://www.w3.org/2000/svg", W = narrow ? 360 : 600, H = narrow ? 220 : 230, L = narrow ? 34 : 40, B = 14, T = 12, fs = narrow ? 13 : 13;
    var top = Math.max(need * 2, Math.min(Math.max.apply(null, gaps), need * 4)), bw = (W - L - 8) / gaps.length;
    var y = function (v) { return H - B - (Math.min(v, top) / top) * (H - B - T); };
    var svg = document.createElementNS(NS, "svg");
    svg.setAttribute("viewBox", "0 0 " + W + " " + H);
    svg.setAttribute("role", "img");
    var nOk = gaps.filter(function (g) { return g >= need; }).length;
    svg.setAttribute("aria-label", gaps.length + " gaps; " + nOk + " are at least " + need.toFixed(1) + " s, the gap an elderly person needs");
    var h = '<rect x="0" y="0" width="' + W + '" height="' + H + '" fill="#fff"/>';
    [0, 0.5, 1].forEach(function (f) {
      var v = top * f, yy = y(v).toFixed(1);
      h += '<line x1="' + L + '" x2="' + (W - 6) + '" y1="' + yy + '" y2="' + yy + '" stroke="#e1e6e2"/>' +
        '<text x="' + (L - 6) + '" y="' + (+yy + 4) + '" font-size="' + fs + '" text-anchor="end" fill="#3d4448">' + Math.round(v) + " s</text>";
    });
    gaps.forEach(function (g, i) {
      var x = L + i * bw, yy = y(g), ok = g >= need;
      h += '<rect x="' + (x + bw * 0.12).toFixed(1) + '" y="' + yy.toFixed(1) + '" width="' + Math.max(bw * 0.76, 0.8).toFixed(1) + '" height="' + (H - B - yy).toFixed(1) +
        '" fill="' + (ok ? "#0B5D3B" : "#9aa1a7") + '"/>';
    });
    var ny = y(need).toFixed(1);
    h += '<line x1="' + L + '" x2="' + (W - 6) + '" y1="' + ny + '" y2="' + ny + '" stroke="#B92D1B" stroke-width="3" stroke-dasharray="8 4"/>' +
      (function () {
        var lab = "Elderly person needs " + need.toFixed(1) + " s", lw = lab.length * (fs + 1) * 0.56 + 10;
        return '<rect x="' + (W - 8 - lw) + '" y="' + (ny - fs - 12) + '" width="' + lw + '" height="' + (fs + 8) + '" fill="#fff" stroke="#B92D1B"/>' +
          '<text x="' + (W - 13) + '" y="' + (ny - 9) + '" font-size="' + (fs + 1) + '" text-anchor="end" fill="#B92D1B" font-weight="bold">' + lab + "</text>";
      })() +
      '<line x1="' + L + '" x2="' + (W - 6) + '" y1="' + (H - B) + '" y2="' + (H - B) + '" stroke="#43484E"/>' +
      "";
    svg.innerHTML = h;
    box.appendChild(svg);
    var cap = document.createElement("p");
    cap.className = "small";
    cap.textContent = "Each bar is one gap between two vehicles, in the order counted (seconds). Dashed red line: the gap an elderly person needs. Bars reaching above it: " +
      nOk + " of " + gaps.length + "." + (Math.max.apply(null, gaps) > top ? " Very long gaps are cut at " + Math.round(top) + " s." : "");
    box.appendChild(cap);
  }

  function setButtons(isRunning) {
    running = isRunning;
    $("start").disabled = running; $("stop").disabled = !running; $("tap").disabled = !running; $("undo").disabled = !running;
    var has = count && count.times.length > 1 && !running;
    $("save").disabled = !has; $("csv").disabled = !has; $("to-letter").disabled = !has;
  }

  $("start").onclick = function () {
    var w = parseFloat($("width").value);
    if (!(w > 0)) { alert("Enter the width of what you are counting."); return; }
    count = { stop_id: stop ? stop.id : "custom", stop_name: stop ? stop.name : ($("c-name").value.trim() || "unnamed stop"),
      road: stop ? null : $("c-road").value.trim() || null,
      lat: stop ? stop.lat : parseFloat($("c-lat").value) || null, lon: stop ? stop.lon : parseFloat($("c-lon").value) || null,
      stream: $("stream").value, width: w,
      started: new Date().toLocaleString(), times: [], sample: false };
    t0 = performance.now();
    timer = setInterval(function () { $("clock").textContent = mmss((performance.now() - t0) / 1000); }, 500);
    $("count").textContent = 0;
    setButtons(true); showResults();
  };
  $("tap").onclick = function () {
    count.times.push(Math.round((performance.now() - t0) / 100) / 10);
    $("count").textContent = count.times.length;
    if (navigator.vibrate) navigator.vibrate(30);
  };
  $("undo").onclick = function () { count.times.pop(); $("count").textContent = count.times.length; };
  $("stop").onclick = function () { clearInterval(timer); setButtons(false); showResults(); };

  function toCSV(c) {
    var lines = ["stop_osm_node,stop_name,stream,width_m,started,tap,seconds_from_start,data_type"];
    c.times.forEach(function (t, i) {
      lines.push([c.stop_id || "", '"' + (c.stop_name || "").replace(/"/g, "'") + '"', c.stream, c.width, '"' + (c.started || "") + '"', i + 1, t,
        c.sample ? "SAMPLE DATA - not a field count" : "field count"].join(","));
    });
    return lines.join("\r\n") + "\r\n";
  }

  $("csv").onclick = function () {
    var blob = new Blob([toCSV(count)], { type: "text/csv" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "gap_count_" + (count.stop_id || "stop") + (count.sample ? "_SAMPLE" : "") + ".csv";
    document.body.appendChild(a); a.click(); a.remove();
  };

  function savedList() { try { return JSON.parse(lsGet("sc_counts") || "[]"); } catch (e) { return []; } }
  function showSaved() {
    var list = savedList(), box = $("saved");
    if (!list.length) { box.innerHTML = "<p>None.</p>"; return; }
    box.innerHTML = "<table><thead><tr><th>Stop</th><th>Counted</th><th>Started</th><th class='num'>Vehicles</th><th></th></tr></thead><tbody>" +
      list.map(function (c, i) {
        return "<tr><td>" + esc(c.stop_name) + (c.sample ? " <b>(SAMPLE DATA)</b>" : "") + "</td><td>" + esc(c.stream) + "</td><td>" + esc(c.started) +
          '</td><td class="num">' + c.times.length + '</td><td><button data-open="' + i + '">Open</button> <button data-del="' + i + '">Delete</button></td></tr>';
      }).join("") + "</tbody></table>";
    box.querySelectorAll("[data-open]").forEach(function (b) { b.onclick = function () { count = savedList()[+b.dataset.open]; setButtons(false); showResults(); }; });
    box.querySelectorAll("[data-del]").forEach(function (b) {
      b.onclick = function () { if (confirm("Delete this count?")) { var l = savedList(); l.splice(+b.dataset.del, 1); lsSet("sc_counts", JSON.stringify(l)); showSaved(); } };
    });
  }
  $("save").onclick = function () {
    var l = savedList(); l.push(count);
    if (lsSet("sc_counts", JSON.stringify(l))) showSaved(); else alert("This browser blocks saving. Use Export CSV.");
  };
  $("to-letter").onclick = function () {
    if (!count.stop_id) count.stop_id = "custom";
    if (count.stop_id === "custom") {
      lsSet("sc_custom_stop", JSON.stringify({ name: count.stop_name, road: count.road, lat: count.lat, lon: count.lon,
        divided: count.stream !== "both directions", width: count.width }));
    }
    lsSet("sc_count_" + count.stop_id + "_" + count.stream, JSON.stringify(count));
    location.href = "letter.html?stop=" + count.stop_id;
  };
  $("load-sample").onclick = function () {
    var smp = D.sample;
    if (!smp) { alert("Sample data not found."); return; }
    var st = D.stops.filter(function (s) { return s.id === smp.stop_id; })[0];
    var stream = smp.streams[$("stream").value] ? $("stream").value : "near carriageway";
    count = { stop_id: smp.stop_id, stop_name: smp.stop_name, stream: stream, width: st ? SC.stageWidth(st, S.laneWidth) : 7,
      started: "SAMPLE DATA", times: smp.streams[stream].slice(), sample: true };
    setButtons(false); showResults();
  };
  $("import").onchange = function (e) {
    var file = e.target.files[0];
    if (!file) return;
    var rd = new FileReader();
    rd.onload = function () {
      var lines = rd.result.split(/\r?\n/).filter(Boolean), head = lines.shift().split(",");
      var ix = function (n) { return head.indexOf(n); };
      var rows = lines.map(function (l) { return l.match(/("[^"]*"|[^,]*)(,|$)/g).map(function (x) { return x.replace(/,$/, "").replace(/^"|"$/g, ""); }); });
      if (ix("seconds_from_start") < 0 || !rows.length) { alert("Not a Safe Crossing gap count CSV."); return; }
      var r0 = rows[0], id = +r0[ix("stop_osm_node")] || null;
      var st = D.stops.filter(function (s) { return s.id === id; })[0];
      count = { stop_id: id, stop_name: r0[ix("stop_name")], stream: r0[ix("stream")],
        width: ix("width_m") >= 0 ? +r0[ix("width_m")] : (st ? SC.stageWidth(st, S.laneWidth) : 7),
        started: ix("started") >= 0 ? r0[ix("started")] : "", times: rows.map(function (r) { return +r[ix("seconds_from_start")]; }),
        sample: rows.some(function (r) { return /SAMPLE/.test(r.join(",")); }) };
      setButtons(false); showResults();
    };
    rd.readAsText(file);
  };

  showSaved();
  showResults();
  if (stop) {
    ["near carriageway", "far carriageway", "both directions"].some(function (st) {
      try {
        var prev = JSON.parse(lsGet("sc_count_" + stop.id + "_" + st) || "null");
        if (prev) { count = prev; $("stream").value = st; setButtons(false); showResults(); return true; }
      } catch (e) { }
      return false;
    });
  }

  // ---- expected wait when no count is available (calculated estimate, not a field count) ----
  function ewShow() {
    var q = parseFloat(document.getElementById("ew-q").value), t = parseFloat(document.getElementById("ew-t").value);
    var out = document.getElementById("ew-out");
    if (!(q > 0) || !(t > 0)) { out.textContent = "Enter vehicles per hour and the gap needed."; return; }
    out.textContent = "Calculated estimate: about " + Math.round(SC.expectedWaitRandom(q, t)) + " s average wait (not a field count).";
  }
  (function ewTable() {
    var flows = [300, 600, 900, 1200], times = [7.6, 10.2, 13.8, 17.4];
    var h = "<thead><tr><th>Gap needed</th>" + flows.map(function (f) { return "<th class='num'>" + f + " veh/h</th>"; }).join("") + "</tr></thead><tbody>";
    times.forEach(function (t) {
      h += "<tr><td>" + t + " s</td>" + flows.map(function (f) { return "<td class='num'>" + Math.round(SC.expectedWaitRandom(f, t)) + " s</td>"; }).join("") + "</tr>";
    });
    document.getElementById("ew-table").innerHTML = "<caption class='small'>Calculated estimate, not a field count: average wait in seconds, random arrivals. 7.6 s = adult, 10.2 s = elderly person, one 7 m half; 13.8 s and 17.4 s = elderly person on 10.5 m and 14 m in one go.</caption>" + h + "</tbody>";
  })();
  document.getElementById("ew-go").addEventListener("click", ewShow);
  ewShow();
})();
