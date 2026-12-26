"""Build docs/Safe_Crossing_Idea.docx and docs/Safe_Crossing_Pilot_Plan.docx.

The pitch deck to submit is the team's own docs/Safe_Crossing_Pitch_Final.pptx; it is not built here.
build_deck() is kept only for reference and is not run.

Numbers are read from results/summary.json so they match the app and README.
Needs: pip install python-docx python-pptx
Run python tools/screenshots.py first so the screenshots are current.
"""
import json
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, Cm, RGBColor
from docx.oxml.ns import qn
from pptx import Presentation
from pptx.util import Inches, Pt as PPt
from pptx.dml.color import RGBColor as PRGB
from pptx.enum.text import PP_ALIGN

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
SHOT = DOCS / "screenshots"
S = json.loads((ROOT / "results/summary.json").read_text(encoding="utf-8"))

TEAM = "Code Rangers"
COLLEGE = "VSB College of Engineering Technical Campus"
LEADER = "Evangelin Vinisha R"
MEMBERS = "Divyadharshini S, Darshini J"
THEME = "Protecting Two-Wheeler Riders and Pedestrians"
USERS = "Pedestrians who use highway bus stops, especially children and elderly people"

N_STOPS = S["stops"]
N_X = S["crossing_features"]
N_300 = S["stops_no_mapped_crossing_within_300m"]
N_2K = S["stops_no_mapped_crossing_within_2km"]
N_SIG = S["traffic_signals_on_road"]
V_ZEB = S["checked_no_mapped_but_crossing_visible"]
V_N = S["checked_no_mapped_within_300m"]
V_NONE = S["checked_no_mapped_none_visible"]
V_UNC = S["checked_no_mapped_unclear"]
V_ALL = S["checked_with_imagery"]
V_CLEAR = V_ZEB + V_NONE
V_PCT = round(100 * V_ZEB / V_CLEAR)
import sys  # noqa: E402
sys.path.insert(0, str(ROOT))
from safecrossing.calc import expected_wait_random as EW  # noqa: E402
W600, W1200 = round(EW(600, 10.2)), round(EW(1200, 10.2))

NOVELTY = ("Ranking bus stops is not new. Our question is: can a grandmother cross here in the gap she gets? "
           "Residents check it with a 30-minute tap count on a phone, and the answer becomes a request letter "
           "to the highway office, in English and Tamil. No crash records are needed.")


