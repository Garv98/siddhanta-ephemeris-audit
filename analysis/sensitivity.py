"""Robustness of the best-fit epochs, and how finely a yuga text CAN encode an epoch at all.

Answers three reviewer questions (reports/Paper novelty and publishability check.md):

1. Sensitivity. Does the elongation epoch depend on choices we made?
     baseline     yearly-mean TRUE elongation error, 95-yr rolling mean, zero crossing (as R2/R6)
     mean         MEAN elongation (text mean Moon − mean Sun vs Meeus 47.2 D) — Billard/Mercier use means
     ΔT model     reference shifted to another ΔT model: error changes by −ω·(ΔT_alt − ΔT_used)
     meridian     text evaluated on a meridian Δλ east of Ujjain: error changes by +ω·Δλ/360 day
2. Mercier-style per-body epochs for the Āryabhaṭīya (mean places relative to the Sun), to compare
   with Mercier (1987) 498 ± 32 (luminaries) / 502 ± 5 (all bodies) and Billard (1971) ≈ 510.
3. Resolution / null model (the Pingree–Plofker objection that a minimum-error year can be an
   artefact of integer yuga parameters). In a yuga text every mean position is 0 at Kali, so the
   elongation error at a date is fixed by two integers: Moon revolutions E (multiple of 4, so the
   Kali position stays 0) and civil days D (multiple of 4, so 452.75 or 3/4 mahāyuga is whole days).
   Over the admissible lattice (E + 4i, D + 4j) we find, for each year, the pair with the smallest
   |error|. The years in which the PRINTED pair is that optimum are what the integers can say about
   the date: a narrow window means the epoch is genuinely encoded; a window spanning millennia
   would mean the "best-fit year" is an artefact.

Output: data/grid/sensitivity_epochs.csv, data/grid/epoch_resolution.csv
Run:    .venv/Scripts/python.exe -m analysis.sensitivity
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from analysis.bija import modern_mean
from analysis.build_grid import TEXTS, UJJAIN_LON, jd_to_year
from analysis.errors import MAIN_WINDOW, add_errors, wrap180, yearly_mean, zero_crossings
from classical import model as M
from classical.ahargana import jd_ut_to_ahargana
from classical.mean import mean_longitude

ROOT = Path(__file__).resolve().parents[1]
GRID = ROOT / "data" / "grid"
OMEGA_DAY = 12.190749        # mean synodic rate, deg/day
TARGET = {"ss": 1000.0, "ar": 550.0}


def dt_espenak_meeus(y: np.ndarray) -> np.ndarray:
    """ΔT (s), Espenak & Meeus 2006 polynomials (NASA eclipse web site), valid −500…2150."""
    y = np.asarray(y, float)
    out = np.empty_like(y)
    def seg(lo, hi):
        return (y >= lo) & (y < hi)
    u = y / 100; m = seg(-500, 500)
    out[m] = (10583.6 - 1014.41 * u + 33.78311 * u**2 - 5.952053 * u**3 - 0.1798452 * u**4
              + 0.022174192 * u**5 + 0.0090316521 * u**6)[m]
    u = (y - 1000) / 100; m = seg(500, 1600)
    out[m] = (1574.2 - 556.01 * u + 71.23472 * u**2 + 0.319781 * u**3 - 0.8503463 * u**4
              - 0.005050998 * u**5 + 0.0083572073 * u**6)[m]
    t = y - 1600; m = seg(1600, 1700); out[m] = (120 - 0.9808 * t - 0.01532 * t**2 + t**3 / 7129)[m]
    t = y - 1700; m = seg(1700, 1800)
    out[m] = (8.83 + 0.1603 * t - 0.0059285 * t**2 + 0.00013336 * t**3 - t**4 / 1174000)[m]
    t = y - 1800; m = seg(1800, 1860)
    out[m] = (13.72 - 0.332447 * t + 0.0068612 * t**2 + 0.0041116 * t**3 - 0.00037436 * t**4
              + 0.0000121272 * t**5 - 0.0000001699 * t**6 + 0.000000000875 * t**7)[m]
    t = y - 1860; m = seg(1860, 1900)
    out[m] = (7.62 + 0.5737 * t - 0.251754 * t**2 + 0.01680668 * t**3 - 0.0004473624 * t**4 + t**5 / 233174)[m]
    t = y - 1900; m = seg(1900, 1920)
    out[m] = (-2.79 + 1.494119 * t - 0.0598939 * t**2 + 0.0061966 * t**3 - 0.000197 * t**4)[m]
    t = y - 1920; m = seg(1920, 1941); out[m] = (21.20 + 0.84493 * t - 0.076100 * t**2 + 0.0020936 * t**3)[m]
    t = y - 1950; m = seg(1941, 1961); out[m] = (29.07 + 0.407 * t - t**2 / 233 + t**3 / 2547)[m]
    t = y - 1975; m = seg(1961, 1986); out[m] = (45.45 + 1.067 * t - t**2 / 260 - t**3 / 718)[m]
    t = y - 2000; m = seg(1986, 2005)
    out[m] = (63.86 + 0.3345 * t - 0.060374 * t**2 + 0.0017275 * t**3 + 0.000651814 * t**4
              + 0.00002373599 * t**5)[m]
    m = seg(2005, 2050); out[m] = (62.92 + 0.32217 * t + 0.005589 * t**2)[m]
    u = (y - 1820) / 100; m = seg(2050, 2150); out[m] = (-20 + 32 * u**2 - 0.5628 * (2150 - y))[m]
    m = y >= 2150; out[m] = (-20 + 32 * u**2)[m]
    return out


DT_MODELS = {
    "Espenak & Meeus 2006": dt_espenak_meeus,
    "Morrison & Stephenson 2004 parabola": lambda y: -20 + 32 * ((np.asarray(y) - 1820) / 100) ** 2,
    "Stephenson et al. 2016 parabola": lambda y: -320 + 32.5 * ((np.asarray(y) - 1825) / 100) ** 2,
}


def crossing(ym: pd.Series, target: float) -> float | None:
    c = zero_crossings(ym, MAIN_WINDOW)
    return float(min(c, key=lambda z: abs(z - target))) if c else None


def sensitivity(df: pd.DataFrame) -> pd.DataFrame:
    yr = df.year.to_numpy()
    rows = []
    s = df.iloc[::5].reset_index(drop=True)       # mean elements are smooth; 5-day step is plenty
    D_ref = modern_mean(s.jd_ut.to_numpy() + s.delta_t_s.to_numpy() / 86400)
    D_mod = (D_ref["moon"] - D_ref["sun"]) % 360
    for k, name in TEXTS.items():
        m = M.load(name)
        base = yearly_mean(df, f"{k}_err_elong")
        rows.append({"text": k, "variant": "baseline: true elongation, Skyfield ΔT (Morrison et al. 2021 splines)",
                     "epoch": crossing(base, TARGET[k])})
        a = jd_ut_to_ahargana(s.jd_ut.to_numpy(), m, UJJAIN_LON)
        e_mean = wrap180((mean_longitude("moon", a, m) - mean_longitude("sun", a, m)) - D_mod)
        ym = yearly_mean(pd.DataFrame({"year": s.year, "e": e_mean}), "e")
        rows.append({"text": k, "variant": "mean elongation (text means vs Meeus D)", "epoch": crossing(ym, TARGET[k])})
        for label, f in DT_MODELS.items():
            shift = -OMEGA_DAY / 86400 * (f(yr) - df.delta_t_s.to_numpy())
            d2 = df.assign(e=df[f"{k}_err_elong"] + shift)
            rows.append({"text": k, "variant": f"ΔT: {label}", "epoch": crossing(yearly_mean(d2, "e"), TARGET[k])})
        for dl in (-5, -2, 2, 5):
            d2 = df.assign(e=df[f"{k}_err_elong"] + OMEGA_DAY * dl / 360)
            rows.append({"text": k, "variant": f"meridian {dl:+d}° from Ujjain",
                         "epoch": crossing(yearly_mean(d2, "e"), TARGET[k])})
    return pd.DataFrame(rows)


def _window(yrs, ok, point):
    """Contiguous run of years around `point` in which `ok` holds."""
    if point is None or not ok.any():
        return None, None
    i = int(np.argmin(np.abs(yrs - point)))
    if not ok[i]:
        return None, None
    lo = hi = i
    while lo > 0 and ok[lo - 1]:
        lo -= 1
    while hi < len(yrs) - 1 and ok[hi + 1]:
        hi += 1
    return float(yrs[lo]), float(yrs[hi])


def resolution(df: pd.DataFrame, span: int = 400) -> pd.DataFrame:
    """How finely can each yuga integer encode the epoch?

    Two separate one-parameter tests (all else as printed):
      E-test: Moon revolutions E + 4i — window of years in which the printed E is the best choice;
      D-test: civil days D + 4j        — the same for the printed day count.
    The window half-width is ≈ half a quantum of elongation divided by the drift rate.
    (Varying both together is not informative: combinations reach arbitrarily fine steps.)
    """
    rows = []
    for k, name in TEXTS.items():
        m = M.load(name)
        ym = yearly_mean(df, f"{k}_err_elong").rolling(MAIN_WINDOW, center=True).mean().dropna()
        yrs = ym.index.to_numpy(dtype=float)
        A = jd_ut_to_ahargana(2451545.0 + (yrs + 0.5 - 2000.0) * 365.25, m, UJJAIN_LON)
        E0, D0 = m.revolutions("moon") - m.revolutions("sun"), m.civil_days
        point = crossing(yearly_mean(df, f"{k}_err_elong"), TARGET[k])
        steps = np.arange(-span, span + 1)[:, None] * 4
        row = {"text": k, "epoch": point}
        for label, delta in [("E", 360.0 * A[None, :] * steps / D0),
                             ("D", 360.0 * A[None, :] * (E0 / (D0 + steps) - E0 / D0))]:
            err = np.abs(ym.to_numpy()[None, :] + delta)       # no wrap: whole extra turns are not "corrections"
            ok = err.argmin(axis=0) == span
            lo, hi = _window(yrs, ok, point)
            q = float(np.interp(point, yrs, np.abs(delta[span + 1]))) if point else None
            row.update({f"{label}_quantum_deg": q, f"{label}_window_lo": lo, f"{label}_window_hi": hi})
        rows.append(row)
    return pd.DataFrame(rows)


def ar_mercier(df: pd.DataFrame) -> pd.DataFrame:
    """Āryabhaṭīya mean places relative to the Sun: per-body zero crossings (cf. Mercier 1987)."""
    from analysis.bija import MEAN_BODIES, crossing_nearest, mean_place_errors
    A = mean_place_errors(df, {"ar": M.load("aryabhata")})
    yrs = A.year.to_numpy()
    rows = []
    for lab in MEAN_BODIES:
        rel = A[f"ar_rel_{lab}"].to_numpy()
        rows.append({"body": lab, "rel_sun_epoch": crossing_nearest(yrs, rel, 500.0),
                     "rel_rate_arcmin_per_century": float(np.polyfit(yrs[(yrs > 0) & (yrs < 1200)],
                                                                    rel[(yrs > 0) & (yrs < 1200)], 1)[0] * 6000)})
    return pd.DataFrame(rows)


def main():
    df = add_errors(pd.read_parquet(GRID / "grid_5_2500_s1.parquet"))
    sens = sensitivity(df)
    res = resolution(df)
    merc = ar_mercier(df)
    sens.round(1).to_csv(GRID / "sensitivity_epochs.csv", index=False)
    res.round(4).to_csv(GRID / "epoch_resolution.csv", index=False)
    merc.round(2).to_csv(GRID / "ar_mercier_style.csv", index=False)
    pd.set_option("display.width", 200)
    print(sens.round(1).to_string(index=False), "\n")
    print(res.round(3).to_string(index=False), "\n")
    print(merc.round(1).to_string(index=False))


if __name__ == "__main__":
    main()
