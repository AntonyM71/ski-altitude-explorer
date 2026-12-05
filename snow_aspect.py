"""Fit how much higher a south face's snow line sits than a north face's, from Météo-France's snow model (decision 020).

For each massif, A is fitted to the median shift of each aspect's snow line above the north-facing one:
shift = A x (1 - cos aspect) / 2. A is then regressed on the middle of the massif's altitude span, and the site sets
each domain's A from its median piste altitude with that line (build_stats.py).

Data: "Données de Modèle de Simulation Nivologique", Météo-France, Licence Ouverte 2.0 (data.gouv.fr).

usage: uv run python snow_aspect.py [--data data/nivo] [--out snow_aspect.json] [--no-download]
"""
import argparse
import collections
import gzip
import json
import math
import shutil
import statistics as st
import sys
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).parent
URL = "https://meteofrance.s3.sbg.io.cloud.ovh.net/data/REF_CC/NIVO/donnees_nivologiques_{}.csv.gz"
SOURCE = "Météo-France, Données de Modèle de Simulation Nivologique (data.gouv.fr), Licence Ouverte 2.0"
THR_CM = 30  # a snow line is the lowest altitude above which every band has this much snow
SLOPE = "20"  # degrees
ASPECTS = (45, 90, 135, 180, 225, 270, 315)  # 0 (north) is the reference
MIN_DAYS = 30  # paired days an aspect needs for its median shift to count
MIN_WINTERS, MIN_MASSIFS = 3, 20
A_BOUNDS = (150, 700)  # metres: a fitted line giving A outside this anywhere in its range is refused

# Météo-France's massif list (descriptif_massifs, 2025-06-25): number -> (name, lowest point, highest point), for the
# Alps and the Pyrenees. Andorra has no lowest point in the list, so it gets an A but no place on the line.
MASSIFS = {
    1: ("Chablais", 398, 3085), 2: ("Aravis", 343, 2737), 3: ("Mont-Blanc", 554, 4798), 4: ("Bauges", 244, 2198),
    5: ("Beaufortain", 328, 2983), 6: ("Haute-Tarentaise", 780, 3803), 7: ("Chartreuse", 186, 2071),
    8: ("Belledonne", 206, 2952), 9: ("Maurienne", 286, 3170), 10: ("Vanoise", 320, 3836),
    11: ("Haute-Maurienne", 1019, 3739), 12: ("Grandes-Rousses", 704, 3481), 13: ("Thabor", 1196, 3208),
    14: ("Vercors", 171, 2326), 15: ("Oisans", 248, 3997), 16: ("Pelvoux", 945, 4080), 17: ("Queyras", 896, 3288),
    18: ("Devoluy", 484, 2789), 19: ("Champsaur", 789, 3477), 20: ("Embrunnais-Parpaillon", 651, 3057),
    21: ("Ubaye", 771, 3390), 22: ("Haut-Var/Haut-Verdon", 266, 3032), 23: ("Mercantour", 398, 3036),
    64: ("Pays-Basque", 198, 2027), 65: ("Aspe-Ossau", 270, 2953), 66: ("Haute-Bigorre", 343, 3284),
    67: ("Aure-Louron", 471, 3085), 68: ("Luchonnais", 461, 3132), 69: ("Couserans", 423, 2847),
    70: ("Haute-Ariege", 519, 3120), 71: ("Andorre", None, 2923), 72: ("Orlu-St-Barthelemy", 468, 2830),
    73: ("Capcir-Puymorens", 341, 2891), 74: ("Cerdagne-Canigou", 254, 2862), 75: ("Pyrénées Audoises", 186, 1923),
}


def snow_line(profile, thr_cm=THR_CM):
    """The lowest altitude above which every band has at least thr_cm, interpolated; None if the top band is bare."""
    alts = sorted(profile)
    for i in range(len(alts) - 1, -1, -1):
        if profile[alts[i]] < thr_cm:
            if i == len(alts) - 1:
                return None
            a0, a1 = alts[i], alts[i + 1]
            return a0 + (thr_cm - profile[a0]) / (profile[a1] - profile[a0]) * (a1 - a0)
    return alts[0]


def fit_a(shifts):
    """Least-squares A in shift = A (1 - cos aspect) / 2, from {aspect: median shift}."""
    w = {a: (1 - math.cos(math.radians(a))) / 2 for a in shifts}
    return sum(shifts[a] * w[a] for a in shifts) / sum(w[a] ** 2 for a in shifts)


