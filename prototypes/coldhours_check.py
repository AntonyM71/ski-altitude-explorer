"""Research task 2 (decision 022): do Open-Meteo cold hours match published measurements?

    uv run python prototypes/coldhours_check.py

Coordinates are approximate (resort bases from general knowledge, not from the papers); the altitude is the
papers' measurement altitude, which Open-Meteo corrects the temperature to.
"""

import statistics
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import snowmaking_shift as sm  # noqa: E402

# Hennessy et al. 2008, Table 6 and Fig. 8: hours with wet-bulb < -2 C, May-September, measured at each resort.
AUSTRALIA = [  # name, lat, lon, altitude (m), years measured, published hours (read off Fig. 8, +-25)
    ("Perisher", -36.405, 148.411, 1720, (1997, 2001), 1480),
    ("Falls Creek", -36.865, 147.281, 1642, (1997, 1999), 780),
    ("Mt Buller", -37.146, 146.438, 1720, (1997, 2000), 730),  # measured 1997 and 2000 only
    ("Mt Selwyn", -35.917, 148.448, 1550, (1997, 2001), 660),
    ("Thredbo", -36.505, 148.306, 1340, (1997, 2001), 640),
    ("Mt Baw Baw", -37.840, 146.272, 1460, (1998, 2002), 350),
    ("Lake Mountain", -37.497, 145.880, 1340, (1997, 2002), 170),
]
BULLER_YEARS = {1997, 2000}

# Wilson et al. 2018, Fig. 3: days with a daily mean (max + min) / 2 <= -2 C, 1 Nov-25 Dec, 1965-2015,
# rain gauge 14 (728 m, north-facing; latitude approximate). Published: about 37 days falling to about 30.
HUBBARD = (43.935, -71.766, 728)


def australia():
    print(f"{'resort':14}{'alt':>6}{'published':>10}{'open-meteo':>11}{'ratio':>7}")
    rows = []
    for name, lat, lon, alt, (y0, y1), pub in AUSTRALIA:
        d = sm.fetch_hourly(lat, lon, alt, f"{y0}-05-01", f"{y1}-09-30")
        per_year = defaultdict(int)
        for iso, wb in zip(d["hourly"]["time"], d["hourly"]["wet_bulb_temperature_2m"], strict=True):
            t = datetime.fromisoformat(iso)
            if 5 <= t.month <= 9 and wb is not None and wb < -2 and (name != "Mt Buller" or t.year in BULLER_YEARS):
                per_year[t.year] += 1
        years = BULLER_YEARS if name == "Mt Buller" else range(y0, y1 + 1)
        ours = statistics.mean(per_year[y] for y in years)
        rows.append((name, pub, ours))
        print(f"{name:14}{alt:6}{pub:10}{ours:11.0f}{ours / pub:7.2f}")
    rank = lambda i: [r[0] for r in sorted(rows, key=lambda r: -r[i])]  # noqa: E731
    print("published order: ", rank(1))
    print("open-meteo order:", rank(2))


def hubbard():
    lat, lon, alt = HUBBARD
    d = sm.fetch_hourly(lat, lon, alt, "1965-11-01", "2015-12-25")
    days = defaultdict(list)
    for iso, t in zip(d["hourly"]["time"], d["hourly"]["temperature_2m"], strict=True):
        dt = datetime.fromisoformat(iso)
        if t is not None and (dt.month == 11 or (dt.month == 12 and dt.day <= 25)):
            days[dt.date()].append(t)
    per_year = defaultdict(int)
    for day, ts in days.items():
        if (max(ts) + min(ts)) / 2 <= -2:
            per_year[day.year] += 1
    ys = sorted(per_year.keys() | set(range(1965, 2016)))
    vals = [per_year[y] for y in ys]
    first, last = statistics.mean(vals[:10]), statistics.mean(vals[-10:])
    print(f"\nHubbard Brook RG14 ({alt} m): mean {statistics.mean(vals):.0f} days/season; "
          f"1965-74 {first:.0f}, 2006-15 {last:.0f}  (published trend line about 37 falling to 30)")


if __name__ == "__main__":
    australia()
    hubbard()
