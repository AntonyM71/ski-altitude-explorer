from datetime import datetime, timedelta

import snowmaking_shift as sm


def hours(start, end):
    """Open-Meteo style ISO hours from start up to (not including) end."""
    t, out = datetime.fromisoformat(start), []
    while t < datetime.fromisoformat(end):
        out.append(t.strftime("%Y-%m-%dT%H:%M"))
        t += timedelta(hours=1)
    return out


def test_fit_s_line():
    f = sm.fit_s([100, 200, 300, 400], [300, 500, 700, 900])  # S = 100 + 2 x hours exactly
    assert (round(f["intercept"]), round(f["slope"], 3), round(f["r"], 3), round(f["resid_sd"])) == (100, 2.0, 1.0, 0)
    assert (f["hours_min"], f["hours_max"]) == (100, 400)


def test_s_for_clamps():
    f = sm.fit_s([100, 200, 300, 400], [300, 500, 700, 900])
    assert sm.s_for(250, f) == 600
    assert sm.s_for(50, f) == 300  # below the fitted range: the range's edge, never extrapolated
    assert sm.s_for(1000, f) == 900


def test_wet_bulb_stull():
    assert abs(sm.wet_bulb_c(20, 50) - 13.7) < 0.1  # Stull 2011's worked example


def test_season_northern_straddles_year():
    assert sm.season_of(datetime(2000, 11, 15), 45) == 2000
    assert sm.season_of(datetime(2001, 2, 15), 45) == 2000
    assert sm.season_of(datetime(2001, 3, 15), 45) is None


def test_season_southern():
    assert sm.season_of(datetime(1999, 7, 15), -36) == 1999
    assert sm.season_of(datetime(1999, 1, 15), -36) is None


def test_cold_hours_counts_below_threshold():
    t = hours("2000-11-01", "2001-03-01")
    wb = [-3.0] * 100 + [0.0] * (len(t) - 100)
    assert sm.cold_hours(t, wb, 45) == (100.0, 1)


def test_cold_hours_skips_incomplete_season():
    t = hours("2000-11-01", "2001-03-01") + hours("2001-12-01", "2002-01-01")
    wb = [-3.0] * 100 + [0.0] * (len(t) - 100)
    assert sm.cold_hours(t, wb, 45) == (100.0, 1)


