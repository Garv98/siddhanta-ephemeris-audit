# Computational Assessment of Classical Indian Astronomical Models

**Accuracy and Long-Term Drift Against Modern Ephemerides**

Open, reproducible audit of the Sūrya Siddhānta and Āryabhaṭīya against JPL DE441:
tithi, nakṣatra, yoga, planetary longitudes and lunar eclipses, 500–2500 CE.

Full plan: [docs/MASTER_PLAN.md](docs/MASTER_PLAN.md)

## Setup
```powershell
py -3.12 -m venv .venv        # or full path to python.exe
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest
```

## Layout
| Path | Purpose |
|---|---|
| `classical/params/*.yaml` | Constants per text (one engine, many texts) |
| `classical/` | ahargaṇa, mean/true longitudes, pañcāṅga, eclipses |
| `modern/` | Skyfield DE441 reference, ΔT, NASA eclipse catalog parser |
| `validation/` | Fidelity tests (Burgess, Pancanga 3.14, Sewell & Dikshit) |
| `analysis/` | Error grids, drift fits, figures |
| `api/` | FastAPI backend (`/api/panchanga`, `/api/drift`, `/api/eclipses`, `/api/scorecard`) |
| `web/` | React + Vite frontend |
| `paper/`, `deck/` | Manuscript and slides |

## Status
- [x] Weeks 1–2: ahargaṇa, mean longitudes, R-sine table
- [x] Weeks 3–4: true longitudes (manda + śīghra), pañcāṅga elements, end-time root finding
- [x] RQ1 fidelity (partial): `pancanga` mode = Pancanga 3.14 port to 1e-9° (Sun, Moon, Mercury, Venus, tithi); 51 tests passing
- [x] Superior planets: validated (corrected Pancanga port 1e-9°; Burgess 1860 example ≤ 1.1′)
- [x] Week 5: JPL DE441 reference (Skyfield, excerpted 490–2510 CE), ΔT, Citrā ayanāṃśa, NASA eclipse canon parser
- [x] Full grid 5–2500 CE (911,300 days, ~2 min). Best-fit epochs: SS ≈ 994 CE (991–1001), Āryabhaṭīya ≈ 553 CE — see [docs/results_log.md](docs/results_log.md)
- [x] Code review (medium): 3 important + 5 nits; fixes applied, regression tests in `validation/test_review_fixes.py`
- [x] Fig. 1 elongation drift (`analysis/figures/`)
- [x] Week 6: window-sensitivity ranges on epochs, tithi end-time deviations (SS median 1.9 h, AR 2.8 h), SS trepidation ayanāṃśa + frame sensitivity, Figs 2–3 (tithi timing, agreement heatmap)
- [x] Analysis protocol frozen before eclipse run ([docs/analysis_protocol.md](docs/analysis_protocol.md))
- [x] Week 7: lunar eclipses vs NASA canon — SS recall 90.5%, precision 82.3%, mid-time median error 21 min; Fig. 4
- [x] Week 8: FastAPI backend + React frontend (pañcāṅga dial, drift explorer, eclipse audit, method)

## Run the app
```
.venv\Scripts\python.exe -m uvicorn api.main:app --port 8000     # terminal 1, from iks/
cd web; npm install; npx vite --host 127.0.0.1 --port 5173       # terminal 2
```
Open http://127.0.0.1:5173. Vite proxies `/api` to port 8000. The drift and eclipse pages need the `data/grid/` outputs from `analysis/`.
- Swiss Ephemeris dropped: pyswisseph has no Python 3.12 wheel. Licence can therefore be MIT (decide before publishing).
- [x] Every constant in `params/*.yaml` checked against Burgess / Clark (open: Āryabhaṭīya quadrant mapping, Kali weekday)
- [x] All numeric claims re-derived independently: `validation/verify_claims.py` (69/69); paper in `paper/` (IJHS, Springer Nature LaTeX)
- [x] Tier 1 (R6): 95% intervals incl. ΔT (`analysis/uncertainty.py`); Burgess 1860 worked example reproduced
  (`validation/test_burgess_1860.py`); superior planets vs corrected Pancanga port; pañcāṅga at true sunrise +
  kṣaya/adhika audit (`analysis/sunrise_audit.py`); parameter vs algorithm split (`analysis/decompose.py`)
- [x] Tier 2: bīja test (`analysis/bija.py`, results_log R7)
- [ ] Tier 2: meridian recovery, festival audit, more texts

## License
Undecided. Swiss Ephemeris was dropped, so nothing forces AGPL; MIT is possible. Add `LICENSE` before publishing.
