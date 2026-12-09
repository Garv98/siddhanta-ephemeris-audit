"""Paper figures (IJHS). Palette: dataviz reference slots 1-2 (validated, CVD ΔE 26.6);
orange < 3:1 contrast → relieved by direct labels, dashed line style, legend, CSV table.
Heatmap: single-hue blue ramp (dataviz sequential), with colorbar + CSV table.

Usage:  python -m analysis.figures data/grid/grid_5_2500_s1.parquet
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

from analysis.errors import add_errors, best_epoch  # noqa: E402

FIG = Path(__file__).resolve().parent / "figures"
TIMING = Path(__file__).resolve().parents[1] / "data" / "grid" / "tithi_timing.parquet"
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
SERIES = {"ss": ("Sūrya Siddhānta", "#257de0", "-"),
          "ar": ("Āryabhaṭīya", "#f47230", "--")}
BLUE_RAMP = LinearSegmentedColormap.from_list(
    "blue", ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"])

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "text.color": INK,
    "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.6, "legend.frameon": False,
})


def century_stats(df: pd.DataFrame, col: str, center="mean") -> pd.DataFrame:
    df = df[(df["year"] >= 100) & (df["year"] < 2500)]       # whole centuries only
    c = (np.floor(df["year"] / 100) * 100 + 50).rename("mid")
    g = df.groupby(c)[col]
    return pd.DataFrame({"center": g.mean() if center == "mean" else g.median(),
                         "p5": g.quantile(0.05), "p95": g.quantile(0.95)})


def _band_lines(ax, stats: dict, center_label: str) -> list:
    table = []
    for key, s in stats.items():
        label, color, ls = SERIES[key]
        table.append(s.add_prefix(f"{key}_"))
        ax.fill_between(s.index, s["p5"], s["p95"], color=color, alpha=0.12, linewidth=0)
        ax.plot(s.index, s["center"], color=color, ls=ls, lw=2, marker="o", ms=4,
                markeredgecolor="white", markeredgewidth=1,
                label=f"{label} ({center_label}, 5–95% band)")
        ax.annotate(label, (s.index[-1], s["center"].iloc[-1]), xytext=(6, 0),
                    textcoords="offset points", va="center", fontsize=8.5, color=INK)
    ax.axhline(0, color=INK, lw=0.8)
    ax.set_xlim(100, 2650)
    ax.set_xlabel("Year (CE)")
    ax.legend(loc="upper left", bbox_to_anchor=(0, -0.16), ncol=2, fontsize=8)
    return table


def _save(fig, name: str, table: pd.DataFrame) -> Path:
    fig.tight_layout()
    FIG.mkdir(exist_ok=True)
    out = FIG / name
    fig.savefig(out.with_suffix(".png"), dpi=300)
    fig.savefig(out.with_suffix(".pdf"))
    table.round(4).to_csv(out.with_suffix(".csv"))
    plt.close(fig)
    return out.with_suffix(".png")


def fig_elongation_drift(df: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(6.8, 3.6), dpi=150)
    table = _band_lines(ax, {k: century_stats(df, f"{k}_err_elong") for k in SERIES}, "mean")
    unc = pd.read_csv(TIMING.parent / "uncertainty.csv")
    for row, key in enumerate(SERIES):
        label, color, _ = SERIES[key]
        u = unc[(unc.text == key) & (unc.quantity == "best-fit epoch (CE)")].iloc[0]
        yr, lo, hi = round(u.point), round(u.lo), round(u.hi)
        ax.axvspan(lo, hi, color=color, alpha=0.10, linewidth=0)
        ax.axvline(yr, color=color, lw=1, ls=":", alpha=0.9)
        ax.annotate(f"{label}: zero ≈ {yr} CE (95%: {lo}–{hi})", (yr, 1),
                    xycoords=("data", "axes fraction"), xytext=(3, -10 - 12 * row),
                    textcoords="offset points", fontsize=8, color=INK2)
    ax.annotate("JPL DE441 = 0", (1900, 0), xytext=(0, -5), textcoords="offset points",
                va="top", fontsize=8, color=INK2)
    ax.set_ylabel("Elongation error, classical − DE441 (°)")
    return _save(fig, "fig_elongation_drift", pd.concat(table, axis=1))


def fig_tithi_timing(timing: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(6.8, 3.6), dpi=150)
    stats = {k: century_stats(timing[timing.text == k], "dev_hours", center="median")
             for k in SERIES}
    table = _band_lines(ax, stats, "median")
    ax.annotate("DE441 = 0; positive ⇒ classical tithi ends early", (1300, 0),
                xytext=(0, -4), textcoords="offset points", va="top", fontsize=8, color=INK2)
    ax.set_ylabel("Tithi end, DE441 − classical (hours)")
    return _save(fig, "fig_tithi_timing", pd.concat(table, axis=1))


def fig_agreement_heatmap(df: pd.DataFrame) -> Path:
    d = df[(df["year"] >= 100) & (df["year"] < 2500)]
    cent = (np.floor(d["year"] / 100) * 100).astype(int)
    rows, labels = [], []
    for key in SERIES:
        for el, name in [("tithi", "tithi"), ("nak", "nakṣatra"), ("yoga", "yoga")]:
            rows.append(d.groupby(cent)[f"{key}_{el}_ok"].mean() * 100)
            labels.append(f"{SERIES[key][0]} · {name}")
    mat = pd.DataFrame(rows, index=labels)
    fig, ax = plt.subplots(figsize=(7.2, 2.6), dpi=150)
    im = ax.imshow(mat.to_numpy(), aspect="auto", cmap=BLUE_RAMP, vmin=40, vmax=100)
    ax.set_yticks(range(len(labels)), labels, fontsize=8)
    ax.set_xticks(range(0, mat.shape[1], 2), [f"{c}" for c in mat.columns[::2]], fontsize=7.5)
    ax.set_xticks(np.arange(-0.5, mat.shape[1]), minor=True)
    ax.set_yticks(np.arange(-0.5, len(labels)), minor=True)
    ax.grid(False)
    ax.grid(which="minor", color="white", linewidth=2)     # 2px surface gap between cells
    ax.tick_params(which="minor", length=0)
    ax.axhline(2.5, color="white", lw=5)
    ax.set_xlabel("Century (CE, start year)")
    cb = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.01)
    cb.set_label("Agreement with DE441 (%)", color=INK2)
    cb.outline.set_visible(False)
    return _save(fig, "fig_agreement_heatmap", mat)


def fig_eclipses() -> Path:
    """Small multiples (shared x): recall, precision, median |timing residual| per century."""
    grid = TIMING.parent
    fig, axes = plt.subplots(1, 3, figsize=(7.4, 2.9), dpi=150, sharex=True)
    tables = []
    for key, (label, color, ls) in SERIES.items():
        m = pd.read_parquet(grid / f"eclipses_{key}.parquet")
        m = m[(m.year >= 100) & (m.year < 2500)]
        c = (np.floor(m.year / 100) * 100 + 50).rename("mid")
        hit = m.predicted & m.actual
        t = pd.DataFrame({
            "recall": hit.groupby(c).sum() / m.actual.groupby(c).sum() * 100,
            "precision": hit.groupby(c).sum() / m.predicted.groupby(c).sum() * 100,
            "timing_h": m[hit].resid_hours.abs().groupby(c[hit]).median()})
        tables.append(t.add_prefix(f"{key}_"))
        for ax, col in zip(axes, t.columns):
            ax.plot(t.index, t[col], color=color, ls=ls, lw=2, marker="o", ms=3.5,
                    markeredgecolor="white", markeredgewidth=0.8, label=label)
    titles = ["Recall (%)", "Precision (%)", "Median |mid-time error| (h)"]
    for ax, title in zip(axes, titles):
        ax.set_title(title, loc="left", fontsize=9, color=INK)
        ax.set_xlim(100, 2500)
        ax.set_xticks([500, 1500, 2500])
    for ax in axes[:2]:
        ax.set_ylim(30, 100)
    axes[2].set_ylim(bottom=0)
    axes[1].set_xlabel("Year (CE)")
    axes[0].legend(loc="lower left", fontsize=7.5)
    return _save(fig, "fig_eclipses", pd.concat(tables, axis=1))


def fig_lunar_terms() -> Path:
    """Spread of the elongation error as each missing lunar term is fitted and removed."""
    t = pd.read_csv(FIG / "fig_lunar_terms.csv")
    fig, ax = plt.subplots(figsize=(6.8, 3.3), dpi=150)
    steps = sorted(t.step.unique())
    labels = ["as computed"] + [f"− {r.term} ({r.argument}, {r.amplitude_deg:.2f}°)"
                                for r in t[(t.text == "ss") & (t.step > 0)].itertuples()]
    for j, (key, (label, color, _)) in enumerate(SERIES.items()):
        d = t[t.text == key].set_index("step")
        y = np.arange(len(steps)) * 1.0 + (0.17 if j == 0 else -0.17)
        ax.hlines(y, d.loc[steps, "p05"], d.loc[steps, "p95"], color=color, lw=6, capstyle="round",
                  label=f"{label}: 5–95% range")
        for yi, st in zip(y, steps):
            if key == "ss":
                ax.annotate(f"σ {d.loc[st, 'sd_deg']:.2f}°  ({d.loc[st, 'variance_explained'] * 100:.0f}% explained)",
                            (d.loc[st, "p95"], yi), xytext=(8, 0), textcoords="offset points",
                            va="center", fontsize=7.5, color=INK2)
    ax.set_yticks(np.arange(len(steps)), labels, fontsize=7.8)
    ax.invert_yaxis()
    ax.axvline(0, color=INK, lw=0.8)
    ax.set_xlim(-3, 5.4)
    ax.set_xticks(range(-3, 4))
    ax.set_xlabel("Elongation error after removing the drift (°)")
    ax.grid(axis="y", visible=False)
    ax.legend(loc="upper left", bbox_to_anchor=(0, -0.2), ncol=2, fontsize=7.5)
    return _save(fig, "fig_lunar_terms_paper", t.set_index(["text", "step"]))


def fig_bija() -> Path:
    """Rounding windows of the bīja: years in which each printed correction is the right multiple of 4."""
    e = pd.read_csv(TIMING.parent / "bija_epochs.csv")
    q = pd.read_csv(TIMING.parent / "bija_quantum.csv")
    order = [("venus", "Venus"), ("jupiter", "Jupiter"), ("moon_apogee", "Moon's apsis"),
             ("moon_node", "Moon's node"), ("mars", "Mars (0)"), ("moon", "Moon (0)"),
             ("mercury", "Mercury"), ("saturn", "Saturn")]
    best = q[q.n_ok == q.n_ok.max()].year
    fig, ax = plt.subplots(figsize=(6.8, 3.4), dpi=150)
    ax.axvspan(best.min(), best.max(), color=SERIES["ss"][1], alpha=0.10, lw=0)
    ax.annotate(f"{best.min():.0f}–{best.max():.0f}", ((best.min() + best.max()) / 2, 1), xycoords=("data", "axes fraction"),
                xytext=(0, 3), textcoords="offset points", ha="center", fontsize=8, color=SERIES["ss"][1])
    rows = []
    for i, (k, lab) in enumerate(order):
        ok = q.year[q[f"ok_{k}"]]
        off = k in ("mercury", "saturn")
        col = "#9a9a9a" if off else SERIES["ss"][1]
        if len(ok):
            ax.hlines(i, max(ok.min(), 700), min(ok.max(), 2200), color=col, lw=7, alpha=0.45, capstyle="round")
        t0 = e[(e.model == "ss") & (e.body == k)].mean_rel_epoch.iloc[0]
        t1 = e[(e.model == "bija") & (e.body == k)].mean_rel_epoch.iloc[0]
        bg = e[(e.model == "bija") & (e.body == k)].burgess_rel_epoch.iloc[0]
        if pd.notna(t0) and pd.notna(t1) and abs(t1 - t0) > 1:
            ax.annotate("", (t1, i), (t0, i), arrowprops=dict(arrowstyle="->", color=INK2, lw=0.8, ls=":"))
            ax.plot(t0, i, "o", mfc="white", mec=INK2, ms=5)
        if pd.notna(bg):
            ax.plot(bg, i, "o", mfc="none", mec=INK, ms=10, mew=1)
        if pd.notna(t1):
            ax.plot(t1, i, "o", color=SERIES["ss"][1], ms=6, mec="white", mew=1)
        rows.append({"body": k, "window_lo": ok.min() if len(ok) else None, "window_hi": ok.max() if len(ok) else None,
                     "text_epoch": t0, "bija_epoch": t1, "burgess": bg})
    ax.set_yticks(range(len(order)), [l for _, l in order], fontsize=8)
    ax.invert_yaxis()
    ax.set_xlim(700, 2200)
    ax.set_xlabel("Year (CE)")
    ax.grid(axis="y", visible=False)
    from matplotlib.lines import Line2D
    h = [Line2D([], [], color=SERIES["ss"][1], lw=7, alpha=0.45, label="printed bīja is the right rounding"),
         Line2D([], [], marker="o", ls="", mfc="white", mec=INK2, label="no error, text as written"),
         Line2D([], [], marker="o", ls="", color=SERIES["ss"][1], label="no error, with bīja"),
         Line2D([], [], marker="o", ls="", mfc="none", mec=INK, ms=9, label="Burgess (1860)")]
    ax.legend(handles=h, loc="upper left", bbox_to_anchor=(0, -0.16), ncol=4, fontsize=7.2, handletextpad=0.3, columnspacing=1)
    return _save(fig, "fig_bija_paper", pd.DataFrame(rows))


def main(path: str):
    df = add_errors(pd.read_parquet(path))
    print("wrote", fig_elongation_drift(df))
    print("wrote", fig_agreement_heatmap(df))
    if TIMING.exists():
        print("wrote", fig_tithi_timing(pd.read_parquet(TIMING)))
    if (TIMING.parent / "eclipses_ss.parquet").exists():
        print("wrote", fig_eclipses())
    print("wrote", fig_lunar_terms())
    print("wrote", fig_bija())


if __name__ == "__main__":
    main(sys.argv[1])
