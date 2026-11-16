"""Exploratory: lift waits from the owner's tracked days. Reads data/observed/sessions.json and the map geometry in
data/runs/, writes one HTML page of charts and tables. Throwaway analysis, not production code.

usage: python prototypes/observed/queues.py <repo root> data/observed/queues.html
(waits.json, budgets.json and a lift_bboxes.json cache are written beside the page)
"""

import json
import math
import statistics
import sys
from collections import defaultdict
from datetime import UTC, datetime
from html import escape
from pathlib import Path

ROOT, OUT = Path(sys.argv[1]), Path(sys.argv[2])

ON_LIFT_M = 30  # a point this close to a lift line can be on it
MOVING_MS = 1.0  # ...and moving at least this fast
RIDE_GAIN_M = 30  # a ride climbs at least this much
ZONE_M = 100  # the wait is time spent within this distance of the lift's bottom before boarding
STILL_M, STILL_S = 20, 480  # staying within 20 m for 8 minutes or more: not a queue's creep
QUEUE_MAX_S = 25 * 60  # the owner's longest remembered queue is about 20 minutes
LUNCH = (11.5, 14.5)
BREAK_S, BREAK_M = 300, 50  # elsewhere: 5 minutes within 50 m is a break
GAP_S = 120  # a recording gap this long inside a wait means it can't be read (Slopes stops logging when still)
JIGBACK = {"cable_car", "funicular"}  # cars on a timetable: waiting up to a full cycle is normal


def metres(a, b):
    kx = 111_320 * math.cos(math.radians(a[0]))
    return math.hypot((b[1] - a[1]) * kx, (b[0] - a[0]) * 110_540)


def seg_dist(p, a, b):
    """Distance from p to segment a-b, all (lat, lon)."""
    kx = 111_320 * math.cos(math.radians(p[0]))
    ax, ay = (a[1] - p[1]) * kx, (a[0] - p[0]) * 110_540
    bx, by = (b[1] - p[1]) * kx, (b[0] - p[0]) * 110_540
    vx, vy = bx - ax, by - ay
    t = max(0.0, min(1.0, -(ax * vx + ay * vy) / (vx * vx + vy * vy or 1)))
    return math.hypot(ax + t * vx, ay + t * vy)


# --- Days: one tracked source per local date ---------------------------------------------------------------------
sessions = json.loads((ROOT / "data/observed/sessions.json").read_text("utf-8"))
by_day = defaultdict(lambda: defaultdict(list))
for s in sessions:
    if len(s["track"]) >= 100:
        d = datetime.fromtimestamp(s["start"] + s["utc_offset"], UTC).date().isoformat()
        by_day[d][s["source"]].append(s)
days = []
for d, per in sorted(by_day.items()):
    src = max(sorted(per), key=lambda k: sum(len(s["track"]) for s in per[k]))
    track = sorted(tuple(p) for s in per[src] for p in s["track"])
    days.append({"date": d, "source": src, "offset": per[src][0]["utc_offset"], "track": track})
print(f"{len(days)} tracked days")

# --- Which domain each day is in --------------------------------------------------------------------------------
index = json.loads((ROOT / "data/domains.json").read_text("utf-8"))
names = {k: v["name"] for k, v in index.items()}
for k, v in index.items():  # an area's file is named by the area id; name it after the domain holding it
    for a in v.get("areas", []):
        names.setdefault(a, v["name"])
cache = Path(OUT).with_name("lift_bboxes.json")
if cache.exists():
    boxes = json.loads(cache.read_text("utf-8"))
else:
    boxes = {}
    for f in (ROOT / "data/runs").glob("*.json"):
        lifts = json.loads(f.read_text("utf-8"))["lifts"]
        pts = [p for lf in lifts for line in lf["c"] for p in line]
        if pts:
            boxes[f.stem] = [min(p[1] for p in pts), min(p[0] for p in pts), max(p[1] for p in pts),
                             max(p[0] for p in pts)]
    cache.write_text(json.dumps(boxes))


