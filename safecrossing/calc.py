"""Crossing-time and gap calculations.

The same formulas are in web/js/calc.js. tests/test_calc.py checks that both agree.

crossing time        = road width / walking speed + starting delay
clear distance needed = vehicle speed (m/s) x crossing time

On a divided road the person crosses one carriageway, waits at the median,
then crosses the other. Each half is a separate crossing.
"""
from dataclasses import dataclass

# Default walker types. All values are assumptions that the user can change.
# Sources are listed in README.md ("Assumptions and sources").
WALKERS = {
    "adult": {"label": "Adult", "speed": 1.25, "delay": 2.0},
    "child": {"label": "Child", "speed": 1.00, "delay": 3.0},
    "elderly": {"label": "Elderly person", "speed": 0.97, "delay": 3.0},
}

LANE_WIDTH_M = 3.5
DEFAULT_VEHICLE_KMH = 80.0


def kmh_to_ms(kmh):
    return kmh / 3.6


def crossing_time(width_m, speed_ms, delay_s):
    if width_m <= 0 or speed_ms <= 0 or delay_s < 0:
        raise ValueError("width and speed must be positive, delay not negative")
    return width_m / speed_ms + delay_s


def clear_distance(vehicle_kmh, cross_time_s):
    return kmh_to_ms(vehicle_kmh) * cross_time_s


@dataclass
class CrossingNeed:
    walker: str
    stage_width_m: float
    stages: int
    time_per_stage_s: float
    distance_per_stage_m: float

    @property
    def total_time_s(self):
        return self.time_per_stage_s * self.stages


def crossing_need(width_m, divided, walker, vehicle_kmh=DEFAULT_VEHICLE_KMH, walkers=None):
    """width_m is the full carriageway width for an undivided road,
    or the width of ONE carriageway for a divided road."""
    w = (walkers or WALKERS)[walker]
    t = crossing_time(width_m, w["speed"], w["delay"])
    return CrossingNeed(walker, width_m, 2 if divided else 1, t, clear_distance(vehicle_kmh, t))


# ---------- gap analysis (used for the gap counter) ----------

def gaps_from_times(times_s):
    """Gaps (headways) between successive vehicle taps, in seconds."""
    ts = sorted(times_s)
    return [b - a for a, b in zip(ts, ts[1:])]


def mean_wait(times_s, needed_s):
    """Average wait for a gap of at least needed_s, for a person who arrives
    at a random moment between the first and last vehicle.

    A person can start as soon as a vehicle passes if the time to the next
    vehicle is at least needed_s. If they arrive in the middle of a gap and the
    remaining time is too short, they wait for the start of the next long gap.
    Arrivals with no long gap left before the count ended are not counted;
    their share is returned as 'unresolved'.
    Returns (mean_wait_s or None, unresolved_share).
    """
    ts = sorted(times_s)
    if len(ts) < 2:
        return None, 1.0
    gaps = gaps_from_times(ts)
    n = len(gaps)
    # start time of the next long gap at or after gap index i
    next_long = [None] * (n + 1)
    for i in range(n - 1, -1, -1):
        next_long[i] = ts[i] if gaps[i] >= needed_s else next_long[i + 1]
    total_wait = 0.0
    resolved = 0.0
    for i, g in enumerate(gaps):
        a0, a1 = ts[i], ts[i + 1]
        if g >= needed_s:
            # arrive in [a0, a1-needed]: wait 0. arrive in (a1-needed, a1): wait for next long gap
            ok = g - needed_s
            resolved += ok
            later = next_long[i + 1]
            if later is not None:
                # arrival x in (a1-needed, a1) waits later - x
                lo, hi = a1 - needed_s, a1
                total_wait += (later - lo) * (hi - lo) - (hi - lo) ** 2 / 2
                resolved += hi - lo
        else:
            later = next_long[i + 1]
            if later is not None:
                total_wait += (later - a0) * g - g * g / 2
                resolved += g
    span = ts[-1] - ts[0]
    unresolved = 1 - resolved / span if span > 0 else 1.0
    if resolved == 0:
        return None, unresolved
    return total_wait / resolved, max(0.0, unresolved)


def gap_summary(times_s, needed_by_walker):
    gaps = gaps_from_times(times_s)
    out = {
        "vehicles": len(times_s),
        "gaps": len(gaps),
        "longest_gap_s": max(gaps) if gaps else None,
        "duration_s": (max(times_s) - min(times_s)) if len(times_s) > 1 else 0,
        "by_walker": {},
    }
    for k, need in needed_by_walker.items():
        ok = sum(1 for g in gaps if g >= need)
        w, unres = mean_wait(times_s, need)
        out["by_walker"][k] = {
            "needed_s": need,
            "long_enough": ok,
            "share": ok / len(gaps) if gaps else None,
            "mean_wait_s": w,
            "unresolved_share": unres,
        }
    return out


# ---------- expected wait when no count is available ----------

def expected_wait_random(vehicles_per_hour, needed_s):
    """Calculated estimate, not a field count.

    Average wait for a gap of at least needed_s seconds, if vehicles arrive
    at random (a Poisson stream) at q vehicles per second:
        average wait = (e^(qT) - qT - 1) / q
    Real traffic often comes in bunches (signals, buses), so this is only a guide.
    """
    if vehicles_per_hour <= 0 or needed_s <= 0:
        raise ValueError("vehicles per hour and gap needed must be positive")
    import math
    q = vehicles_per_hour / 3600.0
    return (math.exp(q * needed_s) - q * needed_s - 1) / q


WHAT_IF_KMH = (40, 60, 80, 100)
