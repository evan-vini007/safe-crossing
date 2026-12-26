"""Helper for the manual second-source check (see results/verification.md).

Downloads a small Esri World Imagery mosaic around each chosen stop so a team
member can look for zebra markings, footbridges and bus shelters. Images are
saved outside the project (pass an output folder) and are not redistributed.
Imagery: Esri, Maxar, Earthstar Geographics and the GIS user community.
"""
import io, json, math, sys, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw

URL = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"


def tile_xy(lat, lon, z):
    n = 2 ** z
    x = (lon + 180) / 360 * n
    y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    return x, y


def mosaic(lat, lon, z=18, r=1):
    fx, fy = tile_xy(lat, lon, z)
    tx, ty = int(fx), int(fy)
    img = Image.new("RGB", ((2 * r + 1) * 256,) * 2)
    for dx in range(-r, r + 1):
        for dy in range(-r, r + 1):
            req = urllib.request.Request(URL.format(z=z, x=tx + dx, y=ty + dy), headers={"User-Agent": "SafeCrossing-student-check"})
            for attempt in range(4):
                try:
                    tile = Image.open(io.BytesIO(urllib.request.urlopen(req, timeout=30).read()))
                    break
                except OSError:
                    if attempt == 3:
                        raise
            img.paste(tile, ((dx + r) * 256, (dy + r) * 256))
    px, py = (fx - tx + r) * 256, (fy - ty + r) * 256
    d = ImageDraw.Draw(img)
    d.ellipse([px - 8, py - 8, px + 8, py + 8], outline="red", width=3)
    return img


if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    ids = [int(i) for i in sys.argv[2:]]
    data = json.loads((Path(__file__).resolve().parent.parent / "data/stops.json").read_text(encoding="utf-8"))
    for s in data["stops"]:
        if s["id"] in ids:
            mosaic(s["lat"], s["lon"]).save(out / f"{s['rank']:02d}_{s['id']}.jpg", quality=85)
            print("saved", s["rank"], s["name"])
