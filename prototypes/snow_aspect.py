"""Snow line by aspect, from Météo-France's open snow model (decision 020).

Data: "Données de Modèle de Simulation Nivologique" (data.gouv.fr, Licence Ouverte, source Météo-France), one file per
year: https://meteofrance.s3.sbg.io.cloud.ovh.net/data/REF_CC/NIVO/donnees_nivologiques_<year>.csv.gz, saved as
data/nivo/n<year>.csv.gz.

Snow line = the lowest altitude above which every 300 m band has at least THR cm, on a 20° slope, interpolated.
Prints the median shift of each aspect's snow line above north's by month, the March melt by altitude and aspect,
and the fit of A in shift = A (1 - cos aspect) / 2. Writes the fit to data/nivo/aspect_fit.json.

usage: python prototypes/snow_aspect.py data/nivo [threshold cm, default 30]"""
import gzip, sys, collections, statistics as st

DIR = sys.argv[1]
THR = float(sys.argv[2]) if len(sys.argv) > 2 else 30
MASSIFS = {10: "Vanoise", 13: "Thabor", 16: "Pelvoux", 17: "Queyras", 6: "Haute-Tarentaise", 11: "Haute-Maurienne"}
MONTHS = [12, 1, 2, 3, 4]
ASP = [0, 45, 90, 135, 180, 225, 270, 315]

prof = collections.defaultdict(dict)   # (massif, date, aspect) -> {alt: depth}
melt = collections.defaultdict(list)   # (massif, month, aspect, alt) -> runoff mm/day
for y in (2021, 2022, 2023, 2024, 2025, 2026):
    with gzip.open(f"{DIR}/n{y}.csv.gz", "rt") as f:
        next(f)
        for line in f:
            m, d, alt, e, p, h, _, run = line.rstrip().split(";")
            m = int(m)
            if m not in MASSIFS or p != "20":
                continue
            mo = int(d[4:6])
            if mo not in MONTHS:
                continue
            if h == "" or run == "":
                continue
            prof[(m, d, int(e))][int(alt)] = float(h)
            melt[(m, mo, int(e), int(alt))].append(float(run))

def line(p):
    alts = sorted(p)
    for i in range(len(alts) - 1, -1, -1):     # from the top down, find the first band below threshold
        if p[alts[i]] < THR:
            if i == len(alts) - 1:
                return None
            a0, a1 = alts[i], alts[i + 1]
            return a0 + (THR - p[a0]) / (p[a1] - p[a0]) * (a1 - a0)
    return alts[0]  # snow all the way down: no line

shift = collections.defaultdict(list)  # (massif, month, aspect) -> metres above north
for (m, d, e), p in prof.items():
    if e != 0:
        continue
    n = line(p)
    if n is None or n <= min(p):
        continue
    for a in ASP[1:]:
        q = prof.get((m, d, a))
        s = q and line(q)
        if s is not None and s > min(q):
            shift[(m, int(d[4:6]), a)].append(s - n)

print(f"Snow line ({THR:.0f} cm, slope 20°): median metres above the north-facing line\n")
print("massif           month  n    " + "".join(f"{a:>6}" for a in ASP[1:]))
for m, name in MASSIFS.items():
    for mo in MONTHS:
        xs = [shift.get((m, mo, a), []) for a in ASP[1:]]
        print(f"{name:16} {mo:>5} {len(xs[3]):>4}  " + "".join(f"{(st.median(x) if x else float('nan')):6.0f}" for x in xs))

print("\nMean melt runoff, mm/day, March, slope 20° (rows altitude)")
for m in (13, 16):
    print(MASSIFS[m])
    for alt in range(1200, 3001, 300):
        print(f"  {alt:>5} " + "".join(f"{st.mean(melt[(m, 3, a, alt)] or [0]):6.1f}" for a in ASP))
    print("        " + "".join(f"{a:>6}" for a in ASP))

# Fit A in shift = A (1 - cos aspect) / 2, over all months; dump shifts and melt for the run check.
import json, math
out = {}
for m, name in MASSIFS.items():
    pooled = {a: [x for mo in MONTHS for x in shift.get((m, mo, a), [])] for a in ASP[1:]}
    med = {a: st.median(v) for a, v in pooled.items() if v}
    w = {a: (1 - math.cos(math.radians(a))) / 2 for a in med}
    A = sum(med[a] * w[a] for a in med) / sum(w[a] ** 2 for a in med)
    resid = max(abs(med[a] - A * w[a]) for a in med)
    print(f"{name:16} A = {A:4.0f} m, worst residual {resid:3.0f} m;", {a: round(v) for a, v in med.items()})
    meltgrid = {f"{a}/{alt}": st.mean([x for mo in (2, 3, 4) for x in melt[(m, mo, a, alt)]] or [0])
                for a in ASP for alt in range(900, 3601, 300)}
    out[name] = {"A": A, "shift": med, "melt": meltgrid}
json.dump(out, open(f"{DIR}/aspect_fit.json", "w"), indent=1)
