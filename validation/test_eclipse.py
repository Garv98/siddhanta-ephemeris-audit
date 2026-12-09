import pytest

from classical import model as M
from classical.ahargana import ahargana_to_jd_ut, jd_ut_to_ahargana
from classical.eclipse import lunar_eclipse_at, opposition_near, oppositions
from classical.panchanga import elongation

SS = M.load("surya")


def test_opposition_is_full_moon():
    a = opposition_near(float(jd_ut_to_ahargana(2451564.7, SS)), SS)
    assert float(elongation(a, SS)) == pytest.approx(180.0, abs=1e-6)


def test_2000_jan_21_eclipse_predicted_and_timed():
    # Canon: total lunar eclipse, greatest 2000-01-21 04:43 UT (JD 2451564.697)
    a = opposition_near(float(jd_ut_to_ahargana(2451564.7, SS)), SS)
    r = lunar_eclipse_at(a, SS)
    assert r["kind"] in ("P", "T")
    assert abs(float(ahargana_to_jd_ut(a, SS)) - 2451564.697) * 24 < 1.0


def test_diameters_plausible():
    a = opposition_near(float(jd_ut_to_ahargana(2451564.7, SS)), SS)
    r = lunar_eclipse_at(a, SS)
    assert 29 < r["moon_diam_min"] < 36
    assert 70 < r["shadow_diam_min"] < 95


def test_oppositions_spacing_one_synodic_month():
    import numpy as np
    opp = oppositions(1_871_000.0, 1_872_000.0, SS)
    gaps = np.diff(opp)
    assert 29.2 < gaps.min() and gaps.max() < 29.9