# ---------------------------------------------------------------- idea document
def build_doc():
    d = Document()
    st = d.styles["Normal"]
    st.font.name = "Arial"
    st.font.size = Pt(10)
    st.paragraph_format.space_after = Pt(3)
    for s in d.sections:
        s.top_margin = s.bottom_margin = Cm(1.6)
        s.left_margin = s.right_margin = Cm(1.9)
    for name in ("Heading 1", "Heading 2", "Title"):
        h = d.styles[name]
        h.font.name = "Arial"
        h.font.color.rgb = RGBColor(0, 0, 0)
        h.font.bold = True
        rpr = h.element.get_or_add_rPr()
        fonts = rpr.find(qn("w:rFonts"))
        if fonts is None:
            fonts = rpr.makeelement(qn("w:rFonts"), {})
            rpr.append(fonts)
        for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            fonts.set(qn(a), "Arial")
        for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
            fonts.attrib.pop(qn(a), None)
    d.styles["Heading 1"].font.size = Pt(12)
    d.styles["Heading 1"].paragraph_format.space_before = Pt(8)
    d.styles["Heading 1"].paragraph_format.space_after = Pt(2)

    t = d.add_paragraph()
    r = t.add_run("Safe Crossing: can a grandmother cross here in the gap she gets?")
    r.bold = True
    r.font.size = Pt(15)
    p = d.add_paragraph()
    p.add_run(f"Team {TEAM}, {COLLEGE}. Team leader: {LEADER}. Members: {MEMBERS}. "
              "Road Safety Hackathon 2027, IIT Madras.").font.size = Pt(9)

    def h(text):
        d.add_heading(text, level=1)

    def para(text):
        return d.add_paragraph(text)

    def bullets(items):
        for it in items:
            d.add_paragraph(it, style="List Bullet")

    h("1. Theme")
    para(f"{THEME}. Road users protected: {USERS.lower()}.")

    h("2. Problem definition")
    para("A person who takes a bus on a highway usually has to cross it on one of their two trips, going out or coming back. "
         "Many highway stops have no safe place to cross. Villages usually have no crash records or traffic study to support a request for one, "
         "so a request is easy to set aside. Pedestrians were 20.6% of road deaths in India in 2024: 36,526 people "
         "(MoRTH, Road Accidents in India 2024, paragraphs 4.14 and 4.20).")
    para("The question a highway office needs answered is simple: can the slowest person who uses this stop, a child or an elderly person, "
         "get a gap in traffic long enough to cross? Today nobody measures this at village stops.")

    h("3. Road users and place")
    para(f"East Coast Road (SH49), Thiruvanmiyur to Mamallapuram, Tamil Nadu, about 44 km. It is a divided road with two lanes each way on most of its length. "
         f"It passes fishing villages such as Kovalam, Nemmeli and Pattipulam. OpenStreetMap has {N_STOPS} bus stop points within 30 m of the road "
         f"and only {N_X} mapped pedestrian crossings on it, with no mapped footbridges or underpasses. "
         "We first tried the Coimbatore to Pollachi road near our college, but only 22 stops were mapped there.")

    h("4. Proposed solution")
    para("Safe Crossing has three connected parts. One stop can be followed through all three.")
    bullets([
        f"Stop finder: uses saved OpenStreetMap data to list stops, the distance to the nearest mapped crossing, and the gap an adult, a child and an elderly person need. "
        "Gap needed = road width / walking speed + starting delay; clear road needed = vehicle speed x gap. On a divided road each half is a separate crossing with a wait at the median. "
        "Every stop was also checked on satellite images, and the ranking puts stops with none visible first. It is a list for checking, not a crash probability. "
        "A 'what if' table gives the clear road needed at 40, 60, 80 and 100 km/h, and a calculator estimates the wait when no count exists.",
        "Gap counter: a phone page that works offline. A resident stands well back from the road and taps each time a vehicle passes. "
        "It shows the gaps, the longest gap, the share long enough for each type of person, and the average wait for a safe gap, and exports CSV. "
        "It is a survey tool and must never be used to decide when to cross.",
        "Request letter: a one-page printable letter to the panchayat or highway office, in English and Tamil, with the stop, a map, the measurements, the assumptions, "
        "and low-cost options for an engineer to consider (moving the stop, a median refuge, speed calming, lighting, signs), asking for a site inspection.",
    ])
    d.add_picture(str(SHOT / "crop_finder.png"), width=Cm(11))
    d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap = para("Stop finder: the moving road picture explains the crossing-time sum for an elderly person (real screenshot).")
    cap.runs[0].font.size = Pt(8)
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER

    h("5. Novelty")
    para("Researchers have ranked hazardous bus stops before, using crash data and GIS (for example Pulugurtha and Vanapalli, 2008). "
         "The pedestrian gap formula comes from the Highway Capacity Manual, and gap acceptance has been studied for decades. Phone apps that tell people when to cross also exist; we deliberately do not do that. "
         "What is different here: (1) no crash records are needed, which villages do not have; (2) it starts from the slowest likely user, a child or an elderly person; "
         "(3) the evidence is a 30-minute tap count by residents, not a traffic study; (4) the output is a bilingual letter an office can act on; "
         "(5) it is honest about map gaps: it says \"no mapped crossing\" and checked every stop on satellite images.")

    h("6. Road safety impact")
    para("The tool does not prevent crashes by itself. It gets a specific, measured request in front of the people who can change a crossing. "
         "The chain is: find stops with no mapped crossing, measure whether a child or elderly person gets a long enough gap, send a letter with the measurement, "
         "get a site inspection, and then a low-cost change such as moving the stop to an existing crossing, a median refuge, lower speeds or lighting. "
         "A median refuge matters on this road: an elderly person needs a 10.2 s gap for each 7 m half, instead of a single 17.4 s gap for the full 14 m. "
         "We do not claim a number of lives saved. A pilot should measure letters sent, inspections, changes made, and before and after waits, unsafe crossings, speeds, near-misses, "
         "and police-recorded pedestrian crashes over at least three years.")

    h("7. Evidence")
    tbl = d.add_table(rows=1, cols=2)
    tbl.style = "Table Grid"
    tbl.rows[0].cells[0].text = "Measure (ECR; OSM data and satellite images checked 26 Dec 2026)"
    tbl.rows[0].cells[1].text = "Result"
    rows = [
        ("Stops checked by eye on satellite images", f"All {V_ALL}"),
        (f"Of {V_N} stops with no mapped crossing within 300 m", f"{V_ZEB} crossing visible (map missed it), {V_NONE} none visible, {V_UNC} unclear"),
        ("How often the map was wrong", f"{V_ZEB} of {V_CLEAR} stops with a clear image ({V_PCT}%). All 3 mapped crossings near stops were real"),
        ("Gap needed per 7 m half: elderly / child / adult", "10.2 s / 10.0 s / 7.6 s"),
        ("Clear road needed, elderly, at 40 / 60 / 80 / 100 km/h", "114 / 170 / 227 / 284 m"),
        ("Full 14 m in one go (no refuge), elderly", "17.4 s"),
        ("Expected wait for a 10.2 s gap, random traffic (calculated estimate, not a field count)", f"about {W600} s at 600 vehicles/hour, {W1200} s at 1,200"),
        ("Field gap counts", "None yet. The demo uses a count marked SAMPLE DATA. The field count is the next step"),
        ("Automated tests", "21 pass, including the brief's test cases (10.75 s and 239 m; 17 s and 77 s)"),
    ]
    for a_, b_ in rows:
        c = tbl.add_row().cells
        c[0].text, c[1].text = a_, b_
    for row in tbl.rows:
        for c in row.cells:
            for pp in c.paragraphs:
                for rr in pp.runs:
                    rr.font.size = Pt(9)
    para(f"Only {V_NONE} stops have none visible on the images and none mapped. These are the stops to count first. "
         "Limits: images can be old or hazy, and zebra marks do not prove a crossing is safe; no night or rain counts; curves and blocked views not modelled; "
         "vehicle speed assumed (80 km/h); walking speeds from published values and our own assumption for children.")

    h("8. Feasibility")
    para("It runs on a normal Windows laptop with Python and a browser, using two commands, with no paid services, API keys or internet. "
         "The phone page is a single file. Users: panchayat members, school and college road safety clubs and NSS units who do the count, and highway engineers and the district road safety committee who receive the letter. "
         "We have not contacted them yet. After a pilot, hosting can be free (static files), the map data is refreshed by one script once or twice a year, "
         "and the main cost is about one hour of two people's time per stop plus one printed page. A one-page pilot plan covers 5 stops, before and after, for about Rs 2,800 (our estimate). "
         "The gap counter and letter also work at a stop that is not in our map data, so the method can move to any road. The next step is the field count; then a real-phone test, "
         "a check of the Tamil letter, and adding confirmed crossings to OpenStreetMap.")
    out = DOCS / "Safe_Crossing_Idea.docx"
    d.save(out)
    print("wrote", out)


