"""Equivalent altitude for every named run in a domain, and where the observed runs rank.
equivalent altitude = mean altitude - A (1 - cos aspect) / 2, aspect = direction of the summed descending segments.
A comes from the domain's median altitude with snow_aspect.json's line, as the site does (decision 020).
usage: python prototypes/snow_aspect_runs.py data/runs/<domain>.json <median altitude> snow_aspect.json "Run" ..."""
import json, math, sys, collections

runs_file, median, fit_file, *watch = sys.argv[1:]
cfg = json.load(open(fit_file, encoding="utf-8"))
A = cfg["intercept"] + cfg["slope"] * min(max(float(median), cfg["alt_min"]), cfg["alt_max"])

acc = collections.defaultdict(lambda: [0.0, 0.0, 0.0, 0.0, 9e9, 0])  # sx, sy, length*alt, length, min alt, max alt
for r in json.load(open(runs_file, encoding="utf-8"))["runs"]:
    if not r.get("n"):
        continue
    a = acc[r["n"]]
    for line in r["c"]:
        for (x0, y0, z0), (x1, y1, z1) in zip(line, line[1:]):
            dx, dy = (x1 - x0) * math.cos(math.radians(y0)) * 111320, (y1 - y0) * 110540
            l = math.hypot(dx, dy)
            if z1 < z0:
                a[0] += dx; a[1] += dy
            a[2] += l * (z0 + z1) / 2; a[3] += l
            a[4] = min(a[4], z0, z1); a[5] = max(a[5], z0, z1)

rows = []
for n, (sx, sy, la, l, lo, hi) in acc.items():
    if l < 200 or (sx == 0 and sy == 0):
        continue
    asp = (math.degrees(math.atan2(sx, sy)) + 360) % 360
    alt = la / l
    rows.append((n, asp, alt, lo, hi, alt - A * (1 - math.cos(math.radians(asp))) / 2))

def pct(key, x):  # share of named runs below x
    return 100 * sum(1 for r in rows if key(r) < x) / len(rows)

print(f"median {median} m: A = {A:.0f} m, {len(rows)} named runs (>= 200 m)")
print(f"{'run':22} {'faces':>6} {'alt range':>11} {'mean':>5} {'equiv':>6}  {'alt pct':>7} {'equiv pct':>9}")
for n in watch:
    for r in rows:
        if r[0] == n:
            print(f"{n:22} {r[1]:5.0f}° {r[3]:5.0f}-{r[4]:<5.0f} {r[2]:5.0f} {r[5]:6.0f}  {pct(lambda q: q[2], r[2]):6.0f}% {pct(lambda q: q[5], r[5]):8.0f}%")
