"""The snowmaking shift S: how much lower a gunned run stays reliably skiable (decision 022).

Cold hours (wet-bulb below -2 C) per snowmaking season, from Open-Meteo's hourly ERA5-Land, are the predictor S is
fitted on. See docs/superpowers/plans/2026-12-21-snowmaking-shift-research.md.
"""

import json
import math
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

from snow_aspect import fit_line

COMPLETE = 0.95  # share of a season's calendar hours that must be present for it to count
SEASONS = (1985, 2004)  # Spandre's 1986-2005 winters, named here by the year they start

# Spandre et al. 2019, Table A1, 7 winters in 10 (as in decision 022): massif -> (region, groomed line G, snowmaking
# line M, M at the paper's floor, approximate centre lat, lon). The centres are hand-placed, good to about 15 km.
SPANDRE = {
    "Chablais": ("N Alps", 1410, 670, False, 46.25, 6.65), "Aravis": ("N Alps", 1370, 750, True, 45.95, 6.45),
    "Mont Blanc": ("N Alps", 1390, 1050, True, 45.90, 6.85), "Bauges": ("N Alps", 1440, 450, False, 45.65, 6.15),
    "Beaufortain": ("N Alps", 1430, 750, True, 45.70, 6.60),
    "Haute-Tarentaise": ("N Alps", 1560, 750, True, 45.55, 6.90),
    "Chartreuse": ("N Alps", 1490, 680, False, 45.35, 5.80), "Belledonne": ("N Alps", 1510, 650, False, 45.20, 6.05),
    "Maurienne": ("N Alps", 1550, 620, False, 45.25, 6.35), "Vanoise": ("N Alps", 1690, 750, True, 45.40, 6.70),
    "Haute-Maurienne": ("N Alps", 2050, 1050, True, 45.30, 6.95),
    "Grandes-Rousses": ("N Alps", 1790, 750, False, 45.10, 6.15), "Vercors": ("N Alps", 1700, 850, False, 45.00, 5.50),
    "Oisans": ("N Alps", 1870, 800, False, 44.95, 6.25), "Thabor": ("S Alps", 2040, 1350, True, 45.05, 6.55),
    "Pelvoux": ("S Alps", 2010, 1050, True, 44.90, 6.45), "Queyras": ("S Alps", 2480, 1050, True, 44.75, 6.85),
    "Dévoluy": ("S Alps", 2030, 1100, False, 44.65, 5.90), "Champsaur": ("S Alps", 1990, 1050, True, 44.65, 6.25),
    "Embrunnais Parpaillon": ("S Alps", 2520, 940, False, 44.55, 6.55),
    "Ubaye": ("S Alps", 2560, 1050, False, 44.40, 6.75),
    "Haut-Var Haut-Verdon": ("S Alps", 2330, 1230, False, 44.20, 6.65),
    "Mercantour": ("S Alps", 2360, 1280, False, 44.15, 7.15),
    "Aspe Ossau": ("FR Pyr", 1620, 1050, False, 42.90, -0.50),
    "Haute-Bigorre": ("FR Pyr", 1730, 1060, False, 42.90, 0.05),
    "Aure Louron": ("FR Pyr", 1860, 990, False, 42.80, 0.40), "Luchonnais": ("FR Pyr", 1830, 960, False, 42.75, 0.60),
    "Couserans": ("FR Pyr", 1620, 1000, False, 42.85, 1.05), "Haute-Ariège": ("FR Pyr", 1640, 970, False, 42.70, 1.75),
    "Orlu St-Barthélémy": ("FR Pyr", 1680, 1230, False, 42.75, 1.90),
    "Capcir-Puymorens": ("FR Pyr", 2380, 1310, False, 42.55, 2.00),
    "Cerdagne-Canigou": ("FR Pyr", 2360, 1310, False, 42.45, 2.30),
    "Andorra": ("ES/AD Pyr", 1990, 1130, False, 42.55, 1.55),
    "Jacetania": ("ES/AD Pyr", 1930, 1280, False, 42.75, -0.65),
    "Gallego": ("ES/AD Pyr", 1900, 1160, False, 42.70, -0.30), "Esera": ("ES/AD Pyr", 2260, 1170, False, 42.60, 0.50),
    "Aran": ("ES/AD Pyr", 2070, 1140, False, 42.75, 0.85), "Ribagorçana": ("ES/AD Pyr", 2200, 1150, False, 42.55, 0.80),
    "Pallaresa": ("ES/AD Pyr", 2150, 1050, False, 42.55, 1.15),
    "Ter-Freser": ("ES/AD Pyr", 2570, 1320, False, 42.35, 2.20),
    "Cadi Moixero": ("ES/AD Pyr", 2070, 1170, False, 42.25, 1.70),
    "Pre-Pyrenees": ("ES/AD Pyr", 2060, 1230, False, 42.20, 1.20),
}


