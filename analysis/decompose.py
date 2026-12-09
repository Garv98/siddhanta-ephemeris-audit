"""Tier-1 item 4: how much of each text's error is PARAMETERS and how much is ALGORITHM?

Counterfactual: run each text's own true-place procedure (its manda epicycle, sine rule, step order)
on MODERN mean elements instead of its own:

    classical  = text algorithm ∘ text mean elements
    hybrid     = text algorithm ∘ modern mean elements      (Simon et al. 1994 / Meeus 1998 ch. 25, 47)
    reference  = DE441 apparent positions

    algorithm error = hybrid − reference      (what remains with perfect mean motions & epochs)
    parameter error = classical − hybrid      (what the text's mean motions, epochs and apsides add)
    total           = classical − reference   (= algorithm + parameter, exactly)

Modern means are tropical of date; they are put in the Citrā frame with the same ayanāṃśa used
for DE441, so for the Sun and Moon the frame cancels in the parameter/algorithm split except for
the definition of the zodiac origin, and the ELONGATION split is frame-free.
Bodies: Sun, Moon, elongation (the headline). Planets would need modern heliocentric elements
mapped onto the śīghra model and are left for later.

Output: analysis/figures/fig_decomposition.csv (per century) + printed summary.
Run:    .venv/Scripts/python.exe -m analysis.decompose
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from analysis.build_grid import TEXTS
from classical import model as M
from classical.true_ import _cycles, manda_equation

ROOT = Path(__file__).resolve().parents[1]
GRID = ROOT / "data" / "grid" / "grid_5_2500_s1.parquet"
OUT = ROOT / "analysis" / "figures" / "fig_decomposition.csv"


def w180(x):
    return (np.asarray(x) + 180.0) % 360.0 - 180.0


def modern_means(jd_tt: np.ndarray) -> dict[str, np.ndarray]:
    """Mean tropical longitudes of date (deg): Sun, Sun's apogee, Moon, Moon's apogee (Meeus 25.2, 47.1–47.4)."""
    T = (jd_tt - 2451545.0) / 36525.0
    Ls = 280.46646 + 36000.76983 * T + 0.0003032 * T ** 2
    Ms = 357.52911 + 35999.05029 * T - 0.0001537 * T ** 2
    Lm = 218.3164477 + 481267.88123421 * T - 0.0015786 * T ** 2 + T ** 3 / 538841 - T ** 4 / 65194000
    Mm = 134.9633964 + 477198.8675055 * T + 0.0087414 * T ** 2 + T ** 3 / 69699 - T ** 4 / 14712000
    return {"sun": Ls % 360, "sun_apogee": (Ls - Ms + 180) % 360,
            "moon": Lm % 360, "moon_apogee": (Lm - Mm + 180) % 360}


def hybrid(body: str, mean: np.ndarray, apo: np.ndarray, model) -> np.ndarray:
    """The text's own manda step (true = mean − equation(mean − apogee)) on given mean elements."""
    return (mean - manda_equation(w180(mean - apo) % 360, _cycles("manda", body, model, "faithful"), "faithful")) % 360


def run() -> tuple[pd.DataFrame, pd.DataFrame]:
    g = pd.read_parquet(GRID, columns=["jd_ut", "year", "delta_t_s", "ref_sun", "ref_moon", "citra_ayanamsa",
                                       "ss_sun", "ss_moon", "ar_sun", "ar_moon"])
    mm = modern_means(g.jd_ut.to_numpy() + g.delta_t_s.to_numpy() / 86400.0)
    ay = g.citra_ayanamsa.to_numpy()
    ref = {"sun": (g.ref_sun.to_numpy() - ay) % 360, "moon": (g.ref_moon.to_numpy() - ay) % 360}
    cent = (np.floor(g.year.to_numpy()) // 100) * 100 + 50
    per, summ = [], []
    for key, name in TEXTS.items():
        m = M.load(name)
        hyb = {b: hybrid(b, (mm[b] - ay) % 360, (mm[f"{b}_apogee"] - ay) % 360, m) for b in ("sun", "moon")}
        cls = {b: g[f"{key}_{b}"].to_numpy() for b in ("sun", "moon")}
        comps = {}
        for q in ("sun", "moon", "elongation"):
            if q == "elongation":
                c, h, r = (cls["moon"] - cls["sun"]), (hyb["moon"] - hyb["sun"]), (ref["moon"] - ref["sun"])
            else:
                c, h, r = cls[q], hyb[q], ref[q]
            comps[q] = {"total": w180(c - r), "algorithm": w180(h - r), "parameter": w180(c - h)}
            tot = comps[q]["total"]
            for part in ("algorithm", "parameter"):
                x = comps[q][part]
                summ.append({"text": key, "quantity": q, "component": part, "mean": x.mean(), "sd": x.std(),
                             "median_abs": np.median(np.abs(x)),
                             "share_of_total_var": np.cov(x, tot, ddof=0)[0, 1] / tot.var()})
            summ.append({"text": key, "quantity": q, "component": "total", "mean": tot.mean(), "sd": tot.std(),
                         "median_abs": np.median(np.abs(tot)), "share_of_total_var": 1.0})
        df = pd.DataFrame({"mid": cent, **{f"{q}_{p}": comps[q][p] for q in comps for p in comps[q]}})
        agg = df.groupby("mid").agg(["mean", "std"])
        agg.columns = [f"{key}_{a}_{b}" for a, b in agg.columns]
        per.append(agg)
    return pd.concat(per, axis=1).reset_index(), pd.DataFrame(summ)


def main():
    per, summ = run()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    per.round(4).to_csv(OUT, index=False)
    summ.round(4).to_csv(OUT.with_name("decomposition_summary.csv"), index=False)
    pd.set_option("display.width", 200)
    print(summ.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
