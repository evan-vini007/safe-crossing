"""Build the ranked stop list from the saved OpenStreetMap file.

Input : data/raw/ecr_osm.json  (saved by scripts/fetch_osm.py)
Output: data/stops.json, web/js/data.js, results/stops_ranked.csv, results/summary.json

No internet needed.
"""
import csv
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from safecrossing.calc import (  # noqa: E402
    WALKERS, LANE_WIDTH_M, DEFAULT_VEHICLE_KMH, crossing_need,
)

ROAD_REF = "SH49"          # East Coast Road
STOP_MAX_M = 30            # a stop counts if it is this close to the ECR carriageway
CROSS_ON_ROAD_M = 20       # a crossing feature counts if it is this close to the ECR
SEARCH_M = 2000            # we report "none within 2 km" beyond this
NEAR_M = 300               # ranking threshold, editable in the page
# Akkarai is roughly where the Chennai city part of ECR ends. Used only to
# split results into "city" and "outside city".
CITY_SOUTH_LAT = 12.885


def to_xy(lat, lon, lat0=12.8):
    return lon * 111320 * math.cos(math.radians(lat0)), lat * 110540


def seg_dist(p, a, b):
    (px, py), (ax, ay), (bx, by) = p, a, b
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def dist_to_way(p, way_xy):
    return min(seg_dist(p, way_xy[i], way_xy[i + 1]) for i in range(len(way_xy) - 1))