def fit_s(hours, s):
    """S against cold hours by least squares: intercept, slope, r, the residuals' spread and the hours range fitted."""
    a, b, r = fit_line(list(zip(hours, s, strict=True)))
    resid = [y - (a + b * x) for x, y in zip(hours, s, strict=True)]
    sd = math.sqrt(sum(e * e for e in resid) / (len(resid) - 2)) if len(resid) > 2 else 0.0
    return {"intercept": a, "slope": b, "r": r, "resid_sd": sd, "hours_min": min(hours), "hours_max": max(hours)}


def s_for(hours, fit):
    """S (m) for a place's cold hours, with the hours held to the fitted range, as aspect holds altitude."""
    return fit["intercept"] + fit["slope"] * min(max(hours, fit["hours_min"]), fit["hours_max"])


def place_hours(lat, lon, alt):
    """Mean cold hours per season over Spandre's 20 seasons (1985-2004 starts) at a place and altitude."""
    y0, y1 = SEASONS
    start, end = (f"{y0}-05-01", f"{y1}-08-31") if lat < 0 else (f"{y0}-11-01", f"{y1 + 1}-02-28")
    d = fetch_hourly(lat, lon, alt, start, end)["hourly"]
    return cold_hours(d["time"], d["wet_bulb_temperature_2m"], lat)[0]


def massif_hours(below_g=0):
    """{massif: mean cold hours per season at the massif's centre and G - below_g metres}."""
    return {m: place_hours(lat, lon, g - below_g) for m, (_, g, _, _, lat, lon) in SPANDRE.items()}


def report(below_g=0):
    """Fit S on the massifs whose snowmaking line isn't at the floor; check the floor massifs stay above the fit."""
    hrs = massif_hours(below_g)
    exact = [m for m, v in SPANDRE.items() if not v[3]]
    fit = fit_s([hrs[m] for m in exact], [SPANDRE[m][1] - SPANDRE[m][2] for m in exact])
    print(f"cold hours at G - {below_g} m; fit on {len(exact)} massifs: S = {fit['intercept']:.0f} + "
          f"{fit['slope']:.3f} x hours, r = {fit['r']:.2f}, residual spread {fit['resid_sd']:.0f} m, "
          f"hours {fit['hours_min']:.0f}-{fit['hours_max']:.0f}")
    print(f"{'massif':22}{'region':10}{'G':>6}{'S':>6}{'hours':>7}{'fit':>6}{'resid':>7}")
    for m, (reg, g, ml, floor, _, _) in sorted(SPANDRE.items(), key=lambda kv: hrs[kv[0]]):
        s, f = g - ml, s_for(hrs[m], fit)
        flag = "  floor: S is a minimum" + ("  ** fit below it by more than the spread" if s - f > fit["resid_sd"]
                                             else "") if floor else ""
        print(f"{m:22}{reg:10}{g:6}{s:6}{hrs[m]:7.0f}{f:6.0f}{s - f:+7.0f}{flag}")
    return fit
CACHE = Path(__file__).parent / "data" / "coldhours"
ARCHIVE = "https://archive-api.open-meteo.com/v1/archive"


def fetch_hourly(lat, lon, elevation, start, end, retries=5):
    """Hourly wet-bulb and air temperature from Open-Meteo's ERA5-Land, corrected to `elevation`, cached on disk.

    Weather data by Open-Meteo.com (CC BY 4.0), from Copernicus ERA5-Land. One request per point and period.
    """
    path = CACHE / f"{lat:.3f}_{lon:.3f}_{elevation:.0f}_{start}_{end}.json"
    if not path.exists():
        q = urllib.parse.urlencode({
            "latitude": lat, "longitude": lon, "elevation": elevation, "start_date": start, "end_date": end,
            "hourly": "wet_bulb_temperature_2m,temperature_2m", "models": "era5_land", "timezone": "GMT",
        })
        for attempt in range(retries + 1):  # long hourly requests hit Open-Meteo's rate limit: back off and retry
            try:
                with urllib.request.urlopen(f"{ARCHIVE}?{q}", timeout=60) as r:  # good ones take seconds
                    body = r.read()
                break
            except urllib.error.HTTPError as e:
                if e.code != 429 or attempt == retries:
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


WINTERS = 10  # most recent complete seasons a domain's cold hours average over
STALE_YEARS = 3  # refetch a domain when its seasons end more than this before the latest complete one
ALT_TOL_M = 100  # ...or when its median altitude has moved more than this from the altitude counted at
# Domains fetched per run at most. A 10-winter hourly request counts as about 260 of Open-Meteo's free calls (5,000 an
# hour, 10,000 a day, shared with everyone on the same runner address), so 15 stays well inside a day's quota.
MAX_FETCH = 15
# Seconds to wait after each fetch: about 260 calls a request, so 2 a minute stays under the free 600 calls a minute.
# Back-to-back requests stalled at the TLS handshake on the runner after a few.
SPACING_S = 30
STATS_URL = "https://antonym71.github.io/ski-altitude-explorer/data/ski_area_stats.json"


def winters(today, lat):
    """(first, last) starting years of the WINTERS most recent snowmaking seasons complete by `today`."""
    last = today.year
    while season_bounds(last, lat)[1] > today:
        last -= 1
    return last - WINTERS + 1, last


