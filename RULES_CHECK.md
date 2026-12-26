# Rules check

Checked on 26 December 2026 against:
* **the submission guidelines PDF**, found one folder up as `6b1a6a2a00aba_online_hackathon_submission_guidelines_1.pdf` (there is no file named `guidelines.pdf`; we treated this one as the guidelines), and
* the rules in the original brief.

PASS = met and checked. TEAM TO DO = needs the team (we cannot do it, or it involves uploading or submitting).

## Submission guidelines PDF

| Guideline | Where we meet it | Status |
|---|---|---|
| Card 01 idea submission (required): doc, PDF or PPT covering 8 points: theme, problem, road users and place, solution, novelty, road safety impact, evidence, feasibility | `docs/Safe_Crossing_Idea.docx` and `.pdf`, 2 pages, headings 1 to 8 in that order | PASS |
| Card 02 PoC: one ZIP of the complete repository: source code, configuration, sample data, scripts | `Safe_Crossing_Project.zip` | PASS. TEAM TO DO: upload to Google Drive |
| README covers 8 sections: theme and problem, solution overview, how it works, setup and run, data or components, results (tests, conditions, numbers, where it fails), demo and pitch links, team (who built what) | README "Contents" lists where each section is. "Data and components", "Demo and pitch links" and "Team: who built what" were added for this | PASS. TEAM TO DO: paste the video and deck Drive links into README "Demo and pitch links" |
| Card 03 demo video: 2 minutes at most; shows the product working, not slides; first 20 s problem, next 70 s solution working, last 30 s impact and next steps | `VIDEO_SCRIPT.md` and `video/Safe_Crossing_Demo.webm`: 1:53, browser only, no slides. 0:00 to 0:24 problem (moving road picture), 0:24 to 1:37 solution working, 1:37 to 1:51 impact and next step | PASS. Silent captioned recording made: `video/Safe_Crossing_Demo.webm`, 1:49, browser only. TEAM TO DO: optionally record a voice version; upload to Drive |
| Card 04 pitch deck: PDF or PPT, 50 MB or less, 10 slides or fewer, 8 topics starting with novelty: novelty, solution, current stage, road safety impact, feasibility and adoption, scalability, team, roadmap | `docs/Safe_Crossing_Pitch_Final.pptx` and `docs/Safe_Crossing_Pitch_Final.pdf` (the team's final deck), 10 slides, under 1 MB. Order: 1 novelty, 2 problem, 3 solution, 4 stop finder and satellite results, 5 gap counter and letter, 6 current stage, 7 safety impact, 8 feasibility and pilot, 9 scalability, 10 team and next steps | PASS |
| Upload each item to Google Drive; evaluators can view and download without asking for access; check every link in a private window | Not done by us, by instruction | TEAM TO DO |
| Marking: road safety impact 25% (clear link, measurable outcome) | Impact chain and before/after measures: README "Who would use it", idea section 6, deck slide 7, `PILOT_PLAN.md` | PASS (no lives-saved claim) |
| Marking: PoC 20% (works as claimed, tested in realistic conditions, reproducible) | 21 tests, browser test at laptop and phone size, fresh-folder test of the ZIP. Real conditions: real map data and a satellite check of all 74 stops; no field count yet | PASS for reproducible. Weak on "realistic conditions" until a field count is done |
| Marking: problem understanding and evidence 10% | Satellite check of all 74 stops; map error rate reported | PASS |
| Marking: feasibility and pilot readiness 10% | `PILOT_PLAN.md`: who, equipment, time, cost with assumptions, before/after measures | PASS |
| Marking: scalability and cost 5% | README and deck slide 9: any OSM road, "other stop" mode, no running cost | PASS |

## Rules in the original brief

| # | Rule | Where we meet it | Status |
|---|---|---|---|
| 1 | Plausibly reduce crashes, injuries or deaths within one theme; no navigation, parking or traffic-flow tools | Output is a measured request for a safer crossing at highway bus stops | PASS |
| 2 | State the theme and the road users protected | README top; idea document section 1; deck slide 1 | PASS |
| 3 | Original work; credit every dataset, model, library and source | README "Credits" and "Data and components". No pre-trained models | PASS |
| 4 | Report results honestly, including where it fails: night, rain, rural roads | README "Results" and "Limits"; deck slide 6 | PASS |
| 5 | Everything in the video runs from the repository | `VIDEO_SCRIPT.md` uses only `web/*.html`; the same flow runs in `tools/screenshots.py` (passed) | PASS for the script |
| 6 | Who would use or deploy it, and what it takes after the pilot | README "Who would use it"; `PILOT_PLAN.md`; deck slide 8 | PASS |
| 7 | Idea document with the 8 headings | see Card 01 above | PASS |
| 8 | Complete ZIP with a README a reviewer can follow | Tested by unzipping into a new folder and following only the README | PASS |
| 9 | Video at most 2 minutes | `video/Safe_Crossing_Demo.webm`, 1:53 | PASS. TEAM TO DO: upload |
| 10 | Deck 10 slides or fewer, starting with novelty | `docs/Safe_Crossing_Pitch_Final.pptx`, 10 slides | PASS |
| 11 | Clear road safety outcome; complete application | Done for our files | TEAM TO DO: fill every field on Unstop |
| 12 | Submissions close 26 December 2026, 11:59 PM IST | Files ready before 6:00 PM IST | TEAM TO DO: submit |

## Other requirements

| Requirement | Status |
|---|---|
| Exact spellings: Code Rangers; VSB College of Engineering Technical Campus; Evangelin Vinisha R; Divyadharshini S; Darshini J | PASS (text search across all files) |
| Say "no mapped crossing", never "no crossing" | PASS (a test checks the pages and README) |
| Crossing time and clear distance; test case 10.75 s and about 239 m | PASS (tests) |
| "What if" table at 40, 60, 80 and 100 km/h for adult, child, elderly | PASS (stop finder, README, deck slide 7; a test checks the elderly row) |
| Expected wait calculator, labelled "calculated estimate, not a field count", random arrivals stated; 17 s and 77 s test | PASS (gap counter page; tests) |
| Satellite check of as many stops as possible, three allowed results, date, no guessing; corrected ranking with the map rank beside it; map error rate reported | PASS (all 74; `results/verification.md`) |
| One-page pilot plan | PASS (`PILOT_PLAN.md`, `docs/Safe_Crossing_Pilot_Plan.pdf`, 1 page) |
| SAMPLE DATA labels kept | PASS (test checks every row; pages and letter show it) |
| Gap counter on a real phone | TEAM TO DO |
| Tamil letter checked by Divyadharshini S or Darshini J | Reviewed by the AI assistant and one wording fix made; still marked DRAFT. TEAM TO DO: a Tamil-speaking member must confirm |
| 20.6% figure traced to the MoRTH report | PASS: *Road Accidents in India 2024*, paragraphs 4.14 and 4.20 (36,526 pedestrians killed, 20.6%) |
| Field count | Not done (no time before the deadline). Next step |
| Credit AI tools | PASS (README) |
| Look: road-sign colours, large text and buttons, meaning never by colour alone (shapes and words too); no gradients, emojis or icons; works offline with no libraries or online fonts. (The team replaced the earlier black-and-white rule.) The printed letter stays plain and one A4 page in both languages | PASS |
| Do not submit, upload or publish anything | PASS (nothing uploaded) |
