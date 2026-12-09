"""RQ4: classical lunar-eclipse prediction vs NASA Five Millennium Canon (protocol frozen in
docs/analysis_protocol.md before running).

Usage: python -m analysis.eclipses
Output: data/grid/eclipses_<text>.parquet, data/grid/eclipse_summary.csv
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from analysis.build_grid import TEXTS, UJJAIN_LON, jd_to_year, year_to_jd
from classical import model as M
from classical.ahargana import ahargana_to_jd_ut, jd_ut_to_ahargana
from classical.eclipse import lunar_eclipse_at, oppositions
from modern import eclipse_canon

OUT = Path(__file__).resolve().parents[1] / "data" / "grid"
START, END, MATCH_DAYS = 100, 2500, 2.0


def classical_events(model) -> pd.DataFrame:
    a0 = float(jd_ut_to_ahargana(year_to_jd(START), model, UJJAIN_LON))
    a1 = float(jd_ut_to_ahargana(year_to_jd(END), model, UJJAIN_LON))
    rows = [lunar_eclipse_at(a, model) for a in oppositions(a0, a1, model)]
    df = pd.DataFrame(rows)
    df["jd_ut"] = ahargana_to_jd_ut(df["ahargana"].to_numpy(), model, UJJAIN_LON)
    df["year"] = jd_to_year(df["jd_ut"])
    return df


def canon_umbral() -> pd.DataFrame:
    c = eclipse_canon.load()
    c["jd_ut"] = c["jd_td"] - c["delta_t_s"] / 86400.0
    c["year"] = jd_to_year(c["jd_ut"])
    return c[(c.year >= START) & (c.year < END) & c.kind.isin(["P", "T"])].reset_index(drop=True)


def match(cl: pd.DataFrame, canon: pd.DataFrame) -> pd.DataFrame:
    """One row per opposition: predicted?, actual?, timing residual for hits."""
    cj = canon["jd_ut"].to_numpy()
    idx = np.searchsorted(cj, cl["jd_ut"].to_numpy())
    best, dist = np.full(len(cl), -1), np.full(len(cl), np.inf)
    for off in (-1, 0):
        j = np.clip(idx + off, 0, len(cj) - 1)
        d = np.abs(cj[j] - cl["jd_ut"].to_numpy())
        better = d < dist
        best[better], dist[better] = j[better], d[better]
    actual = dist < MATCH_DAYS
    out = cl.copy()
    out["predicted"] = out["kind"].isin(["P", "T"])
    out["actual"] = actual
    out["canon_kind"] = np.where(actual, canon["kind"].to_numpy()[best], "N")
    out["canon_um_mag"] = np.where(actual, canon["um_mag"].to_numpy()[best], np.nan)
    out["resid_hours"] = np.where(actual, (cl["jd_ut"].to_numpy() - cj[best]) * 24.0, np.nan)
    # every canon umbral eclipse must correspond to some opposition
    n_unmatched = len(canon) - len(set(best[actual]))
    out.attrs["canon_unmatched"] = n_unmatched
    return out


def summarize(m: pd.DataFrame, text: str) -> dict:
    hit = m.predicted & m.actual
    hits = m[hit]
    return {
        "text": text, "oppositions": len(m), "canon_umbral": int(m.actual.sum()),
        "predicted": int(m.predicted.sum()), "hits": int(hit.sum()),
        "misses": int((~m.predicted & m.actual).sum()),
        "false_alarms": int((m.predicted & ~m.actual).sum()),
        "recall": hit.sum() / m.actual.sum(), "precision": hit.sum() / m.predicted.sum(),
        "type_agree": float((hits.kind == hits.canon_kind).mean()),
        "resid_median_abs_h": float(hits.resid_hours.abs().median()),
        "resid_p95_abs_h": float(hits.resid_hours.abs().quantile(0.95)),
        "resid_mean_h": float(hits.resid_hours.mean()),
        "canon_unmatched": m.attrs.get("canon_unmatched", 0),
    }


def main():
    canon = canon_umbral()
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for key, name in TEXTS.items():
        m = match(classical_events(M.load(name)), canon)
        m.to_parquet(OUT / f"eclipses_{key}.parquet")
        rows.append(summarize(m, key))
        print(f"{key}: done ({len(m)} oppositions)", flush=True)
    s = pd.DataFrame(rows)
    s.to_csv(OUT / "eclipse_summary.csv", index=False)
    print(s.round(3).T.to_string())


if __name__ == "__main__":
    main()
