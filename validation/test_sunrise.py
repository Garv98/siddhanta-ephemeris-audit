"""Sunrise per the Sūrya Siddhānta's own rules (classical/sunrise.py) vs DE441 sunrise."""
import numpy as np
import pytest

from classical import model as M
from classical.ahargana import ahargana_to_jd_ut, jd_ut_to_ahargana
from classical.sunrise import cara_degrees, sunrise_ahargana
from modern.reference import DATA

SS, AR = M.load("surya"), M.load("aryabhata")
LON, LAT = 75.7683, 23.1765


def _rise_lmt_hours(model, jd_local_midnight):
    jd_ut = jd_local_midnight - LON / 360
    a = sunrise_ahargana(jd_ut_to_ahargana(jd_ut, model, LON), model, LAT)
    return (float(ahargana_to_jd_ut(a, model, LON)) - jd_ut) * 24


@pytest.mark.parametrize("model", [SS, AR], ids=["ss", "ar"])
def test_summer_sunrise_earlier_than_winter(model):
    june, dec = _rise_lmt_hours(model, 2451716.5), _rise_lmt_hours(model, 2451899.5)   # 2000-06-21, 2000-12-21
    assert june < 5.6 and dec > 6.4          # Ujjain: ~±0.7 h of cara at the solstices


def test_cara_sign_and_size_at_solstice():
    a = jd_ut_to_ahargana(2451716.5, SS, LON)
    c = float(cara_degrees(a, SS, LAT))
    assert 9 < c < 12                          # arcsin(tan 23.18° · tan 24°) ≈ 10.9°


@pytest.mark.skipif(not (DATA / "de441_1969_2510.bsp").exists(), reason="DE441 excerpt not downloaded")
def test_ss_sunrise_within_text_limits_of_modern():
    from analysis.sunrise_audit import build
    df = build(2000, 2001)
    err_min = (df.ss_rise_ut - df.ref_rise_ut) * 1440
    # The text omits the obliquity part of the equation of time (≤ ~10 min) — nothing larger.
    assert np.abs(err_min).max() < 15 and abs(np.median(err_min)) < 2
