// Moving road picture for the stop finder. It explains the sum in calc.js:
// crossing time = width / walking speed + starting delay, compared with the time until the vehicle arrives.
// The picture stops when the vehicle reaches the crossing. It never shows a person being hit.
(function () {
  var NS = "http://www.w3.org/2000/svg";
  var $ = function (id) { return document.getElementById(id); };
  var svg = $("road-svg");
  if (!svg) return;

  var who = "elderly", widthM = 7, raf = null, playing = false;
  var ROAD_TOP = 52, ROAD_BOT = 178, ZEBRA_X = 170, ZEBRA_W = 56, STOP_X = ZEBRA_X + ZEBRA_W + 26, CAR_L = 64;
  var PX_PER_M = (780 - STOP_X - CAR_L) / 400;   // along the road, shrunk so 400 m fits

  function el(name, attrs, parent) {
    var e = document.createElementNS(NS, name);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    (parent || svg).appendChild(e);
    return e;
  }

  // ---------- static scene ----------
  el("rect", { x: 0, y: 0, width: 800, height: 230, fill: "#6f8f5f" });
  el("rect", { x: 0, y: ROAD_TOP - 16, width: 800, height: 16, fill: "#c9c3b5" });         // far footpath / median
  el("rect", { x: 0, y: ROAD_BOT, width: 800, height: 20, fill: "#c9c3b5" });               // near footpath
  el("rect", { x: 0, y: ROAD_TOP, width: 800, height: ROAD_BOT - ROAD_TOP, fill: "#43484E" });
  el("line", { x1: 0, x2: 800, y1: ROAD_TOP + 2, y2: ROAD_TOP + 2, stroke: "#F5B700", "stroke-width": 3 });
  el("line", { x1: 0, x2: 800, y1: ROAD_BOT - 2, y2: ROAD_BOT - 2, stroke: "#fff", "stroke-width": 3 });
  el("line", { x1: 0, x2: 800, y1: (ROAD_TOP + ROAD_BOT) / 2, y2: (ROAD_TOP + ROAD_BOT) / 2, stroke: "#fff", "stroke-width": 3, "stroke-dasharray": "26 22" });
  for (var y = ROAD_TOP + 6; y < ROAD_BOT - 6; y += 16) el("rect", { x: ZEBRA_X, y: y, width: ZEBRA_W, height: 9, fill: "#f3f3f3" });
  el("line", { x1: STOP_X, x2: STOP_X, y1: (ROAD_TOP + ROAD_BOT) / 2 + 4, y2: ROAD_BOT - 4, stroke: "#fff", "stroke-width": 4 });
  var t1 = el("text", { x: 10, y: 28, fill: "#fff", "font-size": 15, "font-family": "Bahnschrift, Segoe UI, Arial", "class": "rt" });
  t1.textContent = "Median: the person waits here before the second half";
  var t2 = el("text", { x: 10, y: 222, fill: "#fff", "font-size": 15, "font-family": "Bahnschrift, Segoe UI, Arial", "class": "rt" });
  t2.textContent = "Bus stop side";
  var wl = el("text", { x: ZEBRA_X - 10, y: ROAD_TOP + 30, fill: "#fff", "font-size": 14, "text-anchor": "end", "font-family": "Bahnschrift, Segoe UI, Arial", "class": "rt" });
  var arrow = el("text", { x: 790, y: ROAD_TOP + 26, fill: "#fff", "font-size": 13, "text-anchor": "end", "font-family": "Segoe UI, Arial", "class": "rt-long" });
  arrow.textContent = "traffic direction ←  (along-road distance shrunk to fit)";

  // vehicle: a plain car shape seen from above, moving right to left in the near lane
  var car = el("g", {});
  el("rect", { x: 0, y: -15, width: CAR_L, height: 30, rx: 7, fill: "#B92D1B", stroke: "#1b1f22", "stroke-width": 2 }, car);
  el("rect", { x: 12, y: -11, width: 14, height: 22, rx: 3, fill: "#d9e3ea" }, car);
  el("rect", { x: 40, y: -11, width: 12, height: 22, rx: 3, fill: "#d9e3ea" }, car);
  var distLab = el("text", { x: CAR_L + 8, y: 6, fill: "#fff", "font-size": 14, "class": "rt", "font-family": "Bahnschrift, Segoe UI, Arial" }, car);
  var carY = ROAD_BOT - (ROAD_BOT - ROAD_TOP) / 4;

  // person: drawn with simple lines, walking up the zebra
  var man = el("g", {});
  el("circle", { cx: 0, cy: -20, r: 6, fill: "#F5B700", stroke: "#1b1f22", "stroke-width": 2 }, man);
  el("line", { x1: 0, y1: -14, x2: 0, y2: 2, stroke: "#F5B700", "stroke-width": 5, "stroke-linecap": "round" }, man);
  var legA = el("line", { x1: 0, y1: 2, x2: -5, y2: 13, stroke: "#1b1f22", "stroke-width": 3, "stroke-linecap": "round" }, man);
  var legB = el("line", { x1: 0, y1: 2, x2: 5, y2: 13, stroke: "#1b1f22", "stroke-width": 3, "stroke-linecap": "round" }, man);
  var manX = ZEBRA_X + ZEBRA_W / 2, manY0 = ROAD_BOT + 16, manY1 = ROAD_TOP - 4;
  var msgBg = el("rect", { x: 262, y: ROAD_TOP + 40, width: 528, height: 32, rx: 5, fill: "#1b1f22", stroke: "#F5B700", "stroke-width": 2, visibility: "hidden", "class": "rt-long" });
  var msg = el("text", { x: 526, y: ROAD_TOP + 62, fill: "#fff", "font-size": 17, "text-anchor": "middle", "font-family": "Bahnschrift, Segoe UI, Arial", "font-weight": "bold", "class": "rt-long" });

  function walker() { var S = SC.loadSettings(); return S.walkers[who]; }
  function sums() {
    var w = walker(), kmh = +$("r-speed").value, d = +$("r-dist").value;
    return { w: w, cross: SC.crossingTime(widthM, w.speed, w.delay), veh: d / (kmh / 3.6), kmh: kmh, d: d };
  }

  function draw(t, s) {
    // vehicle front position; it stops at the stop line
    var left = Math.max(0, s.d - (s.kmh / 3.6) * t);
    car.setAttribute("transform", "translate(" + (STOP_X + left * PX_PER_M) + "," + carY + ")");
    distLab.textContent = Math.round(left) + " m";
    // person: waits for the starting delay, then walks at constant speed
    var walkT = s.cross - s.w.delay, f = t <= s.w.delay ? 0 : Math.min(1, (t - s.w.delay) / walkT);
    man.setAttribute("transform", "translate(" + manX + "," + (manY0 + (manY1 - manY0) * f) + ")");
    var step = f > 0 && f < 1 ? Math.sin(t * 9) * 5 : 4;
    legA.setAttribute("x2", -step); legB.setAttribute("x2", step);
  }

  function update() {
    var s = sums();
    $("r-speed-v").textContent = s.kmh;
    $("r-dist-v").textContent = s.d;
    $("t-cross").textContent = s.cross.toFixed(1) + " s";
    $("t-cross-l").textContent = "time " + ({ adult: "an adult", child: "a child", elderly: "an elderly person" }[who]) + " needs to cross one " + (+widthM.toFixed(1)) + " m half";
    $("t-veh").textContent = s.veh.toFixed(1) + " s";
    wl.textContent = (+widthM.toFixed(1)) + " m";
    var v = $("verdict");
    if (s.veh >= s.cross) {
      v.className = "ok";
      v.textContent = "Enough time on paper: the vehicle arrives " + (s.veh - s.cross).toFixed(1) + " s after the person finishes this half.";
    } else {
      v.className = "no";
      v.textContent = "Not enough time: the vehicle arrives " + (s.cross - s.veh).toFixed(1) + " s before the person finishes this half.";
    }
    $("speedup").textContent = speedFactor(s).toFixed(1) + " times";
    if (!playing) { msg.textContent = ""; msgBg.setAttribute("visibility", "hidden"); draw(0, s); }
  }

  function speedFactor(s) { return Math.max(1, s.veh / 9); }

  function play() {
    cancelAnimationFrame(raf);
    var s = sums(), k = speedFactor(s), start = performance.now();
    playing = true; msg.textContent = ""; msgBg.setAttribute("visibility", "hidden");
    $("play").textContent = "Playing...";
    function frame(now) {
      var t = (now - start) / 1000 * k;
      if (t >= s.veh) {
        draw(s.veh, s);
        playing = false;
        $("play").textContent = "Play";
        msgBg.setAttribute("visibility", "visible");
        msg.textContent = s.veh >= s.cross ? "Vehicle at the crossing. The person had crossed this half."
          : "Stopped: vehicle at the crossing, person still on the road.";
        return;
      }
      draw(t, s);
      raf = requestAnimationFrame(frame);
    }
    raf = requestAnimationFrame(frame);
  }

  function reset() { cancelAnimationFrame(raf); playing = false; $("play").textContent = "Play"; update(); }

  document.querySelectorAll("#who button").forEach(function (b) {
    b.addEventListener("click", function () {
      who = b.dataset.w;
      document.querySelectorAll("#who button").forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
      reset();
    });
  });
  $("r-speed").addEventListener("input", reset);
  $("r-dist").addEventListener("input", reset);
  $("play").addEventListener("click", play);
  $("replay-reset").addEventListener("click", reset);

  window.RoadDemo = {
    setWidth: function (w) { if (w > 0) { widthM = w; reset(); } },
    setSpeed: function (kmh) { $("r-speed").value = kmh; reset(); },
    refresh: reset
  };
  update();
})();
