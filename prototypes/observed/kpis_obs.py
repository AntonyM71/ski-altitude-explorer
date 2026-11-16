"""Exploratory: tuning KPIs from the owner's tracks (data/observed/waits.json and budgets.json, from queues.py), with the
model's own times for the same lifts and descents from the test domains' structure files. Writes
data/observed/kpis_obs.json. usage: python prototypes/observed/kpis_obs.py <repo root>"""

import heapq
import json
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(sys.argv[1])
HERE = ROOT / "data/observed"
waits = json.loads((HERE / "waits.json").read_text("utf-8"))
budgets = json.loads((HERE / "budgets.json").read_text("utf-8"))
FIXTURES = {"GrandValira / Canaro": "grandvalira", "Les Trois Vallées": "les-trois-vallees",
            "Tignes - Val d'Isère": "tignes-val-d-isere"}
WAIT_S = 40  # loading, inside every model lift link's time (busyness/params.py)


def med(xs):
    return st.median(xs) if xs else float("nan")


def p90(xs):
    return sorted(xs)[int(0.9 * len(xs))] if xs else float("nan")


# The model's network for each test domain: ride time per lift id, quickest ski time between junctions.
nets = {}
for name, f in FIXTURES.items():
    s = json.loads((ROOT / "tests/fixtures/busyness/domains" / f"{f}.json").read_text("utf-8"))
    out = defaultdict(list)
    ride, ends = {}, {}
    for lk in s["links"]:
        if lk["k"] in ("run", "walk"):
            out[lk["a"]].append((lk["b"], lk["rt"], s["z"][lk["a"]] - s["z"][lk["b"]]))
        elif lk["k"] == "lift":
            lid = s["lifts"][str(lk["lift"])]["id"]
            ride[lid] = ride.get(lid, 0) + lk["rt"] - WAIT_S
            a, b = ends.get(lid, (lk["a"], lk["b"]))
            ends[lid] = (a if s["z"][a] <= s["z"][lk["a"]] else lk["a"], b if s["z"][b] >= s["z"][lk["b"]] else lk["b"])
    nets[name] = (out, ride, ends)


def ski_time(out, a, b):
    best = {a: 0.0}
    h = [(0.0, a)]
    while h:
        d, n = heapq.heappop(h)
        if n == b:
            return d
        if d > best.get(n, 1e18):
            continue
        for m, t, _ in out[n]:
            if d + t < best.get(m, 1e18):
                best[m] = d + t
                heapq.heappush(h, (d + t, m))
    return None


# Laps: consecutive boardings on the same day.
by_day = defaultdict(list)
for w in waits:
    by_day[w["date"]].append(w)
laps = []
for day, ws in by_day.items():
    ws.sort(key=lambda w: w["t_board"])
    for a, b in zip(ws, ws[1:], strict=False):
        laps.append({"domain": a["domain"], "a": a, "b": b, "ride": a["t_top"] - a["t_board"],
                     "down": b["t_wait"] - a["t_top"], "wait": b["t_board"] - b["t_wait"],
                     "lap": b["t_board"] - a["t_board"], "same": a["lift_id"] == b["lift_id"],
                     "vert": a["z_top"] - b["z_bottom"]})

GOOD = lambda w: w["class"] in ("queue", "waiting for the car")  # noqa: E731


def kpis(domain=None):
    ws = [w for w in waits if domain in (None, w["domain"])]
    ls = [lp for lp in laps if domain in (None, lp["domain"])]
    bs = [b for b in budgets if domain in (None, b["domain"])]
    clean = [lp for lp in ls if GOOD(lp["b"]) and lp["down"] < 1800]  # laps with no break in them
    active = sum(sum(b.get(k, 0) for k in ("riding", "waiting at lifts", "skiing", "short stops")) for b in bs) / 3600
    out_h = sum(b["last"] - b["first"] for b in bs) / 3600
    q = [w["wait"] / 60 for w in ws if w["class"] == "queue"]
    k = {
        "days": len(bs),
        "rides per hour out": len(ws) / out_h,
        "rides per hour active": len(ws) / active,
        "lift vertical per hour active, m": sum(w["z_top"] - w["z_bottom"] for w in ws) / active,
        "lap, median min": med([lp["lap"] / 60 for lp in clean]),
        "lap, mean min (active time per ride)": 60 * active / len(ws),
        "  descent, mean min": st.mean([lp["down"] / 60 for lp in clean]) if clean else float("nan"),
        "  riding, median min": med([lp["ride"] / 60 for lp in clean]),
        "  descent, median min": med([lp["down"] / 60 for lp in clean]),
        "  wait, median min": med([lp["wait"] / 60 for lp in clean]),
        "descent, s per 100 m vertical": 100 * sum(lp["down"] for lp in clean if lp["vert"] > 50)
        / max(1, sum(lp["vert"] for lp in clean if lp["vert"] > 50)),
        "queue wait, median min": med(q),
        "queue wait, 90th pct min": p90(q),
        "boardings waiting 5+ min, %": 100 * sum(x >= 5 for x in q) / max(1, len(q)),
        "next lift is the same lift, %": 100 * sum(lp["same"] for lp in ls) / max(1, len(ls)),
        "lift bottom altitude rank (0 lowest, 1 highest)": st.mean(w["z_rank"] for w in ws),
        "breaks, % of time out": 100 * sum(b.get("breaks", 0) for b in bs) / 3600 / out_h,
        "short stops, % of active": 100 * sum(b.get("short stops", 0) for b in bs) / 3600 / active,
    }
    if domain in nets:  # the model's times for the same lifts and descents
        out, ride, ends = nets[domain]
        rr = [(w["t_top"] - w["t_board"], ride[w["lift_id"]]) for w in ws if w["lift_id"] in ride and GOOD(w)]
        k["ride time, real / model"] = med([a / b for a, b in rr if b > 0])
        dd = []
        for lp in clean:
            ea, eb = ends.get(lp["a"]["lift_id"]), ends.get(lp["b"]["lift_id"])
            if ea and eb:
                t = ski_time(out, ea[1], eb[0])
                if t:
                    dd.append((lp["down"], t))
        k["descent time, real / model"] = sum(a for a, _ in dd) / max(1, sum(b for _, b in dd))
        k["descents compared"] = len(dd)
    return k


result = {"all": kpis(), **{d: kpis(d) for d in sorted({w["domain"] for w in waits})}}
(HERE / "kpis_obs.json").write_text(json.dumps(result, indent=1, ensure_ascii=False), "utf-8")
names = list(result)
print(f"{'':48}" + "".join(f"{n[:14]:>15}" for n in names))
for key in result["all"] | result.get("Les Trois Vallées", {}):
    print(f"{key[:48]:48}" + "".join(f"{result[n].get(key, float('nan')):15.2f}" for n in names))
