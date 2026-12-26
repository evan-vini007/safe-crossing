"""Download OpenStreetMap data for the East Coast Road (SH49) stretch from the Overpass API.

Run once. The saved file data/raw/ecr_osm.json is used by everything else,
so the demo never needs the internet.
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import urllib.request
import urllib.parse

# Thiruvanmiyur (north) to Mamallapuram (south), with a margin on each side
BBOX = "12.600,80.150,12.985,80.290"

QUERY = f"""[out:json][timeout:180];
(
  node["highway"="bus_stop"]({BBOX});
  node["public_transport"="platform"]["bus"="yes"]({BBOX});
);
out body;
way["highway"~"^(trunk|primary|trunk_link|primary_link)$"]({BBOX});
out geom;
(
  node["highway"="crossing"]({BBOX});
  node["crossing"]["crossing"!="no"]({BBOX});
  node["highway"="traffic_signals"]({BBOX});
);
out body;
(
  way["footway"="crossing"]({BBOX});
  way["highway"~"^(footway|pedestrian|path|steps)$"]["bridge"]({BBOX});
  way["highway"~"^(footway|pedestrian|path|steps)$"]["tunnel"]({BBOX});
  way["highway"~"^(footway|pedestrian|path|steps)$"]["layer"~"^-"]({BBOX});
  way["man_made"="bridge"]["bridge:support"]({BBOX});
);
out geom;
"""

URL = "https://overpass-api.de/api/interpreter"


def main():
    out = Path(__file__).resolve().parent.parent / "data" / "raw" / "ecr_osm.json"
    req = urllib.request.Request(
        URL,
        data=urllib.parse.urlencode({"data": QUERY}).encode(),
        headers={"User-Agent": "SafeCrossing-student-project/1.0"},
    )
    with urllib.request.urlopen(req, timeout=240) as r:
        data = json.loads(r.read().decode("utf-8"))
    data["safe_crossing_meta"] = {
        "downloaded_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": URL,
        "bbox": BBOX,
        "query": QUERY,
        "licence": "OpenStreetMap contributors, ODbL 1.0",
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    print(f"Saved {len(data['elements'])} elements to {out}")


if __name__ == "__main__":
    sys.exit(main())
