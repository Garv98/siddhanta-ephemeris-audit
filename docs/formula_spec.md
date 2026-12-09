# Formula specification (fill from primary texts — Week 1)

Each entry: formula, source verse, implementation file, interpretive choice, status.
Verse numbers below are approximate placeholders — confirm each against the Burgess scan.

| # | Quantity | Source | Code | Status |
|---|---|---|---|---|
| 1 | Mahāyuga constants, revolutions | SS I.29–44 (Burgess) | `params/surya.yaml` | ☐ verify vs scan |
| 2 | Kali epoch & ahargaṇa | SS I.45–53 | `ahargana.py` | ✅ tested (1 Jan 2024 = 1,871,845) |
| 3 | Motion before Kali (452.75 MY) | SS I.24, I.45 | `mean.py` | ✅ tested (apogee 90°, node 180°) |
| 4 | Apsides/nodes per kalpa | SS I.41–44 | `mean.kalpa_mean_longitude` | ✅ Sun apogee 77.12° |
| 5 | Sine table (24 R-sines, R = 3438) | SS II.15–27 | `sine_table.py` | ✅ tested (≤1.5′ from true sine) |
| 6 | Manda correction, pulsating epicycle | SS II.34–39 | `true_.py` | ✅ pancanga-mode = oracle to 1e-9° |
| 7 | Śīghra correction, four-step procedure | SS II.40–45 | `true_.py` | ✅ Mercury/Venus = oracle; Mars/Jup/Sat ☐ no oracle yet |
| 9a | Tithi/nakṣatra end-time root finding | — | `panchanga.py` | ✅ tested |
| 8 | Deśāntara, bhujāntara, cara | SS I.60–II.61 | `sunrise.py` | ☐ |
| 9 | Tithi/nakṣatra/yoga/karaṇa | SS II.64–69 | `panchanga.py` | ☐ |
| 10 | Ayanāṃśa (trepidation) | SS III.9–12 | `ayanamsa.py` | ☐ |
| 11 | Lunar eclipse | SS IV | `eclipse.py` | ☐ |
| 12 | Āryabhaṭīya parameters | Gītikāpāda 3–9 (Shukla & Sarma) | `params/aryabhata.yaml` | ☐ verify |

Interpretive choices log:
- Ahargaṇa counted in Ujjain local mean time; integer at local midnight (ārdharātrika).
- Two engine modes: `faithful` (pulsating epicycles, R-sine table, moving apsides) and
  `pancanga` (Pancanga 3.14 simplifications: averaged epicycles, exact trig, fixed apsides).
  Measured interpretation gap (1000 dates, 500–2050 CE): Sun/Moon ≈ 0.03°, Mercury ≈ 0.37°, Venus ≈ 0.44°.
- RESOLVED: Mercury śīghra epicycle — Burgess II.36-37 prints 133/132 (ours correct). Pancanga's
  131.5° is its own deviation from the text; documented as part of the interpretation gap.
- VERIFIED 2026-12-05: all SS constants vs Burgess (archive.org dli.bengal.10689.17955);
  Āryabhaṭīya revolutions/apsides/nodes/epicycles vs Clark 1930 (archive.org TheAryabhatiyaOfAryabhata).
- Kali motion years: Burgess's 1,953,720,000 is to end of Kṛta; +2,160,000 (Tretā+Dvāpara) = 1,955,880,000.
- Āryabhaṭa epoch positions (apogee 90°, node 180°) are DERIVED from 3 yugapadas × revolutions, not stated.
- OPEN: Āryabhaṭa epicycle quadrant mapping (I.8 "1st & 3rd" → odd, I.9 → even) and Kali weekday
  (Wednesday/Thursday wording) — confirm with Shukla & Sarma (1976).
- Oracle caveat: `panchanga` 0.1.2 `get_true_long` uses mean Sun as mean planet for Mars/Jupiter/Saturn
  (porting bug) → validate superior planets against Pancanga 3.14 Perl or hand-worked Burgess example.
- Numerical: epoch offsets (452.75 MY of motion) computed in exact integer arithmetic; naive float
  lost ~1e-3° for the Moon.
