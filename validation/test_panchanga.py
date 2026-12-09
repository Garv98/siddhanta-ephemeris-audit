import numpy as np
import pytest

from classical import model as M
from classical.panchanga import (NAK, elements, elongation, karana_name, nakshatra_end,
                                 tithi_end)
from classical.true_ import true_moon

SS = M.load("surya")


def test_vara_1_jan_2024_is_monday():
    assert int(elements(np.array([1_871_845.0]), SS)["vara"][0]) == 1  # 0 = Ravi (Sunday)


def test_karana_names():
    assert karana_name(0) == "Kiṃstughna"
    assert karana_name(1) == "Bava"
    assert karana_name(56) == "Viṣṭi"
    assert karana_name(59) == "Nāga"


@pytest.mark.parametrize("a0", [1_500_000.3, 1_871_845.0, 1_700_123.7])
def test_tithi_end_on_boundary(a0):
    t = tithi_end(a0, SS)
    assert t > a0
    e = float(elongation(t, SS))
    assert min(e % 12, 12 - e % 12) < 1e-6


def test_tithi_lengths_plausible():
    a, lengths = 1_871_845.0, []
    for _ in range(60):
        nxt = tithi_end(a + 1e-6, SS)
        lengths.append(nxt - a)
        a = nxt
    lengths = np.array(lengths[1:])
    assert 0.8 < lengths.min() and lengths.max() < 1.15
    assert lengths.mean() == pytest.approx(29.530589 / 30, abs=0.01)


def test_nakshatra_end_on_boundary():
    t = nakshatra_end(1_871_845.0, SS)
    m = float(true_moon(t, SS))
    assert min(m % NAK, NAK - m % NAK) < 1e-6
