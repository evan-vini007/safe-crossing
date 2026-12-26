"""Cut the screenshots used in the idea document and deck (run after tools/screenshots.py)."""
from pathlib import Path
import pymupdf
from PIL import Image

SHOT = Path(__file__).resolve().parent.parent / "docs/screenshots"


def main():
    Image.open(SHOT / "laptop_1_finder.png").crop((70, 125, 1210, 725)).save(SHOT / "crop_finder.png")  # the road picture
    Image.open(SHOT / "laptop_2_gaps.png").crop((60, 120, 1220, 1020)).save(SHOT / "crop_gaps_laptop.png")  # counter and results side by side
    Image.open(SHOT / "phone_2_gaps.png").crop((0, 0, 780, 1560)).save(SHOT / "crop_gaps_phone_top.png")
    for lang in ("en", "ta"):
        page = pymupdf.open(SHOT / f"letter_{lang}_print.pdf")[0]
        page.get_pixmap(dpi=110).save(SHOT / f"letter_{lang}_page.png")
    print("crops written")


if __name__ == "__main__":
    main()
