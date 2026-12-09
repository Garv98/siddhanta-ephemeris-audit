"""Pañcāṅga elements from classical true longitudes, with end-time root finding.

tithi    = ⌊(Moon − Sun) / 12°⌋ + 1            (1–30, frame-free)
karaṇa   = half-tithi index ⌊(Moon − Sun) / 6°⌋  (0–59, frame-free)
nakṣatra = ⌊Moon / 13°20′⌋ + 1                  (1–27, sidereal)
yoga     = ⌊(Sun + Moon) / 13°20′⌋ + 1          (1–27, sidereal)
vāra     = weekday from params `kali_weekday` (SS: Kali day 0 = Friday)
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import brentq

from .model import TextModel
from .true_ import true_moon, true_sun

NAK = 360.0 / 27.0
VARA = ["Ravi", "Soma", "Maṅgala", "Budha", "Guru", "Śukra", "Śani"]
_MOVABLE = ["Bava", "Bālava", "Kaulava", "Taitila", "Gara", "Vaṇija", "Viṣṭi"]


def karana_name(half_index: int) -> str:
    if half_index == 0:
        return "Kiṃstughna"
    if half_index >= 57:
        return ["Śakuni", "Catuṣpāda", "Nāga"][half_index - 57]
    return _MOVABLE[(half_index - 1) % 7]


def elongation(a, model: TextModel, mode="faithful"):
    return np.mod(true_moon(a, model, mode) - true_sun(a, model, mode), 360.0)


def yoga_sum(a, model: TextModel, mode="faithful"):
    return np.mod(true_moon(a, model, mode) + true_sun(a, model, mode), 360.0)


def elements(a, model: TextModel, mode="faithful") -> dict:
    sun, moon = true_sun(a, model, mode), true_moon(a, model, mode)
    e = np.mod(moon - sun, 360.0)
    return {
        "sun": sun, "moon": moon, "elongation": e,
        "tithi": np.floor(e / 12.0).astype(int) + 1,
        "karana_index": np.floor(e / 6.0).astype(int),
        "nakshatra": np.floor(moon / NAK).astype(int) + 1,
        "yoga": np.floor(np.mod(sun + moon, 360.0) / NAK).astype(int) + 1,
        "vara": np.mod(np.floor(a).astype(np.int64) + model.raw.get("kali_weekday", 5), 7),
    }


def next_boundary(angle_fn, a0: float, step_deg: float, max_days: float = 3.0) -> float:
    """Ahargaṇa at which angle_fn (increasing, mod 360) next crosses a multiple of step_deg."""
    start = float(angle_fn(a0))
    target = (np.floor(start / step_deg) + 1) * step_deg

    def f(a):
        d = float(angle_fn(a)) - start
        return np.mod(d, 360.0) - (target - start)

    lo, hi = a0, a0 + 0.25
    while f(hi) < 0:
        lo, hi = hi, hi + 0.25
        if hi - a0 > max_days:
            raise RuntimeError("no boundary found")
    return brentq(f, lo, hi, xtol=1e-9)


def tithi_end(a0: float, model: TextModel, mode="faithful") -> float:
    return next_boundary(lambda a: elongation(a, model, mode), a0, 12.0)


def nakshatra_end(a0: float, model: TextModel, mode="faithful") -> float:
    return next_boundary(lambda a: true_moon(a, model, mode), a0, NAK, max_days=2.0)


def yoga_end(a0: float, model: TextModel, mode="faithful") -> float:
    return next_boundary(lambda a: yoga_sum(a, model, mode), a0, NAK, max_days=2.0)
