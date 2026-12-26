# Safe Crossing

**Team:** Code Rangers, VSB College of Engineering Technical Campus
**Team leader:** Evangelin Vinisha R. **Members:** Divyadharshini S, Darshini J
**Hackathon:** Road Safety Hackathon 2027 (IIT Madras, on Unstop)
**Theme:** Protecting Two-Wheeler Riders and Pedestrians
**Road users protected:** pedestrians who use highway bus stops, especially children and elderly people
**Place studied:** East Coast Road (SH49), Thiruvanmiyur to Mamallapuram, Tamil Nadu

**Stage:** working proof of concept. Desk work only. **No field count yet: the field count is the next step.**

## Contents (the 8 README sections in the submission guidelines)
1. Theme and problem: "Theme and problem"
2. Solution overview: "What Safe Crossing does" and "Who would use it"
3. How it works: "Method"
4. Setup and run: "How to run (Windows)"
5. Data or components: "Data and components"
6. Results: "Results" (tests, conditions, numbers) and "Limits" (where it fails)
7. Demo and pitch links: "Demo and pitch links"
8. Team: "Team: who built what"

## Key results first

| Result (East Coast Road, desk work on 26 Dec 2026) | Number |
|---|---|
| Bus stop points checked by eye on satellite images | all 74 |
| Stops with no mapped crossing within 300 m | 71 |
| ...of these, crossing visible on the images (the map missed it) | 36 |
| ...none visible | 14 |
| ...unclear (haze, trees, traffic, road works) | 21 |
| How often the map was wrong, where the image was clear | 36 of 50 (72%) |
| Gap needed for each 7 m half: elderly / child / adult | 10.2 s / 10.0 s / 7.6 s |
| Clear road needed for an elderly person at 40 / 60 / 80 / 100 km/h | 114 / 170 / 227 / 284 m |
| Expected wait for a 10.2 s gap if traffic is random (calculated estimate, not a field count) | about 17 s at 600 vehicles/hour, 77 s at 1,200 |
| Field gap counts | none yet (the demo count is SAMPLE DATA) |

The 14 "none visible" stops are where a field count should start. They are at the top of the corrected ranking.

## Theme and problem

**Theme:** Protecting Two-Wheeler Riders and Pedestrians. **Road users:** pedestrians at highway bus stops, especially children and elderly people.

Can a grandmother cross here in the gap she gets?

A person who takes a bus on a highway usually has to cross it on one of their two trips, going out or coming back.
Many highway stops have no safe place to cross. Villages often have no crash records or traffic study to support
a request for a crossing, so the request is easy to ignore.

Pedestrians were 20.6% of road deaths in India in 2024: 36,526 people (Ministry of Road Transport and Highways, *Road Accidents in India 2024*, paragraphs 4.14 and 4.20; checked in the report PDF on 26 Dec 2026).

## What Safe Crossing does

Three connected parts. The demo follows one stop through all three.

1. **Stop finder** (`web/index.html`). Uses saved OpenStreetMap data for the ECR. Lists 74 mapped bus stop points within 30 m of the road,
   the distance to the nearest *mapped* crossing, footbridge or underpass, the satellite image result for every stop, and the gap an adult, a child and an elderly person need to cross.
   A "what if" table shows the clear road needed at 40, 60, 80 and 100 km/h. Stops are ranked by a simple rule shown on the page, with the map-only rank beside it.
2. **Gap counter** (`web/gaps.html`, or the single file `web/gaps_offline.html` for a phone). A person stands well back from the road and taps
   each time a vehicle passes. The page shows the number of gaps, the longest gap, the share long enough for each type of person,
   and the average wait for a safe gap. Counts can be saved on the device and exported as CSV.
   When no count is available, an **expected wait calculator** gives a calculated estimate (not a field count) from vehicles per hour, assuming vehicles arrive at random.
3. **Request letter** (`web/letter.html`). A one-page printable letter to the panchayat or highway office with the stop, a small map,
   the measurements, the assumptions, low-cost options for an engineer to consider, and a request for a site inspection.
   English and Tamil. The Tamil text is a draft that a team member must check.

The gap counter is a survey tool. It must never be used to decide when to cross.

## How to run (Windows)

