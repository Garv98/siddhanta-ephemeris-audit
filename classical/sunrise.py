"""Sunrise as the Sūrya Siddhānta computes it (Burgess ii.46, ii.57–63; iii.9–12).

The text's apparent sunrise on a civil day at a place on the Ujjain meridian is

    mean midnight  (the ahargaṇa boundary)
  + bhujāntara     (Sun's equation of centre as time: apparent − mean midnight; ii.46)
  + 6 h            (quarter day)
  − cara           (ascensional difference; ii.61: sunrise is earlier by cara when the Sun is north)

with cara from sin(cara) = tan φ · tan δ and sin δ = sin 24° · sin(λ_sun + ayanāṃśa) (ii.28, iii.9–12).
What the text does NOT include, and modern sunrise does: the obliquity part of the equation of
time (udayāntara, a later addition), the Sun's semidiameter and refraction are both conventionally
omitted (disc centre on the true horizon), and the Sun's motion during the cara interval.
The same rules are applied to the Āryabhaṭīya with its own true Sun (Ā.B. uses 24° obliquity too).

Exact trigonometry is used for the cara step (the R-sine table would change cara by < 0.1 min).
"""
from __future__ import annotations

import numpy as np

from .ayanamsa import ss_ayanamsa
from .mean import mean_longitude
from .model import TextModel
from .true_ import _cycles, apogee, manda_equation, true_longitude

OBLIQUITY = 24.0


def sun_equation(ahargana, model: TextModel, mode: str = "faithful") -> np.ndarray:
    """True − mean Sun (degrees) at the given ahargaṇa."""
    a = np.asarray(ahargana, dtype=float)
    m = mean_longitude("sun", a, model)
    return -manda_equation(m - apogee("sun", a, model, mode), _cycles("manda", "sun", model, mode), mode)


def cara_degrees(ahargana, model: TextModel, lat_deg: float, mode: str = "faithful") -> np.ndarray:
    """Ascensional difference (degrees of hour angle); positive when the Sun is north."""
    # SS adds its trepidation ayanāṃśa (iii.9–12); the Āryabhaṭīya has no precession theory, so its
    # declination is taken from its own (fixed-zodiac) longitude directly.
    ayan = ss_ayanamsa(ahargana, model) if model.is_surya else 0.0
    lam = true_longitude("sun", ahargana, model, mode) + ayan
    sin_d = np.sin(np.radians(OBLIQUITY)) * np.sin(np.radians(lam))
    tan_d = sin_d / np.sqrt(1 - sin_d ** 2)
    return np.degrees(np.arcsin(np.clip(np.tan(np.radians(lat_deg)) * tan_d, -1, 1)))


def sunrise_ahargana(a_midnight, model: TextModel, lat_deg: float, mode: str = "faithful",
                     iterations: int = 2) -> np.ndarray:
    """Ahargaṇa of the text's apparent sunrise following the local MEAN midnight `a_midnight`.

    `a_midnight` must be the ahargaṇa (on this model's own scale, see classical/ahargana.py) of mean
    midnight on the Ujjain meridian; this works for both midnight-epoch (SS) and sunrise-epoch
    (Āryabhaṭīya) models because the offset is applied to the instant, not to the day count.
    """
    d = np.asarray(a_midnight, dtype=float)
    t = d + 0.25
    for _ in range(iterations):           # evaluate Sun-dependent terms at the sunrise itself
        t = d + 0.25 + sun_equation(t, model, mode) / 360.0 - cara_degrees(t, model, lat_deg, mode) / 360.0
    return t
