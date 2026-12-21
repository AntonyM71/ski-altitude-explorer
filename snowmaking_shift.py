"""The snowmaking shift S: how much lower a gunned run stays reliably skiable (decision 022).

Cold hours (wet-bulb below -2 C) per snowmaking season, from Open-Meteo's hourly ERA5-Land, are the predictor S is
fitted on. See docs/superpowers/plans/2026-12-21-snowmaking-shift-research.md.
"""

import json
import math
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from datetime import datetime
from pathlib import Path

COMPLETE = 0.95  # share of a season's calendar hours that must be present for it to count
CACHE = Path(__file__).parent / "data" / "coldhours"
ARCHIVE = "https://archive-api.open-meteo.com/v1/archive"


def fetch_hourly(lat, lon, elevation, start, end):
    """Hourly wet-bulb and air temperature from Open-Meteo's ERA5-Land, corrected to `elevation`, cached on disk.

    Weather data by Open-Meteo.com (CC BY 4.0), from Copernicus ERA5-Land. One request per point and period.
    """
    path = CACHE / f"{lat:.3f}_{lon:.3f}_{elevation:.0f}_{start}_{end}.json"
    if not path.exists():
        q = urllib.parse.urlencode({
            "latitude": lat, "longitude": lon, "elevation": elevation, "start_date": start, "end_date": end,
            "hourly": "wet_bulb_temperature_2m,temperature_2m", "models": "era5_land", "timezone": "GMT",
        })
        for attempt in range(6):  # long hourly requests hit Open-Meteo's rate limit: back off and retry
            try:
                with urllib.request.urlopen(f"{ARCHIVE}?{q}", timeout=300) as r:
                    body = r.read()
                break
            except urllib.error.HTTPError as e:
                if e.code != 429 or attempt == 5:
                    raise
                time.sleep(60 * (attempt + 1))
        CACHE.mkdir(parents=True, exist_ok=True)
        path.write_bytes(body)
    return json.loads(path.read_text(encoding="utf-8"))


def wet_bulb_c(t_c, rh_pct):
    """Wet-bulb temperature (C) from air temperature (C) and relative humidity (%), Stull 2011 (+-0.3 C, sea level)."""
    t, rh = t_c, rh_pct
    return (t * math.atan(0.151977 * math.sqrt(rh + 8.313659)) + math.atan(t + rh) - math.atan(rh - 1.676331)
            + 0.00391838 * rh ** 1.5 * math.atan(0.023101 * rh) - 4.686035)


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
