"""How far below the natural (groomed) reliability line do mapped gunned runs reach? Spandre 2019 Table A1, 7/10 winters.

    uv run python prototypes/gun_reach.py data/runs   # after a build with data/snow_cannons.json (decision 022)
"""
import glob, json, math, sys
# area id prefix -> (label, massif, groomed line G, snowmaking line M) -- massif assignment by hand, approximate
AREAS = {
    "de4f884c4097": ("Grandvalira", "Andorra", 1990, 1130),
    "125d02338620": ("Baqueira-Beret", "Aran", 2070, 1140),
    "52c9c35a9f63": ("Boí Taüll", "Ribagorçana", 2200, 1150),
    "7e2b2e2ae39a": ("Astún", "Jacetania", 1930, 1280),
    "cb17ba3f0104": ("Ax 3 Domaines", "Haute-Ariège", 1640, 970),
    "94cb050e1e20": ("Serre Chevalier", "Pelvoux", 2010, 1050),
    "0c1ee22aff92": ("Galibier-Thabor", "Thabor", 2040, 1350),
    "46e449b1b9a7": ("Auron", "Mercantour", 2360, 1280),
    "6a9f3afdd5d5": ("Isola 2000", "Mercantour", 2360, 1280),
    "4236aff4e09a": ("Pra-Loup", "Ubaye", 2560, 1050),
    "05ec76274883": ("Val d'Allos", "Haut-Var Haut-Verdon", 2330, 1230),
    "775634f8f5f5": ("Les Sybelles", "Maurienne", 1550, 620),
    "b2d026c49e73": ("Les Gets-Morzine", "Chablais", 1410, 670),
}
geo = lambda a, b: math.hypot((b[0]-a[0]) * 111320 * math.cos(math.radians(a[1])), (b[1]-a[1]) * 110540)
def wq(pairs, q):  # length-weighted quantile of (alt, len)
    pairs = sorted(pairs); tot = sum(l for _, l in pairs); acc = 0
    for z, l in pairs:
        acc += l
        if acc >= q * tot: return z
if __name__ == "__main__":
    print(f"{'area':17}{'massif':21}{'G':>5}{'M':>5} | {'gunned km':>9}{'lowest gun':>11}{'p10 gun':>8}{'area low':>9} | {'G-lowest':>9}{'G-p10':>6}{'%gun km<G':>10}")
    for f in glob.glob(sys.argv[1] + "/*.json"):
        key = f.replace("\\", "/").split("/")[-1][:12]
        if key not in AREAS: continue
        name, massif, G, M = AREAS[key]
        runs = json.load(open(f, encoding="utf-8"))["runs"]
        gun, allz = [], []
        for r in runs:
            segs = [(min(a[2], b[2]) / 2 + max(a[2], b[2]) / 2, geo(a, b)) for ln in r["c"] for a, b in zip(ln, ln[1:]) if len(a) > 2 and len(b) > 2 and a[2] and b[2]]
            allz += [z for z, _ in segs]
            if r.get("cv", 0) >= 0.5: gun += segs
        if not gun: print(name, "no gunned runs"); continue
        lo, p10, alo = min(z for z, _ in gun), wq(gun, 0.10), min(allz)
        below = sum(l for z, l in gun if z < G) / sum(l for _, l in gun)
        print(f"{name:17}{massif:21}{G:5}{M:5} | {sum(l for _, l in gun)/1000:9.1f}{lo:11.0f}{p10:8.0f}{alo:9.0f} | {G-lo:9.0f}{G-p10:6.0f}{below:10.0%}")
