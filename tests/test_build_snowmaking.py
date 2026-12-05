"""Mapped snowmaking in the build: guns snapped to runs and coverage along them (build_stats.py, decision 021)."""
import math

import pytest

from build_stats import REACH_M, coverage, gun_grid, snap_guns, snow_fields

LAT = 45.0
M_LON = 1 / (111_320 * math.cos(math.radians(LAT)))  # degrees of longitude per metre east
M_LAT = 1 / 110_540  # degrees of latitude per metre north


def at(east, north=0.0, z=2000):
    return [6.0 + east * M_LON, LAT + north * M_LAT, z]


RUN = [[at(0), at(500), at(1000)]]  # 1 km, due east


def test_evenly_spaced_guns_cover_the_whole_run():
    assert coverage(list(range(75, 1000, 150)), 1000) == pytest.approx(1)


def test_one_gun_mid_way_down_a_1km_run():
    assert coverage([500], 1000) == pytest.approx(2 * REACH_M / 1000)  # 15%: not covered


def test_overlapping_stretches_count_once():
    assert coverage([500, 510], 1000) == pytest.approx((2 * REACH_M + 10) / 1000)


def test_a_gun_at_the_end_is_clipped_to_the_run():
    assert coverage([0], 1000) == pytest.approx(REACH_M / 1000)
    assert coverage([], 1000) == 0


def test_a_gun_beside_the_run_counts_where_it_stands():
    pts = [at(400, 30)[:2]]
    length, guns = snap_guns(RUN, pts, gun_grid(pts))
    assert length == pytest.approx(1000, abs=1)
    assert guns[0] == pytest.approx(400, abs=1)


def test_a_gun_too_far_away_counts_for_nothing():
    pts = [at(400, 50)[:2]]
    assert snap_guns(RUN, pts, gun_grid(pts))[1] == {}


def test_a_gun_between_two_runs_counts_for_both():
    pts = [at(400, 20)[:2]]
    other = [[at(0, 40), at(1000, 40)]]
    grid = gun_grid(pts)
    assert 0 in snap_guns(RUN, pts, grid)[1] and 0 in snap_guns(other, pts, grid)[1]


def test_chainage_continues_across_a_run_in_pieces():
    pts = [at(700, 10)[:2]]
    length, guns = snap_guns([[at(0), at(500)], [at(500), at(1000)]], pts, gun_grid(pts))
    assert length == pytest.approx(1000, abs=1) and guns[0] == pytest.approx(700, abs=1)


def test_a_domain_counts_each_gun_once():
    runs = [({1, 2}, 1.0, True), ({2, 3}, 0.5, False), (set(), 2.0, False)]
    assert snow_fields(runs) == {"smk": 1.0, "sg": 3}
