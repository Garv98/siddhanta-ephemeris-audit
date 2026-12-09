import pytest

from modern import eclipse_canon as ec


def test_calendar_to_jd_known_values():
    assert ec.calendar_to_jd(2000, 1, 1.5) == 2451545.0           # J2000.0
    assert ec.calendar_to_jd(-3101, 2, 18) == pytest.approx(588465.5)  # Kali epoch (Julian)
    assert ec.calendar_to_jd(1582, 10, 15) - ec.calendar_to_jd(1582, 10, 4) == 1


@pytest.mark.skipif(not ec.CATALOG.exists(), reason="catalogue not downloaded")
def test_catalog_parses():
    df = ec.load()
    assert len(df) == 12064
    row = df[(df.year == 1999) & (df.month == 7) & (df.day == 28)]
    assert len(row) == 1 and row.kind.iloc[0] == "P"
