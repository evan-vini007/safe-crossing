# Demo video script (about 1 minute 50 seconds)

**Rules (submission guidelines):** at most 2 minutes. Show the product working, not slides. Suggested shape: problem first, then the solution working, then the safety impact and what happens next. Everything shown runs from this project.

**Ready-made silent version:** `video/Safe_Crossing_Demo.webm` (1:53, 1280 x 720) was recorded automatically with `python tools/record_demo.py`. It follows this script, with the narration shown as captions at the bottom of the screen. It can be uploaded as it is. A version with a team member's voice is better: record it with the steps below, or play the silent video and record the voice over it.

**Before recording**
* Open a new Chrome **Incognito** window (Ctrl + Shift + N), so no counts from practice runs appear in the letter. Drag `web/index.html` into it. Window about 1280 x 800, zoom 100%.
* If you do not use Incognito: open **Assumptions** on the stop finder and click **Reset**, and clear old counts (Chrome settings, Privacy, Site data, delete data for "file").
* Record the screen with the Windows Game Bar (Win + Alt + R) or OBS. One person speaks. Speak slowly. About 250 words.
* The whole video is the browser. No slides.

| Time | Show and click | Say |
|---|---|---|
| 0:00 to 0:24 | Stop finder opens on the moving road picture. **Elderly** is selected. Click **Play**. Then click **Adult**, move the distance slider to **300 m**, click **Play** again | "We are Code Rangers from VSB College of Engineering Technical Campus. Can a grandmother cross here in the gap she gets? An elderly person needs 10.2 seconds to cross one 7 metre half. A vehicle 200 metres away at 80 kilometres per hour arrives in 9 seconds: not enough time. An adult, with the vehicle 300 metres away: enough time on paper. This picture only explains the sum. Never use it to decide when to cross." |
| 0:24 to 0:40 | Scroll to the satellite bar. Then click the **None visible** filter above the stop list | "On the East Coast Road, 71 of 74 bus stops have no mapped crossing within 300 metres. We checked every stop on satellite images. At 36 the map had simply missed a crossing. 14 had none visible, 21 were unclear. The ranking puts the 14 none-visible stops first, with the map rank beside it." |
| 0:40 to 0:58 | Click **Pattipulam Kaavamaram**. Point to the three large figures, then scroll to the **What if** table | "At this village stop the images show none, and none is mapped within two kilometres. The road is divided, so a person crosses in two halves: 10.2 seconds each for an elderly person. That is 227 metres of clear road at 80, and 284 at 100. Every assumption can be changed." |
| 0:58 to 1:24 | Gap counter. Click **Start count**, tap the yellow **VEHICLE PASSED** button a few times, click **Stop**. Click **Load SAMPLE DATA**. Point to the SAMPLE DATA box and the bar chart. Scroll to **Expected wait** and point to "about 17 s" | "The gap counter is for a resident standing well back from the road. It is a survey tool, never a signal to cross. Results appear only after Stop. This is sample data, not a real count. Each bar is one gap; the red line is the gap an elderly person needs. With no count, this calculator gives an estimate: about 17 seconds' wait at 600 vehicles an hour, 77 at 1,200. It assumes random traffic." |
| 1:24 to 1:37 | Click **Use this count in the letter**. Scroll the paper sheet. Switch to **Tamil** | "Part three is a one-page letter to the highway office, in English and Tamil, with the measurements and low-cost options. A sample count prints a do-not-send warning." |
| 1:37 to 1:51 | Back to the stop finder, the stop list | "We have no field counts yet. That is the next step: count at the 14 none-visible stops, send the letters, and measure waits before and after any change. We do not claim lives saved. Thank you." |

**Check after recording:** length under 1:55; the words SAMPLE DATA are visible when the sample is on screen; "calculated estimate, not a field count" is visible when the calculator is on screen; the road picture never shows a person being hit (it stops when the vehicle reaches the crossing); no claim of lives saved.

**If the team does a real field count before filming:** export the CSV from the phone, use **Import CSV** in the gap counter, and say where and when it was counted. Do not describe the sample as a real count.
