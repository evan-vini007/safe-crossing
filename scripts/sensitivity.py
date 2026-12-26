"""Write results/sensitivity.csv and results/road_parts.json.

Shows how the gap an elderly person needs changes with the assumptions,
and how long each part of the ECR is, so crossing density can be compared.
"""
import csv
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from safecrossing.calc import crossing_time, clear_distance  # noqa: E402


def main():
    rows = []
    for width, label in [(7.0, "one half of a divided road (2 lanes)"), (14.0, "4 lanes with no median refuge")]:
        for speed in (0.8, 0.97, 1.25):
            for delay in (2, 3):
                t = crossing_time(width, speed, delay)
                rows.append([label, width, speed, delay, round(t, 2)] + [round(clear_distance(v, t)) for v in (50, 60, 80, 100)])
    with open(ROOT / "results/sensitivity.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["crossing", "width_m", "walk_speed_ms", "delay_s", "gap_needed_s",
                    "clear_m_at_50kmh", "clear_m_at_60kmh", "clear_m_at_80kmh", "clear_m_at_100kmh"])
        w.writerows(rows)

    raw = json.loads((ROOT / "data/raw/ecr_osm.json").read_text(encoding="utf-8"))
    data = json.loads((ROOT / "data/stops.json").read_text(encoding="utf-8"))
    length = {"city": 0.0, "outside city": 0.0}
    for e in raw["elements"]:
        if e["type"] == "way" and e.get("tags", {}).get("ref") == "SH49" and e["tags"].get("highway") in ("primary", "trunk"):
            g = e["geometry"]
            for a, b in zip(g, g[1:]):
                d = math.hypot((b["lon"] - a["lon"]) * 111320 * math.cos(math.radians(12.8)), (b["lat"] - a["lat"]) * 110540)
                length["city" if (a["lat"] + b["lat"]) / 2 >= 12.885 else "outside city"] += d
    out = {}
    for part in length:
        km = length[part] / 2 / 1000  # two carriageways mapped separately
        n_x = sum(1 for f in data["features"] if (f["lat"] >= 12.885) == (part == "city"))
        n_s = sum(1 for f in data["signals"] if (f["lat"] >= 12.885) == (part == "city"))
        out[part] = {"road_km_approx": round(km, 1), "mapped_crossings": n_x, "mapped_signals": n_s,
                     "mapped_crossings_per_km": round(n_x / km, 2) if km else None,
                     "stops": sum(1 for s in data["stops"] if s["part"] == part)}
    (ROOT / "results/road_parts.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))
    for r in rows:
        print(r)


if __name__ == "__main__":
    main()
