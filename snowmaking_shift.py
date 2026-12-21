"""The snowmaking shift S: how much lower a gunned run stays reliably skiable (decision 022).

Cold hours (wet-bulb below -2 C) per snowmaking season, from Open-Meteo's hourly ERA5-Land, are the predictor S is
fitted on. See docs/superpowers/plans/2026-12-21-snowmaking-shift-research.md.
"""

from collections import Counter
from datetime import datetime

COMPLETE = 0.95  # share of a season's calendar hours that must be present for it to count


def season_bounds(year, lat):
    """(start, end) of the snowmaking season starting in `year`: Nov-Feb in the north, May-Aug in the south."""
    if lat < 0:
        return datetime(year, 5, 1), datetime(year, 9, 1)
    return datetime(year, 11, 1), datetime(year + 1, 3, 1)


def season_of(t, lat):
    """The starting year of the snowmaking season `t` falls in, or None outside one."""
    if lat < 0:
        return t.year if 5 <= t.month <= 8 else None
    if t.month >= 11:
        return t.year
    return t.year - 1 if t.month <= 2 else None


def cold_hours(times, wet_bulb, lat, below=-2.0):
    """(mean hours per complete season with wet-bulb below `below`, number of complete seasons)."""
    present, cold = Counter(), Counter()
    for iso, wb in zip(times, wet_bulb, strict=True):
        s = season_of(datetime.fromisoformat(iso), lat)
        if s is None or wb is None:
            continue
        present[s] += 1
        cold[s] += wb < below
    full = []
    for s, n in present.items():
        start, end = season_bounds(s, lat)
        if n >= COMPLETE * (end - start).total_seconds() / 3600:
            full.append(s)
    return (sum(cold[s] for s in full) / len(full) if full else 0.0), len(full)
