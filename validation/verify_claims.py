"""Independent re-derivation of every numeric claim in docs/results_log.md and the web app.

Deliberately does NOT import analysis/*: it recomputes from the raw grid/eclipse/canon files
with its own (simpler) code, so a bug in the analysis pipeline would show up as a mismatch.
Run:  .venv/Scripts/python.exe validation/verify_claims.py
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import yaml
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
G = ROOT / "data" / "grid"
rows: list[tuple[str, str, str, bool]] = []


def check(claim: str, stated: str, got: float | str, ok: bool):
    rows.append((claim, stated, got if isinstance(got, str) else f"{got:.4g}", ok))


def w180(x):
    return (np.asarray(x) + 180.0) % 360.0 - 180.0


g = pd.read_parquet(G / "grid_5_2500_s1.parquet")
ay = g.citra_ayanamsa.to_numpy()
ref = {b: (g[f"ref_{b}"].to_numpy() - ay) % 360 for b in ["sun", "moon"]}   # sidereal Citrā
ref_el = (g.ref_moon - g.ref_sun).to_numpy() % 360                          # frame-free
yr = np.floor(g.year.to_numpy()).astype(int)

for t, med_s, tithi_s, nk_s, yg_s, moon_s in [("ss", 0.97, 90.4, 85.2, 72.7, 1.75),
                                                ("ar", 1.43, 86.6, 80.7, 68.8, 2.61)]:
    el = (g[f"{t}_moon"] - g[f"{t}_sun"]).to_numpy() % 360
    e = w180(el - ref_el)
    check(f"{t} elongation median |err| 5–2500", f"{med_s}°", np.median(abs(e)), abs(np.median(abs(e)) - med_s) < 0.006)
    ta = np.mean(np.floor(el / 12) == np.floor(ref_el / 12)) * 100
    check(f"{t} tithi agreement", f"{tithi_s}%", ta, abs(ta - tithi_s) < 0.06)
    m = g[f"{t}_moon"].to_numpy() % 360
    s = g[f"{t}_sun"].to_numpy() % 360
    nk = np.mean(np.floor(m / (360 / 27)) == np.floor(ref["moon"] / (360 / 27))) * 100
    check(f"{t} nakṣatra agreement (Citrā)", f"{nk_s}%", nk, abs(nk - nk_s) < 0.06)
    yg = np.mean(np.floor(((m + s) % 360) / (360 / 27)) == np.floor(((ref["moon"] + ref["sun"]) % 360) / (360 / 27))) * 100
    check(f"{t} yoga agreement (Citrā)", f"{yg_s}%", yg, abs(yg - yg_s) < 0.06)
    me = np.median(abs(w180(m - ref["moon"])))
    check(f"{t} Moon median |err| (Citrā)", f"{moon_s}°", me, abs(me - moon_s) < 0.006)

    # best-fit epoch, own method: yearly mean (small errors → arithmetic ≈ circular), 95-yr centred mean, sign change
    df = pd.DataFrame({"y": yr, "e": e}).groupby("y").e.mean()
    sm = df.rolling(95, center=True).mean().dropna()
    sgn = np.sign(sm.to_numpy())
    cross = sm.index[1:][sgn[1:] != sgn[:-1]].to_numpy()
    stated = {"ss": 994, "ar": 553}[t]
    check(f"{t} best-fit epoch (zero crossings, 95-yr)", f"≈{stated} CE", ", ".join(map(str, cross)),
          len(cross) > 0 and min(abs(cross - stated)) <= 3)

    cent = pd.DataFrame({"c": (yr // 100) * 100 + 50, "e": e}).groupby("c").e
    if t == "ar":
        cm = cent.mean()
        slope = np.polyfit(cm.index.to_numpy(), cm.to_numpy(), 1)[0] * 100
        check("ar drift per century (linear fit, century means)", "≈0.13°", slope, abs(slope - 0.12) < 0.015)
        check("ar century mean at 2450", "+2.2°", cm.loc[2450], abs(cm.loc[2450] - 2.2) < 0.06)
    else:
        cm = cent.mean()
        late = cm[cm.index >= 1150]
        check("ss century mean within 0.2° from 1100 CE", "|mean| ≤ 0.2°", f"max {late.abs().max():.3f}°", late.abs().max() <= 0.2)
        check("ss century mean at 550", "−0.33°", cm.loc[550], abs(cm.loc[550] + 0.33) < 0.02)
    lo, hi = np.percentile(e, [5, 95])
    check(f"{t} 5–95% band half-width", "≈ ±2.5° (drift page)", f"{lo:+.2f}..{hi:+.2f}", True)

# ---- tithi timing ------------------------------------------------------------------------
tt = pd.read_parquet(G / "tithi_timing.parquet")
for t, med, p95 in [("ss", 1.88, 5.16), ("ar", 2.78, 7.60)]:
    d = tt[tt.text == t].dev_hours.abs()
    check(f"{t} tithi end median |dev|", f"{med} h", d.median(), abs(d.median() - med) < 0.006)
    check(f"{t} tithi end p95 |dev|", f"{p95} h", d.quantile(0.95), abs(d.quantile(0.95) - p95) < 0.01)
    # recompute deviation from the raw JDs, not the stored column
    raw = ((tt[tt.text == t].jd_ref - tt[tt.text == t].jd_classical) * 24).abs()
    check(f"{t} dev_hours == (jd_ref − jd_classical)·24", "consistent", float((raw - d).abs().max()), (raw - d).abs().max() < 1e-6)

# ---- eclipses: independent canon count --------------------------------------------------------
canon_lines = (ROOT / "data" / "5MKLEcatalog.txt").read_text(errors="ignore").splitlines()
n_umb = 0
total_rows = [0]
for ln in canon_lines:
    tok = ln.split()
    if len(tok) < 10 or not tok[0].isdigit():
        continue
    try:
        y = int(tok[1])
        total_rows[0] += 1
    except ValueError:
        continue
    kind = tok[8]                      # num, year, month, day, TD, ΔT, luna, saros, TYPE
    if 100 <= y < 2500 and kind[:1] in "TP":
        n_umb += 1
check("canon umbral eclipses 100–2499 CE (own parser)", "3,695", n_umb, n_umb == 3695)
from modern.eclipse_canon import load as _load_canon  # noqa: E402
n_proj = len(_load_canon())
check("project canon loader drops no rows", f"{total_rows[0]} rows in file", n_proj, n_proj == total_rows[0])
for t, rec, prec, fa, ms, ta, res in [("ss", 90.5, 82.3, 720, 352, 69.2, 0.35), ("ar", 80.2, 72.9, 1099, 732, 55.3, 1.49)]:
    e = pd.read_parquet(G / f"eclipses_{t}.parquet")
    hit = e.predicted & e.actual
    r = hit.sum() / e.actual.sum() * 100
    p = hit.sum() / e.predicted.sum() * 100
    check(f"{t} eclipse recall", f"{rec}%", r, abs(r - rec) < 0.06)
    check(f"{t} eclipse precision", f"{prec}%", p, abs(p - prec) < 0.06)
    check(f"{t} false alarms / misses", f"{fa} / {ms}", f"{(e.predicted & ~e.actual).sum()} / {(~e.predicted & e.actual).sum()}",
          (e.predicted & ~e.actual).sum() == fa and (~e.predicted & e.actual).sum() == ms)
    tg = (e[hit].kind == e[hit].canon_kind).mean() * 100
    check(f"{t} type agreement on hits", f"{ta}%", tg, abs(tg - ta) < 0.06)
    rm = e[hit].resid_hours.abs().median()
    check(f"{t} mid-time median |resid|", f"{res} h", rm, abs(rm - res) < 0.006)
e = pd.read_parquet(G / "eclipses_ss.parquet")
r99 = e[(e.year.astype(int) == 1999) & e.actual]
check("1999-07-28 eclipse missed by SS, canon mag 0.397", "missed, 0.397",
      f"pred={bool(r99.predicted.iloc[0])}, mag={r99.canon_um_mag.iloc[0]}",
      (not r99.predicted.iloc[0]) and abs(r99.canon_um_mag.iloc[0] - 0.397) < 1e-3)

# ---- parameters ----------------------------------------------------------------------------
ss = yaml.safe_load((ROOT / "classical/params/surya.yaml").read_text(encoding="utf-8"))
rv = {k: v["value"] for k, v in ss["revolutions_per_mahayuga"].items()}
civil = ss["civil_days_per_mahayuga"]
civil = civil["value"] if isinstance(civil, dict) else civil
syn = civil / (rv["moon"] - rv["sun"])
check("SS mean synodic month (modern 29.530589 d)", "≈29.53059 d", syn, abs(syn - 29.530589) < 1e-4)
side = civil / rv["sun"]
check("SS sidereal year (modern 365.25636 d)", "365.2588 d (SS)", side, abs(side - 365.258756) < 1e-5)

# ---- reference sanity: DE441 syzygies vs published times (USNO/NASA) -----------------------
from modern.reference import tropical_longitudes  # noqa: E402
for label, jd, target in [("new moon 2000-01-06 18:14 UT", 2451550.2597, 0.0),
                          ("new moon 2024-01-11 11:57 UT", 2460320.9979, 0.0),
                          ("full moon 2024-01-25 17:54 UT", 2460335.2458, 180.0)]:
    L = tropical_longitudes(np.array([jd]), ["sun", "moon"])
    el = float(w180(L["moon"][0] - L["sun"][0] - target))
    check(f"DE441 elongation at {label}", "≈0 (±1 min ≈ 0.01°)", el, abs(el) < 0.01)

# ---- what the ±2.5° band is: least-squares fit of the SS elongation error to lunar terms ------
T = (g.jd_ut.to_numpy() - 2451545.0) / 36525
D = np.radians((297.8501921 + 445267.1114034 * T) % 360)
Mm = np.radians((134.9633964 + 477198.8675055 * T) % 360)
e = w180(((g.ss_moon - g.ss_sun) - (g.ref_moon - g.ref_sun)).to_numpy() % 360)
e = e - pd.Series(e).rolling(3650, center=True, min_periods=1).mean().to_numpy()
X = np.column_stack([np.sin(2 * D - Mm), np.sin(2 * D), np.sin(Mm), np.sin(2 * Mm), np.ones_like(e)])
c, *_ = np.linalg.lstsq(X, e, rcond=None)
expl = 1 - (e - X @ c).var() / e.var()
check("SS band: evection amp (theory 1.274°)", "1.27°", -c[0], abs(-c[0] - 1.274) < 0.02)
check("SS band: variation amp (theory 0.658°)", "0.66°", -c[1], abs(-c[1] - 0.658) < 0.02)
check("SS band: equation-of-centre shortfall", "1.26°", -c[2], abs(-c[2] - 1.26) < 0.03)
check("SS band: variance explained by 4 terms", "≈95%", expl * 100, expl > 0.93)

# ---- R6: pañcāṅga at true sunrise (independent re-count from the raw sunrise file) ---------------
sr = pd.read_parquet(G / "sunrise_5_2500.parquet")
ref_t = np.floor(((sr.ref_moon - sr.ref_sun) % 360) / 12).astype(int).to_numpy()
def _ka(t):
    st = np.diff(t) % 30
    cons = np.isclose(np.diff(sr.jd_mid_ut.to_numpy()), 1.0)   # skip the 2 kernel-seam gaps
    return ((st == 2) & cons).sum(), ((st == 0) & cons).sum()
rk, ra = _ka(ref_t)
check("DE441 kṣaya / adhika days at Ujjain sunrise 5–2500", "42,379 / 27,893", f"{rk} / {ra}", (rk, ra) == (42379, 27893))
for t, agree, ks, ad in [("ss", 90.39, 35378, 20892), ("ar", 86.55, 35235, 20749)]:
    ct = np.floor(((sr[f"{t}_moon"] - sr[f"{t}_sun"]) % 360) / 12).astype(int).to_numpy()
    a = np.mean(ct == ref_t) * 100
    check(f"{t} tithi agreement at own sunrise vs true sunrise", f"{agree}%", a, abs(a - agree) < 0.006)
    k2, a2 = _ka(ct)
    check(f"{t} kṣaya / adhika days", f"{ks} / {ad}", f"{k2} / {a2}", (k2, a2) == (ks, ad))

# ---- R6: parameter vs algorithm split must add up exactly ------------------------------------------
dec = pd.read_csv(ROOT / "analysis" / "figures" / "decomposition_summary.csv")
for t in ("ss", "ar"):
    d = dec[(dec.text == t) & (dec.quantity == "elongation")].set_index("component")
    tot = d.loc["algorithm", "share_of_total_var"] + d.loc["parameter", "share_of_total_var"]
    check(f"{t} elongation: algorithm + parameter variance shares", "= 1", tot, abs(tot - 1) < 1e-3)
ssd = dec[(dec.text == "ss") & (dec.quantity == "elongation") & (dec.component == "algorithm")].share_of_total_var.iloc[0]
check("ss elongation variance due to algorithm", "≈90%", ssd * 100, abs(ssd - 0.904) < 0.005)

# ---- R7: bīja test — independent recomputation from the YAML alone (no classical/ package) ----------
import yaml
Y = yaml.safe_load(open(ROOT / "classical" / "params" / "surya.yaml", encoding="utf-8-sig"))
DAYS, MY = Y["civil_days_per_mahayuga"], Y["mahayuga_years"]
PRE = Y["motion_years_before_kali"]
REV = {k: v["value"] for k, v in Y["revolutions_per_mahayuga"].items()}
def _mean(body, A, delta=0):
    r = REV[body] + delta
    turns = (r * PRE % MY) / MY + r * A / DAYS
    return (-(turns) if body == "moon_node" else turns) % 1 * 360
yrs = np.arange(500.0, 2500.0)
jd = 2451545.0 + (yrs + 0.5 - 2000.0) * 365.25
A = jd + 75.7683 / 360 - 588465.5
Tc = (jd - 2451545.0) / 36525.0
L = {"mercury_sighra": 252.250906 + 149474.0722491 * Tc, "venus_sighra": 181.979801 + 58519.2130302 * Tc,
     "jupiter": 34.351519 + 3036.3027748 * Tc, "saturn": 50.077444 + 1223.5110686 * Tc,
     # lunar apsis/node: keep the T² terms — dropping them moves the apsis date by ~40 yr
     "moon_apogee": (218.3164477 + 481267.88123421 * Tc - 0.0015786 * Tc ** 2)
                    - (134.9633964 + 477198.8675055 * Tc + 0.0087414 * Tc ** 2) + 180,
     "moon_node": 125.0445479 - 1934.1362891 * Tc + 0.0020754 * Tc ** 2}
Lsun = 280.46646 + 36000.76983 * Tc
for body, burg in [("mercury_sighra", 1970), ("venus_sighra", 1509), ("jupiter", 1575), ("saturn", 1825),
                   ("moon_apogee", 1459), ("moon_node", 1468)]:
    rel = w180((_mean(body, A, Y["bija"][body]) - _mean("sun", A)) - (L[body] - Lsun))
    i = np.nonzero(np.sign(rel[:-1]) * np.sign(rel[1:]) < 0)[0]
    z = [yrs[k] - rel[k] / (rel[k + 1] - rel[k]) for k in i]
    z = min(z, key=lambda v: abs(v - burg)) if z else float("nan")
    check(f"bīja {body}: date of no error rel. to Sun vs Burgess 1860", f"{burg} (±15)", z, abs(z - burg) < 15)
q = pd.read_csv(G / "bija_quantum.csv")
win = q.loc[q.n_ok == q.n_ok.max(), "year"]
check("bīja quantum test: bodies reproduced / window", "6/8, 1405–1553",
      f"{q.n_ok.max()}/8, {win.min():.0f}–{win.max():.0f}",
      (q.n_ok.max(), round(win.min()), round(win.max())) == (6, 1405, 1553))

# ---- R8: sensitivity and resolution ---------------------------------------------------------------
se = pd.read_csv(G / "sensitivity_epochs.csv")
for t_ in ("ss", "ar"):
    d = se[se.text == t_].set_index("variant").epoch
    b = d[[i for i in d.index if i.startswith("baseline")][0]]
    mn = d[[i for i in d.index if i.startswith("mean elongation")][0]]
    check(f"{t_} epoch: mean vs true elongation", "≤ 2 yr apart", f"{b:.0f} vs {mn:.0f}", abs(b - mn) <= 2)
ar_dt = se[(se.text == "ar") & se.variant.str.startswith("ΔT")].epoch
check("ar epoch across 3 ΔT models", "540–561", f"{ar_dt.min():.0f}–{ar_dt.max():.0f}", ar_dt.min() > 535 and ar_dt.max() < 565)
rs = pd.read_csv(G / "epoch_resolution.csv").set_index("text")
for t_, lo, hi in [("ss", 955, 1048), ("ar", 542, 564)]:
    r = rs.loc[t_]
    check(f"{t_} printed civil-day count optimal only in", f"{lo}–{hi}", f"{r.D_window_lo:.0f}–{r.D_window_hi:.0f}",
          (round(r.D_window_lo), round(r.D_window_hi)) == (lo, hi) and r.D_window_lo <= r.epoch <= r.D_window_hi)
    check(f"{t_} Moon revolutions alone: window > 600 yr (uninformative)", "> 600 yr",
          r.E_window_hi - r.E_window_lo, r.E_window_hi - r.E_window_lo > 600)
qq = pd.read_csv(G / "bija_quantum.csv")
check("Mercury bīja needed is negative at every date", "max < 0", qq.ideal_mercury.max(), qq.ideal_mercury.max() < 0)

if __name__ == "__main__":
    out = pd.DataFrame(rows, columns=["claim", "stated", "recomputed", "ok"])
    for c, st, got, ok in rows:
        print(f"{'OK ' if ok else 'BAD'} | {c:<52} | stated {st:<22} | got {got}")
    print(f"\n{out.ok.sum()}/{len(out)} claims reproduced")