def lifts_of(dom):
    out = []
    for lf in json.loads((ROOT / "data/runs" / f"{dom}.json").read_text("utf-8"))["lifts"]:
        lines = [[(p[1], p[0], p[2]) for p in line] for line in lf["c"]]
        ends = [lines[0][0], lines[-1][-1]]
        bottom, top = sorted(ends, key=lambda p: p[2])
        out.append({"id": lf["i"], "name": lf.get("n") or f"(unnamed {lf.get('t', 'lift')})", "type": lf.get("t"),
                    "segs": [(a, b) for line in lines for a, b in zip(line, line[1:], strict=False)],
                    "bottom": bottom, "top": top})
    return out


def near_lift(p, lifts, grid):
    best = (ON_LIFT_M, None)
    for li in grid.get((round(p[0] * 500), round(p[1] * 500)), ()):
        for a, b in lifts[li]["segs"]:
            d = seg_dist(p, a, b)
            if d < best[0]:
                best = (d, li)
    return best[1]


def build_grid(lifts):
    grid = defaultdict(set)  # ~150-200 m cells, each lift added to its cells and their neighbours
    for li, lf in enumerate(lifts):
        for a, b in lf["segs"]:
            n = max(1, int(metres(a, b) / 50))
            for k in range(n + 1):
                la, lo = a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n
                cy, cx = round(la * 500), round(lo * 500)
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        grid[(cy + dy, cx + dx)].add(li)
    return grid


# --- Per day: rides, waits, breaks -------------------------------------------------------------------------------
def local_h(t, off):
    d = datetime.fromtimestamp(t + off, UTC)
    return d.hour + d.minute / 60 + d.second / 3600


