import numpy as np
import pytest

from classical import model as M
from classical.ahargana import ahargana_to_jd_ut, civil_ahargana, jd_ut_to_ahargana
from classical.mean import (kalpa_mean_longitude, mean_longitude, period_days,
                            synodic_month_days)

SS = M.load("surya")
AR = M.load("aryabhata")


def test_ahargana_tabulated_value():
    # 1 Jan 2024 (local midnight JD 2460310.5) → 1,871,845 (Wikipedia "Kali ahargana")
    assert civil_ahargana(2460310.5) == 1_871_845


def test_ahargana_roundtrip():
    jd = np.array([2_000_000.25, 2_460_650.0])
    assert np.allclose(ahargana_to_jd_ut(jd_ut_to_ahargana(jd, SS), SS), jd)


def test_ss_sidereal_year():
    assert period_days("sun", SS) == pytest.approx(365.258756, abs=1e-6)


@pytest.mark.parametrize("m", [SS, AR], ids=["surya", "aryabhata"])
def test_synodic_month_close_to_modern(m):
    assert synodic_month_days(m) == pytest.approx(29.530589, abs=2e-5)


def test_ss_mean_planets_zero_at_kali():
    for body in ["sun", "moon", "mars", "mercury_sighra", "jupiter", "venus_sighra", "saturn"]:
        lon = float(mean_longitude(body, 0.0, SS))
        assert min(lon, 360 - lon) < 1e-9, body


@pytest.mark.parametrize("m", [SS, AR], ids=["surya", "aryabhata"])
def test_moon_apogee_node_at_kali(m):
    # SS: 452.75 mahāyugas × revs leaves apogee at 90°, node at 180° — same as Āryabhaṭa
    assert float(mean_longitude("moon_apogee", 0.0, m)) == pytest.approx(90.0, abs=1e-6)
    assert float(mean_longitude("moon_node", 0.0, m)) == pytest.approx(180.0, abs=1e-6)


def test_ss_sun_apogee_at_kali():
    # Known SS value ≈ 77°7'
    assert float(kalpa_mean_longitude(387, 0.0, SS)) == pytest.approx(77.12, abs=0.05)
