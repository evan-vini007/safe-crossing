# Notes and decisions

Work log for 26 December 2026 (IST). The brief asked us to work without questions and record our choices here.

## Guidelines
* First session: no guidelines file was found, so we followed the brief.
* Second session (desk-work update): there is no `guidelines.pdf`, but `../6b1a6a2a00aba_online_hackathon_submission_guidelines_1.pdf` is the hackathon's submission guidelines. We followed it: README now has the 8 required sections, the deck follows the 8 topics in order (novelty first), and the video script shows the product only (no slides). See `RULES_CHECK.md`.

## Timeline (clock checked at each stage)
| Time (IST) | Stage |
|---|---|
| 14:10 | Started. Checked tools: Python 3.12, Node 24, Chrome, Word, PowerPoint |
| 14:16 | ECR data saved from Overpass |
| 14:25 | Calculations written and tested (target 14:50) |
| 14:39 | All three pages working (target 16:00) |
| 14:55 | README and verification finished (target 16:40) |
| 14:45 | Idea document, deck, video script, team guide, rules check written |
| 14:50 | Judge review; fixes: per-carriageway counts, "other stop" mode, short-count warning, field protocol |
| 14:57 | Final checks: tests, fresh unzip test, phone and laptop screenshots, one-page letters, document and deck rendered as images |

### Second session: desk-work update (no field count possible before the deadline)
| Time (IST) | Stage |
|---|---|
| 16:29 | Started. Found the submission guidelines PDF one folder up |
| 16:34 | Expected wait formula added to Python and JavaScript, with tests |
| 16:55 | Satellite check of all 74 stops finished (45 image groups) |
| 17:00 | Corrected ranking, what-if table, wait calculator, pilot plan |
| 17:05 | Idea document, deck (re-ordered to the guidelines), pilot plan PDF |
| 17:10 | README, video script, team guide, rules check updated |

## Choice of road
* **Tried first: Coimbatore to Pollachi road (NH83)**, near our college. Only 22 bus stops were mapped in a large box around it. Too few.
* **Chosen: East Coast Road (SH49), Thiruvanmiyur to Mamallapuram.** 74 mapped stop points within 30 m of the road. It has a city part (north of Akkarai) and an outside-city part with fishing villages (Kovalam, Nemmeli, Pattipulam), so we can compare.
* The ECR is mapped as a divided road (two one-way carriageways) for the whole stretch. This makes it a good test of the "two crossings with a wait at the median" case. It also means we have no two-lane rural road in the results. Listed under limits.

## Data choices
* Stop = `highway=bus_stop` or `public_transport=platform` + `bus=yes`, within 30 m of an SH49 carriageway. 30 m allows for stops mapped on the footpath or in a bus bay.
* Crossing feature = crossing node, `footway=crossing` way, or footpath bridge/tunnel, within 20 m of the ECR. Crossings of side roads are left out because they do not help anyone cross the ECR.
* Traffic signals are shown but **not counted as crossings**. A signal at a junction does not always give pedestrians a phase. This is a judgement call; counting them would change "no mapped crossing within 300 m" from 71 to 58 stops. Both numbers are reported.
* Stops mapped on both sides of the road are kept as separate points. We did not merge pairs, because each side can have a different nearest crossing.
* Road width: lanes x 3.5 m. No ECR segment has a `width` tag. 8 stops have no lane count; we assume 2 lanes per carriageway.
* The "city part" boundary is a single latitude near Akkarai (12.885 N). It is approximate and only used to split the results.

