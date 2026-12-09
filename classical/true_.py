"""True (sphuṭa) longitudes: manda and śīghra corrections (SS ch. II).

Two modes:
  "faithful" – the text as written: pulsating epicycles, 24-entry R-sine table,
               apsides moving per kalpa.
  "pancanga" – the simplifications of Pancanga 3.14 (Yano & Fushimi) and its Python
               port: mean epicycle, exact trigonometry, fixed planetary apsides.
               Used to validate our engine against that reference implementation.

Sign conventions: manda anomaly κ = mean − apogee, true = mean − Δmanda(κ);
śīghra anomaly σ = śīghrocca − planet, true = planet + Δśīghra(σ).
"""
from __future__ import annotations

import numpy as np

from . import sine_table as st
from .mean import kalpa_mean_longitude, mean_longitude
from .model import TextModel

MODES = ("faithful", "pancanga")
INNER = ("mercury", "venus")
OUTER = ("mars", "jupiter", "saturn")

# Fixed apsides used by Pancanga 3.14 (degrees)
_PANCANGA_APOGEE = {"sun": 77 + 17 / 60, "mercury": 220 + 27 / 60, "venus": 79 + 50 / 60,
                    "mars": 130 + 2 / 60, "jupiter": 171 + 18 / 60, "saturn": 236 + 37 / 60}


# Single (already averaged) epicycles used by Pancanga 3.14. Mercury śīghra 131.5 is
# Pancanga's own value; Burgess II.36-37 prints 133/132 (used in faithful mode).
_PANCANGA_MANDA = {"sun": 13 + 50 / 60, "moon": 31 + 50 / 60, "mercury": 29, "venus": 11.5,
                   "mars": 73.5, "jupiter": 32.5, "saturn": 48.5}
_PANCANGA_SIGHRA = {"mercury": 131.5, "venus": 261, "mars": 233.5, "jupiter": 71, "saturn": 39.5}


def _check_mode(model, mode):
    if mode not in MODES:
        raise ValueError(f"mode must be one of {MODES}")
    if mode == "pancanga" and not model.is_surya:
        raise ValueError("'pancanga' mode replicates Pancanga 3.14 (SS only)")


def _cycles(kind, body, model, mode):
    _check_mode(model, mode)          # every true-place path goes through here
    if mode == "pancanga":
        c = (_PANCANGA_MANDA if kind == "manda" else _PANCANGA_SIGHRA)[body]
        return (c, c)
    return model.raw[f"{kind}_epicycle"][body]


def _wrap(x):
    return np.mod(x, 360.0)


def _trig(mode):
    if mode == "faithful":
        return st.rsin, st.rcos, st.arc_rsin
    if mode == "pancanga":
        return st.sin_exact, st.cos_exact, st.arcsin_exact
    raise ValueError(f"mode must be one of {MODES}")


def _epicycle(cycles, anomaly, mode, rsin):
    """Pulsating epicycle circumference (deg): c_even at quadrant 0/180, c_odd at 90/270."""
    c_even, c_odd = (float(v) for v in cycles)
    if mode == "pancanga":
        return np.full_like(np.asarray(anomaly, dtype=float), (c_even + c_odd) / 2)
    return c_even - (c_even - c_odd) * np.abs(rsin(anomaly)) / st.R


def manda_equation(anomaly, cycles, mode="faithful"):
    rsin, _, arc = _trig(mode)
    c = _epicycle(cycles, anomaly, mode, rsin)
    return arc(c / 360.0 * rsin(anomaly))


def sighra_equation(anomaly, cycles, mode="faithful"):
    rsin, rcos, arc = _trig(mode)
    c = _epicycle(cycles, anomaly, mode, rsin)
    bhuja = c / 360.0 * rsin(anomaly)
    koti = c / 360.0 * rcos(anomaly)
    karna = np.sqrt((st.R + koti) ** 2 + bhuja ** 2)
    return arc(st.R * bhuja / karna)


