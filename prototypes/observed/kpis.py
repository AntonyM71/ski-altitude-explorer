"""KPIs for a day, from its track where there is one, otherwise from the source's totals.

Track-based figures need no map: lift rides are sustained climbs, and breaks are stretches without moving. Matching the
track to runs and lifts (time per grade, waits at lift bottoms) is the next step and needs the domain's geometry.
"""

import math
from datetime import timedelta

from .days import Day, local
from .sources import Point

CLIMB_M = 30  # a climb at least this high is a lift ride
CLIMB_END_M = 15  # ...and ends once the altitude falls this far below its top
STOP_RADIUS_M = 50  # staying within this distance...
BREAK_S = 300  # ...for this long is a break
LUNCH = (11.0, 14.5)  # local hours: the longest break starting in this window counts as lunch


def climbs(track: list[Point]) -> list[tuple[float, float, float]]:
    """(start, end, metres) of each sustained climb.
    ponytail: by altitude alone, so back-to-back lifts with under CLIMB_END_M between them count as one ride, and a long
    hike up would count as one; matching to the lift lines fixes both."""
    out = []
    lo, lo_t, hi, hi_t = track[0][3], track[0][0], None, None
    for t, _, _, z, _ in track:
        if hi is None:
            if z < lo:
                lo, lo_t = z, t
            elif z - lo >= CLIMB_M:
                hi, hi_t = z, t
        elif z > hi:
            hi, hi_t = z, t
        elif hi - z >= CLIMB_END_M:
            out.append((lo_t, hi_t, hi - lo))
            lo, lo_t, hi = z, t, None
    if hi is not None:
        out.append((lo_t, hi_t, hi - lo))
    return out


def _metres(a: Point, b: Point) -> float:
    kx = 111_320 * math.cos(math.radians(a[1]))
    return math.hypot((b[2] - a[2]) * kx, (b[1] - a[1]) * 110_540)


def stops(track: list[Point]) -> list[tuple[float, float]]:
    """(start, end) of each stretch of BREAK_S or more within STOP_RADIUS_M of where it began. A recording gap with no
    movement counts too; a long lift queue would as well."""
    out = []
    i = 0
    while i < len(track):
        j = i
        while j + 1 < len(track) and _metres(track[i], track[j + 1]) < STOP_RADIUS_M:
            j += 1
        if track[j][0] - track[i][0] >= BREAK_S:
            out.append((track[i][0], track[j][0]))
            i = j + 1
        else:
            i += 1
    return out


def measure(day: Day) -> dict:
    ss = day.sessions
    off = ss[0].utc_offset
    track = sorted(p for s in ss for p in s.track)
    every = ss + [s for v in day.others.values() for s in v]
    k = {
        "date": day.date,
        "source": day.source,
        "place": next((s.place for s in every if s.place), None),
        "descent_m": _sum(s.descent_m for s in ss),
        "runs": _sum(s.runs for s in ss),
        "max_speed_kmh": round(max(s.max_speed_ms or 0 for s in ss) * 3.6) or None,
        "also": {src: _sum(s.descent_m for s in v) for src, v in day.others.items()},  # descent by other sources
    }
    if track:
        first, last = track[0][0], track[-1][0]
        ups = climbs(track)
        breaks = stops(track)
        lo, hi = LUNCH
        lunches = [b for b in breaks if lo <= _hour(b[0], off) < hi]
        lunch = max(lunches, key=lambda b: b[1] - b[0], default=None)
        active = last - first - sum(b - a for a, b in breaks)
        k |= {
            "lift_rides": len(ups),
            "lift_vertical_m": round(sum(u[2] for u in ups)),
            "breaks_min": round(sum(b - a for a, b in breaks) / 60),
            "lunch": f"{_hm(lunch[0], off)} {round((lunch[1] - lunch[0]) / 60)}′" if lunch else None,
        }
        if k["descent_m"] is None:
            k["descent_m"] = round(sum(max(0, a[3] - b[3]) for a, b in zip(track, track[1:], strict=False)))
    else:
        first = ss[0].start
        last = max(min(s.end, s.start + (s.active_s or 0)) for s in ss)
        active = _sum(s.active_s for s in ss) or (last - first)  # the source's own active time
        k |= {"lift_rides": None, "lift_vertical_m": None, "breaks_min": None, "lunch": None}
    hours = active / 3600
    k |= {
        "first": _hm(first, off),
        "last": _hm(last, off),
        "out_h": round((last - first) / 3600, 1),
        "active_h": round(hours, 1),
        "rides_per_h": round(k["lift_rides"] / hours, 1) if k["lift_rides"] and hours else None,
        "vertical_per_h": round((k["lift_vertical_m"] or k["descent_m"] or 0) / hours) if hours else None,
        "track_points": len(track),
    }
    return k


def _sum(xs):
    xs = [x for x in xs if x is not None]
    return round(sum(xs)) if xs else None


def _hm(t: float, off: int) -> str:
    return local(t, off).strftime("%H:%M")


def _hour(t: float, off: int) -> float:
    d = local(t, off)
    return (d - d.replace(hour=0, minute=0, second=0, microsecond=0)) / timedelta(hours=1)
