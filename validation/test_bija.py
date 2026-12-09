"""The bīja-corrected Sūrya Siddhānta (Burgess & Whitney 1860, note to i.29-34 and i.67)."""
import numpy as np
import pytest

from classical import model as M
from classical.mean import mean_longitude

SS, BIJA = M.load("surya"), M.load("surya_bija")
CORR = {"mercury_sighra": -16, "venus_sighra": -12, "jupiter": -8, "saturn": 12,
        "moon_apogee": -4, "moon_node": 4}


def dms(s, d, m, sec=0.0):
    return s * 30 + d + m / 60 + sec / 3600


def angdiff(a, b):
    return abs((a - b + 180.0) % 360.0 - 180.0)


def test_bija_revolutions_match_burgess_table():
    # "Mean Motions of the Planets as corrected by the bīja" (scan p. 20)
    want = {"mercury_sighra": 17_937_044, "venus_sighra": 7_022_364, "jupiter": 364_212,
            "saturn": 146_580, "moon_apogee": 488_199, "moon_node": 232_242,
            "sun": 4_320_000, "moon": 57_753_336, "mars": 2_296_832}
    for body, revs in want.items():
        assert BIJA.revolutions(body) == revs, body


def test_unrevised_text_untouched():
    for body in CORR:
        assert SS.revolutions(body) == BIJA.revolutions(body) - CORR[body]
    assert BIJA.is_surya and SS.is_surya and not M.load("aryabhata").is_surya


@pytest.mark.parametrize("body", list(CORR))
def test_corrections_divisible_by_four_leave_kali_epoch_unchanged(body):
    assert CORR[body] % 4 == 0
    assert angdiff(float(mean_longitude(body, 0.0, SS)), float(mean_longitude(body, 0.0, BIJA))) < 1e-9


# Burgess's bīja mean places, 1 Jan 1860 midnight Ujjain, A = 1,811,945 (note to i.67, "with bīja")
BIJA_1860 = {"mercury_sighra": dms(4, 8, 36, 16), "venus_sighra": dms(10, 16, 11, 22),
             "jupiter": dms(2, 22, 41, 41), "saturn": dms(3, 25, 8, 50),
             "moon_apogee": dms(10, 8, 3, 13), "moon_node": dms(9, 22, 46, 51)}


@pytest.mark.parametrize("body", list(BIJA_1860))
def test_bija_mean_places_1860(body):
    got = float(mean_longitude(body, 1_811_945.0, BIJA)) % 360
    assert angdiff(got, BIJA_1860[body]) * 3600 < 2.0, (body, got, BIJA_1860[body])


def test_bija_is_linear_in_time_from_kali():
    a = np.array([1e5, 1e6, 1.8e6])
    for body, d in CORR.items():
        shift = (mean_longitude(body, a, BIJA) - mean_longitude(body, a, SS) + 180) % 360 - 180
        sign = -1 if body == "moon_node" else 1
        assert np.allclose(shift, sign * d * 360 * a / SS.civil_days, atol=1e-6), body
