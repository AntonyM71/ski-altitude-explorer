"""Tracked ski sessions in one format, read from whatever is in a folder: Slopes exports (*.slopes), the Paradiski app's
database (PerformanceTracking.db) and Apple Health exports (export*.zip). The Les 3 Vallées app (SkiPlus.sqlite) keeps
no sessions on the phone, so it isn't read.
"""

import csv
import io
import re
import sqlite3
import xml.etree.ElementTree as ET
import zipfile
from collections.abc import Iterator
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

# A track point: (unix seconds UTC, latitude, longitude, altitude m, speed m/s or None).
Point = tuple[float, float, float, float, float | None]


@dataclass
class Session:
    source: str  # the app or device, e.g. "apple-health:watch"
    id: str  # unique within the source
    start: float  # unix seconds, UTC
    end: float
    utc_offset: int  # seconds: local time = UTC + this
    place: str | None = None  # the resort, as the source names it
    active_s: float | None = None  # the time the source counts as active, by its own definition
    descent_m: float | None = None  # vertical skied down
    downhill_m: float | None = None  # distance skied down
    distance_m: float | None = None  # all distance, lifts included, where the source gives it
    runs: int | None = None  # descents, as the source counts them
    max_speed_ms: float | None = None
    track: list[Point] = field(default_factory=list)


def sessions(folder: Path) -> Iterator[Session]:
    """Every session from every source found in the folder."""
    for f in sorted(folder.glob("*.slopes")):
        yield slopes(f)
    for f in folder.glob("PerformanceTracking.db"):
        yield from paradiski(f)
    for f in folder.glob("export*.zip"):
        yield from apple_health(f)


def parse_time(s: str) -> float:
    """'2022-01-17 09:57:42 +0100' (the format Slopes and Apple Health both use) -> unix seconds."""
    return datetime.strptime(s, "%Y-%m-%d %H:%M:%S %z").timestamp()


# --- Slopes: a zip of Metadata.xml (the day's totals) and GPS.csv (the smoothed track) ----------------------------
def slopes(path: Path) -> Session:
    with zipfile.ZipFile(path) as z:
        a = ET.fromstring(z.read("Metadata.xml"))
        if a.tag != "Activity":
            a = a.find(".//Activity")
        track: list[Point] = []
        for r in csv.reader(io.TextIOWrapper(z.open("GPS.csv"), encoding="utf-8")):
            # time, lat, lon, altitude, course, speed, horizontal and vertical accuracy; no header
            if len(r) >= 6:
                speed = float(r[5])
                track.append((float(r[0]), float(r[1]), float(r[2]), float(r[3]), speed if speed >= 0 else None))
    g = a.get
    return Session(
        source="slopes",
        id=g("identifier") or path.stem,
        start=parse_time(g("start")),
        end=parse_time(g("end")),
        utc_offset=round(float(g("timeZoneOffset") or 0) * 3600),
        place=g("locationName") or None,
        active_s=float(g("duration")) if g("duration") else None,
        descent_m=float(g("vertical")) if g("vertical") else None,
        downhill_m=float(g("distance")) if g("distance") else None,  # Slopes' distance is the runs' only
        runs=int(g("runCount")) if g("runCount") else None,
        max_speed_ms=float(g("topSpeed")) if g("topSpeed") else None,
        track=sorted(track),
    )


# --- The Paradiski resort app: session totals only, no track ------------------------------------------------------
PARADISKI_UTC_OFFSET = 3600  # ponytail: French resorts only and no zone recorded; winter time


def _text(b: bytes) -> str:
    try:
        return b.decode("utf-8")
    except UnicodeDecodeError:
        return b.decode("cp1252")


def paradiski(db: Path) -> Iterator[Session]:
    con = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True)
    con.text_factory = _text
    try:
        names = dict(con.execute("SELECT id, name FROM Station"))
        rows = con.execute(
            "SELECT timestamp, stationId, verticalDrop, distance, downhillDistance, maximumSpeed, downhillCount,"
            " duration FROM TrackingSession ORDER BY timestamp"
        ).fetchall()
    finally:
        con.close()
    for ts, station, vertical, distance, downhill, vmax, count, duration in rows:
        start = ts / 1000 if ts > 1e11 else ts  # milliseconds in the files seen so far
        yield Session(source="paradiski-app", id=str(ts), start=start, end=start + (duration or 0),
                      utc_offset=PARADISKI_UTC_OFFSET, place=(names.get(station) or "").strip() or None,
                      active_s=duration, descent_m=vertical, downhill_m=downhill, distance_m=distance, runs=count,
                      max_speed_ms=vmax)  # m/s: the app's own speed badges use m/s


