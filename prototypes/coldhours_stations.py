"""Research task 2 (decision 022): where do Open-Meteo cold hours match real mountain thermometers?

    uv run python prototypes/coldhours_stations.py          # a sample of mountain stations per country
    uv run python prototypes/coldhours_stations.py --ski    # the station nearest each ski area, capped per region
    uv run python prototypes/coldhours_stations.py ID ...   # given Meteostat station ids

Observed hourly temperature and humidity from Meteostat (bulk.meteostat.net, CC BY-NC 4.0) at mountain stations in
skiing countries, against Open-Meteo's ERA5-Land at the same point and altitude, hour for hour, in the snowmaking
season (Nov-Feb north, May-Aug south) from 2021-05 to 2024-08. Cold hour: wet-bulb below -2 C.
"""

import csv
import gzip
import json
import math
import statistics
import sys
import urllib.request
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import snowmaking_shift as sm  # noqa: E402

DIR = Path(__file__).parent.parent / "data" / "meteostat"
COUNTRIES = {"AU", "NZ", "JP", "KR", "CH", "AT", "FR", "IT", "DE", "ES", "AD", "SI", "PL", "SK", "CZ", "BG", "RO",
             "NO", "SE", "FI", "US", "CA", "CL", "AR"}
PER_COUNTRY, MIN_ALT, MIN_HOURS = 10, 900, 2000
START, END = "2021-05-01", "2024-08-31"


def candidates():
    s = json.load(gzip.open(DIR / "stations.json.gz"))
    by = {}
    for x in s:
        if x["country"] in COUNTRIES and (x["location"]["elevation"] or 0) >= MIN_ALT:
            by.setdefault(x["country"], []).append(x)
    out = []
    for xs in by.values():
        xs.sort(key=lambda x: x["location"]["elevation"])
        step = max(1, len(xs) / PER_COUNTRY)
        out += [xs[int(i * step)] for i in range(min(PER_COUNTRY, len(xs)))]  # evenly spread over altitude
    return out


CAPS = {"Alps": 25, "North America West": 20}  # stations per site region; 10 for every other region


def near_ski():
    """The nearest station (within 20 km, >= 500 m) to each ski area of 10+ km, biggest areas first, capped per region,
    leaving out stations already in a comparison file."""
    stations = [x for x in json.load(gzip.open(DIR / "stations.json.gz"))
                if (x["location"]["elevation"] or 0) >= 500 and x["location"]["latitude"] is not None]
    done = {r["id"] for f in DIR.glob("comparison*.csv") for r in csv.DictReader(open(f, encoding="utf-8"))}
    grid = {}
    for x in stations:
        grid.setdefault((round(x["location"]["latitude"]), round(x["location"]["longitude"])), []).append(x)
    stats = json.load(open(DIR.parent / "ski_area_stats.json", encoding="utf-8"))["areas"]
    areas = sorted((a for a in stats if not a.get("parent") and a["lat"] and a["km"] >= 10), key=lambda a: -a["km"])
    picked, per_region = {}, {}
    for a in areas:
        best = None
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                for x in grid.get((round(a["lat"]) + dy, round(a["lon"]) + dx), []):
                    loc = x["location"]
                    d = math.hypot((a["lon"] - loc["longitude"]) * 111 * math.cos(math.radians(a["lat"])),
                                   (a["lat"] - loc["latitude"]) * 111)
                    if d <= 20 and x["id"] not in done and x["id"] not in picked and (best is None or d < best[0]):
                        best = (d, x)
        if best and per_region.get(a["region"], 0) < CAPS.get(a["region"], 10):
            per_region[a["region"]] = per_region.get(a["region"], 0) + 1
            picked[best[1]["id"]] = best[1] | {"ski": a["name"], "region": a["region"]}
    return list(picked.values())


def observed(sid):
    path = DIR / f"{sid}.csv.gz"
    if not path.exists():
        try:
            with urllib.request.urlopen(f"https://bulk.meteostat.net/v2/hourly/{sid}.csv.gz", timeout=120) as r:
                path.write_bytes(r.read())
        except Exception:  # noqa: BLE001 - a station without hourly data is skipped
            path.write_bytes(b"")
    try:
        rows = gzip.open(path, "rt").read().splitlines()
    except (OSError, EOFError):
        return {}
    obs = {}
    for line in rows:
        c = line.split(",")
        if c[2] and c[4] and START <= c[0] <= END:
            obs[f"{c[0]}T{int(c[1]):02d}:00"] = (float(c[2]), float(c[4]))
    return obs


def compare(x):
    loc = x["location"]
    lat, lon, alt = loc["latitude"], loc["longitude"], loc["elevation"]
    obs = observed(x["id"])
    if len(obs) < MIN_HOURS:
        return None
    om = sm.fetch_hourly(lat, lon, alt, START, END)["hourly"]
    n = cold_o = cold_m = 0
    dt, dw = [], []
    for iso, t_m, wb_m in zip(om["time"], om["temperature_2m"], om["wet_bulb_temperature_2m"], strict=True):
        o = obs.get(iso)
        if o is None or t_m is None or wb_m is None or sm.season_of(datetime.fromisoformat(iso), lat) is None:
            continue
        wb_o = sm.wet_bulb_c(*o)
        n += 1
        cold_o += wb_o < -2
        cold_m += wb_m < -2
        dt.append(t_m - o[0])
        dw.append(wb_m - wb_o)
    if n < MIN_HOURS or cold_o == 0:
        return None
    season = 2880 if lat >= 0 else 2952  # hours in Nov-Feb / May-Aug, to state counts per season
    return {"id": x["id"], "country": x["country"], "name": x["name"]["en"][:26], "alt": alt, "lat": lat, "lon": lon,
            "hours": n, "obs_per_season": round(cold_o / n * season), "om_per_season": round(cold_m / n * season),
            "ratio": round(cold_m / cold_o, 2), "t_bias": round(statistics.mean(dt), 2),
            "wb_bias": round(statistics.mean(dw), 2), "ski": x.get("ski", ""),
            "region": x.get("region", "")}


def main(ids):
    """Survey the sampled stations, or only `ids` if given (written to comparison-<first id>.csv)."""
    if ids == ["--ski"]:
        stations = near_ski()
    elif ids:
        every = {x["id"]: x for x in json.load(gzip.open(DIR / "stations.json.gz"))}
        stations = [every[i] for i in ids]
    else:
        stations = candidates()
    rows = []
    for x in stations:
        try:
            r = compare(x)
        except Exception as e:  # noqa: BLE001 - one bad station shouldn't stop the survey
            print(f"skip {x['id']}: {e}", file=sys.stderr)
            continue
        if r:
            rows.append(r)
            print(f"{r['country']} {r['name']:26}{r['alt']:6}  obs {r['obs_per_season']:5}  om {r['om_per_season']:5}"
                  f"  ratio {r['ratio']:5.2f}  t {r['t_bias']:+5.1f}  wb {r['wb_bias']:+5.1f}", flush=True)
    name = "comparison.csv" if not ids else "comparison-ski.csv" if ids == ["--ski"] else f"comparison-{ids[0]}.csv"
    out = DIR / name
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"\n{len(rows)} stations; written to {out}")


if __name__ == "__main__":
    main(sys.argv[1:])
