# Team guide

For Evangelin Vinisha R, Divyadharshini S and Darshini J. Read this before the presentation.

## The idea in three sentences
People who take a bus on a highway must cross it once, and village stops often have nowhere safe to cross and no crash records to prove it.
Safe Crossing asks whether the slowest person at a stop, a child or an elderly person, gets a gap in traffic long enough to cross.
It finds the stops from map data, checks every stop on satellite images, measures the gaps with a phone tap count, and prints a request letter for the highway office.
We have not done a field count yet. That is the next step.

## How the code works (simple version)

| File | What it does |
|---|---|
| `scripts/fetch_osm.py` | Asks the Overpass API for bus stops, the ECR road, crossings and signals in a box around the ECR. Saves the answer to `data/raw/ecr_osm.json`. Run once; the demo never needs the internet. |
| `scripts/build_stops.py` | Reads the saved file. Keeps bus stops within 30 m of the ECR. Finds crossings within 20 m of the ECR. Measures the straight-line distance from each stop to the nearest crossing. Works out the road width (lanes x 3.5 m) and whether the road is divided (`oneway=yes`). Calculates the gap each person needs. Sorts the stops by the map rule (map rank), then reads `data/verification.csv` (satellite result for every stop) and sorts again (corrected rank). Writes `data/stops.json`, `web/js/data.js` (the same data for the pages) and `results/stops_ranked.csv`. |
| `safecrossing/calc.py` | The formulas. `crossing_time = width / speed + delay`. `clear_distance = speed in m/s x crossing_time`. `gap_summary` and `mean_wait` for the gap counter. `expected_wait_random` for the calculator: (e^(qT) - qT - 1) / q. |
| `web/js/calc.js` | The same formulas in JavaScript for the pages. A test checks that both give the same answers. |
| `web/index.html` + `js/finder.js` + `js/map.js` + `js/road.js` | Stop finder: the moving road picture (`road.js`, uses the same crossing-time formula), the satellite bar, the map (drawn as SVG from the saved road shape, dots coloured and shaped by satellite result), the filters, the table, the assumptions and the stop details. |
| `web/gaps.html` + `js/gaps.js` | Gap counter: start, tap, stop, results, save, CSV export and import, sample data, and the expected wait calculator. |
| `web/letter.html` + `js/letter.js` | The letter in English and Tamil. Reads the count saved by the gap counter for the same stop. |
| `scripts/make_offline.py` | Makes `web/gaps_offline.html`, one file to send to a phone. |
| `data/verification.csv` | Satellite result for all 74 stops: crossing visible, none visible or unclear, with the date and what we saw. `results/verification.md` is the readable version. |
| `PILOT_PLAN.md` | One-page pilot plan: who counts, equipment, time, cost, what to measure. |
| `tests/test_calc.py` | 21 tests. Run `python -m unittest discover -s tests`. |
| `tools/` | Helpers we used while building: screenshots, satellite image check, making the document and deck. Not needed to run the demo. |

**Average wait, explained simply:** imagine a person arrives at a random moment during the count. If the next vehicle is far enough away, they wait 0. If not, they wait until the next long enough gap starts. We average this over every possible arrival moment.

**Expected wait, explained simply:** if no one has counted, but you know roughly how many vehicles pass per hour, and you assume they come at random, the formula gives the average wait for a long enough gap. It is a calculated estimate, not a field count. Real traffic comes in bunches, so a count is better.

**Ranking rule (corrected):** first the satellite result: "none visible" stops, then "unclear", then stops where a crossing is visible or mapped. Inside each group the map rule: (1) no mapped crossing within 300 m first, (2) then farther from the nearest mapped crossing, (3) then longer elderly crossing time. The map rank is shown beside the corrected rank.

## Who presents what

| Person | Part | Slides |
|---|---|---|
| Evangelin Vinisha R (leader) | Novelty, the problem, current stage, safety impact, team and next steps | 1, 2, 6, 7, 10 |
| Divyadharshini S | The solution, the stop finder and satellite results, scalability | 3, 4, 9 |
| Darshini J | Gap counter and letter (expected wait, Tamil, safety note); pilot plan | 5, 8 |

Slides are in the team's final deck, `docs/Safe_Crossing_Pitch_Final.pptx` (PDF copy `docs/Safe_Crossing_Pitch_Final.pdf`).

Tamil check: Divyadharshini S or Darshini J must read the Tamil letter in `web/letter.html` (choose Tamil) and fix it in `web/js/letter.js` (the `ta:` section) before the letter is shown as final.

