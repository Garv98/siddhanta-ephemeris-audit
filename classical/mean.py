"""Mean (madhyama) longitudes from the ahargaṇa.

mean_longitude = frac(epoch_revs + revs_per_mahayuga * A / civil_days_per_mahayuga) * 360

For the Sūrya Siddhānta the mean planets are all at 0° at the Kali epoch, because
452.75 mahāyugas of motion elapse before Kali and every revolution count is
divisible by 4. Apsides and nodes move per *kalpa*, so their epoch positions are
not zero (e.g. the Sun's apogee ≈ 77°).
"""
from __future__ import annotations

import numpy as np

from .model import TextModel


def _frac(x):
    return x - np.floor(x)


def _epoch_turns(revs: int, model: TextModel, per: int = 1) -> float:
    """Exact fractional turns elapsed before Kali (integer arithmetic, no float loss).

    `per` = mahāyugas per revolution-count unit (1 for per-mahāyuga, kalpa size for per-kalpa).
    """
    years = model.raw.get("motion_years_before_kali", 0)
    denom = model.mahayuga_years * per
    return (revs * years % denom) / denom


def mean_longitude(body: str, ahargana, model: TextModel) -> np.ndarray:
    """Sidereal mean longitude in degrees [0, 360) of a body moving per mahāyuga."""
    a = np.asarray(ahargana, dtype=float)
    revs = model.revolutions(body)
    sign = -1.0 if model.is_retrograde(body) else 1.0
    epoch_deg = model.raw.get("epoch_longitude_deg", {}).get(body, 0.0)
    # Texts that count motion from creation (SS): add revolutions elapsed before Kali.
    turns = sign * (_epoch_turns(revs, model) + revs * a / model.civil_days) + epoch_deg / 360.0
    return _frac(turns) * 360.0


def kalpa_mean_longitude(revs_per_kalpa: int, ahargana, model: TextModel,
                         retrograde: bool = False) -> np.ndarray:
    """Mean longitude of a slowly moving apsis or node (revolutions per kalpa), SS only."""
    kalpa_mys = model.raw["kalpa_mahayugas"]
    a = np.asarray(ahargana, dtype=float)
    turns = (_epoch_turns(revs_per_kalpa, model, per=kalpa_mys)
             + revs_per_kalpa * a / (model.civil_days * kalpa_mys))
    return _frac(-turns if retrograde else turns) * 360.0


def mean_elongation(ahargana, model: TextModel) -> np.ndarray:
    """Moon − Sun mean elongation in degrees (frame-free)."""
    return _frac((mean_longitude("moon", ahargana, model)
                  - mean_longitude("sun", ahargana, model)) / 360.0) * 360.0


def period_days(body: str, model: TextModel) -> float:
    return model.civil_days / model.revolutions(body)


def synodic_month_days(model: TextModel) -> float:
    return model.civil_days / (model.revolutions("moon") - model.revolutions("sun"))
