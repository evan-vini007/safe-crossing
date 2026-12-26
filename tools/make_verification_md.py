"""Write results/verification.md from data/verification.csv and data/stops.json."""
import csv, json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    rows = list(csv.DictReader(open(ROOT / "data/verification.csv", encoding="utf-8")))
    stops = {s["id"]: s for s in json.loads((ROOT / "data/stops.json").read_text(encoding="utf-8"))["stops"]}
    S = json.loads((ROOT / "results/summary.json").read_text(encoding="utf-8"))
    nm = [r for r in rows if stops[int(r["osm_node"])]["nearest_m"] is None or stops[int(r["osm_node"])]["nearest_m"] > 300]
    c = Counter(r["imagery_result"] for r in nm)
    clear = c["crossing visible"] + c["none visible"]
    out = [
        "# Second-source check: all 74 stops against satellite images",
        "",
        "**Done by:** the project team with an AI assistant, on screen, on 2026-12-26. **Not a site visit.**",
        "**Second source:** Esri World Imagery around each stop (`tools/imagery_check.py`): about 0.3 m per pixel where available, otherwise about 0.6 m per pixel. "
        "Image dates are not shown by the service and may be several years old. Images are not included in the project. Anyone can recheck by opening the coordinates in any satellite map.",
        "",
        "**What we looked for:** zebra marks across the ECR, footbridges or underpasses within about 200 m of the stop.",
        "**Results allowed:** \"crossing visible\", \"none visible\", \"unclear\" (haze, trees, dense traffic, or road works). We did not guess: if we could not see the road surface clearly, we wrote \"unclear\".",
        "**Rounds:** the first 10 stops were checked first (\"first 10\"); the other 64 later the same day (\"second round\"). Stops within about 120 m of each other share one image (\"image group\").",
        "",
        "## How often the map was wrong",
        "",
        "| Stops with no mapped crossing within 300 m | Stops |",
        "|---|---|",
        f"| Crossing visible (map missed it) | {c['crossing visible']} |",
        f"| None visible (map and image agree) | {c['none visible']} |",
        f"| Unclear | {c['unclear']} |",
        f"| **Total** | **{len(nm)}** |",
        "",
        f"Of the {clear} stops with a clear image, the map missed a visible crossing at **{c['crossing visible']} ({round(100 * c['crossing visible'] / clear)}%)**. "
        f"All {S['checked_mapped_within_300m']} stops with a mapped crossing within 300 m had a crossing visible: the map showed no false crossings.",
        "",
        "Zebra marks do not prove a crossing is safe. On a divided road at 80 km/h a painted crossing does not by itself give a person a gap. That is what the gap counter measures.",
        "",
        "## Corrected ranking",
        "",
        "The stop finder now ranks: (1) no mapped crossing within 300 m and **none visible**; (2) no mapped crossing within 300 m and **unclear**; "
        "(3) crossing visible or mapped. Inside each group the map rank is kept. The map rank is shown beside the corrected rank on the page and in `results/stops_ranked.csv`.",
        "",
        "## All stops",
        "",
        "| Rank | Map rank | Stop (name in map) | OSM node | Map says | Image result | What we saw | Checked | Round |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for r in sorted(rows, key=lambda r: stops[int(r["osm_node"])]["rank"]):
        s = stops[int(r["osm_node"])]
        out.append(f"| {s['rank']} | {s['map_rank']} | {r['name_in_map']} | {r['osm_node']} | {r['map_says']} | {r['imagery_result']} | {r['what_was_seen']} | {r['date_checked']} | {r['round']} |")
    out += [
        "",
        "## Other things we noticed",
        "",
        "* **Lane count:** the map gives Sulerikadu 4 lanes in each direction. The image looks like 2 lanes each way. If the map is wrong, our crossing time for that stop is too high.",
        "* **Road works:** at the Mamallapuram bypass junction the road layout was changing in the image.",
        "* **Unclear city stops:** most \"unclear\" stops are in the busy city part, where traffic covers the road surface. A site visit is needed.",
        "",
        "## Limits of this check",
        "",
        "* One look, on screen, by the team with an AI assistant; not repeated by a second person.",
        "* Image dates unknown; marks may have been added or worn away since.",
        "* Distances are estimated by eye from the image scale.",
        "* \"None visible\" does not prove the road has nowhere marked to cross; it means none was seen within about 200 m.",
    ]
    (ROOT / "results/verification.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("wrote results/verification.md")


if __name__ == "__main__":
    main()
