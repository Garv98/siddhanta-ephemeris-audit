"""FastAPI service for the classical-vs-modern audit.

Run:  .venv\\Scripts\\python.exe -m uvicorn api.main:app --reload --port 8000
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from analysis.build_grid import TEXTS, UJJAIN_LON, jd_to_year
from analysis.tithi_timing import ref_crossing
from classical import model as M
from classical.ahargana import ahargana_to_jd_ut, jd_ut_to_ahargana
from classical.panchanga import NAK, VARA, elements, karana_name, tithi_end
from modern.eclipse_canon import calendar_to_jd
from modern.reference import tropical_longitudes

from .names import CITIES, NAKSHATRA, RASHI, YOGA, paksha, tithi_name

ROOT = Path(__file__).resolve().parents[1]
FIG, GRID = ROOT / "analysis" / "figures", ROOT / "data" / "grid"
TEXT_LABEL = {"ss": "Sūrya Siddhānta", "ar": "Āryabhaṭīya", "de441": "JPL DE441"}

app = FastAPI(title="Classical Indian astronomical models — audit API", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_methods=["GET"],
                   allow_headers=["*"])


@lru_cache(maxsize=4)
def _model(name: str):
    return M.load(name)


def _describe(sun: float, moon: float, jd_local: float) -> dict:
    # x % 360 can return exactly 360.0 for a tiny negative x; fold it back to 0 before indexing
    sun, moon = (0.0 if v >= 360.0 else v for v in (sun % 360.0, moon % 360.0))
    e = (moon - sun) % 360.0
    e = 0.0 if e >= 360.0 else e
    t = int(e // 12) + 1
    nk = min(int(moon // NAK), 26) + 1
    yg = min(int(((sun + moon) % 360) // NAK), 26) + 1
    return {"sun": round(sun, 4), "moon": round(moon, 4), "elongation": round(e, 4),
            "tithi": t, "tithi_name": tithi_name(t), "paksha": paksha(t),
            "nakshatra": nk, "nakshatra_name": NAKSHATRA[nk - 1],
            "yoga": yg, "yoga_name": YOGA[yg - 1],
            "karana": karana_name(int(e // 6)),
            "sun_rashi": RASHI[int(sun // 30)], "moon_rashi": RASHI[int(moon // 30)],
            "vara": VARA[int(np.floor(jd_local + 0.5) + 1) % 7]}   # civil weekday, 0 = Ravi


def _validate_date(y: int, mo: int, d: int) -> None:
    """Reject dates that do not exist (Julian before 1582-10-15, Gregorian after; 5–14 Oct 1582 skipped)."""
    if not 1 <= mo <= 12:
        raise HTTPException(422, f"Month {mo} does not exist.")
    julian = (y, mo, d) < (1582, 10, 15)
    leap = y % 4 == 0 if julian else (y % 4 == 0 and (y % 100 != 0 or y % 400 == 0))
    days = [31, 29 if leap else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][mo - 1]
    if not 1 <= d <= days:
        raise HTTPException(422, f"{y}-{mo:02d} has {days} days in the {'Julian' if julian else 'Gregorian'} calendar.")
    if (y, mo) == (1582, 10) and 5 <= d <= 14:
        raise HTTPException(422, "5–14 October 1582 do not exist: the Gregorian reform skipped them.")


def _local_jd(jd_ut: float, lon: float) -> float:
    return jd_ut + lon / 360.0


@app.get("/api/cities")
def cities():
    return [{"id": k, "name": v[0], "lat": v[1], "lon": v[2]} for k, v in CITIES.items()]


@app.get("/api/panchanga")
def panchanga(date: str = Query(..., pattern=r"^-?\d{1,4}-\d{2}-\d{2}$"),
              time: str = Query("06:00", pattern=r"^\d{2}:\d{2}$"),
              city: str = "ujjain"):
    """Pañcāṅga at a local-mean-time instant: SS, Āryabhaṭīya, DE441 (Citrā frame)."""
    if city not in CITIES:
        raise HTTPException(404, f"Unknown city '{city}'. Choose one of: {', '.join(CITIES)}")
    neg = date.startswith("-")
    y, mo, d = (int(x) for x in date.lstrip("-").split("-"))
    y = -y if neg else y
    if not 5 <= y <= 2500:
        raise HTTPException(422, "Date must be between 5 CE and 2500 CE (range of the JPL excerpt).")
    _validate_date(y, mo, d)
    hh, mm = (int(x) for x in time.split(":"))
    if hh > 23 or mm > 59:
        raise HTTPException(422, f"Time {time} is not a valid hh:mm (00:00–23:59).")
    name, lat, lon = CITIES[city]
    jd_ut = calendar_to_jd(y, mo, d) + (hh + mm / 60) / 24 - lon / 360.0

    ref = tropical_longitudes([jd_ut], ("sun", "moon"))
    ay = float(ref["citra_ayanamsa"][0])
    jd_loc = _local_jd(jd_ut, lon)
    now_h = hh + mm / 60
    sources = {"de441": _describe((ref["sun"][0] - ay) % 360, (ref["moon"][0] - ay) % 360, jd_loc)}
    for key, mname in TEXTS.items():
        m = _model(mname)
        a = float(jd_ut_to_ahargana(jd_ut, m, UJJAIN_LON))   # positions always on Ujjain meridian
        el = elements(np.array([a]), m)
        sources[key] = _describe(float(el["sun"][0]), float(el["moon"][0]), jd_loc)
        jd_end = float(ahargana_to_jd_ut(tithi_end(a, m), m, UJJAIN_LON))
        # hours after local midnight of the selected date (may exceed 24)
        sources[key]["tithi_end_local_hours"] = round((jd_end - jd_ut) * 24 + now_h, 3)
        sources[key]["_jd_end"] = jd_end
    # DE441 end of its own current tithi (for display), seeded at the mean-rate estimate
    de = sources["de441"]
    target = (de["tithi"] * 12.0) % 360.0
    seed = jd_ut + ((target - de["elongation"]) % 360.0) / 12.19
    jd_ref_end = float(ref_crossing(np.array([seed]), target)[0])
    de["tithi_end_local_hours"] = round((jd_ref_end - jd_ut) * 24 + now_h, 3)
    for key in TEXTS:
        # Timing error compares like with like: when DE441 crosses the SAME boundary the text ends at.
        # (Subtracting DE441's own end would mix two boundaries whenever the tithis differ.)
        jd_end = sources[key].pop("_jd_end")
        own_target = (sources[key]["tithi"] * 12.0) % 360.0
        jd_ref_same = float(ref_crossing(np.array([jd_end]), own_target)[0])
        sources[key]["error"] = {
            "sun": round(((sources[key]["sun"] - sources["de441"]["sun"] + 180) % 360) - 180, 4),
            "moon": round(((sources[key]["moon"] - sources["de441"]["moon"] + 180) % 360) - 180, 4),
            "elongation": round(((sources[key]["elongation"] - sources["de441"]["elongation"] + 180) % 360) - 180, 4),
            "tithi_end_hours": round((jd_end - jd_ref_same) * 24.0, 3),
        }
    return {"date": date, "time": time, "city": {"id": city, "name": name, "lat": lat, "lon": lon},
            "jd_ut": jd_ut, "year": float(jd_to_year(jd_ut)), "citra_ayanamsa": round(ay, 4),
            "calendar": "Julian" if (y, mo, d) < (1582, 10, 15) else "Gregorian",
            "labels": TEXT_LABEL, "sources": sources}


def _csv(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise HTTPException(503, f"{path.name} not generated yet — run the analysis scripts.")
    return pd.read_csv(path)


@lru_cache(maxsize=1)
def _epochs() -> dict:
    """Best-fit epochs computed from the grid (cached; first call takes a few seconds)."""
    from analysis.errors import add_errors, best_epoch
    path = GRID / "grid_5_2500_s1.parquet"
    if not path.exists():
        raise HTTPException(503, "Grid not generated yet — run `python -m analysis.build_grid --start 5`.")
    df = add_errors(pd.read_parquet(path))
    unc = GRID / "uncertainty.csv"
    ci = {}
    if unc.exists():
        u = pd.read_csv(unc)
        for _, r in u[u.quantity == "best-fit epoch (CE)"].iterrows():
            ci[r.text] = [round(r.lo), round(r.hi)]
    sens = GRID / "sensitivity_epochs.csv"   # epoch under alternative ΔT models (analysis/sensitivity.py)
    dtm = {}
    if sens.exists():
        s = pd.read_csv(sens)
        s = s[s.variant.str.contains("ΔT")]
        for t, g in s.groupby("text"):
            dtm[t] = [round(g.epoch.min()), round(g.epoch.max())]
    out = {}
    for k in TEXTS:
        b = best_epoch(df, k, "elong")
        out[k] = {"year": b["epochs"][0] if b["epochs"] else None,
                  "range": list(b["range"]) if b["range"] else None,
                  "ci95": ci.get(k),
                  "dt_models": dtm.get(k)}          # block bootstrap + ΔT (analysis/uncertainty.py)
    return out


BIJA_ORDER = [  # grouped for the reader: corrected and consistent · not corrected · corrected but off
    ("venus", "Venus", "fit"), ("jupiter", "Jupiter", "fit"), ("moon_apogee", "Moon’s apsis", "fit"),
    ("moon_node", "Moon’s node", "fit"), ("mars", "Mars", "untouched"), ("moon", "Moon", "untouched"),
    ("mercury", "Mercury", "misfit"), ("saturn", "Saturn", "misfit")]
BIJA_REVS = {"venus": "venus_sighra", "mercury": "mercury_sighra"}


def _bija() -> dict | None:
    """The bīja test (analysis/bija.py): per-body dates of no error and rounding windows."""
    ep, qp = GRID / "bija_epochs.csv", GRID / "bija_quantum.csv"
    if not (ep.exists() and qp.exists()):
        return None
    e, q = pd.read_csv(ep), pd.read_csv(qp)
    best = q[q.n_ok == q.n_ok.max()]
    lo, hi = float(best.year.min()), float(best.year.max())
    mid = q.iloc[(q.year - (lo + hi) / 2).abs().argmin()]
    printed = M.load("surya").raw["bija"]
    num = lambda v: None if pd.isna(v) else round(float(v))
    bodies = []
    for key, label, group in BIJA_ORDER:
        ok = q.loc[q[f"ok_{key}"], "year"]
        r_ss = e[(e.model == "ss") & (e.body == key)].iloc[0]
        r_bj = e[(e.model == "bija") & (e.body == key)].iloc[0]
        bodies.append({"body": key, "label": label, "group": group,
                       "printed": int(printed.get(BIJA_REVS.get(key, key), 0)),
                       "needed": round(float(mid[f"ideal_{key}"]), 1),
                       "text_epoch": num(r_ss.mean_rel_epoch), "bija_epoch": num(r_bj.mean_rel_epoch),
                       "burgess": num(r_bj.burgess_rel_epoch),
                       "window": [num(ok.min()), num(ok.max())] if len(ok) else None})
    return {"window": [round(lo), round(hi)], "n_fit": int(q.n_ok.max()), "n_bodies": len(BIJA_ORDER),
            "needed_at": round(float(mid.year)), "bodies": bodies}


@app.get("/api/drift")
def drift():
    df = _csv(FIG / "fig_elongation_drift.csv")
    t = _csv(FIG / "fig_tithi_timing.csv")
    lt = FIG / "fig_lunar_terms.csv"
    terms = pd.read_csv(lt).replace({np.nan: None}).to_dict(orient="records") if lt.exists() else []
    return {"elongation": df.to_dict(orient="records"), "tithi_timing": t.to_dict(orient="records"),
            "lunar_terms": terms, "epochs": _epochs(), "bija": _bija(), "labels": TEXT_LABEL}


@app.get("/api/eclipses/summary")
def eclipse_summary():
    return {"per_century": _csv(FIG / "fig_eclipses.csv").to_dict(orient="records"),
            "overall": _csv(GRID / "eclipse_summary.csv").to_dict(orient="records"),
            "labels": TEXT_LABEL}


@lru_cache(maxsize=2)
def _eclipse_table(key: str) -> pd.DataFrame:
    p = GRID / f"eclipses_{key}.parquet"
    if not p.exists():
        raise HTTPException(503, "Eclipse audit not generated yet — run `python -m analysis.eclipses`.")
    return pd.read_parquet(p)


@app.get("/api/eclipses")
def eclipses(year: int = Query(..., ge=100, le=2499)):
    """Full moons in a year where any source predicts or records an umbral eclipse."""
    ss, ar = _eclipse_table("ss"), _eclipse_table("ar")
    j0, j1 = calendar_to_jd(year, 1, 1), calendar_to_jd(year + 1, 1, 1)   # Julian/Gregorian as in force
    s_y = ss[(ss.jd_ut >= j0 - 40) & (ss.jd_ut < j1 + 40)].sort_values("jd_ut")
    a_y = ar[(ar.jd_ut >= j0 - 40) & (ar.jd_ut < j1 + 40)].sort_values("jd_ut")
    # pair each SS full moon with the AR full moon nearest in time (same lunation: < 1 day apart)
    pair = pd.merge_asof(s_y.reset_index(drop=True), a_y.add_prefix("ar_"), left_on="jd_ut",
                         right_on="ar_jd_ut", direction="nearest", tolerance=1.0)
    pair = pair[(pair.jd_ut >= j0) & (pair.jd_ut < j1)]
    rows = []
    for _, r in pair.iterrows():
        s = r
        a = None if pd.isna(r.ar_jd_ut) else pd.Series({"kind": r.ar_kind, "predicted": bool(r.ar_predicted),
                                                         "resid_hours": r.ar_resid_hours})
        if not (s.predicted or s.actual or (a is not None and a.predicted)):
            continue
        rows.append({"jd_ut": float(s.jd_ut), "canon_kind": s.canon_kind,
                     "canon_um_mag": None if pd.isna(s.canon_um_mag) else round(float(s.canon_um_mag), 3),
                     "ss_kind": s.kind, "ss_resid_hours": None if pd.isna(s.resid_hours) else round(float(s.resid_hours), 2),
                     "ar_kind": None if a is None else a.kind,
                     "ar_resid_hours": None if a is None or pd.isna(a.resid_hours) else round(float(a.resid_hours), 2)})
    return {"year": year, "events": rows}


@app.get("/api/scorecard")
def scorecard():
    ecl = _csv(GRID / "eclipse_summary.csv").set_index("text")
    ep = _epochs()
    out = {}
    for k in TEXTS:
        out[k] = {"best_epoch": ep[k]["year"], "best_epoch_range": ep[k]["range"],
                  "eclipse_recall": round(float(ecl.loc[k, "recall"]), 4),
                  "eclipse_precision": round(float(ecl.loc[k, "precision"]), 4),
                  "eclipse_timing_median_h": round(float(ecl.loc[k, "resid_median_abs_h"]), 3)}
    return {"labels": TEXT_LABEL, "texts": out}
