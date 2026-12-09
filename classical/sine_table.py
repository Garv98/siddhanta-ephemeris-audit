"""Sūrya Siddhānta R-sine table (SS II.15-27): 24 R-sines at 3°45' steps, R = 3438′.

`rsin` / `arc_rsin` interpolate linearly in the table (the textual procedure);
`sin_exact` / `arcsin_exact` are the modern-function equivalents used in
"pancanga" compatibility mode.
"""
from __future__ import annotations

import numpy as np

R = 3438.0
STEP = 3.75
TABLE = np.array([225, 449, 671, 890, 1105, 1315, 1520, 1719, 1910, 2093, 2267, 2431,
                  2585, 2728, 2859, 2978, 3084, 3177, 3256, 3321, 3372, 3409, 3431, 3438],
                 dtype=float)
_XP = np.arange(0, 90.0 + STEP / 2, STEP)          # 0 … 90
_FP = np.concatenate([[0.0], TABLE])                # 0 … 3438


def rsin(theta_deg):
    """R-sine (in arc-minutes, R = 3438) of any angle via table interpolation."""
    t = np.mod(np.asarray(theta_deg, dtype=float), 360.0)
    sign = np.where(t < 180.0, 1.0, -1.0)
    f = np.mod(t, 180.0)
    f = np.where(f > 90.0, 180.0 - f, f)
    return sign * np.interp(f, _XP, _FP)


def rcos(theta_deg):
    return rsin(np.asarray(theta_deg, dtype=float) + 90.0)


def arc_rsin(x):
    """Inverse of rsin, result in [-90, 90] degrees."""
    x = np.asarray(x, dtype=float)
    return np.sign(x) * np.interp(np.minimum(np.abs(x), R), _FP, _XP)


def sin_exact(theta_deg):
    return R * np.sin(np.radians(theta_deg))


def cos_exact(theta_deg):
    return R * np.cos(np.radians(theta_deg))


def arcsin_exact(x):
    return np.degrees(np.arcsin(np.clip(np.asarray(x, dtype=float) / R, -1.0, 1.0)))