def fit_line(points):
    """Least-squares (intercept, slope, r) of y on x."""
    xs, ys = zip(*points, strict=True)
    mx, my = st.mean(xs), st.mean(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    b = sum((x - mx) * (y - my) for x, y in points) / sxx
    return my - b * mx, b, b * math.sqrt(sxx / syy)


def check_line(intercept, slope, alt_min, alt_max):
    """Why a fitted line is implausible (A outside A_BOUNDS at either end of its range), or None if it's fine."""
    lo, hi = intercept + slope * alt_min, intercept + slope * alt_max
    if min(lo, hi) < A_BOUNDS[0] or max(lo, hi) > A_BOUNDS[1]:
        return f"A from {lo:.0f} to {hi:.0f} m over {alt_min}-{alt_max} m, outside {A_BOUNDS[0]}-{A_BOUNDS[1]} m"
    return None


def winters(today, n=5):
    """End years of the n most recent complete winters (December of Y-1 to April of Y, complete from 1 May of Y)."""
    last = today.year if today >= date(today.year, 5, 1) else today.year - 1
    return list(range(last - n + 1, last + 1))


def winter_of(d):
    """The winter (end year) a YYYYMMDD date belongs to, or None outside December-April."""
    y, m = int(d[:4]), int(d[4:6])
    return y + 1 if m == 12 else y if m <= 4 else None


def download(data, years, today):
    data.mkdir(parents=True, exist_ok=True)
    for y in years:
        path = data / f"n{y}.csv.gz"
        if path.exists() and y != today.year:
            continue
        req = urllib.request.Request(URL.format(y), headers={"User-Agent": "ski-altitude-explorer"})
        part = path.with_suffix(".part")  # a dropped download never leaves a truncated year file behind
        try:
            with urllib.request.urlopen(req, timeout=120) as r, open(part, "wb") as f:
                shutil.copyfileobj(r, f)
            part.replace(path)
        finally:
            part.unlink(missing_ok=True)
        print(f"downloaded {path}")


def massif_shifts(data, ends):
    """{massif: {aspect: median shift}} and the winters that had data, from the year files in data."""
    prof = collections.defaultdict(dict)  # (massif, date, aspect) -> {altitude: cm}
    seen = set()
    for y in range(ends[0] - 1, ends[-1] + 1):
        path = data / f"n{y}.csv.gz"
        if not path.exists():
            continue
        with gzip.open(path, "rt") as f:
            next(f, None)
            for line in f:
                m, d, alt, e, p, h, *_ = line.rstrip().split(";")
                if p != SLOPE or h == "" or int(m) not in MASSIFS or winter_of(d) not in ends:
                    continue
                seen.add(winter_of(d))
                prof[(int(m), d, int(e))][int(alt)] = float(h)
    pairs = collections.defaultdict(lambda: collections.defaultdict(list))
    for (m, d, e), p in prof.items():
        if e != 0:
            continue
        n = snow_line(p)
        if n is None or n <= min(p):
            continue
        for a in ASPECTS:
            q = prof.get((m, d, a))
            s = q and snow_line(q)
            if s is not None and s > min(q):
                pairs[m][a].append(s - n)
    shifts = {m: {a: st.median(v) for a, v in by.items()} for m, by in pairs.items()
              if all(len(by[a]) >= MIN_DAYS for a in ASPECTS)}
    return shifts, sorted(seen)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--data", default=str(ROOT / "data" / "nivo"))
    ap.add_argument("--out", default=str(ROOT / "snow_aspect.json"))
    ap.add_argument("--no-download", action="store_true")
    args = ap.parse_args(argv)
    data, out, today = Path(args.data), Path(args.out), date.today()
    ends = winters(today)
    if not args.no_download:
        download(data, range(ends[0] - 1, ends[-1] + 1), today)
    shifts, seen = massif_shifts(data, ends)
    if len(seen) < MIN_WINTERS or len(shifts) < MIN_MASSIFS:
        print(f"too little data: {len(seen)} winters (need {MIN_WINTERS}), {len(shifts)} massifs (need {MIN_MASSIFS});"
              f" {out} left as it was")
        return 1
    a_of = {m: fit_a(s) for m, s in shifts.items()}
    mid = {m: (MASSIFS[m][1] + MASSIFS[m][2]) / 2 for m in a_of if MASSIFS[m][1] is not None}
    intercept, slope, r = fit_line([(mid[m], a_of[m]) for m in mid])
    print(f"{'massif':24} {'A':>5} {'mid':>6}")
    for m in sorted(a_of):
        print(f"{MASSIFS[m][0]:24} {a_of[m]:5.0f} {mid[m] if m in mid else float('nan'):6.0f}")
    problem = check_line(intercept, slope, min(mid.values()), max(mid.values()))
    if problem:
        print(f"implausible fit: {problem}; {out} left as it was")
        return 1
    old = json.loads(out.read_text()) if out.exists() else {}
    result = {
        "intercept": round(intercept), "slope": round(slope, 3), "r": round(r, 2),
        "alt_min": round(min(mid.values())), "alt_max": round(max(mid.values())),
        "fitted": today.isoformat(), "winters": seen, "slope_deg": int(SLOPE), "threshold_cm": THR_CM,
        "massifs": {MASSIFS[m][0]: {"A": round(a_of[m]), "mid": round(mid[m]) if m in mid else None}
                    for m in sorted(a_of)},
        "source": SOURCE,
    }
    for k in ("intercept", "slope", "r", "alt_min", "alt_max"):
        print(f"{k}: {old.get(k)} -> {result[k]}")
    out.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