def main():
    raw = json.loads((ROOT / "data/raw/ecr_osm.json").read_text(encoding="utf-8"))
    els = raw["elements"]
    ways = [e for e in els if e["type"] == "way" and "geometry" in e]
    ecr = [w for w in ways if w.get("tags", {}).get("ref") == ROAD_REF
           and w["tags"].get("highway") in ("primary", "trunk")]
    ecr_xy = [[to_xy(g["lat"], g["lon"]) for g in w["geometry"]] for w in ecr]

    def nearest_ecr(p):
        best = (1e18, None)
        for w, wx in zip(ecr, ecr_xy):
            d = dist_to_way(p, wx)
            if d < best[0]:
                best = (d, w)
        return best

    # ---- crossing features on the ECR ----
    feats = []
    seen = set()
    for e in els:
        t = e.get("tags", {})
        kind = None
        if e["type"] == "node":
            if t.get("highway") == "crossing" or ("crossing" in t and t.get("crossing") != "no"):
                kind = "crossing"
                if t.get("crossing") in ("traffic_signals",) or t.get("crossing:signals") == "yes":
                    kind = "signal crossing"
            elif t.get("highway") == "traffic_signals":
                # Junction signals are kept separately. They are NOT counted as a crossing,
                # because a signal does not always have a pedestrian phase (see NOTES.md).
                kind = "traffic signal"
            if kind:
                pts = [to_xy(e["lat"], e["lon"])]
                lat, lon = e["lat"], e["lon"]
        elif e["type"] == "way" and "geometry" in e:
            hw = t.get("highway")
            if t.get("footway") == "crossing":
                kind = "crossing"
            elif hw in ("footway", "pedestrian", "path", "steps") and t.get("bridge") and t.get("bridge") != "no":
                kind = "footbridge"
            elif hw in ("footway", "pedestrian", "path", "steps") and (
                    (t.get("tunnel") and t.get("tunnel") != "no") or str(t.get("layer", "")).startswith("-")):
                kind = "underpass"
            if kind:
                pts = [to_xy(g["lat"], g["lon"]) for g in e["geometry"]]
                mid = e["geometry"][len(e["geometry"]) // 2]
                lat, lon = mid["lat"], mid["lon"]
        if not kind or (e["type"], e["id"]) in seen:
            continue
        # must touch the ECR itself, not a side street
        d = min(nearest_ecr(p)[0] for p in pts)
        if d > CROSS_ON_ROAD_M:
            continue
        seen.add((e["type"], e["id"]))
        feats.append({"osm": f"{e['type']}/{e['id']}", "kind": kind, "lat": round(lat, 6),
                      "lon": round(lon, 6), "pts": pts})

    signals = [f for f in feats if f["kind"] == "traffic signal"]
    feats = [f for f in feats if f["kind"] != "traffic signal"]

    # ---- bus stops near the ECR ----
    stops = []
    for e in els:
        if e["type"] != "node":
            continue
        t = e.get("tags", {})
        if not (t.get("highway") == "bus_stop" or (t.get("public_transport") == "platform" and t.get("bus") == "yes")):
            continue
        p = to_xy(e["lat"], e["lon"])
        d_road, way = nearest_ecr(p)
        if d_road > STOP_MAX_M:
            continue
        wt = way["tags"]
        divided = wt.get("oneway") == "yes"
        lanes_tag = wt.get("lanes")
        lanes = int(lanes_tag) if lanes_tag and lanes_tag.isdigit() else 2
        width_tag = wt.get("width")
        width = float(width_tag) if width_tag else lanes * LANE_WIDTH_M
        maxspeed = wt.get("maxspeed")
        # nearest crossing feature (straight line)
        best_sig = min((math.hypot(p[0] - f["pts"][0][0], p[1] - f["pts"][0][1]) for f in signals), default=None)
        best = (1e18, None)
        for f in feats:
            d = min(math.hypot(p[0] - q[0], p[1] - q[1]) for q in f["pts"])
            if d < best[0]:
                best = (d, f)
        dist = best[0] if best[0] <= SEARCH_M else None
        name = t.get("name:en") or t.get("name") or ""
        stops.append({
            "id": e["id"],
            "osm": f"node/{e['id']}",
            "name": name or "(no name in map)",
            "name_ta": t.get("name:ta", ""),
            "lat": round(e["lat"], 6),
            "lon": round(e["lon"], 6),
            "road": wt.get("name", "East Coast Road"),
            "road_ref": ROAD_REF,
            "road_way": f"way/{way['id']}",
            "dist_to_road_m": round(d_road, 1),
            "divided": divided,
            "lanes": lanes,
            "lanes_source": "map" if lanes_tag else "assumed",
            "width_m": width,
            "width_source": "map" if width_tag else f"{lanes} lanes x {LANE_WIDTH_M} m (assumed)",
            "maxspeed_map": maxspeed,
            "part": "city" if e["lat"] >= CITY_SOUTH_LAT else "outside city",
            "nearest_kind": best[1]["kind"] if dist is not None else None,
            "nearest_osm": best[1]["osm"] if dist is not None else None,
            "nearest_lat": best[1]["lat"] if dist is not None else None,
            "nearest_lon": best[1]["lon"] if dist is not None else None,
            "nearest_m": round(dist) if dist is not None else None,
            "nearest_signal_m": round(best_sig) if best_sig is not None and best_sig <= SEARCH_M else None,
        })

    # ---- needs for each walker at the default speed ----
    for s in stops:
        s["need"] = {}
        for k in WALKERS:
            n = crossing_need(s["width_m"], s["divided"], k, DEFAULT_VEHICLE_KMH)
            s["need"][k] = {"time_s": round(n.time_per_stage_s, 2),
                            "clear_m": round(n.distance_per_stage_m),
                            "stages": n.stages}
        # extra walking for an elderly person who goes to the nearest mapped crossing and back
        if s["nearest_m"] is not None:
            s["elderly_detour_min"] = round(2 * s["nearest_m"] / WALKERS["elderly"]["speed"] / 60, 1)
        else:
            s["elderly_detour_min"] = None

    # ---- ranking rule (also shown on the page) ----
    # 1. No mapped crossing within NEAR_M comes first.
    # 2. Then the larger the distance to the nearest mapped crossing (none within 2 km = largest).
    # 3. Then the longer the elderly crossing time.
    def key(s):
        d = s["nearest_m"] if s["nearest_m"] is not None else SEARCH_M + 1
        return (0 if d > NEAR_M else 1, -d, -s["need"]["elderly"]["time_s"] * s["need"]["elderly"]["stages"])

    stops.sort(key=key)
    for i, s in enumerate(stops, 1):
        s["rank"] = i

    for f in feats + signals:
        del f["pts"]

    # ---- manual second-source check (results/verification.md) ----
    # Every stop was checked by eye on satellite images. The map rank is kept as
    # "map_rank"; "rank" is the corrected rank:
    #   1. no mapped crossing within NEAR_M and none visible in the images
    #   2. no mapped crossing within NEAR_M and the images are unclear (or not checked)
    #   3. a crossing is visible in the images, or a crossing is mapped within NEAR_M
    #   then the map rank inside each group.
    ver = {}
    with open(ROOT / "data/verification.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            ver[int(row["osm_node"])] = row
    for s in stops:
        s["map_rank"] = s["rank"]
        v = ver.get(s["id"])
        s["imagery_check"] = {"result": v["imagery_result"], "says": v["what_was_seen"], "date": v["date_checked"]} if v else None
    def group(s):
        if s["nearest_m"] is not None and s["nearest_m"] <= NEAR_M:
            return 2
        r = s["imagery_check"]["result"] if s["imagery_check"] else "unclear"
        return {"none visible": 0, "unclear": 1}.get(r, 2)
    stops.sort(key=lambda s: (group(s), s["map_rank"]))
    for i, s in enumerate(stops, 1):
        s["rank"] = i

    # ---- road geometry for the map (simplified) ----
    road_lines = []
    for w in ecr:
        g = w["geometry"]
        step = max(1, len(g) // 40)
        pts = [[round(x["lat"], 5), round(x["lon"], 5)] for x in g[::step]]
        if pts[-1] != [round(g[-1]["lat"], 5), round(g[-1]["lon"], 5)]:
            pts.append([round(g[-1]["lat"], 5), round(g[-1]["lon"], 5)])
        road_lines.append(pts)

    meta = raw.get("safe_crossing_meta", {})
    lat_all = [g["lat"] for w in ecr for g in w["geometry"]]
    summary = {
        "road": "East Coast Road (SH49), Thiruvanmiyur to Mamallapuram, Tamil Nadu",
        "osm_downloaded_utc": meta.get("downloaded_utc"),
        "ecr_way_segments": len(ecr),
        "stops": len(stops),
        "stops_city": sum(1 for s in stops if s["part"] == "city"),
        "stops_outside_city": sum(1 for s in stops if s["part"] != "city"),
        "crossing_features": len(feats),
        "traffic_signals_on_road": len(signals),
        "stops_no_crossing_or_signal_within_300m": sum(1 for s in stops if (s["nearest_m"] is None or s["nearest_m"] > NEAR_M) and (s["nearest_signal_m"] is None or s["nearest_signal_m"] > NEAR_M)),
        "crossing_features_by_kind": {k: sum(1 for f in feats if f["kind"] == k) for k in sorted({f["kind"] for f in feats})},
        "crossing_features_city": sum(1 for f in feats if f["lat"] >= CITY_SOUTH_LAT),
        "crossing_features_outside_city": sum(1 for f in feats if f["lat"] < CITY_SOUTH_LAT),
        "stops_no_mapped_crossing_within_300m": sum(1 for s in stops if s["nearest_m"] is None or s["nearest_m"] > NEAR_M),
        "stops_no_mapped_crossing_within_2km": sum(1 for s in stops if s["nearest_m"] is None),
        "stops_divided_road": sum(1 for s in stops if s["divided"]),
        "stops_lanes_assumed": sum(1 for s in stops if s["lanes_source"] == "assumed"),
        "stops_without_name": sum(1 for s in stops if s["name"] == "(no name in map)"),
        "ecr_segments_with_maxspeed": sum(1 for w in ecr if w["tags"].get("maxspeed")),
        "footbridges_or_underpasses": sum(1 for f in feats if f["kind"] in ("footbridge", "underpass")),
        "checked_with_imagery": len(ver),
        "checked_no_mapped_within_300m": sum(1 for s in stops if s["imagery_check"] and (s["nearest_m"] is None or s["nearest_m"] > NEAR_M)),
        "checked_no_mapped_but_crossing_visible": sum(1 for s in stops if s["imagery_check"] and (s["nearest_m"] is None or s["nearest_m"] > NEAR_M) and s["imagery_check"]["result"] == "crossing visible"),
        "checked_no_mapped_none_visible": sum(1 for s in stops if s["imagery_check"] and (s["nearest_m"] is None or s["nearest_m"] > NEAR_M) and s["imagery_check"]["result"] == "none visible"),
        "checked_no_mapped_unclear": sum(1 for s in stops if s["imagery_check"] and (s["nearest_m"] is None or s["nearest_m"] > NEAR_M) and s["imagery_check"]["result"] == "unclear"),
        "checked_mapped_confirmed": sum(1 for s in stops if s["imagery_check"] and s["nearest_m"] is not None and s["nearest_m"] <= NEAR_M and s["imagery_check"]["result"] == "crossing visible"),
        "checked_mapped_within_300m": sum(1 for s in stops if s["imagery_check"] and s["nearest_m"] is not None and s["nearest_m"] <= NEAR_M),
        "lat_range": [round(min(lat_all), 4), round(max(lat_all), 4)],
        "default_vehicle_kmh": DEFAULT_VEHICLE_KMH,
        "near_threshold_m": NEAR_M,
    }
    for part in ("city", "outside city"):
        ds = [s["nearest_m"] for s in stops if s["part"] == part and s["nearest_m"] is not None]
        summary[f"median_nearest_m_{part.replace(' ', '_')}"] = sorted(ds)[len(ds) // 2] if ds else None

    with open(ROOT / "data/sample_gap_count_SAMPLE.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    streams = {}
    for r in rows:
        streams.setdefault(r["stream"], []).append(float(r["seconds_from_start"]))
    sample = {"stop_id": int(rows[0]["stop_osm_node"]), "stop_name": rows[0]["stop_name"], "streams": streams,
              "note": "SAMPLE DATA - made by scripts/make_sample.py, not a field count"}
    data = {"sample": sample, "summary": summary, "stops": stops, "features": feats, "signals": signals, "road": road_lines,
            "walkers": WALKERS, "lane_width_m": LANE_WIDTH_M, "near_m": NEAR_M}
    (ROOT / "data/stops.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    (ROOT / "web/js/data.js").write_text(
        "// Generated by scripts/build_stops.py from saved OpenStreetMap data. Do not edit.\n"
        "window.SC_DATA = " + json.dumps(data, ensure_ascii=False) + ";\n", encoding="utf-8")
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results/summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    cols = ["rank", "map_rank", "name", "lat", "lon", "part", "divided", "lanes", "lanes_source", "width_m",
            "nearest_m", "nearest_kind", "nearest_osm", "nearest_signal_m", "elderly_detour_min", "osm"]
    with open(ROOT / "results/stops_ranked.csv", "w", newline="", encoding="utf-8-sig") as f:
        wr = csv.writer(f)
        wr.writerow(cols + ["adult_time_s", "child_time_s", "elderly_time_s", "elderly_clear_m_at_80kmh", "stages", "imagery_result", "imagery_date"])
        for s in stops:
            wr.writerow([s[c] if s[c] is not None else "" for c in cols] + [
                s["need"]["adult"]["time_s"], s["need"]["child"]["time_s"], s["need"]["elderly"]["time_s"],
                s["need"]["elderly"]["clear_m"], s["need"]["elderly"]["stages"],
                s["imagery_check"]["result"] if s["imagery_check"] else "not checked",
                s["imagery_check"]["date"] if s["imagery_check"] else ""])
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
    from make_offline import main as make_offline
    make_offline()
