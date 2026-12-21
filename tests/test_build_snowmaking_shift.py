from collections import Counter

import build_stats as bs

FIT = {"intercept": 0, "slope": 0.5, "hours_min": 1000, "hours_max": 2000}


def km(hist):
    return round(sum(hist.values()), 3)


def test_domain_s_from_hours():
    hours = {"a": {"hours": 1500}, "cold": {"hours": 500}}
    assert bs.domain_s("a", 3.0, hours, FIT) == 750
    assert bs.domain_s("cold", 3.0, hours, FIT) == 500  # held to hours_min
    assert bs.domain_s("missing", 3.0, hours, FIT) is None
    assert bs.domain_s("a", 0, hours, FIT) is None  # no mapped snowmaking: no S
    assert bs.domain_s("a", 3.0, None, FIT) is None


# Two runs of 1 km each at 1000-1100 m: grade 0 gunned, grade 1 not. f_sun 1, so the equivalent view moves them by A.
ROWS = [(0, Counter({1000: 1000}), 1.0, True), (1, Counter({1000: 1000}), 1.0, False)]


def test_hist_sm_moves_only_flagged_runs_up_by_s():
    f = bs.sm_fields(ROWS, 300, 0)
    assert f["ss"] == 300
    assert f["hist_sm"] == {"1000": 1.0, "1300": 1.0}
    assert km(f["hist_sm"]) == 2.0


def test_hist_eq_sm_shifts_by_both():
    f = bs.sm_fields(ROWS, 300, 200)  # gunned: -200 + 300 = 100 m up; ungunned: 200 m down
    assert f["hist_eq_sm"] == {"800": 1.0, "1100": 1.0}


def test_split_band_and_grade_totals():
    f = bs.sm_fields(ROWS, 350, 0)
    assert f["hist_sm"] == {"1000": 1.0, "1300": 0.5, "1400": 0.5}
    assert f["gh_sm"] == {"0": {"1300": 0.5, "1400": 0.5}, "1": {"1000": 1.0}}
    by_band = Counter()
    for series in f["gh_sm"].values():
        by_band.update(series)
    assert {z: round(v, 3) for z, v in by_band.items()} == f["hist_sm"]


def test_snowmaking_block():
    cannons = {"fetched": "2026-12-01", "count": 12000}
    assert bs.snowmaking_block(None, None, False) == {}
    assert "shift" not in bs.snowmaking_block(cannons, None, False)["snowmaking"]
    assert "shift" not in bs.snowmaking_block(cannons, {"fetched": "x"}, False)["snowmaking"]  # no domain got S
    assert bs.snowmaking_block(cannons, {"fetched": "2026-12-20"}, True)["snowmaking"]["shift"]["hours_fetched"] == \
        "2026-12-20"
