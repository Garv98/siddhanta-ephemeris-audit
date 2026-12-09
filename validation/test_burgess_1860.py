"""Fidelity against Burgess's own worked example (Burgess & Whitney 1860, notes to i.53 and ii.39–45).

Burgess computes, by hand, for 1 January 1860:
  * the civil days elapsed since creation (p. 34): 714,404,108,573;
  * mean places at midnight, Ujjayinī (table under i.53, scan p. 44 of the archive.org PDF);
  * true places at the midnight preceding 1 Jan 1860 at Washington (ii.45 table "Results of the
    Fourth Process", Sun/Moon under ii.39), i.e. 0.4245 day after Ujjain midnight — the interval
    implied by his own meridian corrections (+25′6″ on the Sun, +1°44′14″ on Mercury's śīghrocca).

He rounds to whole arc-seconds for mean places and to whole arc-minutes, step by step, for true
places, so tolerances are 2″ and 1.5′ respectively. Mercury and Venus mean places are their
śīghroccas (the planet's own mean place equals the mean Sun).
"""
import numpy as np
import pytest

from classical import model as M
from classical.ahargana import civil_ahargana
from classical.mean import mean_longitude
from classical.true_ import true_longitude

SS = M.load("surya")
JD_1860 = 2400410.5                     # 1 Jan 1860, 0h; civil_ahargana counts Ujjain civil days


def dms(s, d, m, sec=0.0):
    return s * 30 + d + m / 60 + sec / 3600


def angdiff(a, b):
    return abs((a - b + 180.0) % 360.0 - 180.0)


def test_days_since_creation():
    a = int(civil_ahargana(JD_1860, SS))
    assert a == 1_811_945
    before_kali = SS.raw["motion_years_before_kali"] * SS.civil_days / SS.mahayuga_years
    # Burgess builds his total from elapsed solar years + intercalary months − omitted lunar days and
    # gets 714,404,108,573; the direct product 452.75 MY × 1,577,917,828 + 1,811,945 is 714,404,108,572.
    # A one-day difference in the grand total is a rounding convention: his mean places (below) match
    # ours to < 2″ at A = 1,811,945, and a one-day shift would move the Moon by 13°.
    assert abs(round(before_kali + a) - 714_404_108_573) <= 1


MEAN = {"sun": dms(8, 17, 48, 7), "moon": dms(11, 15, 23, 24), "moon_apogee": dms(10, 9, 42, 26),
        "moon_node": dms(9, 24, 26, 4), "mercury_sighra": dms(4, 15, 13, 8), "venus_sighra": dms(10, 21, 8, 59),
        "mars": dms(5, 24, 17, 36), "jupiter": dms(2, 26, 0, 7), "saturn": dms(3, 20, 11, 12)}


@pytest.mark.parametrize("body", list(MEAN))
def test_mean_places_ujjain_midnight(body):
    got = float(mean_longitude(body, 1_811_945.0, SS)) % 360
    assert angdiff(got, MEAN[body]) * 3600 < 2.0, (body, got, MEAN[body])


TRUE = {"sun": dms(8, 18, 15), "moon": dms(11, 17, 39), "mercury": dms(7, 24, 51), "venus": dms(9, 14, 35),
        "mars": dms(6, 18, 45), "jupiter": dms(3, 4, 11), "saturn": dms(4, 1, 2)}


@pytest.mark.parametrize("body", list(TRUE))
def test_true_places_washington_midnight(body):
    got = float(true_longitude(body, 1_811_945.0 + 0.4245, SS, "faithful")) % 360
    assert angdiff(got, TRUE[body]) * 60 < 1.5, (body, got, TRUE[body])
