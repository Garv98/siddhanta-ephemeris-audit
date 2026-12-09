"""RQ1 fidelity: our engine vs the `panchanga` port of Pancanga 3.14 (Yano & Fushimi).

Note: the port's get_true_long uses the Sun's mean longitude for Mars/Jupiter/Saturn
(a porting bug), so superior planets are NOT validated against it.
"""
import numpy as np
import pytest

pytest.importorskip("panchanga")
from panchanga import astronomy as O  # noqa: E402

from classical import model as M  # noqa: E402
from classical.panchanga import elements  # noqa: E402
from classical.true_ import true_longitude  # noqa: E402

SS = M.load("surya")
A = np.random.default_rng(42).uniform(1.3e6, 1.88e6, 1000)   # ≈ 500–2050 CE
MEAN_SUN = np.array([O.get_mean_long(a, 4320000) for a in A])


def angdiff(x, y):
    return np.abs((np.asarray(x) - np.asarray(y) + 180.0) % 360.0 - 180.0)


ORACLE = {
    "sun": np.array([O.get_true_solar_longitude(a) for a in A]),
    "moon": np.array([O.get_true_lunar_longitude(a) % 360 for a in A]),
    "mercury": np.array([O.get_true_long(a, m, "mercury") for a, m in zip(A, MEAN_SUN)]),
    "venus": np.array([O.get_true_long(a, m, "venus") for a, m in zip(A, MEAN_SUN)]),
}


@pytest.mark.parametrize("body", list(ORACLE))
def test_pancanga_mode_matches_oracle(body):
    assert angdiff(true_longitude(body, A, SS, "pancanga"), ORACLE[body]).max() < 1e-9


def test_tithi_matches_oracle():
    tithi_oracle = np.floor(((ORACLE["moon"] - ORACLE["sun"]) % 360) / 12).astype(int) + 1
    assert (elements(A, SS, "pancanga")["tithi"] == tithi_oracle).all()


@pytest.mark.parametrize("body,limit", [("sun", 0.05), ("moon", 0.05),
                                        ("mercury", 0.6), ("venus", 0.6)])
def test_faithful_vs_pancanga_interpretation_gap(body, limit):
    """Effect of pulsating epicycles + R-sine table + moving apsides (reported in paper)."""
    gap = angdiff(true_longitude(body, A, SS, "faithful"), true_longitude(body, A, SS, "pancanga"))
    assert gap.max() < limit


# ---- Superior planets: patched oracle -------------------------------------------------------------
# The port's ONLY defect for Mars/Jupiter/Saturn is `planet_mean_position = get_mean_long(a, 4320000)`
# (the mean Sun). Pancanga 3.14 uses the planet's own mean longitude there; the śīghrocca of a superior
# planet is the mean Sun, which the port already does correctly. We rebuild get_true_long from the
# port's own building blocks (its mean-motion routine, equation tables, apogees and step order),
# changing only that line, and check our `pancanga` mode against it.
SUPERIOR_REVS = {"mars": 2296832, "jupiter": 364220, "saturn": 146568}
SUPERIOR_APOGEE = {"mars": 130 + 2 / 60, "jupiter": 171 + 18 / 60, "saturn": 236 + 37 / 60}


def patched_true_long(a: float, planet: str) -> float:
    mean_pl = O.get_mean_long(a, SUPERIOR_REVS[planet])            # the corrected line
    sighrocca = O.get_mean_long(a, 4320000)                          # mean Sun, as in the port
    ap = SUPERIOR_APOGEE[planet]
    e1 = O.get_sighra_equation(sighrocca - mean_pl, planet)
    m1 = mean_pl + e1 / 2
    e2 = O.get_manda_equation(m1 - ap, planet)
    m2 = m1 - e2 / 2
    e3 = O.get_manda_equation(m2 - ap, planet)
    m3 = mean_pl - e3
    return (m3 + O.get_sighra_equation(sighrocca - m3, planet)) % 360


@pytest.mark.parametrize("body", list(SUPERIOR_REVS))
def test_superior_planets_match_patched_oracle(body):
    want = np.array([patched_true_long(a, body) for a in A])
    got = true_longitude(body, A, SS, "pancanga")
    assert angdiff(got, want).max() < 1e-9, angdiff(got, want).max()


def test_port_bug_is_real():
    # Guard: if a future port release fixes the bug, this fails and the note above should be updated.
    buggy = np.array([O.get_true_long(a, m, "mars") for a, m in zip(A[:50], MEAN_SUN[:50])])
    good = np.array([patched_true_long(a, "mars") for a in A[:50]])
    assert angdiff(buggy, good).max() > 1.0
