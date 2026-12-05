"""Aspect fractions, per-domain A and shifted altitude bins in the build (build_stats.py, decision 020)."""
from collections import Counter

import pytest

from build_stats import a_for, area_fraction, aspect_fraction, run_fraction, shift_bins

CFG = {"intercept": 45, "slope": 0.18, "alt_min": 1055, "alt_max": 2676}


def test_fraction_by_aspect():
    assert aspect_fraction(0, 1, 45) == pytest.approx(0)  # downhill to the north: a north face
    assert aspect_fraction(1, 0, 45) == pytest.approx(0.5)  # east
    assert aspect_fraction(0, -1, 45) == pytest.approx(1)  # south


def test_fraction_southern_hemisphere():
    assert aspect_fraction(0, -1, -43) == pytest.approx(0)
    assert aspect_fraction(0, 1, -43) == pytest.approx(1)


def test_run_fraction_flat():
    assert run_fraction([[[6.0, 45.0, 2000], [6.001, 45.0, 2000]]]) == 0.5


def test_run_fraction_no_elevations():
    assert run_fraction([[[6.0, 45.0, None], [6.0, 44.999, None]]]) == 0.5


def test_run_fraction_south_facing_run():
    assert run_fraction([[[6.0, 45.001, 2100], [6.0, 45.0, 2000]]]) == pytest.approx(1)


def test_area_fraction_high_to_low():
    assert area_fraction([[[6.0, 45.001, 2100], [6.001, 45.0005, 2050], [6.0, 45.0, 2000]]]) == pytest.approx(1)


def test_a_for_clamps():
    assert a_for(2000, CFG) == pytest.approx(405)
    assert a_for(300, CFG) == pytest.approx(45 + 0.18 * 1055)
    assert a_for(3500, CFG) == pytest.approx(45 + 0.18 * 2676)


def test_shift_bins():
    assert shift_bins(Counter({2000: 100}), 0) == Counter({2000: 100})
    assert shift_bins(Counter({2000: 100}), 50) == Counter({1900: 50, 2000: 50})
    assert shift_bins(Counter({2000: 100}), 100) == Counter({1900: 100})
    assert sum(shift_bins(Counter({2000: 70, 2100: 30}), 237).values()) == pytest.approx(100)


def test_run_fraction_ignores_bad_elevations():
    # Descends due north; a bogus -9999 vertex off to the east must not bend the direction.
    assert run_fraction([[[6.0, 45.0, 2100], [6.002, 45.0005, -9999], [6.0, 45.001, 2000]]]) == pytest.approx(0)
