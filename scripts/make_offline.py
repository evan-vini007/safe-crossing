"""Make web/gaps_offline.html: the gap counter as ONE file, with the CSS and
scripts copied in. It can be sent to a phone (for example by Bluetooth or
WhatsApp as a file) and opened in the phone browser with no internet.
"""
import re
from pathlib import Path

WEB = Path(__file__).resolve().parent.parent / "web"


def main():
    html = (WEB / "gaps.html").read_text(encoding="utf-8")
    css = (WEB / "css/style.css").read_text(encoding="utf-8")
    html = html.replace('<link rel="stylesheet" href="css/style.css">', "<style>\n" + css + "</style>")

    def inline(m):
        js = (WEB / m.group(1)).read_text(encoding="utf-8")
        return "<script>\n" + js.replace("</script", "<\\/script") + "\n</script>"

    html = re.sub(r'<script src="([^"]+)"></script>', inline, html)
    # links to the other pages do not work in a single file, so remove the menu
    html = re.sub(r"<nav>.*?</nav>", '<p class="tagline" style="margin:8px 0 10px">Offline copy of the gap counter.</p>', html, flags=re.S)
    # the letter page is not in this file: export the CSV and import it on the laptop instead
    old = '<button id="to-letter" class="go" disabled>Use this count in the letter</button>'
    assert old in html, "letter button not found in gaps.html"
    html = html.replace(old,
                        '<span class="small">To make the letter, export the CSV and use Import CSV in the gap counter on the laptop.</span>'
                        '<button id="to-letter" disabled style="display:none"></button>')
    (WEB / "gaps_offline.html").write_text(html, encoding="utf-8")
    print("Wrote", WEB / "gaps_offline.html", f"({len(html) // 1024} KB)")


if __name__ == "__main__":
    main()
