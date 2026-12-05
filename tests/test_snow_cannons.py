"""Fetching OpenStreetMap's snow guns (snow_cannons.py, decision 021)."""
import io
import json
import urllib.error

import snow_cannons
from snow_cannons import main, points

DOC = {"elements": [
    {"type": "node", "id": 1, "lat": 44.9, "lon": 6.55},
    {"type": "way", "id": 2, "center": {"lat": 44.91, "lon": 6.56}},
    {"type": "relation", "id": 3, "center": {"lat": 44.92, "lon": 6.5712345678}},
    {"type": "way", "id": 4},  # no centre: skipped
]}


def test_points_from_nodes_and_centres():
    assert points(DOC) == [[6.55, 44.9], [6.56, 44.91], [6.571235, 44.92]]


def test_too_few_points_refused_without_writing(tmp_path, monkeypatch):
    monkeypatch.setattr(snow_cannons, "fetch", lambda: DOC)
    out = tmp_path / "snow_cannons.json"
    assert main(["--out", str(out)]) == 1
    assert not out.exists()


def test_enough_points_written(tmp_path, monkeypatch):
    monkeypatch.setattr(snow_cannons, "MIN_CANNONS", 3)
    monkeypatch.setattr(snow_cannons, "fetch", lambda: DOC)
    out = tmp_path / "snow_cannons.json"
    assert main(["--out", str(out)]) == 0
    doc = json.loads(out.read_text(encoding="utf-8"))
    assert doc["count"] == 3 and len(doc["points"]) == 3 and doc["fetched"] and "OpenStreetMap" in doc["source"]
    assert [p.name for p in tmp_path.iterdir()] == ["snow_cannons.json"]


def test_fetch_retries_a_busy_server(monkeypatch):
    calls, waits = [], []

    def urlopen(req, timeout):
        calls.append(req.full_url)
        if len(calls) < 3:  # the main server and the mirror are both at capacity on the first round
            raise urllib.error.HTTPError(req.full_url, 502, "at capacity", {}, io.BytesIO(b"# 502 Gateway Timeout"))
        return io.BytesIO(json.dumps(DOC).encode())

    monkeypatch.setattr(snow_cannons.urllib.request, "urlopen", urlopen)
    assert snow_cannons.fetch(sleep=waits.append) == DOC
    assert len(calls) == 3 and waits == [30]


def test_fetch_retries_an_unparsable_body(monkeypatch):
    bodies = [b"<html>runtime error</html>", json.dumps(DOC).encode()]
    monkeypatch.setattr(snow_cannons.urllib.request, "urlopen", lambda req, timeout: io.BytesIO(bodies.pop(0)))
    assert snow_cannons.fetch(sleep=lambda s: None) == DOC
