"""Tier-2 item 5: the bīja test. When were the Sūrya Siddhānta's bīja corrections made?

The bīja (Burgess & Whitney 1860, note to i.29-34, after Bentley) changes the revolutions per
mahāyuga of Mercury's and Venus's śīghroccas, Jupiter, Saturn and the Moon's apsis and node
(classical/params/surya.yaml → `bija`). If it was fitted to the sky of its day, each corrected body
should be right at about the same date. Burgess (note to i.67) tested this with 1860 mean motions:
absolute errors give scattered dates, but errors RELATIVE TO THE SUN ("the sun assumed correct and
regarded as the standard") point to the first half of the 16th century (his mean A.D. 1541).

We redo his test two ways, for the text as written ("ss") and with the bīja ("bija"):

A. Mean places (his method, modern constants): text mean longitude vs modern mean longitude of date
   (Meeus 1998 Table 31.A, heliocentric L of date = geocentric mean for the superior planets and the
   śīghrocca for Mercury/Venus; Sun/Moon/apsis/node Meeus ch. 25, 47). Relative error
       rel = (text_p − text_sun) − (modern_p − modern_sun)          [frame-free]
   and absolute error in the Citrā frame. The date of no error is where the curve crosses zero
   (quadratic and cubic terms included, so no linear extrapolation as in 1860).
B. True places (DE441): yearly mean of (text_p − DE441_p) − (text_sun − DE441_sun) from true
   longitudes, 95-yr rolling mean, zero crossing — this includes everything the mean elements omit
   (e.g. the ~900-yr Jupiter–Saturn great inequality). Superior planets and Moon only (see TRUE_BODIES).

Output: data/grid/bija_epochs.csv, analysis/figures/fig_bija.csv
Run:    .venv/Scripts/python.exe -m analysis.bija
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from analysis.build_grid import UJJAIN_LON
from analysis.errors import MAIN_WINDOW, wrap180, yearly_mean, zero_crossings
from classical import model as M
from classical.ahargana import jd_ut_to_ahargana
from classical.mean import mean_longitude
from classical.true_ import true_longitude

ROOT = Path(__file__).resolve().parents[1]
GRID = ROOT / "data" / "grid" / "grid_5_2500_s1.parquet"
OUT = ROOT / "data" / "grid" / "bija_epochs.csv"
FIG = ROOT / "analysis" / "figures" / "fig_bija.csv"

# Burgess & Whitney 1860, note to i.67, "Errors of the Mean Longitudes ... with bīja", rel. to sun.
BURGESS_REL_BIJA = {"mercury": 1970, "venus": 1509, "mars": 1455, "jupiter": 1575, "saturn": 1825,
                    "moon": 1067, "moon_apogee": 1459, "moon_node": 1468}
BURGESS_REL_TEXT = {"mercury": 3271, "venus": 941, "mars": 1455, "jupiter": 832, "saturn": 857,
                    "moon": 1067, "moon_apogee": 1252}
# text body name used by classical.mean → label
MEAN_BODIES = {"mercury": "mercury_sighra", "venus": "venus_sighra", "mars": "mars", "jupiter": "jupiter",
               "saturn": "saturn", "moon": "moon", "moon_apogee": "moon_apogee", "moon_node": "moon_node"}
CORRECTED = ["mercury", "venus", "jupiter", "saturn", "moon_apogee", "moon_node"]
# B is not used for Mercury and Venus: their geocentric longitude averages to the Sun's over each
# synodic cycle whatever their śīghrocca error, so a yearly-mean true-place error cannot see it.
TRUE_BODIES = ["mars", "jupiter", "saturn", "moon"]


def modern_mean(jd_tt: np.ndarray) -> dict[str, np.ndarray]:
    """Mean tropical longitudes of date (deg)."""
    T = (np.asarray(jd_tt) - 2451545.0) / 36525.0
    P = {  # Meeus 1998, Table 31.A (VSOP87, mean equinox of date): heliocentric mean longitude L
        "mercury": (252.250906, 149474.0722491, 0.00030350, 0.000000018),
        "venus": (181.979801, 58519.2130302, 0.00031014, 0.000000015),
        "mars": (355.433000, 19141.6964471, 0.00031052, 0.000000016),
        "jupiter": (34.351519, 3036.3027748, 0.00022330, 0.000000037),
        "saturn": (50.077444, 1223.5110686, 0.00051908, -0.000000030)}
    out = {k: (a + b * T + c * T ** 2 + d * T ** 3) % 360 for k, (a, b, c, d) in P.items()}
    out["sun"] = (280.46646 + 36000.76983 * T + 0.0003032 * T ** 2) % 360                  # Meeus 25.2
    Lm = 218.3164477 + 481267.88123421 * T - 0.0015786 * T ** 2 + T ** 3 / 538841 - T ** 4 / 65194000
    Mm = 134.9633964 + 477198.8675055 * T + 0.0087414 * T ** 2 + T ** 3 / 69699 - T ** 4 / 14712000
    out["moon"] = Lm % 360
    out["moon_apogee"] = (Lm - Mm + 180) % 360                                               # 47.1–47.3
    out["moon_node"] = (125.0445479 - 1934.1362891 * T + 0.0020754 * T ** 2 + T ** 3 / 467441
                        - T ** 4 / 60616000) % 360                                            # 47.7
    return out


def crossing_nearest(years: np.ndarray, v: np.ndarray, target: float = 1500.0) -> float | None:
    idx = np.nonzero(np.sign(v[:-1]) * np.sign(v[1:]) < 0)[0]
    if not len(idx):
        return None
    c = [years[i] - v[i] * (years[i + 1] - years[i]) / (v[i + 1] - v[i]) for i in idx]
    return float(min(c, key=lambda z: abs(z - target)))


def mean_place_errors(g: pd.DataFrame, models: dict) -> pd.DataFrame:
    """Per-instant mean-place errors (A), on a yearly subsample of the grid (mean motions are smooth)."""
    s = g.iloc[::365].reset_index(drop=True)
    mm = modern_mean(s.jd_ut.to_numpy() + s.delta_t_s.to_numpy() / 86400.0)
    ay = s.citra_ayanamsa.to_numpy()
    out = pd.DataFrame({"year": s.year})
    for key, m in models.items():
        a = jd_ut_to_ahargana(s.jd_ut.to_numpy(), m, UJJAIN_LON)
        out[f"{key}_ahargana"] = a
        sun = mean_longitude("sun", a, m)
        for lab, body in MEAN_BODIES.items():
            p = mean_longitude(body, a, m)
            out[f"{key}_abs_{lab}"] = wrap180(p - (mm[lab] - ay))
            out[f"{key}_rel_{lab}"] = wrap180((p - sun) - (mm[lab] - mm["sun"]))
        out[f"{key}_abs_sun"] = wrap180(sun - (mm["sun"] - ay))
    return out


def true_place_errors(g: pd.DataFrame, models: dict, step: int = 5) -> pd.DataFrame:
    """(text − DE441) − (text_sun − DE441_sun) from TRUE longitudes (B), every `step` days."""
    s = g.iloc[::step].reset_index(drop=True)
    out = pd.DataFrame({"year": s.year})
    for key, m in models.items():
        a = jd_ut_to_ahargana(s.jd_ut.to_numpy(), m, UJJAIN_LON)
        sun_err = true_longitude("sun", a, m, "faithful") - s.ref_sun.to_numpy()
        for b in TRUE_BODIES:
            out[f"{key}_rel_{b}"] = wrap180(true_longitude(b, a, m, "faithful") - s[f"ref_{b}"].to_numpy()
                                            - sun_err)
    return out


def run():
    cols = ["jd_ut", "year", "delta_t_s", "citra_ayanamsa", "ref_sun"] + [f"ref_{b}" for b in TRUE_BODIES]
    g = pd.read_parquet(GRID, columns=cols)
    models = {"ss": M.load("surya"), "bija": M.load("surya_bija")}
    A = mean_place_errors(g, models)
    Bt = true_place_errors(g, models)
    yrs = A.year.to_numpy()
    rows = []
    for key in models:
        for lab in MEAN_BODIES:
            ra, aa = A[f"{key}_rel_{lab}"].to_numpy(), A[f"{key}_abs_{lab}"].to_numpy()
            row = {"model": key, "body": lab,
                   "mean_rel_epoch": crossing_nearest(yrs, ra),
                   "mean_abs_epoch": crossing_nearest(yrs, aa),
                   "rel_rate_arcmin_per_century": float(np.polyfit(yrs, ra, 1)[0] * 100 * 60),
                   "burgess_rel_epoch": (BURGESS_REL_BIJA if key == "bija" else BURGESS_REL_TEXT).get(lab)}
            if lab in TRUE_BODIES:
                ym = yearly_mean(Bt, f"{key}_rel_{lab}")
                c = zero_crossings(ym, MAIN_WINDOW)
                row["true_rel_epoch"] = min(c, key=lambda z: abs(z - 1500)) if c else None
            rows.append(row)
    res = pd.DataFrame(rows)
    q = quantum_test(A, models["bija"])
    fig = A.groupby((np.floor(A.year) // 25) * 25 + 12.5).mean().drop(columns="year").reset_index(names="mid")
    return res, fig, q


def quantum_test(A: pd.DataFrame, model) -> pd.DataFrame:
    """Which years does the bīja fit EXACTLY, given that it was rounded to multiples of 4 revolutions?

    A correction of Δ revolutions/mahāyuga applied from Kali shifts the mean place at ahargaṇa A by
    Δ·360·A/D (D = civil days per mahāyuga). The ideal correction at year t zeroes the error relative
    to the Sun: Δ*(t) = −rel_text(t)·D / (360·A). A reviser working at t and rounding to a multiple of
    4 would print 4·round(Δ*/4). For each year, compare that with the printed bīja (0 for Mars and the
    Moon, which were not corrected) and with the text's own Δ = 0 baseline.
    """
    D, a = model.civil_days, A["ss_ahargana"].to_numpy()
    out = pd.DataFrame({"year": A.year})
    bija = {**{b: 0 for b in MEAN_BODIES}, **{lab: model.raw["bija"][MEAN_BODIES[lab]] for lab in CORRECTED}}
    for lab in MEAN_BODIES:
        ideal = -A[f"ss_rel_{lab}"].to_numpy() * D / (360.0 * a)
        if lab == "moon_node":       # retrograde count: a larger count moves the node faster westward
            ideal = -ideal
        out[f"ideal_{lab}"] = ideal
        out[f"ok_{lab}"] = 4 * np.round(ideal / 4) == bija[lab]
    out["n_ok"] = out[[f"ok_{b}" for b in MEAN_BODIES]].sum(axis=1)
    return out


def cluster(res: pd.DataFrame, model: str, col: str) -> tuple[float, float]:
    v = res[(res.model == model) & res.body.isin(CORRECTED)][col].dropna().to_numpy(dtype=float)
    return float(np.mean(v)), float(np.std(v, ddof=1))


def main():
    res, fig, q = run()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    FIG.parent.mkdir(parents=True, exist_ok=True)
    q.round(3).to_csv(OUT.with_name("bija_quantum.csv"), index=False)
    res.round(2).to_csv(OUT, index=False)
    fig.round(4).to_csv(FIG, index=False)
    pd.set_option("display.width", 200)
    print(res.round(1).to_string(index=False))
    for model in ("ss", "bija"):
        for col in ("mean_rel_epoch", "true_rel_epoch", "mean_abs_epoch"):
            m, s = cluster(res, model, col)
            print(f"{model:5s} {col:16s} corrected bodies: mean {m:7.0f}  sd {s:5.0f}")
    best = q.n_ok.max()
    yrs = q.loc[q.n_ok == best, "year"]
    print(f"quantum test: max {best}/{len(MEAN_BODIES)} bodies reproduced, years {yrs.min():.0f}–{yrs.max():.0f}")
    for lab in MEAN_BODIES:
        y = q.loc[q[f"ok_{lab}"], "year"]
        print(f"  {lab:12s} printed bīja reproduced in {y.min():.0f}–{y.max():.0f}" if len(y) else f"  {lab:12s} never")


if __name__ == "__main__":
    main()
