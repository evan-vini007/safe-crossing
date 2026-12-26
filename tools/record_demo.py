"""Record a silent demo video of the pages with captions, following VIDEO_SCRIPT.md (about 1:51).

Uses the installed Google Chrome through Playwright. Output: video/Safe_Crossing_Demo.webm
(Google Drive plays .webm). The captions are the narration in VIDEO_SCRIPT.md, shortened.
A team member can record a voice version instead, using the same script.
Run: python tools/record_demo.py
"""
import shutil
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
WEB = (ROOT / "web").as_uri()
OUT = ROOT / "video"
STOP = 3259612618  # Pattipulam Kaavamaram

CAPTION_JS = """t => {
  let c = document.getElementById('demo-caption');
  if (!c) {
    c = document.createElement('div');
    c.id = 'demo-caption';
    c.style.cssText = 'position:fixed;left:0;right:0;bottom:0;z-index:9999;background:#fff;color:#000;' +
      'border-top:3px solid #000;padding:12px 24px;font:20px Arial,sans-serif;line-height:1.35;';
    document.body.appendChild(c);
    document.body.style.paddingBottom = '140px';
  }
  c.textContent = t;
}"""


def main():
    OUT.mkdir(exist_ok=True)
    tmp = OUT / "tmp"
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        ctx = b.new_context(viewport={"width": 1280, "height": 720}, record_video_dir=str(tmp),
                            record_video_size={"width": 1280, "height": 720})
        pg = ctx.new_page()
        t0 = time.time()

        def until(sec):
            left = sec - (time.time() - t0)
            if left > 0:
                pg.wait_for_timeout(int(left * 1000))

        def cap(text):
            pg.evaluate(CAPTION_JS, text)

        def scroll_to(sel, block="center"):
            pg.evaluate("([s, b]) => document.querySelector(s).scrollIntoView({behavior: 'smooth', block: b})", [sel, block])

        # 0:00 to 0:20 problem: the moving road picture
        pg.goto(f"{WEB}/index.html")
        pg.wait_for_timeout(400)
        cap("Code Rangers, VSB College of Engineering Technical Campus. Can a grandmother cross here in the gap she gets?")
        until(4)
        pg.click("#play")
        cap("An elderly person needs 10.2 s to cross one 7 m half. A vehicle 200 m away at 80 km/h arrives in 9.0 s. Not enough time.")
        until(14)
        pg.click("#who button[data-w=adult]")
        pg.fill("#r-dist", "300"); pg.dispatch_event("#r-dist", "input")
        pg.click("#play")
        cap("An adult, with the vehicle 300 m away: enough time on paper. The picture explains the sum. Never use it to decide when to cross.")
        until(24)
        # 0:24 to 0:44 satellite check and corrected ranking
        scroll_to("#satbar")
        cap("71 of 74 stops have no mapped crossing within 300 m. On satellite images the map had missed a crossing at 36. 14 had none visible, 21 were unclear.")
        until(33)
        scroll_to("#filters", "start")
        pg.click('#filters button[data-f="none visible"]')
        cap("The ranking puts the 14 \"none visible\" stops first. The map rank stays beside it.")
        until(40)
        pg.locator("#stops tbody tr", has_text="Pattipulam Kaavamaram").first.click()
        pg.wait_for_timeout(800)
        cap("Pattipulam Kaavamaram: no crossing seen on the images, none mapped within 2 km. Divided road: two halves, 10.2 s each for an elderly person.")
        until(50)
        scroll_to("#whatif")
        cap("Clear road needed: 227 m at 80 km/h, 284 m at 100 km/h. Every assumption is shown and can be changed.")
        until(58)
        # 0:58 to 1:22 gap counter
        pg.goto(f"{WEB}/gaps.html?stop={STOP}")
        pg.wait_for_timeout(400)
        cap("Gap counter: a resident stands well back and taps the big yellow button for each vehicle. A survey tool, never a signal to cross.")
        pg.click("#start")
        for _ in range(4):
            pg.wait_for_timeout(700); pg.click("#tap")
        until(66)
        pg.click("#stop")
        pg.click("#load-sample")
        scroll_to("#res-h", "start")
        cap("SAMPLE DATA: made-up taps to show the page. Not a field count. One bar per gap; the red line is the gap an elderly person needs.")
        until(76)
        scroll_to("#ew-out")
        cap("No count yet? Calculated estimate, not a field count: about 17 s wait at 600 vehicles/hour, 77 s at 1,200. Assumes vehicles arrive at random.")
        until(84)
        # 1:24 to 1:36 letter
        scroll_to("#to-letter")
        pg.wait_for_timeout(500)
        pg.click("#to-letter")
        pg.wait_for_timeout(400)
        cap("A one-page letter to the highway office with the measurements and low-cost options. A sample count prints a do-not-send warning.")
        until(91)
        pg.evaluate("l => { const s = document.getElementById('lang'); s.value = l; s.dispatchEvent(new Event('change')); }", "ta")
        pg.wait_for_timeout(300)
        cap("The same letter in Tamil (draft, to be checked by a Tamil-speaking team member).")
        until(97)
        # 1:37 to 1:50 impact and next step
        pg.goto(f"{WEB}/index.html?stop={STOP}")
        pg.wait_for_timeout(400)
        scroll_to("#filters", "start")
        cap("No field count yet. Next: count at the 14 \"none visible\" stops, send the letters, and measure waits before and after any change. We do not claim lives saved.")
        until(109)
        cap("Safe Crossing. Code Rangers. Thank you.")
        until(111)
        video = pg.video.path()
        ctx.close()
        b.close()
    out = OUT / "Safe_Crossing_Demo.webm"
    shutil.move(video, out)
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"Wrote {out} ({out.stat().st_size // 1024} KB, about {round(time.time() - t0)} s)")


if __name__ == "__main__":
    main()