def apogee(body, ahargana, model: TextModel, mode="faithful"):
    if body == "moon":
        return mean_longitude("moon_apogee", ahargana, model)
    if mode == "pancanga":
        return np.full_like(np.asarray(ahargana, dtype=float), _PANCANGA_APOGEE[body])
    if "apsides_per_kalpa" in model.raw:
        return kalpa_mean_longitude(model.raw["apsides_per_kalpa"][body], ahargana, model)
    return np.full_like(np.asarray(ahargana, dtype=float), model.raw["fixed_apsides_deg"][body])


def true_sun(ahargana, model: TextModel, mode="faithful"):
    m = mean_longitude("sun", ahargana, model)
    k = m - apogee("sun", ahargana, model, mode)
    return _wrap(m - manda_equation(k, _cycles("manda", "sun", model, mode), mode))


def true_moon(ahargana, model: TextModel, mode="faithful"):
    m = mean_longitude("moon", ahargana, model)
    k = m - apogee("moon", ahargana, model, mode)
    return _wrap(m - manda_equation(k, _cycles("manda", "moon", model, mode), mode))


def true_planet(body, ahargana, model: TextModel, mode="faithful"):
    """True planet by the text's own step order (`planet_procedure` in params).

    surya (SS II.43-45), all five planets:  ½ śīghra → ½ manda → full manda → full śīghra.
    aryabhata (Āryabhaṭīya III.21-24, Parameśvara via Clark 1930):
      Mars/Jupiter/Saturn: ½ manda → ½ śīghra → full manda (on mean) → full śīghra.
      Mercury/Venus: ½ śīghra applied in reverse to the apsis → full manda → full śīghra.
    """
    _check_mode(model, mode)
    if body in INNER:
        mean_p = mean_longitude("sun", ahargana, model)
        sighrocca = mean_longitude(f"{body}_sighra", ahargana, model)
    elif body in OUTER:
        mean_p = mean_longitude(body, ahargana, model)
        sighrocca = mean_longitude("sun", ahargana, model)
    else:
        raise ValueError(body)
    ap = apogee(body, ahargana, model, mode)
    mc = _cycles("manda", body, model, mode)
    sc = _cycles("sighra", body, model, mode)

    def manda(p, apsis):
        return manda_equation(p - apsis, mc, mode)

    def sighra(p):
        return sighra_equation(sighrocca - p, sc, mode)

    procedure = model.raw.get("planet_procedure", "surya")
    if procedure == "surya":
        p1 = mean_p + sighra(mean_p) / 2
        p2 = p1 - manda(p1, ap) / 2
        p3 = mean_p - manda(p2, ap)
    elif procedure == "aryabhata" and body in OUTER:
        p1 = mean_p - manda(mean_p, ap) / 2
        p2 = p1 + sighra(p1) / 2
        p3 = mean_p - manda(p2, ap)
    elif procedure == "aryabhata":
        ap_corr = ap - sighra(mean_p) / 2            # "vyastam": reverse sign, onto the apsis
        p3 = mean_p - manda(mean_p, ap_corr)
    else:
        raise ValueError(f"unknown planet_procedure {procedure!r}")
    return _wrap(p3 + sighra(p3))


def bhujantara(body, ahargana, model: TextModel, mode="faithful"):
    """SS II.46 bhujāntara: daily motion × Sun's equation of centre / 360°.

    Converts positions from MEAN to APPARENT local midnight (equation-of-time part).
    NOT applied by true_longitude: the comparison grid is defined at fixed mean-time
    instants, where the uncorrected position is the right one. Add it only for
    quantities tied to apparent (sunrise/true midnight) time.
    """
    a = np.asarray(ahargana, dtype=float)
    daily = np.mod(true_longitude(body, a + 0.5, model, mode)
                   - true_longitude(body, a - 0.5, model, mode), 360.0)
    m = mean_longitude("sun", a, model)
    sun_eq = -manda_equation(m - apogee("sun", a, model, mode),
                             _cycles("manda", "sun", model, mode), mode)
    return daily * sun_eq / 360.0


def true_longitude(body, ahargana, model: TextModel, mode="faithful"):
    _check_mode(model, mode)
    if body == "sun":
        return true_sun(ahargana, model, mode)
    if body == "moon":
        return true_moon(ahargana, model, mode)
    return true_planet(body, ahargana, model, mode)