# --- Apple Health's "Export All Health Data" zip: snow-sport workouts from export.xml, with their GPX routes --------
# export.xml holds every health record (often over 1 GB), so it is streamed and everything but snow workouts is dropped
# unread. Apps such as Slopes write their days into Health too; days.py picks one record per day.
SNOW = {"HKWorkoutActivityTypeDownhillSkiing", "HKWorkoutActivityTypeSnowboarding", "HKWorkoutActivityTypeSnowSports"}
UNITS = {"m": 1, "cm": 0.01, "km": 1000, "m/s": 1, "km/hr": 1 / 3.6, "min": 60, "s": 1, "hr": 3600}
# ponytail: Health names the zone (HKTimeZone) but this Python has no zone database; winter offsets for ski regions.
OFFSETS = {"Europe/Paris": 3600, "Europe/Andorra": 3600, "Europe/Zurich": 3600, "Europe/Rome": 3600,
           "Europe/Vienna": 3600, "Europe/Madrid": 3600, "Europe/Berlin": 3600, "Europe/London": 0}


def _quantity(value: str | None) -> float | None:
    """'3199.7 m' or '122532 cm' -> SI units."""
    if not value:
        return None
    num, _, unit = value.partition(" ")
    return float(num) * UNITS.get(unit, 1)


def _device(source_name: str) -> str:
    """The app or device, without the owner's name ('X's Apple Watch' -> 'watch')."""
    if "Watch" in source_name:
        return "watch"
    if "iPhone" in source_name:
        return "iphone"
    return re.sub(r"[^a-z0-9]+", "-", source_name.lower()).strip("-")


def apple_health(zip_path: Path) -> Iterator[Session]:
    with zipfile.ZipFile(zip_path) as z:
        xml_name = next(n for n in z.namelist() if n.endswith("export.xml"))
        base = xml_name.rsplit("/", 1)[0]
        depth = 0
        root = None
        for event, el in ET.iterparse(z.open(xml_name), events=("start", "end")):
            if event == "start":
                depth += 1
                root = root if root is not None else el
                continue
            depth -= 1
            if depth != 1:
                continue  # inside a record: wait for the record to end
            if el.tag == "Workout" and el.get("workoutActivityType") in SNOW:
                yield _workout(el, z, base)
            root.clear()  # keep memory flat across millions of records


def _workout(el: ET.Element, z: zipfile.ZipFile, base: str) -> Session:
    meta = {m.get("key"): m.get("value") for m in el.iter("MetadataEntry")}
    stats = {s.get("type"): s for s in el.iter("WorkoutStatistics")}
    downhill = stats.get("HKQuantityTypeIdentifierDistanceDownhillSnowSports")
    track: list[Point] = []
    for ref in el.iter("FileReference"):
        track += _gpx(z, base + ref.get("path"))
    duration = el.get("duration")
    device = _device(el.get("sourceName", ""))
    return Session(
        source=f"apple-health:{device}",
        id=meta.get("HKMetadataKeySyncIdentifier") or el.get("startDate"),
        start=parse_time(el.get("startDate")),
        end=parse_time(el.get("endDate")),
        utc_offset=OFFSETS.get(meta.get("HKTimeZone"), 0),
        place=None,  # Health doesn't name the resort; the track's position does
        active_s=float(duration) * UNITS.get(el.get("durationUnit", "min"), 60) if duration else None,
        # Slopes writes the descent. The Watch's own descent figure is a few hundred metres at most on full days, so it
        # is ignored; its ascent (recorded since about 2025) matches the day's lift vertical, which over a day out and
        # back equals the descent.
        descent_m=_quantity(meta.get("HKElevationAscended" if device == "watch" else "HKElevationDescended")),
        downhill_m=float(downhill.get("sum")) * UNITS.get(downhill.get("unit"), 1) if downhill is not None else None,
        runs=sum(1 for e in el.iter("WorkoutEvent") if e.get("type") == "HKWorkoutEventTypeSegment") or None,
        max_speed_ms=_quantity(meta.get("HKMaximumSpeed")),
        track=sorted(track),
    )


def _gpx(z: zipfile.ZipFile, name: str) -> list[Point]:
    if name not in z.namelist():
        return []
    out: list[Point] = []
    for _, el in ET.iterparse(z.open(name)):
        if not el.tag.endswith("trkpt"):
            continue
        vals = {c.tag.rsplit("}", 1)[-1]: c.text for c in el.iter()}
        if "time" in vals and "ele" in vals:
            t = parse_time(vals["time"].replace("T", " ").replace("Z", " +0000"))
            speed = float(vals["speed"]) if vals.get("speed") else None
            out.append((t, float(el.get("lat")), float(el.get("lon")), float(vals["ele"]), speed))
        el.clear()
    return out
