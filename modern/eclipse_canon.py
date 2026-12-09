"""Parser for the NASA Five Millennium Canon of Lunar Eclipses (Espenak & Meeus 2009).

Times are TD (≈TT); calendar dates before 1582-10-15 are Julian, Gregorian after.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

CATALOG = Path(__file__).resolve().parents[1] / "data" / "5MKLEcatalog.txt"
MONTHS = {m: i + 1 for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])}
COLS = ["cat", "year", "month", "day", "td", "delta_t_s", "luna", "saros", "type", "qse",
        "gamma", "pen_mag", "um_mag", "dur_pen_min", "dur_par_min", "dur_tot_min", "lat", "lng"]


def calendar_to_jd(year: int, month: int, day: float) -> float:
    """Astronomical year numbering; Julian calendar before 1582-10-15, else Gregorian."""
    gregorian = (year, month, day) >= (1582, 10, 15)
    if month <= 2:
        year, month = year - 1, month + 12
    b = 0
    if gregorian:
        a = year // 100
        b = 2 - a + a // 4
    return int(365.25 * (year + 4716)) + int(30.6001 * (month + 1)) + day + b - 1524.5


def load(path: Path = CATALOG) -> pd.DataFrame:
    rows = []
    with open(path, encoding="latin-1") as fh:
        for line in fh:
            tok = line.split()
            if len(tok) != len(COLS) or not tok[0].isdigit():
                continue
            rows.append(tok)
    df = pd.DataFrame(rows, columns=COLS)
    df["year"] = df["year"].astype(int)
    df["month"] = df["month"].map(MONTHS)
    df["day"] = df["day"].astype(int)
    hms = df["td"].str.split(":", expand=True).astype(int)
    frac = (hms[0] + hms[1] / 60 + hms[2] / 3600) / 24
    df["jd_td"] = [calendar_to_jd(y, m, d) for y, m, d in zip(df["year"], df["month"], df["day"])] + frac
    for c in ["delta_t_s", "gamma", "pen_mag", "um_mag"]:
        df[c] = pd.to_numeric(df[c])
    df["kind"] = df["type"].str[0]        # N penumbral, P partial, T total
    return df
