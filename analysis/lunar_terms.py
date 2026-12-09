"""What the elongation-error scatter is made of: least-squares fit to the lunar terms the texts lack.

For each text, the drift (10-yr centred mean) is removed from the classical − DE441 elongation error,
then the remainder is regressed on sin(2D−M′) evection, sin 2D variation, sin M′ and sin 2M′
(equation-of-centre shortfall and its harmonic). Terms are added cumulatively so the table shows
how much scatter each one removes. Output: analysis/figures/fig_lunar_terms.csv
Run:  .venv/Scripts/python.exe -m analysis.lunar_terms
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
GRID = ROOT / "data" / "grid" / "grid_5_2500_s1.parquet"
OUT = ROOT / "analysis" / "figures" / "fig_lunar_terms.csv"

# Meeus (1998) ch. 47 mean arguments, degrees, T in Julian centuries from J2000
STEPS = [("evection", "sin(2D − M′)", 1.2740), ("variation", "sin 2D", 0.6583),
         ("equation of centre", "sin M′", None), ("2nd harmonic", "sin 2M′", None)]


def fit(df: pd.DataFrame, text: str) -> list[dict]:
    w = lambda x: (x + 180.0) % 360.0 - 180.0
    T = (df.jd_ut.to_numpy() - 2451545.0) / 36525
    D = np.radians((297.8501921 + 445267.1114034 * T) % 360)
    Mm = np.radians((134.9633964 + 477198.8675055 * T) % 360)
    e = w(((df[f"{text}_moon"] - df[f"{text}_sun"]) - (df.ref_moon - df.ref_sun)).to_numpy() % 360)
    e = e - pd.Series(e).rolling(3650, center=True, min_periods=1).mean().to_numpy()
    cols = [np.sin(2 * D - Mm), np.sin(2 * D), np.sin(Mm), np.sin(2 * Mm)]
    rows = [{"text": text, "step": 0, "term": "none removed", "argument": "", "amplitude_deg": np.nan,
             "sd_deg": e.std(), "p05": np.percentile(e, 5), "p95": np.percentile(e, 95)}]
    for k in range(1, 5):
        X = np.column_stack(cols[:k] + [np.ones_like(e)])
        c, *_ = np.linalg.lstsq(X, e, rcond=None)
        r = e - X @ c
        rows.append({"text": text, "step": k, "term": STEPS[k - 1][0], "argument": STEPS[k - 1][1],
                     "amplitude_deg": -c[k - 1], "sd_deg": r.std(),
                     "p05": np.percentile(r, 5), "p95": np.percentile(r, 95)})
    return rows


def main():
    df = pd.read_parquet(GRID, columns=["jd_ut", "ref_sun", "ref_moon", "ss_sun", "ss_moon", "ar_sun", "ar_moon"])
    out = pd.DataFrame([r for t in ("ss", "ar") for r in fit(df, t)])
    out["variance_explained"] = 1 - (out.sd_deg / out.groupby("text").sd_deg.transform("first")) ** 2
    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.round(4).to_csv(OUT, index=False)
    print(out.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