waits, budgets = [], []
for day in days:
    tr = day["track"]
    sample = tr[:: max(1, len(tr) // 200)]
    cands = [k for k, (la0, lo0, la1, lo1) in boxes.items()  # stored as min lat, min lon, max lat, max lon
             if sum(lo0 - 0.01 <= p[2] <= lo1 + 0.01 and la0 - 0.01 <= p[1] <= la1 + 0.01 for p in sample)
             >= 0.5 * len(sample)]
    best = None
    for dom in cands:
        lifts = lifts_of(dom)
        grid = build_grid(lifts)
        hits = sum(near_lift((p[1], p[2]), lifts, grid) is not None for p in sample)
        if best is None or (hits, len(lifts)) > (best[0], len(best[2])):  # ties: the bigger, linked domain
            best = (hits, dom, lifts, grid)
    if best is None or best[0] < 5:
        print(f"{day['date']}: no domain found")
        continue
    _, dom, lifts, grid = best
    day["domain"] = names.get(dom, dom)
    pts = [(t, (la, lo), z) for t, la, lo, z, _ in tr]
    on = [near_lift(p, lifts, grid) for _, p, _ in pts]
    # Rides: runs of points on one lift, moving, climbing RIDE_GAIN_M or more.
    rides = []
    i = 0
    while i < len(pts) - 1:
        li = on[i]
        if li is None:
            i += 1
            continue
        j = i
        while j + 1 < len(pts) and on[j + 1] == li:
            j += 1
        # trim the stationary start (the queue's front, loading) off the ride
        k = i
        while k < j and metres(pts[k][1], pts[k + 1][1]) / max(1, pts[k + 1][0] - pts[k][0]) < MOVING_MS:
            k += 1
        if pts[j][2] - pts[k][2] >= RIDE_GAIN_M:
            rides.append((k, j, li))
        i = j + 1
    # A ride that drifts off its mapped line mid-way comes out in pieces: join pieces on one lift that keep climbing.
    merged = []
    for k, j, li in rides:
        if merged and merged[-1][2] == li and pts[k][0] - pts[merged[-1][1]][0] < 180                 and pts[k][2] >= pts[merged[-1][1]][2] - 15:
            merged[-1] = (merged[-1][0], j, li)
        else:
            merged.append((k, j, li))
    rides = merged
    # Waits: contiguous time before boarding within ZONE_M of the lift's bottom, back to the previous ride.
    prev_end = 0
    in_wait = set()
    for k, j, li in rides:
        bottom = lifts[li]["bottom"][:2]
        a = k
        while a - 1 >= prev_end and metres(pts[a - 1][1], bottom) <= ZONE_M:
            a -= 1
        w = pts[k][0] - pts[a][0]
        # the longest still spell inside the wait
        still, s = 0, a
        for e in range(a, k + 1):
            while metres(pts[s][1], pts[e][1]) > STILL_M:
                s += 1
            still = max(still, pts[e][0] - pts[s][0])
        approach = metres(pts[a][1], bottom) - metres(pts[k][1], bottom)
        h = local_h(pts[k][0], day["offset"])
        gap = max((pts[e + 1][0] - pts[e][0] for e in range(a, k)), default=0)
        cycle = 2 * (pts[j][0] - pts[k][0]) + 120  # up and back, plus loading at each end
        off_map = metres(pts[j][1], lifts[li]["top"][:2]) > 150 or             (pts[j][2] - pts[k][2]) < 0.6 * (lifts[li]["top"][2] - lifts[li]["bottom"][2])
        if off_map:
            cls = "off the map"  # the ride doesn't follow the mapped lift: replaced, re-routed or mismatched
        elif lifts[li]["type"] in JIGBACK and w <= cycle:
            cls = "waiting for the car"
        elif w > QUEUE_MAX_S or (still >= STILL_S and LUNCH[0] <= h < LUNCH[1]):
            cls = "break"
        elif gap > GAP_S:
            cls = "gap"
        elif still >= STILL_S:
            cls = "ambiguous"
        else:
            cls = "queue"
        zs = sorted(lf["bottom"][2] for lf in lifts)
        waits.append({"lift_id": lifts[li]["id"], "t_wait": pts[a][0], "t_board": pts[k][0], "t_top": pts[j][0],
                      "z_bottom": pts[k][2], "z_top": pts[j][2], "domain_id": dom,
                      "z_rank": sum(z < lifts[li]["bottom"][2] for z in zs) / max(1, len(zs) - 1),
                      "date": day["date"], "domain": day["domain"], "lift": lifts[li]["name"],
                      "type": lifts[li]["type"], "hour": h, "wait": w, "still": still, "approach": approach, "gap": gap,
                      # does the ride follow the mapped lift? (a replaced or re-routed lift won't)
                      "top_miss": metres(pts[j][1], lifts[li]["top"][:2]),
                      "gain_ratio": (pts[j][2] - pts[k][2]) / max(1, lifts[li]["top"][2] - lifts[li]["bottom"][2]),
                      "board_ll": pts[k][1], "ride_min": (pts[j][0] - pts[k][0]) / 60,
                      # distance to the bottom station through the wait, one value a minute
                      "trace": [round(metres(pts[e][1], bottom)) for e in range(a, k + 1)
                                if e == a or pts[e][0] - pts[a][0] >= 60 * len([1 for _ in range(0)])][::max(1, (k - a) // 40)],
                      "points": k - a, "class": cls, "source": day["source"]})
        in_wait.update(range(a, k))
        prev_end = j + 1
    # Time budget.
    on_ride = set()
    for k, j, _ in rides:
        on_ride.update(range(k, j))
    budget = defaultdict(float)
    i = 0
    while i < len(pts) - 1:
        if i in on_ride or i in in_wait:
            budget["riding" if i in on_ride else "waiting at lifts"] += pts[i + 1][0] - pts[i][0]
            i += 1
            continue
        j = i
        while j + 1 < len(pts) and j + 1 not in on_ride and j + 1 not in in_wait \
                and metres(pts[i][1], pts[j + 1][1]) < BREAK_M:
            j += 1
        if pts[j][0] - pts[i][0] >= BREAK_S:
            budget["breaks"] += pts[j][0] - pts[i][0]
            i = j
            continue
        dt = pts[i + 1][0] - pts[i][0]
        sp = metres(pts[i][1], pts[i + 1][1]) / max(dt, 1)
        budget["skiing" if sp >= 0.7 else "short stops"] += dt
        i += 1
    budgets.append({"date": day["date"], "domain": day["domain"], "domain_id": dom, "rides": len(rides),
                    "first": pts[0][0], "last": pts[-1][0], "offset": day["offset"], **budget})
    print(f"{day['date']} {day['domain']}: {len(rides)} rides")

# --- Stats -------------------------------------------------------------------------------------------------------
q = [w["wait"] / 60 for w in waits if w["class"] == "queue"]
allw = [w["wait"] / 60 for w in waits]
stats = {
    "Boardings found": len(waits),
    "Classed as queue": f"{len(q)} ({round(100 * len(q) / len(waits))}%)",
    "Car / ambiguous / gap / break / off map": " / ".join(str(sum(w["class"] == c for w in waits))
                                                for c in ("waiting for the car", "ambiguous", "gap", "break", "off the map")),
    "Queue wait, median": f"{statistics.median(q):.1f} min",
    "Queue wait, 90th percentile": f"{sorted(q)[int(0.9 * len(q))]:.1f} min",
    "Share of queues under 2 min": f"{round(100 * sum(x < 2 for x in q) / len(q))}%",
}
print(stats)
for w in sorted((w for w in waits if w["class"] != "break"), key=lambda w: -w["wait"])[:20]:
    print(f"{w['date']} {int(w['hour']):02d}:{int(w['hour'] % 1 * 60):02d} {w['domain'][:20]:20} {w['lift'][:26]:26} {str(w['type']):12} "
          f"wait {w['wait'] / 60:5.1f}  still {w['still'] / 60:4.1f}  gap {w['gap'] / 60:4.1f}  pts {w['points']:3}  {w['class']}")
for w in sorted((w for w in waits if w["class"] == "break"), key=lambda w: -w["wait"]):
    print(f"BREAK {w['date']} {int(w['hour']):02d}:{int(w['hour'] % 1 * 60):02d} {w['lift'][:26]:26} wait {w['wait'] / 60:5.1f} still {w['still'] / 60:4.1f}")

# --- Page --------------------------------------------------------------------------------------------------------
CLASSES = [("queue", "var(--s1)"), ("waiting for the car", "var(--s4)"), ("ambiguous", "var(--s2)"),
           ("gap", "var(--s5)"), ("break", "var(--s3)"), ("off the map", "var(--s6)")]
BUDGET = [("riding", "var(--s1)"), ("waiting at lifts", "var(--s2)"), ("skiing", "var(--s3)"),
          ("short stops", "var(--s4)"), ("breaks", "var(--s5)")]


def legend(items):
    return "".join(f'<span class="key"><i style="background:{c}"></i>{escape(n)}</span>' for n, c in items)


def histogram():
    W, H, L, B, T = 760, 260, 48, 36, 12
    bins = list(range(0, 31))  # one-minute bins, the last is 30+
    counts = {c: [0] * len(bins) for c, _ in CLASSES}
    for w in waits:
        counts[w["class"]][min(int(w["wait"] // 60), 30)] += 1
    top = max(sum(counts[c][b] for c, _ in CLASSES) for b in bins)
    bw = (W - L - 10) / len(bins)
    sy = lambda v: H - B - v / top * (H - B - T)  # noqa: E731
    g = []
    for v in range(0, top + 1, max(1, top // 5)):
        g.append(f'<line x1="{L}" x2="{W - 10}" y1="{sy(v):.1f}" y2="{sy(v):.1f}" class="grid"/>'
                 f'<text x="{L - 6}" y="{sy(v) + 4:.1f}" text-anchor="end">{v}</text>')
    for b in bins:
        base = 0
        for c, col in CLASSES:
            n = counts[c][b]
            if n:
                y0, y1 = sy(base), sy(base + n)
                g.append(f'<rect x="{L + b * bw + 1:.1f}" y="{y1:.1f}" width="{bw - 2:.1f}" height="{y0 - y1 - 1:.1f}" '
                         f'rx="2" fill="{col}"><title>{b if b < 30 else "30+"}–{b + 1} min: {n} {c}</title></rect>')
                base += n
        if b % 5 == 0:
            g.append(f'<text x="{L + b * bw + bw / 2:.1f}" y="{H - B + 16}" text-anchor="middle">'
                     f'{b if b < 30 else "30+"}</text>')
    g.append(f'<text x="{(W + L) / 2}" y="{H - 4}" text-anchor="middle">minutes from reaching the lift bottom to '
             f'boarding</text>')
    return f'<svg viewBox="0 0 {W} {H}" width="100%">{"".join(g)}</svg>'


def scatter():
    W, H, L, B, T = 760, 300, 48, 36, 12
    x0, x1 = 8.5, 17.5
    ymax = 35
    sx = lambda h: L + (h - x0) / (x1 - x0) * (W - L - 10)  # noqa: E731
    sy = lambda m: H - B - min(m, ymax) / ymax * (H - B - T)  # noqa: E731
    g = []
    for m in range(0, ymax + 1, 5):
        g.append(f'<line x1="{L}" x2="{W - 10}" y1="{sy(m):.1f}" y2="{sy(m):.1f}" class="grid"/>'
                 f'<text x="{L - 6}" y="{sy(m) + 4:.1f}" text-anchor="end">{m}{"+" if m == ymax else ""}</text>')
    for h in range(9, 18):
        g.append(f'<text x="{sx(h):.1f}" y="{H - B + 16}" text-anchor="middle">{h:02d}:00</text>')
    g.append(f'<rect x="{sx(LUNCH[0]):.1f}" y="{T}" width="{sx(LUNCH[1]) - sx(LUNCH[0]):.1f}" height="{H - B - T}" '
             f'class="band"><title>lunch window used by the classifier</title></rect>')
    for c, col in CLASSES:
        for w in waits:
            if w["class"] == c:
                g.append(f'<circle cx="{sx(w["hour"]):.1f}" cy="{sy(w["wait"] / 60):.1f}" r="4.5" fill="{col}" '
                         f'class="dot"><title>{escape(w["lift"])} ({escape(w["domain"])}), {w["date"]} '
                         f'{int(w["hour"]):02d}:{int(w["hour"] % 1 * 60):02d}: {w["wait"] / 60:.1f} min, {c}</title>'
                         f'</circle>')
    g.append(f'<text x="{(W + L) / 2}" y="{H - 4}" text-anchor="middle">time of boarding (local)</text>')
    return f'<svg viewBox="0 0 {W} {H}" width="100%">{"".join(g)}</svg>'


def budget_bars():
    W, L, R = 760, 200, 10
    rows = [b for b in budgets]
    bh, gap = 16, 6
    H = len(rows) * (bh + gap) + 30
    tmax = max(sum(r.get(k, 0) for k, _ in BUDGET) for r in rows) / 3600
    sx = lambda h: L + h / tmax * (W - L - R)  # noqa: E731
    g = []
    for h in range(0, int(tmax) + 1):
        g.append(f'<line x1="{sx(h):.1f}" x2="{sx(h):.1f}" y1="0" y2="{H - 24}" class="grid"/>'
                 f'<text x="{sx(h):.1f}" y="{H - 8}" text-anchor="middle">{h} h</text>')
    for n, r in enumerate(rows):
        y = n * (bh + gap)
        g.append(f'<text x="{L - 8}" y="{y + 12}" text-anchor="end">{r["date"]} {escape(r["domain"][:16])}</text>')
        x = 0.0
        for k, col in BUDGET:
            v = r.get(k, 0) / 3600
            if v > 0:
                g.append(f'<rect x="{sx(x) + 1:.1f}" y="{y}" width="{max(sx(x + v) - sx(x) - 2, 0.5):.1f}" '
                         f'height="{bh}" rx="2" fill="{col}"><title>{r["date"]}: {k} {v * 60:.0f} min</title></rect>')
            x += v
    return f'<svg viewBox="0 0 {W} {H}" width="100%">{"".join(g)}</svg>'


def by_lift():
    per = defaultdict(list)
    for w in waits:
        if w["class"] == "queue":
            per[(w["domain"], w["lift"])].append(w["wait"] / 60)
    rows = sorted(((k, v) for k, v in per.items() if len(v) >= 3), key=lambda kv: -statistics.median(kv[1]))
    body = "".join(f"<tr><td>{escape(d)}</td><td>{escape(n)}</td><td class=num>{len(v)}</td>"
                   f"<td class=num>{statistics.median(v):.1f}</td><td class=num>{max(v):.1f}</td></tr>"
                   for (d, n), v in rows)
    return ("<table><thead><tr><th>Domain</th><th>Lift</th><th class=num>Boardings</th><th class=num>Median wait, "
            f"min</th><th class=num>Longest, min</th></tr></thead><tbody>{body}</tbody></table>")


def by_type():
    per = defaultdict(list)
    for w in waits:
        if w["class"] == "queue":
            per[w["type"]].append(w["wait"] / 60)
    body = "".join(f"<tr><td>{escape(str(t))}</td><td class=num>{len(v)}</td><td class=num>{statistics.median(v):.1f}</td>"
                   f"<td class=num>{sorted(v)[int(0.9 * len(v))]:.1f}</td></tr>"
                   for t, v in sorted(per.items(), key=lambda kv: -len(kv[1])))
    return ("<table><thead><tr><th>Lift type</th><th class=num>Boardings</th><th class=num>Median wait, min</th>"
            f"<th class=num>90th percentile, min</th></tr></thead><tbody>{body}</tbody></table>")


def top20():
    rows = sorted((w for w in waits if w["class"] != "break"), key=lambda w: -w["wait"])[:20]
    body = "".join(
        f"<tr><td>{w['date']}</td><td>{int(w['hour']):02d}:{int(w['hour'] % 1 * 60):02d}</td>"
        f"<td>{escape(w['domain'])}</td><td>{escape(w['lift'])}</td><td>{escape(str(w['type']))}</td>"
        f"<td class=num>{w['wait'] / 60:.1f}</td>"
        f"<td class=num>{w['still'] / 60:.1f}</td><td class=num>{w['approach']:.0f}</td>"
        f"<td class=num>{w['points']}</td><td class=num>{w['gap'] / 60:.1f}</td><td>{w['class']}</td></tr>" for w in rows)
    return ("<table><thead><tr><th>Date</th><th>Boarded</th><th>Domain</th><th>Lift</th><th>Type</th>"
            "<th class=num>Wait, min</th><th class=num>Longest still spell, min</th><th class=num>Moved towards lift, m</th>"
            "<th class=num>GPS points</th><th class=num>Longest gap, min</th><th>Class</th></tr></thead>"
            f"<tbody>{body}</tbody></table>")


def breaks_table():
    rows = sorted((w for w in waits if w["class"] == "break"), key=lambda w: -w["wait"])
    body = "".join(
        f"<tr><td>{w['date']}</td><td>{int(w['hour']):02d}:{int(w['hour'] % 1 * 60):02d}</td>"
        f"<td>{escape(w['domain'])}</td><td>{escape(w['lift'])}</td><td class=num>{w['wait'] / 60:.1f}</td>"
        f"<td class=num>{w['still'] / 60:.1f}</td></tr>" for w in rows)
    return ("<table><thead><tr><th>Date</th><th>Boarded</th><th>Domain</th><th>Lift</th><th class=num>Wait, min</th>"
            f"<th class=num>Longest still spell, min</th></tr></thead><tbody>{body}</tbody></table>")


tiles = "".join(f'<div class="tile"><div class="v">{escape(str(v))}</div><div class="l">{escape(k)}</div></div>'
                for k, v in stats.items())
domains_seen = sorted({d.get("domain", "?") for d in days})
page = f"""<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Lift waits from tracks</title><style>
:root{{color-scheme:light;--bg:#fcfcfb;--ink:#0b0b0b;--ink2:#52514e;--rule:#e4e3df;--band:#f1f0ec;
--s1:#2a78d6;--s2:#eb6834;--s3:#1baf7a;--s4:#eda100;--s5:#e87ba4;--s6:#6250d6}}
@media (prefers-color-scheme:dark){{:root{{color-scheme:dark;--bg:#1a1a19;--ink:#f0efec;--ink2:#c3c2b7;--rule:#363633;
--band:#242422;--s1:#3987e5;--s2:#d95926;--s3:#199e70;--s4:#c98500;--s5:#d55181;--s6:#9085e9}}}}
body{{margin:0;background:var(--bg);color:var(--ink);font:14px/1.45 system-ui,sans-serif}}
.wrap{{max-width:900px;margin:0 auto;padding:20px 16px}} h1{{font-size:21px;margin:0 0 6px}}
h2{{font-size:16px;margin:30px 0 4px}} p{{color:var(--ink2);margin:0 0 10px}}
svg text{{fill:var(--ink2);font-size:11px}} .grid{{stroke:var(--rule)}} .band{{fill:var(--band)}}
.dot{{stroke:var(--bg);stroke-width:1.5;fill-opacity:.85}} .dot:hover{{r:7}}
.key{{display:inline-flex;align-items:center;gap:6px;margin-right:14px;font-size:12px;color:var(--ink2)}}
.key i{{width:11px;height:11px;border-radius:3px;display:inline-block}}
.tiles{{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:10px;margin:14px 0}}
.tile{{border:1px solid var(--rule);border-radius:8px;padding:10px 12px}} .tile .v{{font-size:20px;font-weight:600}}
.tile .l{{font-size:12px;color:var(--ink2)}}
.scroll{{overflow-x:auto}} table{{border-collapse:collapse;font-size:13px;width:100%}}
th,td{{text-align:left;padding:5px 8px;border-bottom:1px solid var(--rule);white-space:nowrap}}
th{{color:var(--ink2);font-weight:600}} .num{{text-align:right;font-variant-numeric:tabular-nums}}
</style></head><body><div class="wrap">
<h1>Lift waits from your tracks</h1>
<p>{len(days)} tracked days ({", ".join(escape(d) for d in domains_seen)}). A wait is the time from first coming
within {ZONE_M} m of a lift's bottom station to starting up it, so it includes loading. Exploratory: the thresholds
are guesses, set out below.</p>
<div class="tiles">{tiles}</div>
<h2>How long waits were</h2><p>Every boarding, by wait. One-minute bins; the last holds 30 minutes and over.</p>
<div>{legend(CLASSES)}</div>{histogram()}
<h2>Waits through the day</h2><p>The shaded band is the lunch window the classifier uses. Waits over 35 minutes sit
on the top line. Hover for the lift.</p><div>{legend(CLASSES)}</div>{scatter()}
<h2>Where the day went</h2><p>Each tracked day, start to end of the recording.</p>
<div>{legend(BUDGET)}</div>{budget_bars()}
<h2>Top 20 waits (all but breaks)</h2><p>Check these against memory. A queue creeps towards the lift; a long
still spell suggests waiting for someone or a break.</p><div class="scroll">{top20()}</div>
<h2>Waits by lift type</h2><p>Cable cars and funiculars run on a timetable, so even with no queue the
wait averages about half the interval between departures.</p><div class="scroll">{by_type()}</div>
<h2>Lifts with three or more queued boardings</h2><div class="scroll">{by_lift()}</div>
<h2>Classed as breaks</h2><p>Over 25 minutes, or a still spell of 8 minutes or more in the lunch window.</p>
<div class="scroll">{breaks_table()}</div>
<h2>Classification rules</h2><p>Waiting for the car: a cable car or funicular, up to one cycle (twice the ride
plus two minutes). Break: over 25 minutes, or a spell of 8 minutes or more within 20 m between 11:30 and 14:30. Gap:
the recording stops for over 2 minutes, so the wait can't be read. Ambiguous: such a still spell at other times.
Off the map: the ride ends over 150 m from the mapped lift's top or climbs under 60% of it, so the lift was
probably replaced or re-routed since the track was recorded. Queue: the rest. On a lift: within {ON_LIFT_M} m of its line, moving at {MOVING_MS} m/s or more, climbing {RIDE_GAIN_M} m or
more.</p>
</div></body></html>"""
OUT.write_text(page, "utf-8")
OUT.with_name("waits.json").write_text(json.dumps(waits), "utf-8")
OUT.with_name("budgets.json").write_text(json.dumps(budgets), "utf-8")
print(f"wrote {OUT}")
