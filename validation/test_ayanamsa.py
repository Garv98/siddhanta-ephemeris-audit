import pytest

from classical import model as M
from classical.ayanamsa import ss_ayanamsa

SS = M.load("surya")
DAYS_PER_YEAR = SS.civil_days / SS.mahayuga_years


def test_zero_at_kali_and_499ce():
    assert float(ss_ayanamsa(0.0, SS)) == pytest.approx(0.0, abs=1e-9)
    assert float(ss_ayanamsa(3600 * DAYS_PER_YEAR, SS)) == pytest.approx(0.0, abs=1e-6)


def test_rate_after_499_is_54_arcsec_per_year():
    a = 3600 * DAYS_PER_YEAR
    rate = float(ss_ayanamsa(a + 100 * DAYS_PER_YEAR, SS) - ss_ayanamsa(a, SS)) / 100 * 3600
    assert rate == pytest.approx(54.0, abs=0.01)


def test_bounded_27():
    import numpy as np
    vals = ss_ayanamsa(np.linspace(0, 4e6, 10000), SS)
    assert abs(vals).max() <= 27.0 + 1e-9
