"""Uncertainty on the headline numbers (Tier-1, item 1).

The grid is deterministic, so "uncertainty" has two physical sources, treated separately and combined:

1. Short-period structure (sampling). Yearly mean errors scatter around the slow drift because of
   lunar/solar periodicities (8.85-yr apse, 18.6-yr node, ...). A moving-block bootstrap of the
   yearly residuals (block = 19 yr, also 38 yr as a check) around the smooth trend asks: how far
   could the zero crossing move if those periodicities had fallen differently?
2. ΔT. The reference positions are computed at a UT instant; if true ΔT differs by δ seconds, the
   reference elongation at that UT shifts by +ω·δ (ω = 12.1907°/day mean synodic rate), so the
   classical − DE441 error shifts by −ω·δ. σ_ΔT(year) = 0.8·t² s, t = (year − 1820)/100
   (Morrison & Stephenson 2004, as tabulated by NASA; formally valid −1000…+1200, used here as an
   approximation outside that range). ΔT errors are smooth in time, so each replicate draws ONE
   z ~ N(0,1) and applies z·σ(year) to every year (fully correlated: the conservative choice).

Agreement rates (tithi / nakṣatra / yoga), tithi-timing medians and eclipse recall/precision get
year-block bootstrap intervals (blocks of 19 years of data). ΔT is negligible for those
(≤ 0.02° vs 12° tithi bins) and is not added.

Output: data/grid/uncertainty.csv ; run  .venv/Scripts/python.exe -m analysis.uncertainty
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from analysis.build_grid import TEXTS
from analysis.errors import MAIN_WINDOW, add_errors, yearly_mean, zero_crossings

ROOT = Path(__file__).resolve().parents[1]
GRID = ROOT / "data" / "grid"
OMEGA = 12.1907 / 86400.0          # deg of elongation per second of time
B = 2000
SEED = 20261206


def sigma_dt(year) -> np.ndarray:
    t = (np.asarray(year, dtype=float) - 1820.0) / 100.0
    return 0.8 * t ** 2


def block_resample(n: int, L: int, rng) -> np.ndarray:
    """Indices of a moving-block bootstrap sample of length n (circular blocks of length L)."""
    starts = rng.integers(0, n, size=int(np.ceil(n / L)))
    idx = (starts[:, None] + np.arange(L)[None, :]) % n
    return idx.ravel()[:n]


def nearest_crossing(series: pd.Series, target: float) -> float | None:
    c = zero_crossings(series, MAIN_WINDOW)
    return min(c, key=lambda z: abs(z - target)) if c else None


def epoch_intervals(ym: pd.Series, rng, L: int = 19) -> dict:
    main = zero_crossings(ym, MAIN_WINDOW)
    point = main[0] if main else None
    if point is None:
        nan = (float("nan"), float("nan"), 0.0)
        return {"point": None, "sampling": nan, "delta_t": nan, "combined": nan}
    trend = ym.rolling(MAIN_WINDOW, center=True, min_periods=1).mean()
    resid = (ym - trend).to_numpy()
    yrs = ym.index.to_numpy()
    dt_shift = -OMEGA * sigma_dt(yrs)                      # error change per unit z
    # Resampled residuals are added to the smooth trend, so replicate crossings scatter around the
    # crossing of the (re-smoothed) trend, not around the point estimate. Re-centre them on the point
    # (bootstrap bias correction) so the interval describes spread, not this smoothing offset.
    c_trend = nearest_crossing(trend, point)
    offset = 0.0 if c_trend is None else point - c_trend
    out = {}
    for name, use_boot, use_dt in [("sampling", True, False), ("delta_t", False, True), ("combined", True, True)]:
        vals = []
        for _ in range(B):
            y = (trend.to_numpy() + resid[block_resample(len(resid), L, rng)]) if use_boot else ym.to_numpy().copy()
            if use_dt:
                y = y + rng.standard_normal() * dt_shift
            c = nearest_crossing(pd.Series(y, index=yrs), point - (offset if use_boot else 0.0))
            if c is not None:
                vals.append(c + (offset if use_boot else 0.0))
        vals = np.array(vals)
        if not len(vals):
            out[name] = (float("nan"), float("nan"), 0.0)
            continue
        out[name] = (np.percentile(vals, 2.5), np.percentile(vals, 97.5), len(vals) / B)
    return {"point": point, **out}


def year_block_ci(values: pd.Series, years: np.ndarray, rng, stat=np.mean, L: int = 19) -> tuple[float, float, float]:
    """Point estimate and 95% CI of stat(values), resampling whole blocks of L calendar years."""
    yr = np.floor(years).astype(int)
    uniq = np.unique(yr)
    groups = {y: np.nonzero(yr == y)[0] for y in uniq}
    v = np.asarray(values)
    est = []
    for _ in range(B // 4):                                 # 500 replicates suffice for percentiles of means
        pick = uniq[block_resample(len(uniq), L, rng)]
        idx = np.concatenate([groups[y] for y in pick])
        est.append(stat(v[idx]))
    return float(stat(v)), float(np.percentile(est, 2.5)), float(np.percentile(est, 97.5))


def main():
    rng = np.random.default_rng(SEED)
    df = add_errors(pd.read_parquet(GRID / "grid_5_2500_s1.parquet"))
    rows = []
    for k in TEXTS:
        ym = yearly_mean(df, f"{k}_err_elong")
        ep = epoch_intervals(ym, rng)
        ep38 = epoch_intervals(ym, rng, L=38)
        rows.append({"text": k, "quantity": "best-fit epoch (CE)", "point": ep["point"],
                     "lo_sampling": ep["sampling"][0], "hi_sampling": ep["sampling"][1],
                     "lo_delta_t": ep["delta_t"][0], "hi_delta_t": ep["delta_t"][1],
                     "lo": ep["combined"][0], "hi": ep["combined"][1],
                     "note": f"block 19 yr; with 38-yr blocks combined {ep38['combined'][0]:.0f}–{ep38['combined'][1]:.0f}; "
                             f"crossing found in {ep['combined'][2]:.1%} of replicates"})
        print(k, "epoch", rows[-1])
        for col, label in [("tithi_ok", "tithi agreement (%)"), ("nak_ok", "nakṣatra agreement, Citrā (%)"),
                           ("yoga_ok", "yoga agreement, Citrā (%)")]:
            p, lo, hi = year_block_ci(df[f"{k}_{col}"].astype(float) * 100, df.year.to_numpy(), rng)
            rows.append({"text": k, "quantity": label, "point": p, "lo": lo, "hi": hi, "note": "year-block bootstrap, 19 yr"})
        p, lo, hi = year_block_ci(df[f"{k}_err_elong"].abs(), df.year.to_numpy(), rng, stat=np.median)
        rows.append({"text": k, "quantity": "elongation median |error| (°)", "point": p, "lo": lo, "hi": hi,
                     "note": "year-block bootstrap, 19 yr"})

    tt = pd.read_parquet(GRID / "tithi_timing.parquet")
    for k in TEXTS:
        d = tt[tt.text == k]
        p, lo, hi = year_block_ci(d.dev_hours.abs(), d.year.to_numpy(), rng, stat=np.median)
        rows.append({"text": k, "quantity": "tithi end median |deviation| (h)", "point": p, "lo": lo, "hi": hi,
                     "note": "year-block bootstrap, 19 yr"})
        e = pd.read_parquet(GRID / f"eclipses_{k}.parquet")
        hit = (e.predicted & e.actual).to_numpy().astype(float)
        act, pred = e.actual.to_numpy().astype(float), e.predicted.to_numpy().astype(float)
        yr = e.year.to_numpy()
        for name, num, den in [("eclipse recall (%)", hit, act), ("eclipse precision (%)", hit, pred)]:
            stacked = np.column_stack([num, den])
            p, lo, hi = year_block_ci(pd.Series(range(len(stacked))), yr, rng,
                                      stat=lambda ix: 100 * stacked[ix.astype(int), 0].sum() / stacked[ix.astype(int), 1].sum())
            rows.append({"text": k, "quantity": name, "point": p, "lo": lo, "hi": hi, "note": "year-block bootstrap, 19 yr"})
        res = e[(e.predicted & e.actual)]
        p, lo, hi = year_block_ci(res.resid_hours.abs(), res.year.to_numpy(), rng, stat=np.median)
        rows.append({"text": k, "quantity": "eclipse mid-time median |error| (h)", "point": p, "lo": lo, "hi": hi,
                     "note": "year-block bootstrap, 19 yr"})
    out = pd.DataFrame(rows)
    out.to_csv(GRID / "uncertainty.csv", index=False)
    pd.set_option("display.width", 220, "display.max_colwidth", 80)
    print(out.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
