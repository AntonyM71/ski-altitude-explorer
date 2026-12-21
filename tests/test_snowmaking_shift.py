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