You need Python 3.9 or newer and a web browser (Chrome, Edge or Firefox). No internet and no extra packages are needed to run the demo.

```
python -m unittest discover -s tests
start web\index.html
```

Or double-click `run.bat`, which does both. On macOS or Linux, open `web/index.html` in a browser.

The pages are HTML files with no libraries and no online fonts, and work when opened directly from the folder. Colours follow road signs (green, yellow, asphalt grey, red), and every colour also has a shape or words, so meaning never depends on colour alone. The printed letter is plain black and white. Settings and saved counts are stored in the browser (local storage).

### Optional commands

| Command | What it does | Needs internet? |
|---|---|---|
| `python scripts\build_stops.py` | Rebuilds `data/stops.json`, `web/js/data.js`, `results/stops_ranked.csv` and `web/gaps_offline.html` from the saved OSM file | No |
| `python scripts\sensitivity.py` | Writes `results/sensitivity.csv` and `results/road_parts.json` | No |
| `python scripts\make_sample.py` | Rewrites the SAMPLE gap count | No |
| `python scripts\fetch_osm.py` | Downloads fresh OSM data from the Overpass API into `data/raw/ecr_osm.json` | Yes |
| `python tools
ecord_demo.py` | Records the silent captioned demo video `video/Safe_Crossing_Demo.webm` in Chrome (needs Playwright and `python -m playwright install ffmpeg`) | No |
| `python tools\record_demo.py` | Records the silent captioned demo video `video/Safe_Crossing_Demo.webm` in Chrome (needs Playwright and `python -m playwright install ffmpeg`) | No |
| `python tools\make_verification_md.py` | Rewrites `results/verification.md` from `data/verification.csv` | No |
| `python tools\screenshots.py` | Opens every page in Chrome at laptop and phone size, follows the demo flow and saves screenshots. Needs `pip install playwright` and Google Chrome | No |

### Using the gap counter on a phone

Copy `web/gaps_offline.html` to the phone (USB, Bluetooth or as a file in a messaging app) and open it in the phone browser.
It is one file and needs no internet. Export the CSV after counting, then use **Import CSV** in the gap counter on the laptop to make the letter.
We tested this file in desktop Chrome at phone size. **We have not yet tested it on a real phone** (team to do).

### A stop that is not on the ECR
Open `web/gaps.html?stop=custom` (or the link "Counting at a stop that is not in our map data?" in the gap counter). Type the stop name, road name and location.
The count and the letter then use those details. The letter says the nearest crossing was not checked, because the stop is not in our map data.
This lets anyone count at their own village stop, for example on the Coimbatore to Pollachi road near our college.

### Field protocol (for a real count)
1. Two people, daylight, dry weather. Note the date, time and weather.
2. Stand on the footpath side, at least 3 m back from the road edge, where you can see the stop sign. Never stand in the median.
3. Choose the stream: near carriageway, far carriageway, or both directions on a road with no median. Check the width (pace it out from the footpath only if it is safe, otherwise use the lanes x 3.5 m value).
4. Tap when the front of each motor vehicle passes the stop sign, for 15 minutes. The second person watches for missed vehicles and safety.
5. Repeat for the other carriageway. If possible, count once at school opening or closing time.
6. Export the CSV, write the place and time in the file name, and keep it. Do not edit the taps.

## Demo path (one stop through all three parts)

1. Open `web/index.html`. At the top, the moving road picture explains the sum: choose **Elderly**, **Adult** or **Child**, set vehicle speed and distance, and press **Play**.
   It shows the crossing time beside the vehicle's arrival time and says "Enough time on paper" or "Not enough time". It stops when the vehicle reaches the crossing. It only explains the sum; never use it to decide when to cross.
   The page opens on **Pattipulam Kaavamaram** (rank 6; map rank 26). It is in the outside-city part of the ECR, on a divided road,
   with no mapped crossing within 2 km. Our satellite image check saw no zebra marks within about 200 m ("none visible"). Scroll to the "what if" table.
2. Click **Measure gaps at this stop**. Press **Start count**, tap the yellow **VEHICLE PASSED** button a few times, press **Stop**. Results and a bar chart appear only after Stop. Then click **Load SAMPLE DATA**. The SAMPLE DATA box appears. These are made-up numbers.
   Further down, the expected wait calculator shows a calculated estimate for 600 vehicles/hour (about 17 s).
