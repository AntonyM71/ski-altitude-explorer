"""The aspect-shift fit from Météo-France's snow model (snow_aspect.py, decision 020)."""
import gzip
import math
from datetime import date

import pytest

import snow_aspect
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


def test_download_leaves_no_partial_file(tmp_path, monkeypatch):
    class Broken:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self, *a):
            raise ConnectionResetError("dropped")

    monkeypatch.setattr(snow_aspect.urllib.request, "urlopen", lambda *a, **k: Broken())
    with pytest.raises(ConnectionResetError):
        snow_aspect.download(tmp_path, [2020], date(2026, 12, 5))
    assert list(tmp_path.iterdir()) == []


def test_check_line_accepts_a_sensible_fit():
    assert snow_aspect.check_line(49, 0.164, 1054, 2676) is None


def test_check_line_refuses_implausible_fits():
    assert "A from" in snow_aspect.check_line(49, -0.1, 1054, 2676)  # falls with altitude, below 150 m at the top
    assert "A from" in snow_aspect.check_line(600, 0.5, 1054, 2676)  # over 700 m
    assert "A from" in snow_aspect.check_line(-200, 0.1, 1054, 2676)  # under 150 m at the bottom
