"""Research task 4 (decision 022): the fitted S against the points 022 collected to check it.

    uv run python prototypes/shift_checks.py

S = fit on Spandre's massifs (snowmaking_shift.report), applied to cold hours at each place's natural line G.
Coordinates outside the build are approximate.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).parent))
import gun_reach  # noqa: E402

import snowmaking_shift as sm  # noqa: E402

# place, lat, lon, natural line G (m), what S must be at least, and why
POINTS = [
    ("Thredbo lower runs", -36.50, 148.30, 1700, 1700 - 1350,
     "G ~1,700 m (Hennessy Table 5: ~100 days of snow cover); lower runs ~1,350 m run on snowmaking"),
    ("St. Johann in Tirol", 47.52, 12.43, 1100, 1100 - 668,
     "G ~1,050-1,200 m (Abegg 2007); 100% reliable with snowmaking down to 668 m (Steiger 2010)"),
    ("Patscherkofel", 47.21, 11.46, 1600, None,
     "not naturally reliable at its 1,500 m mean (Steiger 2010), so G > 1,500 m; 85% of terrain reliable with guns"),
] + [(f"Loon Mountain, G = {g} m", 44.04, -71.63, g, g - 290,
      "natural line unknown; its base (290 m) runs a full season on snowmaking") for g in (900, 1200, 1500)]


def main():
    fit = sm.report()
    print(f"\n{'check':34}{'G':>6}{'hours':>7}{'S':>6}{'needs':>7}  ok")
    for name, lat, lon, g, need, why in POINTS:
        h = sm.place_hours(lat, lon, g)
        s = sm.s_for(h, fit)
        ok = "-" if need is None else ("yes" if s >= need else "NO")
        print(f"{name:34}{g:6}{h:7.0f}{s:6.0f}{need if need is not None else '':>7}  {ok}   {why}")

    areas = {a["id"][:12]: a for a in json.load(open(ROOT / "data" / "ski_area_stats.json", encoding="utf-8"))["areas"]}
    reach = {  # from 022's gun-reach table: reach below G (m), and whether the domain's lowest run caps it
        "Pra-Loup": (940, True), "Auron": (748, True), "Serre Chevalier": (652, False), "Galibier-Thabor": (622, True),
        "Baqueira-Beret": (560, True), "Val d'Allos": (540, False), "Isola 2000": (532, True),
        "Les Sybelles": (466, True), "Les Gets-Morzine": (296, False), "Grandvalira": (296, True),
        "Astún": (268, True), "Ax 3 Domaines": (246, True), "Boí Taüll": (156, True),
    }
    print(f"\n{'domain':18}{'G':>6}{'hours':>7}{'S':>6}{'reach':>7}  S >= reach")
    for key, (name, _, g, _) in gun_reach.AREAS.items():
        a = areas[key]
        h = sm.place_hours(a["lat"], a["lon"], g)
        s, (r, capped) = sm.s_for(h, fit), reach[name]
        print(f"{name:18}{g:6}{h:7.0f}{s:6.0f}{r:7}  {'yes' if s >= r else 'NO'}{'' if capped else '   (not capped)'}")


if __name__ == "__main__":
    main()
