"""Fetch every snow gun mapped in OpenStreetMap (man_made=snow_cannon) for the site's mapped snowmaking (decision 021).

One Overpass query, about 12,000 points worldwide. The build snaps them to runs (build_stats.py); this only fetches,
checks and writes them. A busy server is retried with backoff, and a result with too few points is refused, so a bad
fetch never replaces the last good file.

usage: uv run python snow_cannons.py [--out data/snow_cannons.json]
"""
import argparse
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).parent
SERVERS = ("https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter")
QUERY = '[out:json][timeout:180];nwr["man_made"="snow_cannon"];out center;'
WAITS = (30, 60, 120, 240)  # seconds before each further round over the servers
MIN_CANNONS = 5000  # about 12,000 were mapped in December 2026; far fewer means a broken fetch
SOURCE = "© OpenStreetMap contributors, ODbL (man_made=snow_cannon, via the Overpass API)"


def points(doc):
    """[[lon, lat], ...] to 6 decimal places: nodes by position, ways and relations by centre."""
    out = []
    for e in doc["elements"]:
        p = e if "lon" in e else e.get("center")
        if p:
            out.append([round(p["lon"], 6), round(p["lat"], 6)])
    return out


def fetch(sleep=time.sleep):
    """The Overpass response, trying each server in turn and waiting longer after each round that all fail."""
    body = urllib.parse.urlencode({"data": QUERY}).encode()
    last = None
    for wait in (0, *WAITS):
        if wait:
            print(f"all servers failed ({last}); retrying in {wait} s")
            sleep(wait)
        for url in SERVERS:
            req = urllib.request.Request(url, data=body, headers={"User-Agent": "ski-altitude-explorer"})
            try:
                with urllib.request.urlopen(req, timeout=240) as r:
                    return json.load(r)
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:  # busy servers answer 502/504
                last = f"{url}: {e}"
    raise RuntimeError(f"no server answered: {last}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default=str(ROOT / "data" / "snow_cannons.json"))
    out = Path(ap.parse_args(argv).out)
    pts = points(fetch())
    if len(pts) < MIN_CANNONS:
        print(f"only {len(pts)} snow guns (need {MIN_CANNONS}); {out} left as it was")
        return 1
    doc = {"fetched": date.today().isoformat(), "count": len(pts), "source": SOURCE, "points": pts}
    out.parent.mkdir(parents=True, exist_ok=True)
    part = out.with_suffix(".part")  # never leave a truncated file where the deploy expects a good one
    try:
        part.write_text(json.dumps(doc, separators=(",", ":")), encoding="utf-8")
        part.replace(out)
    finally:
        part.unlink(missing_ok=True)
    print(f"{len(pts)} snow guns written to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
