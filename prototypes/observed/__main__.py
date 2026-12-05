"""Read every tracked ski day found in a folder, write them in one format, and print each day's KPIs.

    python -m prototypes.observed [--in data/slopes_data] [--out data/observed]

Writes <out>/sessions.json (every session from every source, tracks included) and <out>/days.json (one KPI row per
day). Both hold personal location data: they stay under data/, which git ignores.
"""

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

from .days import days
from .kpis import measure
from .sources import sessions

COLUMNS = [("date", 10), ("source", 20), ("place", 16), ("first", 5), ("last", 5), ("active_h", 6), ("breaks_min", 6),
           ("lunch", 9), ("lift_rides", 5), ("rides_per_h", 5), ("descent_m", 6), ("vertical_per_h", 6), ("runs", 4)]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--in", dest="folder", type=Path, default=Path("data/slopes_data"))
    ap.add_argument("--out", type=Path, default=Path("data/observed"))
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")  # the lunch column's ′ on a Windows console

    found = list(sessions(args.folder))
    for src in sorted({s.source for s in found}):
        print(f"{src}: {sum(s.source == src for s in found)} sessions")
    rows = [measure(d) for d in days(found)]

    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "sessions.json").write_text(json.dumps([asdict(s) for s in found], separators=(",", ":")), "utf-8")
    (args.out / "days.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False), "utf-8")

    print(" ".join(name[:w].ljust(w) for name, w in COLUMNS))
    for r in rows:
        print(" ".join(("" if r[name] is None else str(r[name]))[:w].ljust(w) for name, w in COLUMNS))
    print(f"wrote {args.out / 'sessions.json'} and {args.out / 'days.json'}")


if __name__ == "__main__":
    main()
