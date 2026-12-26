// Draws a plain SVG map from the saved road geometry. No map tiles, so it works offline.
(function () {
  var NS = "http://www.w3.org/2000/svg";

  function el(name, attrs, parent) {
    var e = document.createElementNS(NS, name);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  }

  // opts: {box:[s,w,n,e], width, stops, selectedId, near, onSelect, scaleM, cityLat}
  window.drawMap = function (container, data, opts) {
    var box = opts.box, lat0 = (box[0] + box[2]) / 2, k = Math.cos(lat0 * Math.PI / 180);
    var wDeg = (box[3] - box[1]) * k, hDeg = box[2] - box[0];
    var W = opts.width, H = Math.round(W * hDeg / wDeg);
    function X(lon) { return ((lon - box[1]) * k / wDeg) * W; }
    function Y(lat) { return ((box[2] - lat) / hDeg) * H; }
    var mPerPx = (wDeg * 111320) / W;

    container.innerHTML = "";
    var svg = el("svg", { viewBox: "0 0 " + W + " " + H, role: "img", "aria-label": "Map of the road and bus stops" }, container);
    el("rect", { x: 0, y: 0, width: W, height: H, fill: "#fff" }, svg);

    if (opts.cityLat && opts.cityLat > box[0] && opts.cityLat < box[2]) {
      el("line", { x1: 0, x2: W, y1: Y(opts.cityLat), y2: Y(opts.cityLat), stroke: "#000", "stroke-dasharray": "4 4", "stroke-width": 0.8 }, svg);
      var t0 = el("text", { x: 4, y: Y(opts.cityLat) - 4, "font-size": 11 }, svg); t0.textContent = "Akkarai (approx.)";
    }

    data.road.forEach(function (line) {
      var d = line.map(function (p, i) { return (i ? "L" : "M") + X(p[1]).toFixed(1) + " " + Y(p[0]).toFixed(1); }).join(" ");
      el("path", { d: d, fill: "none", stroke: "#666", "stroke-width": opts.roadWidth || 2 }, svg);
    });

    (data.signals || []).forEach(function (f) {
      var s = opts.markSize || 3;
      el("rect", { x: X(f.lon) - s, y: Y(f.lat) - s, width: 2 * s, height: 2 * s, fill: "#fff", stroke: "#000", "stroke-width": 1 }, svg);
    });
    data.features.forEach(function (f) {
      var x = X(f.lon), y = Y(f.lat), s = (opts.markSize || 3) + 1;
      el("path", { d: "M" + (x - s) + " " + y + "H" + (x + s) + "M" + x + " " + (y - s) + "V" + (y + s), stroke: "#000", "stroke-width": 2 }, svg);
    });

    var sel = null;
    opts.stops.forEach(function (s) {
      var far = s.nearest_m === null || s.nearest_m > opts.near, c, x = X(s.lon), y = Y(s.lat), r = opts.dot || 4;
      var st = opts.stopStyle ? opts.stopStyle(s) : null;
      if (st && st.shape === "diamond") c = el("path", { d: "M" + x + " " + (y - r - 1) + "L" + (x + r + 1) + " " + y + "L" + x + " " + (y + r + 1) + "L" + (x - r - 1) + " " + y + "Z", fill: st.fill, stroke: "#1b1f22", "stroke-width": 1.2 }, svg);
      else if (st && st.shape === "square") c = el("rect", { x: x - r, y: y - r, width: 2 * r, height: 2 * r, fill: st.fill, stroke: "#1b1f22", "stroke-width": 1.2 }, svg);
      else c = el("circle", { cx: x, cy: y, r: r, fill: st ? st.fill : (far ? "#000" : "#fff"), stroke: st ? "#1b1f22" : "#000", "stroke-width": 1.2 }, svg);
      if (opts.onSelect) {
        c.style.cursor = "pointer";
        c.addEventListener("click", function () { opts.onSelect(s.id); });
        var tt = el("title", {}, c); tt.textContent = s.name;
      }
      if (s.id === opts.selectedId) sel = s;
    });
    if (sel) {
      el("circle", { cx: X(sel.lon), cy: Y(sel.lat), r: (opts.dot || 4) + 6, fill: "none", stroke: "#000", "stroke-width": 2 }, svg);
      var tx = X(sel.lon) + 12, anchor = "start";
      if (tx > W * 0.6) { tx = X(sel.lon) - 12; anchor = "end"; }
      var lab = el("text", { x: tx, y: Y(sel.lat) + 4, "font-size": opts.labelSize || 12, "font-weight": "bold", "text-anchor": anchor }, svg);
      lab.textContent = opts.label || sel.name;
    }

    // scale bar and north arrow
    var sm = opts.scaleM || 2000, sp = sm / mPerPx;
    el("path", { d: "M10 " + (H - 12) + "h" + sp + "M10 " + (H - 16) + "v8M" + (10 + sp) + " " + (H - 16) + "v8", stroke: "#000", "stroke-width": 2, fill: "none" }, svg);
    var st = el("text", { x: 10, y: H - 20, "font-size": 11 }, svg);
    st.textContent = sm >= 1000 ? (sm / 1000) + " km" : sm + " m";
    var na = el("text", { x: W - 14, y: 18, "font-size": 13, "font-weight": "bold", "text-anchor": "middle" }, svg);
    na.textContent = "N";
    el("path", { d: "M" + (W - 14) + " 22 v16 M" + (W - 18) + " 27 L" + (W - 14) + " 22 L" + (W - 10) + " 27", stroke: "#000", fill: "none", "stroke-width": 1.5 }, svg);
    return svg;
  };
})();
