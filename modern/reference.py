"""JPL DE441 reference positions via Skyfield.

- Kernels: two excerpts cut from NAIF de441_part-1/2.bsp (see data/README.md).
- Longitudes: apparent geocentric, true ecliptic & equinox of date (tropical).
- Time: UT → TT with Skyfield's ΔT (Morrison–Stephenson–Hohenkerk splines).
- Ayanāṃśa: true Citrā-pakṣa (Spica's apparent longitude − 180°), i.e. Lahiri's definition.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np
from skyfield.api import Loader, Star
from skyfield.framelib import ecliptic_frame

DATA = Path(__file__).resolve().parents[1] / "data"
KERNELS = [("de441_0001_0490.bsp", -np.inf, 1900200.5),   # split mid-490 CE
           ("de441_0490_1969.bsp", 1900200.5, 2440412.5),  # split at 1969-07-10 TT
           ("de441_1969_2510.bsp", 2440412.5, np.inf)]
TARGETS = {"sun": "sun", "moon": "moon", "mercury": "mercury barycenter",
           "venus": "venus barycenter", "mars": "mars barycenter",
           "jupiter": "jupiter barycenter", "saturn": "saturn barycenter"}

# Spica (α Vir), ICRS position at epoch J2000.0 (Skyfield's Star default epoch) with
# Hipparcos proper motion; Skyfield propagates it to each date.
SPICA = Star(ra_hours=(13, 25, 11.5793), dec_degrees=(-11, 9, 40.759),
             ra_mas_per_year=-42.35, dec_mas_per_year=-30.67, parallax_mas=13.06,
             radial_km_per_s=1.0)

_load = Loader(str(DATA), verbose=False)


@lru_cache(maxsize=1)
def timescale():
    return _load.timescale(builtin=True)


@lru_cache(maxsize=2)
def _kernel(name: str):
    path = DATA / name
    if not path.exists():
        raise FileNotFoundError(f"{path} missing — run the jplephem excerpt step (data/README.md)")
    return _load(name)


def ut_to_tt(jd_ut):
    return timescale().ut1_jd(np.atleast_1d(np.asarray(jd_ut, dtype=float)))


def delta_t_seconds(jd_ut):
    return np.asarray(ut_to_tt(jd_ut).delta_t, dtype=float)


def _ecl_lon(observer, target, t):
    lat, lon, _ = observer.at(t).observe(target).apparent().frame_latlon(ecliptic_frame)
    return lon.degrees


def tropical_longitudes(jd_ut, bodies=("sun", "moon")) -> dict[str, np.ndarray]:
    """Apparent geocentric tropical longitudes (deg) at UT instants; vectorised per kernel."""
    jd_ut = np.atleast_1d(np.asarray(jd_ut, dtype=float))
    out = {b: np.full(jd_ut.shape, np.nan) for b in bodies}
    out["citra_ayanamsa"] = np.full(jd_ut.shape, np.nan)
    t_all = ut_to_tt(jd_ut)
    tt = t_all.tt
    for name, lo, hi in KERNELS:
        mask = (tt >= lo) & (tt < hi)
        if not mask.any():
            continue
        k = _kernel(name)
        earth = k["earth"]
        t = timescale().tt_jd(tt[mask])
        for b in bodies:
            out[b][mask] = _ecl_lon(earth, k[TARGETS[b]], t)
        out["citra_ayanamsa"][mask] = np.mod(_ecl_lon(earth, SPICA, t) - 180.0, 360.0)
    return out


def sidereal(tropical_deg, ayanamsa_deg):
    return np.mod(np.asarray(tropical_deg) - np.asarray(ayanamsa_deg), 360.0)
