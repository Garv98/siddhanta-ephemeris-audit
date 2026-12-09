"""Tithi end-time deviations: classical vs DE441.

For N random instants per century: find the classical tithi end (brentq, scalar), then
the DE441 instant when true elongation reaches the same multiple of 12°, by vectorised
Newton iteration starting from the classical end. Deviation = DE441 − classical (hours);
positive ⇒ the classical tithi ends EARLY.

Usage: python -m analysis.tithi_timing --per-century 300
Output: data/grid/tithi_timing.parquet
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from analysis.build_grid import TEXTS, UJJAIN_LON, jd_to_year, year_to_jd
from classical import model as M
from classical.ahargana import ahargana_to_jd_ut, jd_ut_to_ahargana
from classical.panchanga import elongation, tithi_end
from modern.reference import tropical_longitudes

OUT = Path(__file__).resolve().parents[1] / "data" / "grid" / "tithi_timing.parquet"


def ref_elongation(jd_ut):
    r = tropical_longitudes(jd_ut, ("sun", "moon"))
    return np.mod(r["moon"] - r["sun"], 360.0)


def ref_crossing(jd_start, target_deg, iters=4):
    """Vectorised Newton: DE441 instant near jd_start where elongation = target (mod 360)."""
    t = np.asarray(jd_start, dtype=float).copy()
    h = 1.0 / 24
    for _ in range(iters):
        e0, e1 = ref_elongation(t), ref_elongation(t + h)
        rate = np.mod(e1 - e0, 360.0) / h                          # deg/day, ≈ 12.2
        miss = (np.mod(e0 - target_deg + 180.0, 360.0) - 180.0)    # signed, deg
        t = t - miss / rate
    return t


def run(per_century: int, start: int = 100, end: int = 2500, seed: int = 0) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    starts = np.concatenate([rng.uniform(year_to_jd(c), year_to_jd(c + 100), per_century)
                             for c in range(start, end, 100)])
    frames = []
    for key, name in TEXTS.items():
        m = M.load(name)
        a0 = jd_ut_to_ahargana(starts, m, UJJAIN_LON)
        a_end = np.array([tithi_end(a, m) for a in a0])
        target = np.round(elongation(a_end, m) / 12.0) * 12.0 % 360.0
        jd_cl = ahargana_to_jd_ut(a_end, m, UJJAIN_LON)
        jd_ref = ref_crossing(jd_cl, target)
        frames.append(pd.DataFrame({
            "text": key, "jd_classical": jd_cl, "jd_ref": jd_ref, "year": jd_to_year(jd_cl),
            "tithi": ((target / 12).astype(int) - 1) % 30 + 1,   # the tithi that ENDS at this boundary
            "dev_hours": (jd_ref - jd_cl) * 24.0}))
        print(f"{key}: {len(a0)} tithis done", flush=True)
    return pd.concat(frames, ignore_index=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--per-century", type=int, default=300)
    args = p.parse_args()
    df = run(args.per_century)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(OUT)
    for key in TEXTS:
        d = df[df.text == key]["dev_hours"]
        print(f"{key}: median|Δ|={d.abs().median():.2f} h  p95|Δ|={d.abs().quantile(.95):.2f} h  "
              f"mean={d.mean():+.2f} h  max|Δ|={d.abs().max():.2f} h")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
