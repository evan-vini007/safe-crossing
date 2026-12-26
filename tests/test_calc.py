import csv
import json
import random
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from safecrossing.calc import (  # noqa: E402
    WALKERS, crossing_time, clear_distance, crossing_need, gaps_from_times, mean_wait, gap_summary,
    expected_wait_random, WHAT_IF_KMH,
)


def brute_wait(times, need, steps=200000):
    """Check mean_wait by sampling arrival times on a fine grid."""
    ts = sorted(times)
    total = n = 0
    for k in range(steps):
        a = ts[0] + (ts[-1] - ts[0]) * (k + 0.5) / steps
        # find the first moment >= a at which a gap of at least need starts
        start = None
        for i in range(len(ts) - 1):
            if ts[i + 1] <= a:
                continue
            s = max(a, ts[i])
            if ts[i + 1] - s >= need:
                start = s
                break
        if start is not None:
            total += start - a
            n += 1
    return total / n


class TestFormulas(unittest.TestCase):
    def test_given_case(self):
        # 7 m road, 0.8 m/s, 2 s delay, 80 km/h -> 10.75 s and about 239 m
        t = crossing_time(7, 0.8, 2)
        self.assertAlmostEqual(t, 10.75)
        self.assertAlmostEqual(clear_distance(80, t), 238.9, places=1)

    def test_default_walkers_on_7m(self):
        self.assertAlmostEqual(crossing_time(7, WALKERS["adult"]["speed"], WALKERS["adult"]["delay"]), 7.6)
        self.assertAlmostEqual(crossing_time(7, WALKERS["elderly"]["speed"], WALKERS["elderly"]["delay"]), 10.216, places=3)

    def test_divided_is_two_stages(self):
        n = crossing_need(7, True, "elderly", 80)
        self.assertEqual(n.stages, 2)
        self.assertAlmostEqual(n.total_time_s, 2 * n.time_per_stage_s)
        u = crossing_need(14, False, "elderly", 80)
        # one 14 m crossing needs a longer single gap than each 7 m half
        self.assertGreater(u.time_per_stage_s, n.time_per_stage_s)

    def test_bad_input(self):
        for args in [(0, 1, 1), (7, 0, 1), (7, 1, -1)]:
            with self.assertRaises(ValueError):
                crossing_time(*args)


class TestGaps(unittest.TestCase):
    def test_gaps(self):
        self.assertEqual(gaps_from_times([10, 0, 12, 30]), [10, 2, 18])

    def test_hand_case(self):
        # gaps 10, 2, 18; need 8. Arrive 0-2: wait 0. 2-10: wait until 12. 10-12: wait until 12.
        # 12-22: wait 0. 22-30: no long gap left (unresolved).
        # Total wait = integral of (12 - x) over 2..12 = 50. Resolved time = 22 s.
        w, unres = mean_wait([0, 10, 12, 30], 8)
        self.assertAlmostEqual(w, 50 / 22)
        self.assertAlmostEqual(unres, 8 / 30)

    def test_against_brute_force(self):
        rnd = random.Random(1)
        times = sorted(rnd.uniform(0, 300) for _ in range(40))
        for need in (4, 7.6, 10.2):
            w, _ = mean_wait(times, need)
            self.assertAlmostEqual(w, brute_wait(times, need, 40000), delta=0.05)

    def test_no_long_gap(self):
        w, unres = mean_wait([0, 1, 2, 3], 5)
        self.assertIsNone(w)
        self.assertAlmostEqual(unres, 1.0)


class TestExpectedWait(unittest.TestCase):
    def test_brief_cases(self):
        # T = 10.2 s: about 17 s at 600 vehicles/hour, about 77 s at 1,200 vehicles/hour
        self.assertAlmostEqual(expected_wait_random(600, 10.2), 16.6, delta=0.1)
        self.assertEqual(round(expected_wait_random(600, 10.2)), 17)
        self.assertEqual(round(expected_wait_random(1200, 10.2)), 77)

    def test_against_simulation(self):
        # random arrivals, then the exact average wait from mean_wait
        rnd = random.Random(11)
        t, times = 0.0, []
        while t < 200000:
            t += rnd.expovariate(600 / 3600)
            times.append(t)
        w, _ = mean_wait(times, 10.2)
        self.assertAlmostEqual(w, expected_wait_random(600, 10.2), delta=0.6)

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            expected_wait_random(0, 10)

    def test_what_if_7m_elderly(self):
        t = crossing_time(7, WALKERS["elderly"]["speed"], WALKERS["elderly"]["delay"])
        self.assertEqual([round(clear_distance(v, t)) for v in WHAT_IF_KMH], [114, 170, 227, 284])