3. Click **Use this count in the letter**. The letter opens with the stop, map, measurements and the count, and a warning that the count is SAMPLE DATA.
   It also says the other carriageway has not been counted.
4. Optional: go back to the gap counter, choose **Far carriageway only**, click **Load SAMPLE DATA** and **Use this count in the letter** again.
   The letter now shows both sides and the total wait for both halves.
5. Switch the letter to Tamil. Click **Print or save as PDF**. It fits on one A4 page.

## Method

### Data
* OpenStreetMap data downloaded with the Overpass API on 2026-12-26 (`scripts/fetch_osm.py`). The query and download time are saved inside `data/raw/ecr_osm.json`.
* Road: all ways with `ref=SH49` and `highway=primary` or `trunk` (84 segments). The ECR is mapped as two one-way carriageways for the whole stretch.
* Stops: nodes tagged `highway=bus_stop`, or `public_transport=platform` with `bus=yes`, within 30 m of the road. 74 points.
  Many stops are mapped once on each side of the road, so the number of stop *locations* is smaller.
* Crossing features: `highway=crossing` or `crossing=*` (not `no`) nodes, `footway=crossing` ways, and footpaths tagged as bridges or tunnels,
  counted only if within 20 m of the ECR itself (crossings of side roads do not help a person cross the ECR).
  Result: 14 mapped crossings, 0 mapped footbridges, 0 mapped underpasses.
* Traffic signals on the ECR (28) are shown separately and are **not** counted as crossings, because a signal does not always give pedestrians a phase.

### Distances
Straight-line distance from the stop to the nearest point of a crossing feature, using a flat-earth approximation that is accurate to well under 1% over a few kilometres.
Distances over 2 km are shown as "none within 2 km".

### Crossing time and clear distance
```
crossing time (s)        = road width (m) / walking speed (m/s) + starting delay (s)
clear distance needed (m) = vehicle speed (m/s) x crossing time (s)
```
Test case (in `tests/test_calc.py`): 7 m road, 0.8 m/s, 2 s delay, 80 km/h gives 10.75 s and 238.9 m.

On a **divided road** the person crosses one carriageway, waits at the median, then crosses the other.
Each half is a separate crossing, so the gap needed is for one carriageway only, and two such gaps are needed.
This is also why a median refuge helps: an elderly person needs a 10.2 s gap for each 7 m half instead of a single 17.4 s gap for 14 m.

Road width = lanes per carriageway x 3.5 m, unless the map gives a width (it never does on this stretch). 8 of the 74 stops have no lane count in the map; we assume 2 lanes.

### Assumptions and sources (all editable on the stop finder page)

