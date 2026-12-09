"""Error metrics on the comparison grid.

Signed errors are classical − reference, wrapped to [−180°, 180°).
- elongation (Moon − Sun): frame-free headline metric
- sidereal longitudes vs DE441 with true Citrā ayanāṃśa
- tithi / nakṣatra / yoga agreement at the grid instant

Usage:  python -m analysis.errors data/grid/grid_500_2500_s1.parquet
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from analysis.build_grid import BODIES, TEXTS

NAK = 360.0 / 27.0


def wrap180(x):
    return (np.asarray(x) + 180.0) % 360.0 - 180.0


def add_errors(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    ref_sid = {b: (df[f"ref_{b}"] - df["citra_ayanamsa"]) % 360.0 for b in BODIES}
    ref_el = (df["ref_moon"] - df["ref_sun"]) % 360.0
    ref_yoga = (ref_sid["sun"] + ref_sid["moon"]) % 360.0
    for k in TEXTS:
        el = (df[f"{k}_moon"] - df[f"{k}_sun"]) % 360.0
        df[f"{k}_err_elong"] = wrap180(el - ref_el)
        df[f"{k}_tithi_ok"] = np.floor(el / 12) == np.floor(ref_el / 12)
        df[f"{k}_nak_ok"] = np.floor(df[f"{k}_moon"] / NAK) == np.floor(ref_sid["moon"] / NAK)
        df[f"{k}_yoga_ok"] = (np.floor(((df[f"{k}_sun"] + df[f"{k}_moon"]) % 360) / NAK)
                             == np.floor(ref_yoga / NAK))
        for b in BODIES:
            df[f"{k}_err_{b}"] = wrap180(df[f"{k}_{b}"] - ref_sid[b])
    return df


def _circ_median_offset(diff_deg) -> float:
    """Robust constant offset: circular mean of wrapped differences (deg)."""
    r = np.radians(np.asarray(diff_deg))
    return float(np.degrees(np.arctan2(np.sin(r).mean(), np.cos(r).mean())))


def ayanamsa_sensitivity(df: pd.DataFrame) -> pd.DataFrame:
    """Nakṣatra / yoga agreement and Moon error under three sidereal frames.

    citra   : DE441 tropical − true Citrā ayanāṃśa (Lahiri definition)
    ss_trep : DE441 tropical − SS trepidation ayanāṃśa (SS only)
    fitted  : DE441 tropical − (Citrā − constant c); offset_deg reports c, c fitted per text on the Moon
    """
    from classical import model as M
    from classical.ahargana import jd_ut_to_ahargana
    from classical.ayanamsa import ss_ayanamsa
    from analysis.build_grid import UJJAIN_LON

    ss = M.load("surya")
    frames = {"citra": df["citra_ayanamsa"],
              "ss_trep": pd.Series(ss_ayanamsa(jd_ut_to_ahargana(df["jd_ut"], ss, UJJAIN_LON), ss),
                                   index=df.index)}
    rows = []
    for k in TEXTS:
        c = _circ_median_offset(df[f"{k}_moon"] - (df["ref_moon"] - df["citra_ayanamsa"]))
        frames_k = {**frames, "fitted": df["citra_ayanamsa"] - c}
        for fname, ay in frames_k.items():
            if fname == "ss_trep" and k != "ss":
                continue
            moon_sid = (df["ref_moon"] - ay) % 360
            sun_sid = (df["ref_sun"] - ay) % 360
            nak_ok = np.floor(df[f"{k}_moon"] / NAK) == np.floor(moon_sid / NAK)
            yoga_ok = (np.floor(((df[f"{k}_sun"] + df[f"{k}_moon"]) % 360) / NAK)
                       == np.floor(((sun_sid + moon_sid) % 360) / NAK))
            rows.append({"text": k, "frame": fname,
                         "offset_deg": c if fname == "fitted" else 0.0,
                         "moon_median_abs_err": float(np.median(np.abs(wrap180(df[f"{k}_moon"] - moon_sid)))),
                         "nak_agree": float(nak_ok.mean()), "yoga_agree": float(yoga_ok.mean())})
    return pd.DataFrame(rows)


def century_summary(df: pd.DataFrame) -> pd.DataFrame:
    df = df.assign(century=(np.floor(df["year"] / 100) * 100).astype(int))
    rows = []
    for k in TEXTS:
        for metric in ["elong"] + BODIES:
            col = f"{k}_err_{metric}"
            g = df.groupby("century")[col]
            s = pd.DataFrame({"mean": g.mean(), "median_abs": g.apply(lambda x: x.abs().median()),
                              "p95_abs": g.apply(lambda x: x.abs().quantile(0.95))})
            s["text"], s["metric"] = k, metric
            rows.append(s.reset_index())
        for el in ["tithi", "nak", "yoga"]:
            s = df.groupby("century")[f"{k}_{el}_ok"].mean().rename("agreement").reset_index()
            s["text"], s["metric"] = k, f"{el}_agree"
            rows.append(s)
    return pd.concat(rows, ignore_index=True)


WINDOWS = (19, 57, 95, 133, 190)   # years; multiples of ≈ the 18.6/19-yr lunar cycles
MAIN_WINDOW = 95


def yearly_mean(df: pd.DataFrame, col: str) -> pd.Series:
    """Circular mean of a signed angular error per calendar year (robust to ±180° wrap)."""
    yr = np.floor(df["year"]).astype(int)
    rad = np.radians(df[col].to_numpy())
    s, c = pd.Series(np.sin(rad)).groupby(yr.to_numpy()).mean(), pd.Series(np.cos(rad)).groupby(yr.to_numpy()).mean()
    return pd.Series(np.degrees(np.arctan2(s, c)), index=s.index)


def zero_crossings(series: pd.Series, window: int) -> list[float]:
    """Linear-interpolated zero crossings of a centred rolling mean (data-driven, no model)."""
    sm = series.rolling(window, center=True).mean().dropna()
    x, v = sm.index.to_numpy(dtype=float), sm.to_numpy()
    idx = np.nonzero(np.sign(v[:-1]) * np.sign(v[1:]) < 0)[0]
    return [float(x[i] - v[i] * (x[i + 1] - x[i]) / (v[i + 1] - v[i])) for i in idx]


def best_epoch(df: pd.DataFrame, text: str, metric: str) -> dict:
    """Zero-crossing epoch(s) and their spread across smoothing windows.

    The grid is deterministic, so the 'uncertainty' is sensitivity to how periodic lunar
    terms are averaged out — reported as the min–max of the crossing nearest the main one.
    """
    ym = yearly_mean(df, f"{text}_err_{metric}")
    by_w = {w: zero_crossings(ym, w) for w in WINDOWS}
    main = by_w[MAIN_WINDOW]
    if not main:
        return {"epochs": [], "range": None, "by_window": by_w}
    nearest = [min(c, key=lambda z: abs(z - main[0])) for c in by_w.values() if c]
    return {"epochs": [round(z) for z in main],
            "range": (round(min(nearest)), round(max(nearest))), "by_window": by_w}


def _fmt_epoch(b: dict) -> str:
    if not b["epochs"]:
        return "no zero-crossing"
    return f"zero-crossing {b['epochs']} (window range {b['range'][0]}–{b['range'][1]})"


def main(path: str):
    df = add_errors(pd.read_parquet(path))
    summ = century_summary(df)
    out = Path(path).with_name(Path(path).stem + "_summary.csv")
    summ.to_csv(out, index=False)
    print(f"wrote {out}")
    for k in TEXTS:
        print(f"\n== {k} ==")
        for m in ["elong"] + BODIES:
            e = df[f"{k}_err_{m}"]
            print(f"{m:>8}: median|e|={e.abs().median():6.3f}°  p95={e.abs().quantile(.95):6.3f}°  "
                  f"mean={e.mean():+7.3f}°  " + _fmt_epoch(best_epoch(df, k, m)))
        for el in ["tithi", "nak", "yoga"]:
            print(f"{el:>8} agreement: {100 * df[f'{k}_{el}_ok'].mean():5.1f}%")
    sens = ayanamsa_sensitivity(df)
    sens.to_csv(Path(path).with_name(Path(path).stem + "_ayanamsa.csv"), index=False)
    print("\n== ayanāṃśa sensitivity ==")
    print(sens.round(4).to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1])
