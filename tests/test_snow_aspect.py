"""The aspect-shift fit from Météo-France's snow model (snow_aspect.py, decision 020)."""
import gzip
import math
from datetime import date

import pytest

from snow_aspect import fit_a, fit_line, main, snow_line, winters


def test_snow_line_interpolates():
    assert snow_line({1200: 0, 1500: 20, 1800: 40, 2100: 80}) == 1650


def test_snow_line_none_when_top_band_bare():
    assert snow_line({1500: 50, 1800: 10}) is None


def test_fit_a_recovers_a_cosine():
    shifts = {asp: 400 * (1 - math.cos(math.radians(asp))) / 2 for asp in range(45, 360, 45)}
    assert fit_a(shifts) == pytest.approx(400)


def test_fit_line_exact():
    a, b, r = fit_line([(1000, 200), (2000, 400), (1500, 300)])
    assert (a, b, r) == pytest.approx((0, 0.2, 1))


def test_winters_only_complete_ones():
    assert winters(date(2026, 12, 5)) == [2022, 2023, 2024, 2025, 2026]
    assert winters(date(2026, 4, 30)) == [2021, 2022, 2023, 2024, 2025]


def test_fit_refuses_too_few_winters(tmp_path):
    header = b"num_massif;dat;altitude;exposition;pente;neigetot;equivalent_eau;ecoulement\n"
    (tmp_path / "n2026.csv.gz").write_bytes(gzip.compress(header))
    out = tmp_path / "snow_aspect.json"
    out.write_text('{"slope": 0.18}')
    assert main(["--data", str(tmp_path), "--out", str(out), "--no-download"]) == 1
    assert out.read_text() == '{"slope": 0.18}'