| Value | Default | Source |
|---|---|---|
| Adult walking speed | 1.25 m/s | 15th percentile speed, ages 14 to 64. Knoblauch, Pietrucha and Nitzburg (1996), *Field studies of pedestrian walking speed and start-up time*, Transportation Research Record 1538 |
| Elderly walking speed | 0.97 m/s | 15th percentile speed, age 65 and over, same study. Many frail people walk slower; at 0.8 m/s the gap needed per 7 m half is 11.75 s (`results/sensitivity.csv`) |
| Child walking speed | 1.0 m/s | **Our assumption.** We did not find an Indian design value in time. A mean of 0.88 m/s has been reported for preschool children. Children's bigger risk is judging gaps, which a walking speed does not capture |
| Starting delay, child and elderly | 3 s | Default start-up and end clearance time in the Highway Capacity Manual 2000 critical gap equation, as described in FHWA research reports. Team to check against the HCM text |
| Starting delay, adult | 2 s | **Our assumption** (the value used in the hackathon brief's test case) |
| Lane width | 3.5 m | Common Indian design lane width for highways. **Not measured.** Measure on site |
| Vehicle speed | 80 km/h | **Our assumption.** Only 3 of 84 ECR segments have a speed limit in the map, and we did not measure speeds |
| "Near" distance for ranking | 300 m | **Our assumption.** Editable |

### Ranking rule
First the satellite image check (all 74 stops checked on 26 Dec 2026):
1. Stops with no mapped crossing within the "near" distance (300 m) and **none visible** on the images.
2. Stops with no mapped crossing within 300 m where the images are **unclear**.
3. Stops where a crossing is visible on the images, or mapped within 300 m.

Inside each group, the map rule (this alone gives the "map rank", kept beside the corrected rank):
1. Stops with no mapped crossing within 300 m come first.
2. Then stops farther from the nearest mapped crossing ("none within 2 km" counts as farthest).
3. Then stops where an elderly person needs a longer total crossing time.

This is a list for checking, not a crash probability or risk score.

### "What if" vehicle speeds
Clear road needed for each 7 m half (2 lanes x 3.5 m), from the same crossing times:

| Person | Gap needed | 40 km/h | 60 km/h | 80 km/h | 100 km/h |
|---|---|---|---|---|---|
| Adult (1.25 m/s, 2 s) | 7.6 s | 84 m | 127 m | 169 m | 211 m |
| Child (1.0 m/s, 3 s) | 10.0 s | 111 m | 167 m | 222 m | 278 m |
| Elderly person (0.97 m/s, 3 s) | 10.2 s | 114 m | 170 m | 227 m | 284 m |

The stop finder shows this table for the selected stop, using its own width and the current assumptions.

### Expected wait when no count is available
Calculated estimate, not a field count. If vehicles arrive at random (a Poisson stream) at q vehicles per second, the average wait for a gap of at least T seconds is

average wait = (e^(qT) - qT - 1) / q

| Gap needed | 300 veh/h | 600 veh/h | 900 veh/h | 1,200 veh/h |
|---|---|---|---|---|
| 7.6 s (adult, 7 m) | 3 s | 8 s | 15 s | 27 s |
| 10.2 s (elderly, 7 m) | 6 s | 17 s | 37 s | 77 s |
| 13.8 s (elderly, 10.5 m) | 12 s | 40 s | 108 s | 282 s |
| 17.4 s (elderly, 14 m in one go) | 22 s | 86 s | 289 s | 970 s |

The wait grows very fast as traffic grows and as the gap needed grows. That is why a median refuge (two 10.2 s gaps instead of one 17.4 s gap) matters.
Real traffic is often bunched by signals and buses, so the real wait can differ from this estimate. A count on site is better.
The tests check this formula against the brief's values and against a simulation of random traffic.

### Gap analysis
A gap is the time between two vehicle taps. For each type of person, a gap is "long enough" if it is at least the crossing time.
**Average wait** is for a person who arrives at a random moment during the count: if the time left before the next vehicle is enough, the wait is 0;
otherwise they wait for the start of the next long enough gap. It assumes drivers do not stop for pedestrians.
Arrivals after the last long gap in the count are left out and reported as "unresolved".
The formula is checked against a brute-force simulation in the tests, and the JavaScript and Python versions are checked against each other.

## Results

### Stop finder (ECR, OSM data of 2026-12-26)

| Measure | Result |
|---|---|
| Mapped bus stop points within 30 m of the ECR | 74 (23 in the city part north of Akkarai, 51 outside) |
| Mapped crossings on the ECR | 14 (2 in the city part, 12 outside). 0 footbridges, 0 underpasses |
| Mapped traffic signals on the ECR | 28 (24 in the city part) |
| Stops with no mapped crossing within 300 m | 71 of 74 |
| Stops with no mapped crossing within 2 km | 55 of 74 |
| Stops with neither a mapped crossing nor a mapped signal within 300 m | 58 of 74 |
| Gap an elderly person needs for each 7 m half (0.97 m/s, 3 s) | 10.2 s, which is 227 m of clear road at 80 km/h |
| Gap an adult needs for each 7 m half (1.25 m/s, 2 s) | 7.6 s, 169 m at 80 km/h |

The city part has 24 mapped signals but only 2 mapped crossings. This shows that crossings are often not mapped, even where they probably exist.

### Second-source check (all 74 stops, manual, satellite images)
We looked at Esri World Imagery around every stop on 26 Dec 2026 and recorded "crossing visible", "none visible" or "unclear". We did not guess.
The first 10 stops were checked first; the other 64 later the same day. Full table with what we saw at each stop: `results/verification.md` and `data/verification.csv`.

| Stops with no mapped crossing within 300 m (71) | Stops |
|---|---|
| Crossing visible (map missed it) | 36 |
| None visible (agrees with the map) | 14 |
| Unclear (haze, trees, dense traffic, road works) | 21 |

All 3 stops with a mapped crossing within 300 m had a crossing visible (agrees with the map).

**How often the map was wrong:** 36 of the 50 stops with a clear image (72%). The map showed no false crossings.
In the first 10 stops it was 4 of 6 with a clear image, so the full check confirms the early result.

**What this means:** the map stage overstates the problem. The stop finder now ranks the 14 "none visible" stops first. They are the places to count first.
A painted zebra on a divided road with 80 km/h traffic does not by itself give a pedestrian a gap,
which is why the gap counter measures what actually happens. Image dates are unknown, and the check was done on screen, not on site.

### Gap counter
**We have no field counts yet.** The only counts in this project are in `data/sample_gap_count_SAMPLE.csv`: made-up taps for about 15 minutes on each carriageway (14 min 56 s near side, 14 min 31 s far side, so the letter shows the short-count warning)
(105 on the near side, 160 on the far side, made by `scripts/make_sample.py`), used to test and demonstrate the pages. They are marked SAMPLE DATA on every row and on every page that shows them.
On this sample, for an elderly person on a 7 m carriageway, 28 of 104 near-side gaps (27%) and 28 of 159 far-side gaps (18%) were long enough; the average waits were 8.4 s and 14.5 s,
so 22.8 s in total for both halves. **These numbers say nothing about the real road.**

On a divided road, count each carriageway separately. The letter shows each count and, when both sides are counted, adds the two average waits. This assumes a person can wait safely in the median, which must be checked on site.

### Tests
`python -m unittest discover -s tests` runs 21 tests: the given test case (10.75 s, 239 m), divided roads, bad input, the gap and wait calculations (including a brute-force check),
the expected wait formula (17 s and 77 s for a 10.2 s gap at 600 and 1,200 vehicles/hour, and a simulation of random traffic), the "what if" distances,
JavaScript and Python giving the same results (skipped if Node.js is not installed), the saved data following the corrected and the map ranking rules, every stop having a satellite result and date,
the SAMPLE label, and a check that no page says "no crossing" without "mapped".
`python tools\screenshots.py` also follows the demo in Chrome at laptop and phone size and checks for errors and one-page letters.

## Limits (read before using the results)

* **Map gaps.** OpenStreetMap is incomplete, especially for crossings. Our image check of all 74 stops found the map missed a visible crossing at 36 of 50 stops with a clear image; 21 more were unclear. Outside cities, and on other roads, it may be worse.
  The tool says "no mapped crossing", never "no crossing".
* **Night.** We have not counted at night. Gaps may be longer at night, but drivers see pedestrians later and speeds are higher.
  The gap needed should be treated as a minimum at night. Lighting is one of the options in the letter for this reason.
* **Rain.** Not tested. Wet roads lengthen braking distances, and people walk differently in rain. Counts in rain are not comparable with dry counts.
* **Rural roads.** The ECR is a divided road. On a two-lane rural road with no median, the person needs one long gap in both directions together. The tool supports this ("both directions"), but we have not tried it on such a road.
* **Curves and blocked views.** The tool does not know whether a driver can see the pedestrian (or the pedestrian the vehicle) from the clear distance needed.
  At 80 km/h an elderly person needs about 227 m of clear road per half. Curves, parked buses, trees and shops can hide vehicles. Only a site visit can check this.
* **Assumed speeds.** Vehicle speed (80 km/h) is assumed, not measured. Walking speeds come from a 1996 US study and our own assumption for children.
  Indian studies report different values. All values can be changed on the page.
* **Tap timing.** The counter depends on a person tapping at the right moment. We have not measured how accurate taps are. Two-wheelers in a group are easy to miss.
* **Expected wait estimate.** The calculator assumes vehicles arrive at random. Signals, buses and platoons break this. It is a calculated estimate, not a field count.
* **Satellite check.** Done on screen with images of unknown date, not on site. "None visible" means none seen within about 200 m.
* **Drivers who stop.** The wait calculation assumes drivers do not stop for pedestrians. Where drivers do stop, real waits are shorter.
* **Waiting in the median.** On a divided road the method assumes the person can stand safely in the median between the two halves. We do not know the median width at any stop. A narrow median with traffic on both sides is itself dangerous; the letter asks for a refuge wide enough to wait in.
* **One road only.** Only the ECR has been processed.
* **Not a design tool.** The letter lists options for an engineer to consider. We are not engineers and do not recommend a specific design.

## What did not work

* **Coimbatore to Pollachi (NH83).** This is the highway near our college, and we tried it first. Only 22 bus stops were mapped in the whole area, too few for a fair comparison, so we moved to the ECR, which has 74.
* **Downloading the MoRTH report (first try).** The first link we tried returned a web page instead of the PDF, and a mirror returned "forbidden". Later we found the PDF on morth.gov.in and checked the 20.6% figure in it.
* **"No mapped crossing" as a safety signal.** On its own it was wrong at 36 of 50 stops with a clear satellite image. We changed the stop finder wording and made the satellite check part of the result.
* **Signals as crossings.** We first thought of counting traffic signals as crossings, but a signal does not always have a pedestrian phase, so they are shown separately.

## Who would use it, and what it costs after a pilot

| Who | What they do with it |
|---|---|
| Village panchayat members, parent-teacher groups, school or college road safety clubs and NSS units | Pick a stop, do a 30-minute count (15 minutes per carriageway), print the letter |
| Highway engineers (State Highways or NHAI, depending on the road) and the district road safety committee | Receive a letter with a clear location, measurements and assumptions. Decide whether to inspect |
| A local college team | Keeps the map data up to date and checks counts |

We have not contacted any of these groups yet. No one has used the tool except the team.

**Running cost after the pilot:** the pages are static files. They can be hosted for free (for example on GitHub Pages) or shared as files. No server, no paid services and no API keys.
Updating the map data means running one script once or twice a year. The main cost is people's time: about 1 hour for two people per stop for a count, plus printing one page.

**Pilot plan:** `PILOT_PLAN.md` (also `docs/Safe_Crossing_Pilot_Plan.pdf`): 5 stops, before and after, two volunteers per stop, about 1 hour per stop, about Rs 2,800 in total with the assumptions shown.

**What a pilot should measure** (we do not claim any number of lives saved):
* how many letters are sent, how many lead to a site inspection, and how many lead to a change (stop moved, refuge, lighting, signs, speed control);
* at each changed stop, before and after: the average wait for an elderly person's gap, the share of people who cross in gaps shorter than they need, and vehicle speeds at the stop;
* near-misses observed during counts (a vehicle braking or swerving for a pedestrian);
* pedestrian crashes at the stop from police records over at least 3 years, knowing that small numbers make short-term crash changes unreliable.

## Project structure

```
safe-crossing/
  README.md, NOTES.md, RULES_CHECK.md, VIDEO_SCRIPT.md, TEAM_GUIDE.md, PILOT_PLAN.md, run.bat
  data/raw/ecr_osm.json        saved Overpass response (with query and date)
  data/stops.json              processed stops, crossings, signals, road lines
  data/verification.csv        manual satellite image check of all 74 stops
  data/sample_gap_count_SAMPLE.csv   made-up sample count (SAMPLE DATA)
  safecrossing/calc.py         formulas (Python)
  scripts/                     fetch, build, sample, sensitivity, offline page
  web/                         the three pages (+ gaps_offline.html)
  web/js/calc.js               formulas (JavaScript, same as calc.py)
  results/                     ranked CSV, summary, sensitivity, verification notes
  tests/test_calc.py           tests
  tools/                       screenshot and imagery-check helpers (development only)
  docs/                        idea document, pitch deck, pilot plan (docx and pdf), screenshots
```

## Similar work and what is different

Ranking bus stops for pedestrian safety is not new. Pulugurtha and Vanapalli (2008, *Journal of Public Transportation* 11(2)) used GIS and pedestrian crash data to rank hazardous bus stops.
Recent work models pedestrian crashes near bus stops statistically (for example arXiv:2410.22253).
The pedestrian critical gap formula we use is the one in the Highway Capacity Manual, and pedestrian gap acceptance has been studied for decades, including in India.
Phone apps that tell a pedestrian when to cross have also been tested; we deliberately do not do that.

What is different in Safe Crossing:
* It needs **no crash records**, which villages usually do not have. It starts from the slowest likely user (a child or an elderly person) and the gap they need.
* The measurement is a **30-minute tap count by residents** with a phone, not a traffic study.
* The output is a **bilingual request letter** with a map location, measurements and stated assumptions, which a highway office can act on.
* It is **honest about map gaps**: "no mapped crossing", a satellite check of every stop, never "no crossing".

## Data and components

| Data or component | Source | Cost |
|---|---|---|
| Bus stops, ECR road, crossings, signals | OpenStreetMap via the Overpass API, saved on 26 Dec 2026 in `data/raw/ecr_osm.json` | free |
| Satellite check of 74 stops | Esri World Imagery, looked at on screen (images not included) | free |
| Walking speeds and starting delay | Knoblauch et al. (1996); Highway Capacity Manual; our assumption for children | free |
| Sample gap count | `data/sample_gap_count_SAMPLE.csv`, made by a script, SAMPLE DATA | free |
| Software | Python and a web browser; no libraries needed to run | free |
| Hardware | a laptop to build; any phone with a browser to count | already owned |

## Demo and pitch links

* Demo video: TEAM TO ADD the Google Drive link here after uploading. A silent version with captions (1:53) is in the project folder as `video/Safe_Crossing_Demo.webm`, made by `python tools/record_demo.py`; it is not in the ZIP. The script for a voice version is in `VIDEO_SCRIPT.md`.
* Pitch deck: `docs/Safe_Crossing_Pitch_Final.pptx` and `docs/Safe_Crossing_Pitch_Final.pdf` (10 slides). TEAM TO ADD the Google Drive link here.
* Idea document: `docs/Safe_Crossing_Idea.docx` and `.pdf`. Pilot plan: `docs/Safe_Crossing_Pilot_Plan.pdf`.

## Team: who built what

| Person | Role |
|---|---|
| Evangelin Vinisha R (leader) | Idea, results, satellite check review, pitch |
| Divyadharshini S | Stop finder: data, formulas, ranking; Tamil check |
| Darshini J | Gap counter and letter; Tamil check; field protocol |

Code Rangers, VSB College of Engineering Technical Campus. AI help is listed under Credits.

## Credits

* **Map data:** © OpenStreetMap contributors, available under the Open Database Licence (ODbL 1.0). Downloaded through the Overpass API (overpass-api.de).
* **Satellite images (manual check of all 74 stops, not included in this project):** Esri World Imagery (Esri, Maxar, Earthstar Geographics and the GIS user community).
* **Walking speeds:** Knoblauch, R. L., Pietrucha, M. T., and Nitzburg, M. (1996). Field studies of pedestrian walking speed and start-up time. *Transportation Research Record* 1538.
* **Critical gap equation and start-up time:** Transportation Research Board, *Highway Capacity Manual 2000*, as described in FHWA research reports.
* **Road death figure:** Ministry of Road Transport and Highways, *Road Accidents in India 2024*, paragraphs 4.14 and 4.20: 36,526 pedestrians killed, 20.6% of all road deaths. Checked in the report PDF from morth.gov.in on 26 Dec 2026 (morth.gov.in/backend/documents/uploaded/1781177676_V1gUW8tJWT.pdf).
* **Similar work:** Pulugurtha, S. S. and Vanapalli, V. K. (2008), Hazardous bus stops identification: an illustration using GIS, *Journal of Public Transportation* 11(2); arXiv:2410.22253.
* **Software used to run the project:** Python (standard library only) and a web browser. No JavaScript libraries.
* **Expected wait formula:** the standard result for random (Poisson) traffic, as given in the brief.
* **Software used only to develop and check it:** Node.js (one test), Playwright with Google Chrome (screenshots), Pillow (imagery check helper), python-docx and python-pptx (idea document and deck), PyMuPDF and pypdf (checking the PDFs), Microsoft Word and PowerPoint (exporting the document and deck to PDF for checking).
* **AI tools:** Claude (Anthropic), used through Claude Code, helped write the code, tests, documents, pilot plan and the first draft of the Tamil letter, and helped look at the satellite images and record the results. The team must review all of it before submitting. The Tamil text must be checked by a Tamil-speaking team member before use.

## Licence

Code: MIT licence (see `LICENSE`). Map data in `data/` is © OpenStreetMap contributors under the ODbL.
