import pytest
from fastapi.testclient import TestClient

from api.main import app
from modern.reference import DATA

pytestmark = pytest.mark.skipif(not (DATA / "de441_1969_2510.bsp").exists(),
                                reason="DE441 excerpt not downloaded")
client = TestClient(app)


def test_cities():
    r = client.get("/api/cities")
    assert r.status_code == 200 and any(c["id"] == "ujjain" for c in r.json())


def test_panchanga_2024_jan_1():
    r = client.get("/api/panchanga", params={"date": "2024-01-01", "time": "06:00", "city": "ujjain"})
    assert r.status_code == 200
    j = r.json()
    assert j["calendar"] == "Gregorian"
    assert j["sources"]["de441"]["vara"] == "Soma"            # Monday
    assert set(j["sources"]) == {"ss", "ar", "de441"}
    assert abs(j["sources"]["ss"]["error"]["moon"]) < 5
    assert abs(j["sources"]["ss"]["error"]["tithi_end_hours"]) < 10
    assert 23 < j["citra_ayanamsa"] < 25


def test_panchanga_julian_date_and_range():
    assert client.get("/api/panchanga", params={"date": "1000-06-01"}).json()["calendar"] == "Julian"
    assert client.get("/api/panchanga", params={"date": "3000-01-01"}).status_code == 422
    assert client.get("/api/panchanga", params={"date": "2024-01-01", "city": "atlantis"}).status_code == 404


def test_eclipses_year_2000():
    r = client.get("/api/eclipses", params={"year": 2000})
    assert r.status_code == 200
    kinds = [e["canon_kind"] for e in r.json()["events"]]
    assert "T" in kinds          # 2000-01-21 and 2000-07-16 totals


@pytest.mark.parametrize("date,time", [("2024-13-01", "06:00"), ("2024-02-30", "06:00"), ("1582-10-10", "06:00"),
                                       ("2024-01-01", "29:99"), ("1100-02-30", "06:00")])
def test_panchanga_rejects_impossible_dates(date, time):
    assert client.get("/api/panchanga", params={"date": date, "time": time}).status_code == 422


def test_julian_leap_day_accepted():
    # 1100 is a leap year in the Julian calendar (but would not be in the Gregorian)
    assert client.get("/api/panchanga", params={"date": "1100-02-29"}).status_code == 200


@pytest.mark.parametrize("date", ["2024-01-16", "2024-01-30", "2024-02-09"])
def test_tithi_end_error_compares_same_boundary(date):
    # Review finding: on days where a text and DE441 are in different tithis, the old code
    # subtracted two different 12° boundaries (errors of 17-23 h). Same-boundary errors stay below the dataset maximum (AR 10.7 h).
    j = client.get("/api/panchanga", params={"date": date}).json()
    for k in ("ss", "ar"):
        assert abs(j["sources"][k]["error"]["tithi_end_hours"]) < 11, (k, j["sources"][k]["error"])


def test_eclipse_lookup_pairs_by_time():
    ev = client.get("/api/eclipses", params={"year": 1999}).json()["events"]
    jul = [e for e in ev if e["canon_kind"] == "P"]
    assert len(jul) == 1 and jul[0]["ss_kind"] == "N"             # 1999-07-28 partial, missed by SS


def test_drift_bija_block():
    b = client.get("/api/drift").json()["bija"]
    assert b["window"] == [1405, 1553] and (b["n_fit"], b["n_bodies"]) == (6, 8)
    by = {r["body"]: r for r in b["bodies"]}
    assert by["mercury"]["printed"] == -16 and by["saturn"]["printed"] == 12 and by["mars"]["printed"] == 0
    assert all(r["group"] == "misfit" for k, r in by.items() if k in ("mercury", "saturn"))
    for k in ("venus", "jupiter", "moon_apogee", "moon_node", "mars", "moon"):
        lo, hi = by[k]["window"]
        assert lo <= 1405 and hi >= 1553, k