class TestJavaScriptMatchesPython(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "node not installed")
    def test_same_results(self):
        rnd = random.Random(7)
        times = sorted(round(rnd.uniform(0, 600), 1) for _ in range(60))
        need = {"adult": 7.6, "elderly": 10.2165}
        js = (
            "const SC=require(%s);"
            "console.log(JSON.stringify({t:SC.crossingTime(7,0.8,2),d:SC.clearDistance(80,10.75),"
            "s:SC.gapSummary(%s,%s),w:[SC.expectedWaitRandom(600,10.2),SC.expectedWaitRandom(1200,10.2)]}));"
        ) % (json.dumps(str(ROOT / "web/js/calc.js")), json.dumps(times), json.dumps(need))
        out = json.loads(subprocess.check_output(["node", "-e", js], text=True))
        self.assertAlmostEqual(out["t"], 10.75)
        self.assertAlmostEqual(out["d"], clear_distance(80, 10.75))
        py = gap_summary(times, need)
        for k in need:
            for f in ("long_enough", "share", "mean_wait_s", "unresolved_share"):
                self.assertAlmostEqual(out["s"]["by_walker"][k][f], py["by_walker"][k][f], places=9)
        self.assertAlmostEqual(out["s"]["longest_gap_s"], py["longest_gap_s"])
        self.assertAlmostEqual(out["w"][0], expected_wait_random(600, 10.2), places=9)
        self.assertAlmostEqual(out["w"][1], expected_wait_random(1200, 10.2), places=9)


class TestBuiltData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT / "data/stops.json").read_text(encoding="utf-8"))

    def test_stops_close_to_road(self):
        self.assertGreaterEqual(len(self.data["stops"]), 30)
        for s in self.data["stops"]:
            self.assertLessEqual(s["dist_to_road_m"], 30)

    def test_ranking_rule(self):
        # corrected rank: image group first, then the map rank
        near = self.data["near_m"]
        def group(s):
            if s["nearest_m"] is not None and s["nearest_m"] <= near:
                return 2
            return {"none visible": 0, "unclear": 1}.get(s["imagery_check"]["result"], 2)
        st = self.data["stops"]
        self.assertEqual([s["rank"] for s in st], list(range(1, len(st) + 1)))
        for a, b in zip(st, st[1:]):
            self.assertLessEqual((group(a), a["map_rank"]), (group(b), b["map_rank"]), (a["name"], b["name"]))

    def test_map_rank_rule(self):
        near = self.data["near_m"]
        def d(s):
            return s["nearest_m"] if s["nearest_m"] is not None else 10 ** 9
        st = sorted(self.data["stops"], key=lambda s: s["map_rank"])
        for a, b in zip(st, st[1:]):
            ga, gb = d(a) > near, d(b) > near
            self.assertTrue(ga >= gb, (a["name"], b["name"]))
            if ga == gb:
                self.assertGreaterEqual(d(a), d(b))

    def test_every_stop_checked(self):
        allowed = {"crossing visible", "none visible", "unclear"}
        with open(ROOT / "data/verification.csv", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), len(self.data["stops"]))
        self.assertTrue(all(r["imagery_result"] in allowed and r["date_checked"] for r in rows))

    def test_need_matches_formula(self):
        for s in self.data["stops"]:
            w = WALKERS["elderly"]
            t = crossing_time(s["width_m"], w["speed"], w["delay"])
            self.assertAlmostEqual(s["need"]["elderly"]["time_s"], round(t, 2))

    def test_js_data_matches_json(self):
        js = (ROOT / "web/js/data.js").read_text(encoding="utf-8")
        obj = json.loads(js.split("window.SC_DATA = ", 1)[1].rstrip().rstrip(";"))
        self.assertEqual(obj["summary"], self.data["summary"])


class TestHonesty(unittest.TestCase):
    def test_sample_marked(self):
        with open(ROOT / "data/sample_gap_count_SAMPLE.csv", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertTrue(rows)
        self.assertTrue(all("SAMPLE" in r["data_type"] for r in rows))

    def test_never_says_no_crossing(self):
        # We must say "no mapped crossing", never just "no crossing".
        # A quoted "no crossing" is allowed when we talk about the wording itself.
        bad = re.compile(r'(?<!mapped )(?<!")\bno crossing\b', re.I)
        files = list((ROOT / "web").glob("*.html")) + [ROOT / "README.md"]
        for p in files:
            if p.exists():
                text = p.read_text(encoding="utf-8")
                self.assertIsNone(bad.search(text), f"{p.name}: {bad.search(text)}")


if __name__ == "__main__":
    unittest.main()
