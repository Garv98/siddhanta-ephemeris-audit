"""Regression tests for code-review findings (2026-12-05)."""
import numpy as np
import pandas as pd
import pytest

from analysis.errors import zero_crossings
from classical import model as M
from classical.ahargana import civil_ahargana
from classical.true_ import bhujantara, true_longitude

SS, AR = M.load("surya"), M.load("aryabhata")
A = np.linspace(1.4e6, 1.85e6, 400)


def test_pancanga_mode_rejects_non_surya():
    with pytest.raises(ValueError):
        true_longitude("mars", A, AR, "pancanga")


@pytest.mark.parametrize("body", ["mars", "jupiter", "saturn", "mercury", "venus"])
def test_aryabhata_procedure_differs_from_surya_order(body):
    """Same Āryabhaṭa constants, SS step order vs Āryabhaṭa step order → measurable gap."""
    ar_ss_order = M.TextModel("aryabhata", {**AR.raw, "planet_procedure": "surya"})
    gap = np.abs((true_longitude(body, A, AR) - true_longitude(body, A, ar_ss_order) + 180) % 360 - 180)
    assert gap.max() > 0.01


def test_unknown_procedure_raises():
    bad = M.TextModel("aryabhata", {**AR.raw, "planet_procedure": "nonsense"})
    with pytest.raises(ValueError):
        true_longitude("mars", A, bad)


def test_civil_ahargana_uses_model_epoch():
    assert civil_ahargana(2460310.5, SS) == 1_871_845
    assert civil_ahargana(2460310.5, AR) == 1_871_844   # sunrise epoch: day not yet begun


def test_bhujantara_small_and_bounded():
    # |daily motion × Sun eq / 360| ≤ 13.2°×2.2°/360 ≈ 0.08° for the Moon
    assert np.abs(bhujantara("moon", A, SS)).max() < 0.1
    assert np.abs(bhujantara("sun", A, SS)).max() < 0.01


def test_zero_crossings_synthetic():
    s = pd.Series(np.arange(500, 2500) * 0.001 - 1.088, index=np.arange(500, 2500))
    (z,) = zero_crossings(s, 95)
    assert z == pytest.approx(1088, abs=1)
