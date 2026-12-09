"""Tier-1 item 3: the pañcāṅga at SUNRISE (the instant that defines the civil day), Ujjain, 5–2500 CE.

For every civil day:
  * modern sunrise: DE441 via Skyfield, Sun's centre on the geometric horizon, no refraction
    (the Hindu convention, as in Swiss Ephemeris SE_BIT_HINDU_RISING); reference positions at it;
  * classical sunrise: each text's own rule (classical/sunrise.py); classical positions at it.
Each source's pañcāṅga is read at ITS OWN sunrise — exactly what a calendar maker using that text
would publish — and compared with the modern one.

Also: kṣaya (a tithi skipped between two sunrises) and adhika (a tithi spanning two sunrises) days.
Output: data/grid/sunrise_5_2500.parquet, data/grid/sunrise_summary.csv
Run:   .venv/Scripts/python.exe -m analysis.sunrise_audit
"""
from __future__ import annotations

import time
from pathlib import Path

import numpy as np
import pandas as pd
from skyfield import almanac
from skyfield.api import wgs84

from analysis.build_grid import TEXTS, UJJAIN_LON, jd_to_year, year_to_jd
from classical import model as M
from classical.ahargana import ahargana_to_jd_ut, jd_ut_to_ahargana
from classical.sunrise import sunrise_ahargana
from classical.true_ import true_longitude
from modern.reference import KERNELS, _kernel, timescale, tropical_longitudes

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "grid"
UJJAIN_LAT = 23.1765
NAK = 360 / 27


def modern_sunrises(jd0: float, jd1: float) -> np.ndarray:
    """All Ujjain sunrises (UT JD) between jd0 and jd1, chunked and kept inside each kernel."""
    ts = timescale()
    out = []
    for name, lo, hi in KERNELS:
        a, b = max(jd0, lo + 0.1), min(jd1, hi - 0.1)      # TT bounds; ΔT < 0.1 d here
        if a >= b:
            continue
        k = _kernel(name)
        obs = k["earth"] + wgs84.latlon(UJJAIN_LAT, UJJAIN_LON)
        for c0 in np.arange(a, b, 36525.0):
            c1 = min(c0 + 36525.0, b)
            t, ok = almanac.find_risings(obs, k["sun"], ts.ut1_jd(c0), ts.ut1_jd(c1), horizon_degrees=0.0)
            out.append(t.ut1[ok])
    return np.unique(np.concatenate(out))


def tithi(sun, moon):
    return (np.floor(((moon - sun) % 360) / 12).astype(int) % 30) + 1


def kshaya_adhika(t: np.ndarray, jd: np.ndarray | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Flags on day i comparing the sunrise tithi of day i with day i+1.

    `jd` (civil-day midnights) masks pairs that are not consecutive days (rows dropped at kernel seams).
    """
    step = (t[1:] - t[:-1]) % 30
    consecutive = np.ones(step.shape, bool) if jd is None else np.isclose(np.diff(jd), 1.0)
    kshaya = np.append((step == 2) & consecutive, False)      # one tithi never prevails at a sunrise
    adhika = np.append((step == 0) & consecutive, False)      # the same tithi prevails at two sunrises
    return kshaya, adhika


def build(y0: float = 5, y1: float = 2500) -> pd.DataFrame:
    jd_mid_local = np.arange(np.floor(year_to_jd(y0)) + 0.5, np.floor(year_to_jd(y1)) + 0.5)
    jd_mid_ut = jd_mid_local - UJJAIN_LON / 360.0
    t0 = time.time()
    rises = modern_sunrises(jd_mid_ut[0], jd_mid_ut[-1] + 1)
    idx = np.searchsorted(rises, jd_mid_ut)
    ok = idx < len(rises)
    jd_rise = np.full(jd_mid_ut.shape, np.nan)
    jd_rise[ok] = rises[idx[ok]]
    jd_rise[jd_rise - jd_mid_ut > 0.6] = np.nan           # gap at a kernel seam: no sunrise found
    print(f"modern sunrises: {np.isfinite(jd_rise).sum()} in {time.time() - t0:.0f}s", flush=True)

    df = pd.DataFrame({"jd_mid_ut": jd_mid_ut, "year": jd_to_year(jd_mid_ut), "ref_rise_ut": jd_rise})
    good = np.isfinite(jd_rise)
    ref = tropical_longitudes(jd_rise[good], ("sun", "moon"))
    for c in ("sun", "moon", "citra_ayanamsa"):
        df.loc[good, f"ref_{c}"] = ref[c]
    print(f"reference positions: {time.time() - t0:.0f}s", flush=True)
    for key, name in TEXTS.items():
        m = M.load(name)
        a_mid = jd_ut_to_ahargana(jd_mid_ut, m, UJJAIN_LON)
        a_rise = sunrise_ahargana(a_mid, m, UJJAIN_LAT)
        df[f"{key}_rise_ut"] = ahargana_to_jd_ut(a_rise, m, UJJAIN_LON)
        df[f"{key}_sun"] = true_longitude("sun", a_rise, m) % 360
        df[f"{key}_moon"] = true_longitude("moon", a_rise, m) % 360
        print(f"{key}: classical sunrise positions {time.time() - t0:.0f}s", flush=True)
    return df.dropna().reset_index(drop=True)


def summarize(df: pd.DataFrame) -> pd.DataFrame:
    ref_sid = {b: (df[f"ref_{b}"] - df.ref_citra_ayanamsa) % 360 for b in ("sun", "moon")}
    ref_t = tithi(df.ref_sun.to_numpy(), df.ref_moon.to_numpy())
    jd = df.jd_mid_ut.to_numpy()
    ref_k, ref_a = kshaya_adhika(ref_t, jd)
    rows = []
    for key in TEXTS:
        s, m = df[f"{key}_sun"].to_numpy(), df[f"{key}_moon"].to_numpy()
        t = tithi(s, m)
        k, a = kshaya_adhika(t, jd)
        dt_min = (df[f"{key}_rise_ut"] - df.ref_rise_ut).to_numpy() * 1440
        rows.append({
            "text": key, "days": len(df),
            "sunrise_err_median_min": np.median(dt_min), "sunrise_err_p05_min": np.percentile(dt_min, 5),
            "sunrise_err_p95_min": np.percentile(dt_min, 95),
            "tithi_agree_pct": 100 * np.mean(t == ref_t),
            "nakshatra_agree_pct": 100 * np.mean(np.floor(m / NAK) == np.floor(ref_sid["moon"] / NAK)),
            "yoga_agree_pct": 100 * np.mean(np.floor(((s + m) % 360) / NAK)
                                            == np.floor(((ref_sid["sun"] + ref_sid["moon"]) % 360) / NAK)),
            "ref_kshaya_days": int(ref_k.sum()), "ref_adhika_days": int(ref_a.sum()),
            "kshaya_days": int(k.sum()), "adhika_days": int(a.sum()),
            "kshaya_match_pct": 100 * np.sum(k & ref_k) / ref_k.sum(),
            "adhika_match_pct": 100 * np.sum(a & ref_a) / ref_a.sum(),
        })
    return pd.DataFrame(rows)


def main():
    df = build()
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_parquet(OUT / "sunrise_5_2500.parquet")
    s = summarize(df)
    s.to_csv(OUT / "sunrise_summary.csv", index=False)
    pd.set_option("display.width", 200)
    print(s.round(2).T.to_string())


if __name__ == "__main__":
    main()
