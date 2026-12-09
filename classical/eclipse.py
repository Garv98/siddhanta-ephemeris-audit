"""Lunar eclipse prediction, Sūrya Siddhānta ch. IV (Burgess 1860, verified 2026-12-06).

IV.1   diameters (yojanas): Sun 6500, Moon 480; Earth 1600 (I.59)
IV.2   corrected diameter = diameter × true daily motion / mean daily motion
       (Sun additionally × Sun revs / Moon revs, to reduce to the Moon's orbit)
IV.3   ÷ 15 → arc-minutes
IV.4-5 sūci = 1600 × Moon true/mean motion;
       shadow = sūci − (Sun corrected − 1600) × 480 / 6500   (yojanas, then ÷ 15)
I.68, II.57  Moon latitude = 270′ × sin(Moon − node) (mean node, retrograde)
IV.10-11  obscured = ½(Moon + shadow) − |latitude|; > 0 eclipse; > Moon diameter total
IV.16  middle of eclipse = true end of the full-moon tithi (opposition of true longitudes)

The Āryabhaṭīya is run through the SAME geometry (SS diameters and 270′ inclination are
BORROWED; documented in docs/analysis_protocol.md) with its own positions and node.
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import brentq

from . import sine_table as st
from .mean import mean_longitude
from .model import TextModel
from .panchanga import elongation
from .true_ import true_moon, true_sun

D_SUN, D_MOON, D_EARTH = 6500.0, 480.0, 1600.0
MAX_LAT_MIN = 270.0


def _daily(fn, a, model):
    return np.mod(fn(a + 0.5, model) - fn(a - 0.5, model), 360.0) * 60.0   # arc-min / day


def _mean_daily(body, model):
    return 360.0 * 60.0 * model.revolutions(body) / model.civil_days


def opposition_near(a_guess: float, model: TextModel) -> float:
    """Ahargaṇa of true opposition (elongation = 180°) within ±2 days of a_guess."""
    def f(a):
        return (float(elongation(a, model)) - 180.0 + 180.0) % 360.0 - 180.0
    return brentq(f, a_guess - 2.0, a_guess + 2.0, xtol=1e-8)


def lunar_eclipse_at(a_opp: float, model: TextModel) -> dict:
    sun_t, moon_t = _daily(true_sun, a_opp, model), _daily(true_moon, a_opp, model)
    sun_m, moon_m = _mean_daily("sun", model), _mean_daily("moon", model)
    moon_d = D_MOON * moon_t / moon_m / 15.0
    sun_corr = D_SUN * sun_t / sun_m
    suci = D_EARTH * moon_t / moon_m
    shadow_d = (suci - (sun_corr - D_EARTH) * D_MOON / D_SUN) / 15.0
    node = float(mean_longitude("moon_node", a_opp, model))
    lat = MAX_LAT_MIN * float(st.rsin(float(true_moon(a_opp, model)) - node)) / st.R
    obscured = 0.5 * (moon_d + shadow_d) - abs(lat)
    kind = "T" if obscured > moon_d else ("P" if obscured > 0 else "N")
    return {"ahargana": a_opp, "moon_diam_min": moon_d, "shadow_diam_min": shadow_d,
            "latitude_min": lat, "obscured_min": obscured, "kind": kind}


def oppositions(a_start: float, a_end: float, model: TextModel) -> np.ndarray:
    syn = model.civil_days / (model.revolutions("moon") - model.revolutions("sun"))
    e0 = float(elongation(a_start, model))
    first = a_start + ((180.0 - e0) % 360.0) / 360.0 * syn
    guesses = np.arange(first, a_end, syn)
    return np.array([opposition_near(g, model) for g in guesses])