# ---------------------------------------------------------------- pitch deck
BLACK = PRGB(0, 0, 0)


def build_deck():
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    blank = prs.slide_layouts[6]

    def text(slide, x, y, w, h, paras, size=18, bold_first=False):
        tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = tb.text_frame
        tf.word_wrap = True
        for i, ptxt in enumerate(paras):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            bullet = ptxt.startswith("- ")
            r = p.add_run()
            r.text = ("• " + ptxt[2:]) if bullet else ptxt
            r.font.size = PPt(size)
            r.font.name = "Arial"
            r.font.color.rgb = BLACK
            r.font.bold = bold_first and i == 0
            p.space_after = PPt(6)
        return tb

    def slide(title, num):
        s = prs.slides.add_slide(blank)
        text(s, 0.5, 0.3, 12.3, 0.8, [title], size=28, bold_first=True)
        ln = s.shapes.add_connector(1, Inches(0.5), Inches(1.1), Inches(12.83), Inches(1.1))
        ln.line.color.rgb = BLACK
        ln.line.width = PPt(1.5)
        f = text(s, 0.5, 7.0, 12.3, 0.4, [f"Safe Crossing | {TEAM} | {num}/10"], size=11)
        f.text_frame.paragraphs[0].alignment = PP_ALIGN.RIGHT
        return s

    def pic(s, path, x, y, w=None, h=None):
        kw = {}
        if w: kw["width"] = Inches(w)
        if h: kw["height"] = Inches(h)
        p = s.shapes.add_picture(str(path), Inches(x), Inches(y), **kw)
        p.line.color.rgb = BLACK
        p.line.width = PPt(0.75)
        return p

    def table(s, x, y, w, rows, size=14, col_w=None):
        shp = s.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(0.4 * len(rows)))
        t = shp.table
        if col_w:
            for i, cw in enumerate(col_w):
                t.columns[i].width = Inches(cw)
        for i, row in enumerate(rows):
            for j, val in enumerate(row):
                c = t.cell(i, j)
                c.text = str(val)
                c.fill.solid()
                c.fill.fore_color.rgb = PRGB(0xEE, 0xEE, 0xEE) if i == 0 else PRGB(0xFF, 0xFF, 0xFF)
                for p in c.text_frame.paragraphs:
                    for r in p.runs:
                        r.font.size = PPt(size)
                        r.font.name = "Arial"
                        r.font.color.rgb = BLACK
                        r.font.bold = i == 0
        return t

    # 1 novelty + team
    s = slide("Novelty: can a grandmother cross here in the gap she gets?", 1)
    text(s, 0.5, 1.4, 7.6, 4.6, [
        "What is new",
        "- Ranking bus stops is not new. Researchers have done it with crash data.",
        "- We ask a different question: does the slowest person at this stop, a child or an elderly person, get a gap long enough to cross?",
        "- No crash records needed. Residents check it with a phone tap count.",
        "- The answer becomes a one-page request letter to the highway office, in English and Tamil.",
        f"- We checked all {V_ALL} stops on satellite images. The map missed a visible crossing at {V_ZEB} of {V_CLEAR} stops with a clear image.",
    ], size=18, bold_first=True)
    box = text(s, 8.5, 1.4, 4.3, 4.6, [
        f"Team: {TEAM}",
        f"Leader: {LEADER}",
        f"Members: {MEMBERS}",
        f"College: {COLLEGE}",
        f"Theme: {THEME}",
        "Protects: pedestrians at highway bus stops, especially children and elderly people",
        "Place: East Coast Road (SH49), Tamil Nadu",
    ], size=15)
    box.line.color.rgb = BLACK
    box.line.width = PPt(1)
    text(s, 0.5, 6.3, 12.3, 0.5, ["Road Safety Hackathon 2027, IIT Madras"], size=14)

    # 2 problem and what we checked
    s = slide("The problem, and what we checked", 2)
    text(s, 0.5, 1.4, 6.6, 5.4, [
        "- A bus passenger on a highway usually crosses it once, going out or coming back.",
        "- Villages rarely have crash records, so a request for a crossing is easy to set aside.",
        "- Pedestrians were 20.6% of road deaths in India in 2024 (MoRTH, as reported; team to check).",
        f"- ECR: {N_STOPS} stop points, {N_X} mapped crossings, no mapped footbridges or underpasses.",
        "- An elderly person needs a 10.2 s gap for each 7 m half: 227 m of clear road at 80 km/h.",
    ], size=18)
    table(s, 7.4, 1.4, 5.4, [
        [f"{V_N} stops with no mapped crossing within 300 m", "Stops"],
        ["Crossing visible on satellite images", f"{V_ZEB}"],
        ["None visible", f"{V_NONE}"],
        ["Unclear (haze, trees, traffic)", f"{V_UNC}"],
    ], size=15, col_w=[4.2, 1.2])
    text(s, 7.4, 3.6, 5.4, 3.0, [
        f"The map was wrong at {V_ZEB} of {V_CLEAR} stops with a clear image ({V_PCT}%).",
        f"So the {V_NONE} \"none visible\" stops are the ones to count first.",
        "All checked on 26 Dec 2026. Zebra marks do not prove a crossing is safe.",
    ], size=16)

    # 3 solution: how it works
    s = slide("The solution: one stop, three steps", 3)
    table(s, 0.5, 1.4, 12.3, [
        ["1. Stop finder", "2. Gap counter", "3. Request letter"],
        ["Saved OpenStreetMap data; every stop checked on satellite images", "Phone page, works offline", "One printable A4 page"],
        ["Gap needed: adult, child, elderly; what-if speeds", "Tap when each vehicle passes", "Stop, map, measurements, assumptions"],
        ["Corrected ranking: none visible first", "Gaps long enough, average wait, CSV", "English and Tamil, asks for inspection"],
    ], size=15)
    table(s, 0.5, 3.7, 7.4, [
        ["Clear road needed, 7 m half", "40 km/h", "60", "80", "100"],
        ["Adult (7.6 s)", "84 m", "127", "169", "211"],
        ["Child (10.0 s)", "111 m", "167", "222", "278"],
        ["Elderly (10.2 s)", "114 m", "170", "227", "284"],
    ], size=14, col_w=[3.0, 1.1, 1.1, 1.1, 1.1])
    text(s, 8.2, 3.7, 4.6, 3.2, [
        "gap = width / walking speed + delay",
        "clear road = vehicle speed x gap",
        "Divided road: two halves, wait at the median.",
        f"No count yet? Wait = (e^qT - qT - 1) / q: about {W600} s at 600 veh/h, {W1200} s at 1,200. Calculated estimate, not a field count.",
    ], size=15)

    # 4 solution working
    s = slide("The solution working (real screenshots)", 4)
    pic(s, SHOT / "crop_finder.png", 0.5, 1.3, w=5.2)
    pic(s, SHOT / "crop_gaps_phone_top.png", 5.9, 1.3, h=5.5)
    pic(s, SHOT / "letter_en_page.png", 8.9, 1.3, h=5.5)
    text(s, 0.5, 5.3, 5.2, 1.6, [
        "Left: stop finder. Middle: gap counter on a phone. Right: letter.",
        "Numbers in the counter and letter are SAMPLE DATA, not a field count.",
    ], size=13)

    # 5 current stage
    s = slide("Current stage: working proof of concept", 5)
    table(s, 0.5, 1.4, 6.8, [
        ["What", "Status"],
        ["Stop finder, gap counter, letter", "Working, offline"],
        ["Satellite check", f"All {V_ALL} stops"],
        ["Automated tests", "21 of 21 pass"],
        ["Laptop and phone-size browser test", "No errors"],
        ["Field gap count", "Not yet: next step"],
        ["Real phone test, Tamil check", "Not yet"],
    ], size=15, col_w=[4.0, 2.8])
    text(s, 7.6, 1.4, 5.2, 5.4, [
        "Where it fails",
        "- The map misses many crossings; images can be old or hazy.",
        "- No night or rain counts.",
        "- ECR is divided; a two-lane road is supported but not tried.",
        "- Curves and blocked views not modelled.",
        "- Vehicle speed assumed (80 km/h); child walking speed is our assumption.",
        "- The wait formula assumes random traffic.",
    ], size=16, bold_first=True)

    # 6 impact
    s = slide("Road safety impact: target and how we measure it", 6)
    text(s, 0.5, 1.4, 12.3, 5.4, [
        "- Target: a measured request reaches the office that can change the crossing, and a low-cost change follows: move the stop to a crossing, a median refuge, lower speed, lighting.",
        "- A refuge matters: an elderly person needs 10.2 s per half instead of 17.4 s for the full 14 m in one go.",
        "- Measure before and after at the same stop and hour: share of long enough gaps, average wait, people crossing away from the marked place, people stopping or running in the road, vehicle speeds.",
        "- Track letters sent, replies, inspections and changes made.",
        "- Over 3 years: police-recorded pedestrian crashes within 500 m of each stop.",
        "- We do not claim lives saved.",
    ], size=18)

    # 7 feasibility
    s = slide("Feasibility and adoption: pilot plan", 7)
    table(s, 0.5, 1.4, 12.3, [
        ["Who", "What they do"],
        ["Two volunteers per stop (NSS unit, road safety club)", "Count each carriageway for 15 min, note people crossing"],
        ["Panchayat members", "Sign and send the letter"],
        ["Highway engineers, district road safety committee", "Receive a measured request; decide on inspection"],
    ], size=15, col_w=[6.0, 6.3])
    text(s, 0.5, 3.6, 12.3, 3.2, [
        "- About 1 hour per stop plus travel. A phone, two reflective vests, a printed protocol.",
        "- Pilot: 5 stops, before and after = 10 visits, about Rs 2,800 (our estimate: travel, snacks, vests, tape, printing). Software cost: none.",
        "- After the pilot: free static hosting, one script once or twice a year.",
        "- We have not contacted these groups yet. Full plan: PILOT_PLAN.md.",
    ], size=17)

    # 8 scalability
    s = slide("Scalability: beyond one road", 8)
    text(s, 0.5, 1.4, 12.3, 5.4, [
        "- Any road in OpenStreetMap: change the box in one script and rebuild.",
        "- The gap counter and letter work at any stop, even one not in the map (\"other stop\" mode). Checked in the browser with a test stop on NH83.",
        "- Plain files: no server, no paid service, no API key. Works offline on a cheap phone.",
        "- Letter in English and Tamil; other languages can be added as text.",
        "- The satellite check is manual and is the slow part: one look per stop on screen.",
        "- Confirmed crossings can be added back to OpenStreetMap, so the map gets better for everyone.",
    ], size=19)

    # 9 team
    s = slide("Team: who built what", 9)
    table(s, 0.5, 1.4, 12.3, [
        ["Person", "Role"],
        [f"{LEADER} (leader)", "Idea, results, satellite check review, pitch"],
        ["Divyadharshini S", "Stop finder: data, formulas, ranking; Tamil check"],
        ["Darshini J", "Gap counter and letter; Tamil check; field protocol"],
    ], size=16, col_w=[4.5, 7.8])
    text(s, 0.5, 3.6, 12.3, 3.0, [
        f"- {COLLEGE}.",
        "- AI help: Claude (Anthropic) through Claude Code helped write the code, documents, pilot plan and first Tamil draft, and helped look at the satellite images. The team must review all of it. Stated in the README.",
    ], size=17)

    # 10 roadmap
    s = slide("Roadmap and support needed", 10)
    text(s, 0.5, 1.4, 12.3, 5.4, [
        f"- Next step: the field count, starting with the {V_NONE} \"none visible\" stops, in daylight, two people, both carriageways.",
        "- Test the offline page on real phones. Check the Tamil letter and the 20.6% figure.",
        "- Send letters; record replies and inspections.",
        "- Repeat counts after any change; then try a two-lane road without a median.",
        "- Support needed: an introduction to the highway office and the district road safety committee; NSS volunteers; advice from a traffic engineer.",
        "- We do not claim lives saved. We aim to get measured requests to the people who can fix a crossing.",
    ], size=19)

    out = DOCS / "Safe_Crossing_Pitch.pptx"
    prs.save(out)
    print("wrote", out)


