"""Build the comparison grid: classical (SS, Āryabhaṭīya) vs DE441 at fixed instants.

Instants: 06:00 Ujjain local mean time each `step` days (≈ mean sunrise), so the
comparison is geometric (ΔT enters only via the UT→TT conversion of the reference).

Usage:
    python -m analysis.build_grid --start 500 --end 2500 --step 1
Output: data/grid/grid_<start>_<end>_s<step>.parquet
"""
from __future__ import annotations

import argparse
import time
from pathlib import Path

import numpy as np
import pandas as pd

from classical import model as M
from classical.ahargana import jd_ut_to_ahargana
from classical.true_ import true_longitude
from modern.reference import delta_t_seconds, tropical_longitudes

BODIES = ["sun", "moon", "mercury", "venus", "mars", "jupiter", "saturn"]
TEXTS = {"ss": "surya", "ar": "aryabhata"}
UJJAIN_LON = 75.7683
OUT = Path(__file__).resolve().parents[1] / "data" / "grid"


def year_to_jd(year: float) -> float:
    return 2451545.0 + (year - 2000.0) * 365.25


def jd_to_year(jd):
    return 2000.0 + (np.asarray(jd) - 2451545.0) / 365.25


def build(start: float, end: float, step: float, chunk: int = 20000) -> pd.DataFrame:
    # 06:00 Ujjain LMT expressed in UT
    jd0 = np.floor(year_to_jd(start)) - 0.5 + 0.25 - UJJAIN_LON / 360.0
    jd_ut = np.arange(jd0, year_to_jd(end), step)
    models = {k: M.load(v) for k, v in TEXTS.items()}
    frames = []
    for i in range(0, len(jd_ut), chunk):
        jd = jd_ut[i:i + chunk]
        df = pd.DataFrame({"jd_ut": jd, "year": jd_to_year(jd), "delta_t_s": delta_t_seconds(jd)})
        ref = tropical_longitudes(jd, BODIES)
        for b in BODIES:
            df[f"ref_{b}"] = ref[b]
        df["citra_ayanamsa"] = ref["citra_ayanamsa"]
        for key, m in models.items():
            a = jd_ut_to_ahargana(jd, m, UJJAIN_LON)
            for b in BODIES:
                df[f"{key}_{b}"] = true_longitude(b, a, m, "faithful")
        frames.append(df)
        print(f"  {i + len(jd):>8}/{len(jd_ut)} rows", flush=True)
    return pd.concat(frames, ignore_index=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--start", type=float, default=5)
    p.add_argument("--end", type=float, default=2500)
    p.add_argument("--step", type=float, default=1.0)
    args = p.parse_args()
    t0 = time.time()
    df = build(args.start, args.end, args.step)
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"grid_{int(args.start)}_{int(args.end)}_s{args.step:g}.parquet"
    df.to_parquet(path)
    print(f"wrote {path} ({len(df)} rows) in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
