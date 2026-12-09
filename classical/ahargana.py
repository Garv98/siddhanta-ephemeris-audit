"""Ahargaṇa: days elapsed since the Kali epoch.

Convention: the ahargaṇa is counted in local mean time on the text's prime meridian
(Ujjain, ≈75.77° E). For a Julian Day in UT:

    jd_local = jd_ut + lon_deg / 360
    ahargana = jd_local - epoch_jd_local

so an integer ahargaṇa falls at local midnight (ārdharātrika) for SS.
"""
from __future__ import annotations

import numpy as np

from .model import TextModel


def jd_ut_to_ahargana(jd_ut, model: TextModel, lon_deg: float | None = None):
    lon = model.meridian_lon if lon_deg is None else lon_deg
    return np.asarray(jd_ut, dtype=float) + lon / 360.0 - model.epoch_jd_local


def ahargana_to_jd_ut(ahargana, model: TextModel, lon_deg: float | None = None):
    lon = model.meridian_lon if lon_deg is None else lon_deg
    return np.asarray(ahargana, dtype=float) + model.epoch_jd_local - lon / 360.0


def civil_ahargana(jd_local_midnight, model: TextModel | None = None) -> np.ndarray:
    """Integer day count for a calendar date given as JD of its local midnight (x.5).

    Uses the model's epoch (SS midnight 588465.5 by default); for a sunrise-epoch text
    the count is floored so the day changes at that text's day start.
    Matches the common tabulated convention, e.g. 1 Jan 2024 → 1,871,845.
    """
    epoch = 588465.5 if model is None else model.epoch_jd_local
    return np.floor(np.asarray(jd_local_midnight, dtype=float) - epoch + 1e-9).astype(np.int64)