## Numbers to remember (all from `results/summary.json` and `results/verification.md`)
* 74 bus stop points within 30 m of the ECR. 14 mapped crossings, 0 footbridges, 0 underpasses, 28 mapped signals.
* 71 of 74 have no mapped crossing within 300 m. 55 have none within 2 km.
* Satellite check of all 74 stops (26 Dec 2026). Of the 71: 36 crossing visible, 14 none visible, 21 unclear. The map was wrong at 36 of 50 stops with a clear image (72%). All 3 mapped crossings near stops were real.
* Elderly person (0.97 m/s, 3 s delay), one 7 m half: 10.2 s gap. Child 10.0 s. Adult 7.6 s.
* Clear road for an elderly person at 40 / 60 / 80 / 100 km/h: 114 / 170 / 227 / 284 m.
* Without a median refuge, 14 m in one go: 17.4 s for an elderly person.
* Expected wait for a 10.2 s gap, random traffic: about 17 s at 600 vehicles/hour, 77 s at 1,200. Calculated estimate, not a field count.
* Pilot: 5 stops, before and after, about 1 hour per stop, about Rs 2,800 (our estimate).
* Demo stop: Pattipulam Kaavamaram, rank 6 (map rank 26), none visible.
* Test case: 7 m, 0.8 m/s, 2 s, 80 km/h gives 10.75 s and 239 m. 21 tests pass.
* Field counts: none yet. The sample is made-up. The field count is the next step.

## 15 likely judge questions

1. **Ranking bus stops has been done. What is new?**
   Yes, researchers have ranked stops using crash data. We do not need crash data, which villages do not have. We start from the gap the slowest user needs, measure it with a resident's phone count, and turn it into a letter. The new part is the chain from question to measurement to a request an office can act on.

2. **How will this reduce crashes?**
   By itself it does not. It gets a measured request to the office that can change the crossing: move the stop to an existing crossing, add a median refuge, lower speeds, add lighting. Those changes reduce the time a person is exposed in traffic. A pilot must measure whether that happens.

3. **How accurate is the stop finder?**
   It is only as good as the map. We checked all 74 stops on satellite images. Where the image was clear, the map had missed a visible crossing at 36 of 50 stops. So we corrected the ranking: the 14 stops with none visible come first. It picks stops to visit; it does not judge them. All 3 mapped crossings near stops were real.

4. **Why not just count signals as crossings?**
   A signal at a junction does not always give pedestrians a phase or a marked crossing. We show signals separately. If you count them, 58 of 74 stops still have neither within 300 m.

5. **Where do the walking speeds come from?**
   Adult 1.25 m/s and elderly 0.97 m/s are 15th percentile speeds from Knoblauch et al. (1996). Child 1.0 m/s is our own assumption; we say so. All can be changed on the page.

6. **Those are US numbers. Are they right for India?**
   Maybe not. Indian studies report different values, and many elderly people walk slower. That is why they are editable. At 0.8 m/s the gap needed per half rises from 10.2 s to 11.75 s.

7. **How do you know vehicles go 80 km/h?**
   We do not. It is an assumption, because the map has a speed limit on only 3 of 84 segments and we did not measure speeds. A pilot should measure speeds at each stop.

8. **Is the gap counter accurate? People tap late.**
   We have not measured tap accuracy yet. A late tap shifts both ends of a gap, so errors partly cancel, but bunched two-wheelers can be missed. A pilot can compare taps with a video recording of the same 15 minutes.

9. **Is it safe to ask villagers to stand near a highway and count?**
   The page says to stand well back on the footpath side, never on the median, in daylight, with a partner. It is a survey tool and the page says it must never be used to decide when to cross.

10. **Why is the average wait so short in your demo? And what is the expected wait calculator?**
    The demo count is SAMPLE DATA, made-up numbers to test the page. It says nothing about the real road. We have no field counts yet.
    The calculator is a calculated estimate, not a field count: (e^(qT) - qT - 1) / q, assuming vehicles arrive at random. For a 10.2 s gap it gives about 17 s at 600 vehicles/hour and 77 s at 1,200. Real traffic is bunched, so a count is better.

11. **What about night and rain?**
    Not tested. At night drivers see pedestrians later, so the gap needed should be treated as a minimum, and lighting is in the letter. Counts in rain should be kept separate from dry counts.

12. **What about two-lane rural roads without a median?**
    The counter has a "both directions" mode, and the stop finder treats an undivided road as one crossing. The ECR is divided, so we have not tried a two-lane road yet.

13. **Who will actually use it?**
    Panchayat members, school and college road safety clubs and NSS units to count and send letters; highway engineers and the district road safety committee to receive them. We have not contacted any of them yet; that is the next step.

14. **What does it cost to run?**
    Nothing for software: static files, no server, no paid services. Updating the map is one script once or twice a year. The real cost is about one hour of two people's time per stop, plus printing a page. Our pilot plan for 5 stops, before and after, is about Rs 2,800 (travel, snacks, vests, tape, printing; our estimate).

15. **Did you use AI?**
    Yes. We used Claude (Anthropic) through Claude Code to help write the code, documents, the pilot plan and the first Tamil draft, and to help look at the satellite images and record the results. This is stated in the README. The team must review all of it, and a team member must check the Tamil text. The outputs were checked by running the tests and opening every page.