def needs_fetch(prev, alt, last):
    """Whether a domain's published hours (or None) must be fetched again for median altitude `alt`."""
    return prev is None or last - prev["seasons"][1] > STALE_YEARS or abs(alt - prev["alt"]) > ALT_TOL_M


def domain_hours(areas, previous, today, fetch=fetch_hourly, limit=None):
    """({domain id: hours entry}, domains left unfetched) for every domain with mapped snowmaking.

    Fresh published entries are reused; new domains are fetched first, then the stalest. The loop stops after `limit`
    fetches, or at a rate limit or network failure that outlasts `fetch`'s retries: unreached domains keep their
    published entry and wait for the next run.
    """
    out, todo = {}, []
    for a in areas:
        if a.get("smk", 0) <= 0:
            continue
        prev, (first, last) = previous.get(a["id"]), winters(today, a["lat"])
        if needs_fetch(prev, a["median_alt"], last):
            todo.append((prev["seasons"][1] if prev else -1, a, first, last))
        else:
            out[a["id"]] = prev
    todo.sort(key=lambda t: t[0])
    for i, (_, a, first, last) in enumerate(todo):
        if limit is not None and i >= limit:
            return out | {r["id"]: previous[r["id"]] for _, r, _, _ in todo[i:] if r["id"] in previous}, len(todo) - i
        start, end = season_bounds(first, a["lat"])[0], season_bounds(last, a["lat"])[1] - timedelta(days=1)
        try:
            d = fetch(round(a["lat"], 3), round(a["lon"], 3), a["median_alt"], start.date().isoformat(),
                      end.date().isoformat())["hourly"]
        except (urllib.error.URLError, TimeoutError) as e:  # a 429, or Open-Meteo unreachable from the runner
            if isinstance(e, urllib.error.HTTPError) and e.code != 429:
                raise
            print(f"stopped at {a['id']}: {e}", file=sys.stderr)
            return out | {r["id"]: previous[r["id"]] for _, r, _, _ in todo[i:] if r["id"] in previous}, len(todo) - i
        h, n = cold_hours(d["time"], d["wet_bulb_temperature_2m"], a["lat"])
        if n:
            out[a["id"]] = {"hours": round(h), "alt": a["median_alt"], "seasons": [first, last], "n": n}
    return out, 0


def write_domains(out_path, stats=STATS_URL, previous=None, today=None, limit=MAX_FETCH):
    """Fetch the gunned domains' cold hours and write snow_coldhours.json (published by the quarterly refresh)."""
    if stats.startswith("http"):
        with urllib.request.urlopen(stats, timeout=120) as r:
            areas = json.load(r)["areas"]
    else:
        areas = json.loads(Path(stats).read_text(encoding="utf-8"))["areas"]
    prev = json.loads(Path(previous).read_text(encoding="utf-8")).get("domains", {}) if previous else {}
    # No retries: a refusal means the shared quota is spent, so stop and leave the rest to the next run.
    def once(*a):
        d = fetch_hourly(*a, retries=0)
        time.sleep(SPACING_S)  # ponytail: also waits after the last fetch (30 s); fine for a nightly job
        return d
    domains, remaining = domain_hours(areas, prev, today or datetime.now(), once, limit)
    gunned = sum(a.get("smk", 0) > 0 for a in areas)
    doc = {"fetched": datetime.now().date().isoformat(), "winters": WINTERS, "remaining": remaining,
           "source": "Weather data by Open-Meteo.com (CC BY 4.0), from Copernicus ERA5-Land.",
           "domains": dict(sorted(domains.items()))}
    part = Path(str(out_path) + ".part")
    part.write_text(json.dumps(doc, separators=(",", ":")) + "\n", encoding="utf-8")
    part.replace(out_path)
    print(f"{len(domains)} of {gunned} gunned domains have cold hours; {remaining} of {gunned} domains remaining")


def write(path=Path(__file__).parent / "snowmaking_shift.json"):
    """Fit, print the table, and write the constants the build applies (decision 022)."""
    fit = report()
    doc = {k: round(v, 3) if k in ("slope", "r") else round(v) for k, v in fit.items()}
    doc |= {"threshold_c": -2.0, "seasons": [SEASONS[0], SEASONS[1]],
            "massifs": sum(not v[3] for v in SPANDRE.values()), "fitted": datetime.now().date().isoformat(),
            "source": "S: Spandre et al. 2019, The Cryosphere 13:1325, Table A1. Cold hours: weather data by "
                      "Open-Meteo.com (CC BY 4.0), from Copernicus ERA5-Land."}
    path.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {path}")


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description="Fit S (no arguments), or fetch the gunned domains' cold hours.")
    ap.add_argument("--domains", metavar="OUT", help="write the cold hours of every domain with mapped snowmaking")
    ap.add_argument("--stats", default=STATS_URL, help="the site's ski_area_stats.json, a URL or a path")
    ap.add_argument("--previous", help="the last published snow_coldhours.json, whose fresh entries are reused")
    ap.add_argument("--max", type=int, default=MAX_FETCH, help="domains fetched at most (default %(default)s)")
    args = ap.parse_args()
    if args.domains:
        write_domains(args.domains, args.stats, args.previous, limit=args.max)
    else:
        write()
