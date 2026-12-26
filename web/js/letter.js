(function () {
  var D = window.SC_DATA, S = SC.loadSettings();
  // Exact count length, for example "14 min 58 s", so it matches the 15-minute warning.
  function minSec(sec, m, s) {
    var t = Math.floor(sec), mm = Math.floor(t / 60), ss = t % 60;
    return mm + " " + m + " " + ss + " " + s;
  }
  var $ = function (id) { return document.getElementById(id); };
  function lsGet(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function lsSet(k, v) { try { localStorage.setItem(k, v); } catch (e) { } }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function f1(x) { return x === null || x === undefined ? "-" : x.toFixed(1); }

  var params = new URLSearchParams(location.search);
  var stopId = params.get("stop") === "custom" ? "custom" : +(params.get("stop") || lsGet("sc_stop") || D.stops[0].id);
  function customStop() {
    var c = null;
    try { c = JSON.parse(lsGet("sc_custom_stop") || "null"); } catch (e) { }
    if (!c) return null;
    return { id: "custom", name: c.name || "unnamed stop", road: c.road || null, lat: c.lat, lon: c.lon, osm: null, divided: c.divided,
      lanes: Math.round(c.width / 3.5), width_m: c.width, width_source: "map", nearest_m: null, imagery_check: null, custom: true };
  }
  var lang = params.get("lang") || lsGet("sc_lang") || "en";

  // Text for both languages. The Tamil text is a draft and must be checked by a team member.
  var T = {
    en: {
      to: "To", from: "From", date: "Date",
      toDefault: "The Assistant Divisional Engineer (Highways) / The President, Village Panchayat",
      subject: function (s, road) { return "Subject: Request for a site inspection for safe pedestrian crossing at " + s + " bus stop, " + (road || "East Coast Road (SH49)"); },
      sir: "Sir / Madam,",
      intro: function (s, road) {
        return "People who use the " + s + " bus stop on " + (road || "the East Coast Road") + " must cross the road on one of their two trips, going or returning. " +
          "We request a site inspection to check whether people can cross here safely, including slower walkers such as children and elderly people.";
      },
      found: "What we found", place: "Location", road: "Road", nearest: "Nearest mapped crossing", image: "Satellite image check", count: "Gap count",
      divided: function (l, w) { return "Divided road with a median. A person crosses in two halves. Each half has " + l + " lanes, width used " + w + " m."; },
      single: function (l, w) { return "Single carriageway, " + l + " lanes, width used " + w + " m."; },
      noMapped: "No mapped crossing within 2 km in OpenStreetMap. The map may be incomplete.",
      mapped: function (m, k) { return m + " m away (" + k + ") in OpenStreetMap. The map may be incomplete."; },
      notChecked: "Not checked.",
      notInData: "Not checked. This stop is not in our map data.",
      agree: { yes: "Agrees with the map.", no: "Zebra marks are visible nearby that are not in the map.", unclear: "Not clear in the image." },
      needHead: ["Person", "Gap needed for each half (s)", function (v) { return "Clear road needed at " + v + " km/h (m)"; }, "Gaps long enough in our count", "Average wait (s)"],
      people: { adult: "Adult", child: "Child", elderly: "Elderly person" },
      noCount: "Not counted yet.",
      needOne: "Gap needed to cross (s)",
      short: " Warning: this count is shorter than 15 minutes, so the results are not reliable.",
      streamName: { "near carriageway": "near side", "far carriageway": "far side", "both directions": "both directions" },
      colHead: function (n) { return "Count, " + n + ": gaps long enough, average wait (s)"; },
      totalHead: "Both halves: total average wait (s)",
      totalNote: "Total wait adds the average wait on each side. It assumes the person can wait safely in the median, which must be checked on site.",
      otherSide: "The other carriageway has not been counted yet.",
      countText: function (c, r) {
        return "Counted for " + minSec(r.duration_s, "min", "s") + " (" + esc(c.started) + "): " + r.vehicles + " vehicles, about " +
          Math.round(r.vehicles / Math.max(r.duration_s, 1) * 3600) + " per hour. Longest gap " + f1(r.longest_gap_s) + " s." +
          "";
      },
      sample: "SAMPLE DATA. The gap count below is made-up test data, not a field count. Do not send this letter.",
      request: "Our request",
      req1: "Please inspect this place, including at school times and after dark.",
      req2: "Please consider low-cost options such as:",
      options: ["moving the bus stops on both sides to a nearby junction that already has a crossing",
        "a pedestrian refuge island in the median, wide enough for a person to wait safely",
        "speed-calming measures and speed limit signs before the stop",
        "street lighting at the stop and at the crossing point",
        "pedestrian crossing signs and road markings"],
      notEng: "We are not engineers. These are options for an engineer to consider, not designs.",
      assume: function () {
        var w = S.walkers;
        return "How we calculated: gap needed = width / walking speed + starting delay. Walking speeds used: adult " + w.adult.speed + " m/s, child " +
          w.child.speed + " m/s, elderly " + w.elderly.speed + " m/s (published values and our assumptions). Vehicle speed " + S.vehicleKmh +
          " km/h is assumed, not measured. Clear road needed = vehicle speed x gap needed.";
      },
      yours: "Yours faithfully,", sign: "Signature", name: "Name", encl: "Enclosure: gap count (CSV file)",
      made: "Prepared with Safe Crossing, a student project (Code Rangers, VSB College of Engineering Technical Campus)."
    },
    ta: {
      to: "பெறுநர்", from: "அனுப்புநர்", date: "நாள்",
      toDefault: "உதவிக் கோட்டப் பொறியாளர் (நெடுஞ்சாலைகள்) / தலைவர், ஊராட்சி மன்றம்",
      subject: function (s, road) { return "பொருள்: " + (road || "கிழக்கு கடற்கரை சாலை (SH49)") + ", " + s + " பேருந்து நிறுத்தத்தில் பாதசாரிகள் பாதுகாப்பாகச் சாலையைக் கடப்பது குறித்து நேரில் ஆய்வு செய்ய வேண்டுதல்"; },
      sir: "ஐயா / அம்மா,",
      intro: function (s, road) {
        return (road ? road + " சாலையில்" : "கிழக்கு கடற்கரை சாலையில்") + " உள்ள " + s + " பேருந்து நிறுத்தத்தைப் பயன்படுத்தும் மக்கள், போகும்போதோ திரும்பும்போதோ ஒருமுறை சாலையைக் கடக்க வேண்டியுள்ளது. " +
          "குழந்தைகள், முதியவர்கள் போன்ற மெதுவாக நடப்பவர்கள் உட்பட மக்கள் இங்கு பாதுகாப்பாகக் கடக்க முடியுமா என்பதைச் சரிபார்க்க நேரில் ஆய்வு செய்யுமாறு கேட்டுக்கொள்கிறோம்.";
      },
      found: "நாங்கள் கண்டறிந்தவை", place: "இடம்", road: "சாலை", nearest: "வரைபடத்தில் உள்ள அருகிலுள்ள பாதசாரிக் கடவை", image: "செயற்கைக்கோள் படச் சரிபார்ப்பு", count: "வாகன இடைவெளிக் கணக்கெடுப்பு",
      divided: function (l, w) { return "நடுவில் தடுப்பு உள்ள சாலை. ஒருவர் இரண்டு பாதிகளாகக் கடக்க வேண்டும். ஒவ்வொரு பாதியிலும் " + l + " வழித்தடங்கள்; கணக்கில் எடுத்த அகலம் " + w + " மீ."; },
      single: function (l, w) { return "தடுப்பு இல்லாத சாலை, " + l + " வழித்தடங்கள்; கணக்கில் எடுத்த அகலம் " + w + " மீ."; },
      noMapped: "OpenStreetMap வரைபடத்தில் 2 கி.மீ.க்குள் பாதசாரிக் கடவை குறிக்கப்படவில்லை. வரைபடம் முழுமையாக இல்லாமல் இருக்கலாம்.",
      mapped: function (m, k) { return "OpenStreetMap வரைபடத்தில் " + m + " மீ தொலைவில் (" + k + "). வரைபடம் முழுமையாக இல்லாமல் இருக்கலாம்."; },
      notChecked: "சரிபார்க்கப்படவில்லை.",
      notInData: "சரிபார்க்கப்படவில்லை. இந்த நிறுத்தம் எங்கள் வரைபடத் தரவில் இல்லை.",
      agree: { yes: "வரைபடத்துடன் ஒத்துப்போகிறது.", no: "வரைபடத்தில் இல்லாத வரிக்குதிரைக் கோடுகள் (zebra) அருகில் தெரிகின்றன.", unclear: "படத்தில் தெளிவாகத் தெரியவில்லை." },
      needHead: ["நபர்", "ஒரு பாதிக்குத் தேவையான இடைவெளி (வினாடி)", function (v) { return v + " கி.மீ/மணியில் தேவையான காலியான சாலை (மீ)"; }, "எங்கள் கணக்கெடுப்பில் போதுமான இடைவெளிகள்", "சராசரி காத்திருப்பு (வினாடி)"],
      people: { adult: "பெரியவர்", child: "குழந்தை", elderly: "முதியவர்" },
      noCount: "இன்னும் கணக்கெடுக்கப்படவில்லை.",
      needOne: "கடக்கத் தேவையான இடைவெளி (வினாடி)",
      short: " எச்சரிக்கை: இந்தக் கணக்கெடுப்பு 15 நிமிடங்களுக்குக் குறைவு; முடிவுகள் நம்பகமானவை அல்ல.",
      streamName: { "near carriageway": "அருகிலுள்ள பக்கம்", "far carriageway": "எதிர்ப் பக்கம்", "both directions": "இரு திசைகளும்" },
      colHead: function (n) { return n + ": போதுமான இடைவெளிகள், சராசரி காத்திருப்பு (வினாடி)"; },
      totalHead: "இரு பாதிகளுக்கும் மொத்தக் காத்திருப்பு (வினாடி)",
      totalNote: "மொத்தக் காத்திருப்பு = இரு பக்கச் சராசரி காத்திருப்புகளின் கூட்டுத்தொகை. சாலையின் நடுவில் ஒருவர் பாதுகாப்பாக நிற்க முடியும் என்று கணக்கிடப்பட்டுள்ளது; இதை நேரில் சரிபார்க்க வேண்டும்.",
      otherSide: "சாலையின் மறு பக்கம் இன்னும் கணக்கெடுக்கப்படவில்லை.",
      countText: function (c, r) {
        return minSec(r.duration_s, "நிமிடம்", "வினாடி") + " நேரம் கணக்கெடுத்தோம் (" + esc(c.started) + "): " + r.vehicles + " வாகனங்கள், மணிக்குச் சுமார் " +
          Math.round(r.vehicles / Math.max(r.duration_s, 1) * 3600) + ". மிக நீண்ட இடைவெளி " + f1(r.longest_gap_s) + " வினாடி." +
          "";
      },
      sample: "மாதிரித் தரவு. கீழே உள்ள கணக்கெடுப்பு சோதனைக்கான கற்பனை எண்கள்; உண்மையான கணக்கெடுப்பு அல்ல. இந்தக் கடிதத்தை அனுப்ப வேண்டாம்.",
      request: "எங்கள் கோரிக்கை",
      req1: "பள்ளி நேரங்களிலும் இருட்டிய பின்னும் இந்த இடத்தை நேரில் ஆய்வு செய்ய வேண்டுகிறோம்.",
      req2: "குறைந்த செலவிலான பின்வரும் வழிகளைப் பரிசீலிக்க வேண்டுகிறோம்:",
      options: ["இரு பக்கப் பேருந்து நிறுத்தங்களையும் ஏற்கனவே கடவை உள்ள அருகிலுள்ள சந்திப்புக்கு மாற்றுதல்",
        "சாலையின் நடுவில், ஒருவர் பாதுகாப்பாக நிற்கும் அளவு அகலமான பாதசாரித் தீவு",
        "நிறுத்தத்திற்கு முன் வேகத்தைக் குறைக்கும் ஏற்பாடுகளும் வேக வரம்பு அறிவிப்புப் பலகைகளும்",
        "நிறுத்தத்திலும் கடக்கும் இடத்திலும் தெரு விளக்குகள்",
        "பாதசாரிக் கடவை அறிவிப்புப் பலகைகளும் சாலைக் கோடுகளும்"],
      notEng: "நாங்கள் பொறியாளர்கள் அல்ல. இவை பொறியாளர் பரிசீலிக்க வேண்டிய வழிகள் மட்டுமே; வடிவமைப்புகள் அல்ல.",
      assume: function () {
        var w = S.walkers;
        return "கணக்கிட்ட முறை: தேவையான இடைவெளி = அகலம் / நடை வேகம் + தொடங்கும் தாமதம். நடை வேகம்: பெரியவர் " + w.adult.speed + " மீ/வி, குழந்தை " +
          w.child.speed + " மீ/வி, முதியவர் " + w.elderly.speed + " மீ/வி. வாகன வேகம் " + S.vehicleKmh + " கி.மீ/மணி என்று கணித்துள்ளோம்; அளக்கவில்லை. " +
          "தேவையான காலியான சாலை = வாகன வேகம் x தேவையான இடைவெளி.";
      },
      yours: "இப்படிக்கு,", sign: "கையொப்பம்", name: "பெயர்", encl: "இணைப்பு: வாகன இடைவெளிக் கணக்கெடுப்பு (CSV கோப்பு)",
      made: "Safe Crossing என்ற மாணவர் திட்டம் மூலம் தயாரிக்கப்பட்டது (Code Rangers, VSB College of Engineering Technical Campus)."
    }
  };

  function fill(key, def) {
    var v = lsGet("sc_fill_" + key);
    return '<span class="fill" contenteditable="true" data-key="' + key + '">' + esc(v || def || "") + "</span>";
  }

  function render() {
    var t = T[lang], s = stopId === "custom" ? customStop() : D.stops.filter(function (x) { return x.id === stopId; })[0];
    if (!s) { stopId = D.stops[0].id; s = D.stops[0]; }
    document.documentElement.lang = lang;
    var width = SC.stageWidth(s, S.laneWidth);
    // One saved count per stream (near side, far side, or both directions on a road with no median).
    var counts = [];
    ["near carriageway", "far carriageway", "both directions"].forEach(function (st) {
      var c = null;
      try { c = JSON.parse(lsGet("sc_count_" + s.id + "_" + st) || "null"); } catch (e) { }
      if (c && c.times && c.times.length > 1) {
        var nd = {};
        Object.keys(S.walkers).forEach(function (k) { nd[k] = SC.crossingTime(c.width, S.walkers[k].speed, S.walkers[k].delay); });
        counts.push({ c: c, r: SC.gapSummary(c.times, nd) });
      }
    });
    var anySample = counts.some(function (x) { return x.c.sample; });
    var byStream = {};
    counts.forEach(function (x) { byStream[x.c.stream] = x; });
    var halves = byStream["near carriageway"] && byStream["far carriageway"];
    var rows = Object.keys(S.walkers).map(function (k) {
      var tt = SC.crossingTime(width, S.walkers[k].speed, S.walkers[k].delay);
      var cells = counts.map(function (x) {
        var b = x.r.by_walker[k];
        return '<td class="num">' + b.long_enough + "/" + x.r.gaps + " (" + Math.round(100 * b.share) + "%), " +
          (b.mean_wait_s === null ? "-" : f1(b.mean_wait_s)) + "</td>";
      }).join("");
      if (halves) {
        var wn = byStream["near carriageway"].r.by_walker[k].mean_wait_s, wf = byStream["far carriageway"].r.by_walker[k].mean_wait_s;
        cells += '<td class="num">' + (wn === null || wf === null ? "-" : f1(wn + wf)) + "</td>";
      }
      return "<tr><td>" + t.people[k] + '</td><td class="num">' + f1(tt) + '</td><td class="num">' + Math.round(SC.clearDistance(S.vehicleKmh, tt)) +
        "</td>" + cells + "</tr>";
    }).join("");
    var countHeads = counts.map(function (x) { return "<th class='num'>" + t.colHead(t.streamName[x.c.stream]) + "</th>"; }).join("") +
      (halves ? "<th class='num'>" + t.totalHead + "</th>" : "");
    var countItems = counts.length ? counts.map(function (x) { return "<li><b>" + t.count + " (" + t.streamName[x.c.stream] + "):</b> " + t.countText(x.c, x.r) + (x.r.duration_s < 900 ? t.short : "") + "</li>"; }).join("")
      : "<li><b>" + t.count + ":</b> " + t.noCount + "</li>";
    if (s.divided && counts.length && !halves && !byStream["both directions"]) countItems += "<li>" + t.otherSide + "</li>";
    var today = new Date().toLocaleDateString("en-IN");
    var iv = s.imagery_check;
    function agreeKey(st, v) {
      if (v.result === "unclear") return "unclear";
      var mapped = st.nearest_m !== null && st.nearest_m <= D.near_m;
      return (v.result === "crossing visible") === mapped ? "yes" : "no";
    }

    $("letter").innerHTML =
      (lang === "ta" ? '<p class="tamil-check">TAMIL DRAFT - to be checked by a Tamil-speaking team member (Divyadharshini S or Darshini J) before use.</p>' : "") +
      (anySample ? '<p class="sample">' + t.sample + "</p>" : "") +
      '<div class="top"><div>' + t.from + ": " + fill("from", "") + "<br>" + fill("from2", "") + "</div><div>" + t.date + ": " + fill("date", today) + "</div></div>" +
      "<p>" + t.to + ": " + fill("to_" + lang, t.toDefault) + "<br>" + fill("to2", "") + "</p>" +
      "<p><b>" + esc(t.subject(s.name, s.custom ? s.road : null)) + "</b></p>" +
      "<p>" + t.sir + "</p>" +
      '<div class="inset" id="inset"></div>' +
      "<p>" + esc(t.intro(s.name, s.custom ? s.road : null)) + "</p>" +
      "<h3>" + t.found + "</h3>" +
      "<ul>" +
      "<li><b>" + t.place + ":</b> " + (s.lat ? s.lat + ", " + s.lon : "-") + (s.osm ? " (openstreetmap.org/" + s.osm + ")" : "") + "</li>" +
      "<li><b>" + t.road + ":</b> " + (s.divided ? t.divided(s.lanes, width) : t.single(s.lanes, width)) + "</li>" +
      "<li><b>" + t.nearest + ":</b> " + (s.custom ? t.notInData : s.nearest_m === null ? t.noMapped : t.mapped(s.nearest_m, s.nearest_kind)) + "</li>" +
      "<li><b>" + t.image + ":</b> " + (iv ? t.agree[agreeKey(s, iv)] + (lang === "en" ? " (" + esc(iv.says) + ")" : "") : t.notChecked) + "</li>" +
      countItems +
      "</ul>" +
      "<div class='table-wrap'><table><thead><tr><th>" + t.needHead[0] + "</th><th class='num'>" + (s.divided ? t.needHead[1] : t.needOne) + "</th><th class='num'>" + t.needHead[2](S.vehicleKmh) +
      "</th>" + countHeads + "</tr></thead><tbody>" + rows + "</tbody></table></div>" +
      (halves ? '<p class="small">' + t.totalNote + "</p>" : "") +
      "<h3>" + t.request + "</h3>" +
      "<ol><li>" + t.req1 + "</li><li>" + t.req2 + "<ul>" + t.options.map(function (o) { return "<li>" + o + "</li>"; }).join("") + "</ul></li></ol>" +
      "<p>" + t.notEng + "</p>" +
      '<p class="small">' + esc(t.assume()) + "</p>" +
      "<p>" + t.yours + "<br><br>" + t.sign + ": ____________________ &nbsp; " + t.name + ": " + fill("signname", "") + "</p>" +
      '<p class="small">' + t.encl + ". " + t.made + "</p>";

    var d = 0.0045;
    if (s.custom) { $("inset").style.display = "none"; } else { $("inset").style.display = ""; drawMap($("inset"), D, {
      box: [s.lat - d, s.lon - d * 0.75, s.lat + d, s.lon + d * 0.75], width: 200, stops: [s], selectedId: s.id, near: S.near || D.near_m,
      scaleM: 200, roadWidth: 3, markSize: 4, dot: 5, labelSize: 11, label: lang === "ta" ? "நிறுத்தம்" : "Bus stop"
    }); }
    document.querySelectorAll(".fill").forEach(function (f) {
      f.addEventListener("input", function () { lsSet("sc_fill_" + f.dataset.key, f.textContent); });
    });
    $("nav-finder").href = s.custom ? "index.html" : "index.html?stop=" + s.id;
    $("nav-gaps").href = "gaps.html?stop=" + s.id;
  }

  var sel = $("stop-sel");
  D.stops.forEach(function (s) {
    var o = document.createElement("option");
    o.value = s.id; o.textContent = s.rank + ". " + s.name + " (" + s.lat.toFixed(4) + ", " + s.lon.toFixed(4) + ")";
    sel.appendChild(o);
  });
  if (customStop()) {
    var oc = document.createElement("option");
    oc.value = "custom"; oc.textContent = "Other stop: " + customStop().name;
    sel.appendChild(oc);
  }
  sel.value = stopId;
  sel.onchange = function () { stopId = sel.value === "custom" ? "custom" : +sel.value; lsSet("sc_stop", stopId); history.replaceState(null, "", "?stop=" + stopId + "&lang=" + lang); render(); };
  $("lang").value = lang;
  $("lang").onchange = function () { lang = $("lang").value; lsSet("sc_lang", lang); history.replaceState(null, "", "?stop=" + stopId + "&lang=" + lang); render(); };
  render();
})();