# ---------------------------------------------------------------- pilot plan (from PILOT_PLAN.md)
def build_pilot():
    d = Document()
    st = d.styles["Normal"]
    st.font.name = "Arial"
    st.font.size = Pt(8.5)
    st.paragraph_format.space_after = Pt(1)
    for sec in d.sections:
        sec.top_margin = sec.bottom_margin = Cm(1.0)
        sec.left_margin = sec.right_margin = Cm(1.6)
    table_rows = []

    def runs(p, text):
        for i, part in enumerate(text.replace("`", "").split("**")):
            p.add_run(part).bold = i % 2 == 1

    def flush():
        if not table_rows:
            return
        t = d.add_table(rows=0, cols=len(table_rows[0]))
        t.style = "Table Grid"
        for i, row in enumerate(table_rows):
            for c, val in zip(t.add_row().cells, row):
                runs(c.paragraphs[0], val)
                for rr in c.paragraphs[0].runs:
                    rr.font.size = Pt(8)
                    rr.bold = rr.bold or i == 0
        table_rows.clear()

    for ln in (ROOT / "PILOT_PLAN.md").read_text(encoding="utf-8").splitlines():
        if ln.startswith("|"):
            cells = [c.strip() for c in ln.strip("|").split("|")]
            if not all(set(c) <= set("-") for c in cells):
                table_rows.append(cells)
            continue
        flush()
        if not ln.strip():
            continue
        if ln.startswith("# "):
            r = d.add_paragraph().add_run("Safe Crossing: " + ln[2:])
            r.bold = True
            r.font.size = Pt(13)
            d.add_paragraph(f"Team {TEAM}, {COLLEGE}.").runs[0].font.size = Pt(8)
        elif ln.startswith("## "):
            p = d.add_paragraph()
            p.paragraph_format.space_before = Pt(4)
            r = p.add_run(ln[3:])
            r.bold = True
            r.font.size = Pt(10.5)
        elif ln.startswith("* "):
            runs(d.add_paragraph(style="List Bullet"), ln[2:])
        else:
            runs(d.add_paragraph(), ln)
    flush()
    out = DOCS / "Safe_Crossing_Pilot_Plan.docx"
    d.save(out)
    print("wrote", out)


if __name__ == "__main__":
    build_doc()
    build_pilot()
