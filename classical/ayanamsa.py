"""Sūrya Siddhānta trepidation ayanāṃśa (SS III.9-12, Burgess).

The equinox librates: 600 revolutions per mahāyuga of an argument θ; the ayanāṃśa is
3/10 of the bhuja (arc folded into ±90°) of θ, so it oscillates ±27° with a 7200-yr period.
θ ≡ 0 at Kali (600 × 452.75 MY is an integer), so the ayanāṃśa is 0 at Kali and again at
θ = 180° ≈ 499 CE (Kali 3600), from where it grows — the conventional zero year.

Sign: positive after 499 CE (tropical = sidereal + ayanāṃśa), matching traditional usage.
STATUS: interpretation of sign/zero-point to be confirmed against Burgess III.9-12 notes.
"""
from __future__ import annotations

import numpy as np

from .model import TextModel

REVS_PER_MAHAYUGA = 600
AMPLITUDE = 27.0


def ss_ayanamsa(ahargana, model: TextModel):
    a = np.asarray(ahargana, dtype=float)
    theta = np.mod(REVS_PER_MAHAYUGA * a / model.civil_days, 1.0) * 360.0
    bhuja = np.degrees(np.arcsin(np.sin(np.radians(theta))))      # triangular fold to ±90°
    return -AMPLITUDE / 90.0 * bhuja
