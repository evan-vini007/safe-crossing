"""Open each page in Chrome, follow one stop through all three parts, and save screenshots.

Uses the installed Google Chrome through Playwright (pip install playwright).
Also fails if any page logs a JavaScript error. Run: python tools/screenshots.py
"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
WEB = (ROOT / "web").as_uri()
OUT = ROOT / "docs" / "screenshots"
STOP = 3259612618  # Pattipulam Kaavamaram, the demo stop


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    errors = []
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        for label, size in [("laptop", (1280, 800)), ("phone", (390, 844))]:
            ctx = b.new_context(viewport={"width": size[0], "height": size[1]}, device_scale_factor=1 if label == "laptop" else 2)
            pg = ctx.new_page()
            pg.on("pageerror", lambda e: errors.append(str(e)))
            pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
            pg.goto(f"{WEB}/index.html?stop={STOP}")
            pg.wait_for_timeout(300)
            pg.screenshot(path=OUT / f"{label}_1_finder.png", full_page=label == "laptop")
            pg.screenshot(path=OUT / f"{label}_1_finder_top.png")
            assert "284" in pg.inner_text("#whatif"), "what-if table missing"
            first = pg.locator("#stops tbody tr").first.inner_text().split("	")
            assert first[0].strip() == "1" and first[1].strip() == "9", ("map rank column wrong", first[:3])
            assert "none visible" in pg.inner_text("#detail").lower()
            pg.click("text=Measure gaps at this stop")
            pg.wait_for_timeout(200)
            # a short live tap test, then the sample data
            pg.click("#start")
            for _ in range(4):
                pg.click("#tap"); pg.wait_for_timeout(150)
            pg.click("#stop")
            assert pg.inner_text("#count") == "4"
            pg.click("#load-sample")
            pg.wait_for_timeout(200)
            pg.screenshot(path=OUT / f"{label}_2_gaps.png", full_page=True)
            assert "about 17 s" in pg.inner_text("#ew-out") and "not a field count" in pg.inner_text("#ew-out")
            pg.click("#to-letter")
            pg.wait_for_timeout(300)
            assert "other carriageway has not been counted" in pg.inner_text("#letter")
            # count the far side too (SAMPLE DATA), so the letter shows both halves
            pg.goto(f"{WEB}/gaps.html?stop={STOP}")
            pg.select_option("#stream", "far carriageway")
            pg.click("#load-sample")
            pg.wait_for_timeout(200)
            pg.screenshot(path=OUT / f"{label}_2_gaps_far.png", full_page=True)
            pg.click("#to-letter")
            pg.wait_for_timeout(300)
            assert "Both halves" in pg.inner_text("#letter")
            lt = pg.inner_text("#letter")
            assert "Counted for 14 min 5" in lt and "shorter than 15 minutes" in lt, "count length must be exact and match the warning"
            assert "school children" not in lt
            assert "SAMPLE DATA" in pg.inner_text("#letter")
            assert "bus stop, East Coast Road (SH49)" in pg.inner_text("#letter")
            pg.screenshot(path=OUT / f"{label}_3_letter_en.png", full_page=True)
            pg.select_option("#lang", "ta")
            pg.wait_for_timeout(200)
            pg.screenshot(path=OUT / f"{label}_3_letter_ta.png", full_page=True)
            if label == "laptop":
                pg.select_option("#lang", "en")
                pg.emulate_media(media="print")
                pg.pdf(path=str(OUT / "letter_en_print.pdf"), format="A4", print_background=True)
                set_lang = "l => { const s = document.getElementById('lang'); s.value = l; s.dispatchEvent(new Event('change')); }"
                pg.evaluate(set_lang, "ta")
                pg.pdf(path=str(OUT / "letter_ta_print.pdf"), format="A4", print_background=True)
                pg.emulate_media(media="screen")
                pg.evaluate(set_lang, "en")
            if label == "laptop":
                # a stop that is not in the map data
                pg.goto(f"{WEB}/gaps.html?stop=custom")
                pg.fill("#c-name", "Test stop near college")
                pg.fill("#c-lat", "10.85")
                pg.fill("#c-lon", "76.99")
                pg.fill("#c-road", "NH83")
                pg.select_option("#stream", "both directions")
                pg.click("#start")
                for _ in range(5):
                    pg.click("#tap"); pg.wait_for_timeout(120)
                pg.click("#stop")
                pg.click("#to-letter")
                pg.wait_for_timeout(300)
                txt = pg.inner_text("#letter")
                assert "Test stop near college" in txt and "not in our map data" in txt and "NH83" in txt and "East Coast" not in txt, txt[:300]
                pg.screenshot(path=OUT / "laptop_3_letter_other_stop.png", full_page=True)
            # horizontal overflow check
            for page_name in ("index.html", "gaps.html", "letter.html"):
                pg.goto(f"{WEB}/{page_name}?stop={STOP}")
                pg.wait_for_timeout(200)
                sw = pg.evaluate("document.documentElement.scrollWidth")
                if sw > size[0] + 1:
                    errors.append(f"{label} {page_name}: page is {sw}px wide, wider than {size[0]}px")
            ctx.close()
        b.close()
    import pymupdf
    for f in ("letter_en_print.pdf", "letter_ta_print.pdf"):
        n = len(pymupdf.open(OUT / f))
        if n != 1:
            errors.append(f"{f} has {n} pages, should be 1")
    if errors:
        print("PROBLEMS:"); [print(" -", e) for e in errors]; return 1
    print("All pages loaded with no errors. Screenshots in", OUT)


if __name__ == "__main__":
    sys.exit(main())