## Assumption choices
* Adult 1.25 m/s and elderly 0.97 m/s: 15th percentile speeds from Knoblauch et al. (1996). We used the 15th percentile because design should cover slower walkers, not the average.
* Child 1.0 m/s: our own assumption. We did not find an Indian design value in the time we had. Marked as an assumption everywhere.
* Starting delay 3 s for children and elderly people (HCM default start-up and end clearance time) and 2 s for adults (our assumption, matching the brief's test case).
* Vehicle speed 80 km/h: assumed. We did not find a reliable posted speed for this road, and only 3 of 84 segments have `maxspeed` in the map. The legal limit question for this road is not settled in our sources, so we did not use one.
* Ranking threshold 300 m: our assumption. Editable.

## Second source
* We could not visit the road. As a second source we used Esri World Imagery. First 10 stops, then all 74 (see `results/verification.md`).
* Images: about 0.3 m per pixel where Esri has it; for 13 image groups only about 0.6 m per pixel was available, which we enlarged. Hazy or covered images were recorded as "unclear".
* Stops within about 120 m of each other share one image. Each stop still has its own result.
* The first 10 results were kept as they were. The second round agreed with them.
* Result: of 71 stops with no mapped crossing within 300 m, 36 crossing visible, 14 none visible, 21 unclear. Map wrong at 36 of 50 with a clear image (72%).
* Choice: corrected ranking = "none visible" first, then "unclear", then crossing visible or mapped; map rank inside each group, and the map rank is shown beside it. We did not drop "crossing visible" stops, because zebra marks do not prove a person gets a gap.
* We did not use Google Maps or Street View, because automated use is not allowed by their terms and there was no time for manual Street View checks.

## The 20.6% figure
* Found in news reports of MoRTH *Road Accidents in India 2024* (ThePrint, The Policy Edge). The morth.nic.in link for the 2024 PDF returned an HTML page, and a mirror returned 403. We first cited it "as reported".
* Second session: found the report PDF on morth.gov.in (266 pages). Paragraph 4.14: "Pedestrians are the next highest victim of road accident deaths with a share of 20.6% in 2024." Paragraph 4.20: 36,526 pedestrians killed, 20.6% of all road deaths. The README and idea document now cite the report directly. The team's final deck still says "as reported in the news"; that is still true, but the team may want to cite the report.

## Gap counter design
* One tap per vehicle, timestamps from `performance.now()`, rounded to 0.1 s.
* Each count is for one stream: near carriageway, far carriageway, or both directions (road with no median). On a divided road a person must count each carriageway separately.
* Average wait formula: exact average over arrival times (see `safecrossing/calc.py`), checked against brute force.
* A single-file copy (`gaps_offline.html`) is made so it can be sent to a phone. We chose this over a service worker because service workers need https hosting, which we do not have.
* The sample count is made by a script with a fixed random seed and labelled SAMPLE DATA on every row and on screen. It is not used as a result anywhere.

## Letter
* Addressed by default to "The Assistant Divisional Engineer (Highways) / The President, Village Panchayat". The recipient line can be edited, because the right office depends on who owns the road. The ECR's owner has changed over time, and we did not confirm the current owner.
* Options listed are generic low-cost options. We say clearly that we are not engineers.
* Tamil: drafted with an AI tool. Marked on screen and in print as a draft for Divyadharshini S or Darshini J to check.

## Design
* First version: white background, black text, Arial, simple tables, one plain SVG map drawn from the saved data. No map tiles (they need the internet), no libraries, no icons.
* Fourth session redesign (the team replaced the black-and-white rule): road-sign colours (sign green #0B5D3B, road yellow #F5B700, asphalt #43484E, warning red #B92D1B) on white and pale green; Bahnschrift headings with Segoe UI and Arial as backups (no online fonts); green highway-sign header with three tabs; large text and buttons. Meaning is never shown by colour alone: satellite results also have a shape (circle, diamond, square) and words. Still no libraries, no internet, no gradients or icons. The printed letter stays plain black and white. The old pages are in `../web_backup`.

## Desk-work additions (second session)
* "What if" table at 40, 60, 80, 100 km/h on the stop finder detail panel, for the selected stop.
* Expected wait calculator on the gap counter page: (e^(qT) - qT - 1) / q, labelled "calculated estimate, not a field count", random arrivals stated. Checked against the brief (17 s, 77 s) and a simulation.
* `PILOT_PLAN.md` (one page, also as PDF). Costs are our estimates, shown with assumptions.
* Deck re-ordered to the guidelines' 8 topics. The team then made its own final deck, `docs/Safe_Crossing_Pitch_Final.pptx` and `.pdf`, with the 74-stop results. That is the deck to submit; it is not edited by our scripts. The older generated `Safe_Crossing_Pitch` files are left out of the ZIP and no longer built.

## Third session
* Letter: exact count length (min and s) so it matches the 15-minute warning; removed the unsupported sentence about school children and elderly people.
* Final deck is the team's `docs/Safe_Crossing_Pitch_Final.*`; not edited by us; in the ZIP. Old generated deck left out.
* 20.6% checked in the MoRTH report PDF (paragraphs 4.14 and 4.20).
* Silent captioned demo video recorded with Playwright (`tools/record_demo.py`), 1:49 (re-recorded at 1:53 after the redesign). Kept out of the ZIP (19 MB), to be uploaded on its own.
* Watching the video found a bug: the "Map rank" column on the stop finder was wrong for stops tied under the map rule. Fixed (ties now use the order from `build_stops.py`), and the browser test now checks the whole column.
* Tamil text reviewed by the AI assistant; one wording fix. Still needs a Tamil-speaking team member.

## Fourth session: interface redesign
* Stop finder opens with the question and a moving road picture: pick adult, child or elderly, set vehicle speed and distance, press Play. It shows the crossing time (calc.js) beside the vehicle's arrival time and says "Enough time on paper" or "Not enough time". It stops when the vehicle reaches the crossing and never shows a person being hit. Note on the page: "This picture explains the sum. Never use it to decide when to cross."
* Satellite result shown as one bar drawn to scale (36 / 14 / 21); map dots coloured and shaped by satellite result, with a key; filter buttons above the stop list; assumptions and ranking rule fold away; the page opens on Pattipulam Kaavamaram with large figures and the two action buttons at the top.
* Gap counter: large yellow VEHICLE PASSED button; counter and results side by side on a laptop; results (and any "long enough" figure) appear only after Stop; a bar chart with one bar per gap and a line at the elderly person's gap; count details fold away.
* Letter shown as a white sheet on a pale background; print unchanged and still one A4 page in both languages.
* Formulas, data, ranking, results, SAMPLE DATA labels, safety warnings and Tamil text unchanged. Element ids used by tests and tools unchanged.

## Cuts and things not done
* No field counts (we could not go to the road). This is the biggest gap.
* No real-phone test of `gaps_offline.html`.
* No night or rain data.
* Only one road processed.

## Judge review (strict road safety judge)

No marking criteria were provided, so we checked novelty, safety impact, evidence, feasibility, working demo and clarity.

| Area | Verdict |
|---|---|
| Novelty | Fair. Not new as a ranking; new as a chain from "slowest user's gap" to a resident's count to a letter. Similar work is cited and the difference is stated plainly. |
| Safety impact | Plausible but indirect. The tool produces requests, not changes. Impact depends on offices acting. No outcome data yet. |
| Evidence | Weakest area. Map results are real and checked against a second source, but there are no field gap counts. |
| Feasibility | Strong. No cost, no server, runs offline, plain files. |
| Working demo | Strong. All three parts run, follow one stop, and are tested automatically at laptop and phone size. |
| Clarity | Good. One question, one road, plain pages. |

### Three weakest points and what we did

1. **No real gap counts.** The core measurement has never been made on a real road; the demo uses SAMPLE DATA.
   *Fixed what we could:* added a field protocol to the README, and an "other stop" mode so the team can count at a stop near the college (not only on the ECR) and print a real letter. Counts under 15 minutes now show a "not reliable" warning.
   *Still open:* listed under limits and as the first team task.
2. **The stop finder is wrong half the time about crossings.** 4 of 8 checked "no mapped crossing" stops had zebra marks. *Update (second session): the check of all 74 stops gives 36 of 50 with a clear image (72%). The ranking now puts the 14 "none visible" stops first.
   *Fixed:* wording on every page, the image check shown per stop and in the letter, signals shown separately, and this reported as a main result. The finder is presented as a way to pick stops to visit, not to judge them.
3. **Divided-road crossing needs two gaps and a safe median, but the first version handled only one count.**
   *Fixed:* counts are now kept per carriageway; the letter shows both sides and the total wait. *Still open:* median width is unknown; added to limits.

Other weaknesses listed honestly under limits: no night or rain data, assumed vehicle speed, US walking speeds, tap accuracy unmeasured, no contact yet with any office or user group.