def test_cold_hours_null_hours():
    t = hours("2000-11-01", "2001-03-01")
    few = [None] * 10 + [-3.0] * 100 + [0.0] * (len(t) - 110)  # nulls skipped, season still complete
    assert sm.cold_hours(t, few, 45) == (100.0, 1)
    many = [None] * (len(t) // 10) + [-3.0] * (len(t) - len(t) // 10)  # 10% missing: incomplete
    assert sm.cold_hours(t, many, 45) == (0.0, 0)


# Cold hours per gunned domain (openspec/changes/snowmaking-shift, task 1)

TODAY = datetime(2026, 12, 21)


def area(i, smk=1.0, alt=1500, lat=45.0):
    return {"id": i, "lat": lat, "lon": 6.0, "median_alt": alt, "smk": smk}


def fake_fetch(cold=-3.0, fail_after=None):
    """A stub for fetch_hourly: every hour at wet-bulb `cold`; raises a 429 after `fail_after` calls."""
    calls = []

    def fetch(lat, lon, elevation, start, end):
        if fail_after is not None and len(calls) >= fail_after:
            raise sm.urllib.error.HTTPError("u", 429, "Too Many Requests", None, None)
        calls.append((lat, lon, elevation, start, end))
        t = hours(start, (datetime.fromisoformat(end) + timedelta(days=1)).isoformat())
        return {"hourly": {"time": t, "wet_bulb_temperature_2m": [cold] * len(t)}}

    fetch.calls = calls
    return fetch


def test_winters_north_and_south():
    assert sm.winters(TODAY, 45) == (2016, 2025)  # the 2025 season (Nov 2025-Feb 2026) is the latest complete one
    assert sm.winters(TODAY, -36) == (2017, 2026)  # May-Aug 2026 is complete by December


def test_needs_fetch():
    prev = {"hours": 1500, "alt": 1500, "seasons": [2014, 2023], "n": 10}
    assert sm.needs_fetch(None, 1500, 2025)
    assert not sm.needs_fetch(prev, 1500, 2025)
    assert not sm.needs_fetch(prev, 1600, 2026)  # 100 m and 3 years: still fine
    assert sm.needs_fetch(prev, 1500, 2027)  # seasons end more than STALE_YEARS before the latest
    assert sm.needs_fetch(prev, 1650, 2025)  # median altitude moved more than ALT_TOL_M


def test_domain_hours_selects_gunned_domains_new_first():
    areas = [area("stale"), area("new"), area("ungunned", smk=0), {"id": "nosmk", "lat": 45, "lon": 6,
                                                                    "median_alt": 1500}]
    prev = {"stale": {"hours": 1000, "alt": 1500, "seasons": [2010, 2019], "n": 10}}
    fetch = fake_fetch()
    out, remaining = sm.domain_hours(areas, prev, TODAY, fetch)
    assert set(out) == {"stale", "new"} and remaining == 0
    assert [c[2] for c in fetch.calls] == [1500, 1500] and len(fetch.calls) == 2
    assert out["new"]["seasons"] == [2016, 2025] and out["new"]["n"] == 10
    assert out["new"]["hours"] == 2885  # every hour cold: 120-day seasons, two with a 29 February


def test_domain_hours_reuses_fresh():
    prev = {"a": {"hours": 1234, "alt": 1500, "seasons": [2016, 2025], "n": 10}}
    fetch = fake_fetch()
    out, remaining = sm.domain_hours([area("a")], prev, TODAY, fetch)
    assert out == prev and remaining == 0 and not fetch.calls


def test_domain_hours_stops_on_rate_limit():
    prev = {"old": {"hours": 999, "alt": 1500, "seasons": [2010, 2019], "n": 10}}
    fetch = fake_fetch(fail_after=1)
    out, remaining = sm.domain_hours([area("n1"), area("n2"), area("old")], prev, TODAY, fetch)
    assert "n1" in out and "n2" not in out
    assert out["old"]["hours"] == 999  # not reached: the last published hours are kept
    assert remaining == 2


def test_domain_hours_leaves_out_no_complete_season():
    def empty(lat, lon, elevation, start, end):
        return {"hourly": {"time": [], "wet_bulb_temperature_2m": []}}
    out, remaining = sm.domain_hours([area("a")], {}, TODAY, empty)
    assert out == {} and remaining == 0


def test_domain_hours_stops_at_limit():
    prev = {"old": {"hours": 999, "alt": 1500, "seasons": [2010, 2019], "n": 10}}
    fetch = fake_fetch()
    out, remaining = sm.domain_hours([area("n1"), area("n2"), area("old")], prev, TODAY, fetch, limit=1)
    assert len(fetch.calls) == 1 and set(out) == {"n1", "old"} and out["old"]["hours"] == 999 and remaining == 2


def test_domain_hours_stops_on_network_error():
    prev = {"old": {"hours": 999, "alt": 1500, "seasons": [2010, 2019], "n": 10}}
    for err in (TimeoutError("handshake timed out"), sm.urllib.error.URLError("handshake timed out")):
        ok = fake_fetch()

        def fetch(*a, ok=ok, err=err):
            if ok.calls:
                raise err
            return ok(*a)

        out, remaining = sm.domain_hours([area("n1"), area("n2"), area("old")], prev, TODAY, fetch)
        assert "n1" in out and "n2" not in out and out["old"]["hours"] == 999 and remaining == 2


def test_domain_hours_raises_other_http_errors():
    def fetch(*a):
        raise sm.urllib.error.HTTPError("u", 400, "Bad Request", None, None)

    try:
        sm.domain_hours([area("n1")], {}, TODAY, fetch)
    except sm.urllib.error.HTTPError as e:
        assert e.code == 400
    else:
        raise AssertionError("a 400 is a bug in the request, not a reason to stop politely")
