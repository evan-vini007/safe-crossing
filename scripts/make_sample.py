"""Make the SAMPLE gap count used for demos and tests.

This is NOT a field measurement. Times are random numbers with a fixed seed:
About 15 minutes on each carriageway (just under, so the short-count warning shows), with some vehicles bunched behind a slow bus
or lorry.
"""
import csv
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def fake_times(seed, mean_gap):
    rnd = random.Random(seed)
    t, times = 0.0, []
    while True:
        if rnd.random() < 0.25:
            t += rnd.uniform(1.0, 2.5)        # bunched vehicle
        else:
            t += rnd.expovariate(1 / mean_gap)  # free-flow gap
        if t > 900:
            break
        times.append(round(t, 1))
    return times


def main():
    out = ROOT / "data" / "sample_gap_count_SAMPLE.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["stop_osm_node", "stop_name", "stream", "tap", "seconds_from_start", "data_type"])
        for stream, seed, mean_gap in [("near carriageway", 2026, 9.0), ("far carriageway", 2027, 7.0)]:
            times = fake_times(seed, mean_gap)
            for i, s in enumerate(times, 1):
                w.writerow([3259612618, "Pattipulam Kaavamaram", stream, i, s, "SAMPLE DATA - not a field count"])
            print(f"{stream}: {len(times)} taps")
    print("written to", out)


if __name__ == "__main__":
    main()
