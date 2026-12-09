# Results log

## R8 — Reviewer-proofing: sensitivity, Āryabhaṭīya 553 vs 502, the Pingree objection, Mercury ±16 (2026-12-09)

Code: `analysis/sensitivity.py` → `data/grid/sensitivity_epochs.csv`, `epoch_resolution.csv`, `ar_mercier_style.csv`.

**1. Sensitivity of the elongation epoch**

| Variant | SS | AR |
|---|---|---|
| Baseline (true elongation, Skyfield ΔT = Morrison et al. 2021 splines) | 994 | 553 |
| Mean elongation (text means vs Meeus D) instead of true | 994 | 552 |
| ΔT: Espenak & Meeus 2006 | 976 | 561 |
| ΔT: Morrison & Stephenson 2004 parabola | 1154 | 556 |
| ΔT: Stephenson et al. 2016 parabola | 1064 | 540 |
| Meridian 2° west / 2° east of Ujjain | 1225 / 885 | 592 / 514 |
| Meridian 5° west / 5° east of Ujjain | 2029 / 740 | 648 / 458 |

- Mean vs true longitudes: no effect (≤ 1 yr). The Billard/Mercier "means" objection does not apply.
- AR is robust to ΔT (540–561). SS is not (976–1154): its drift curve is shallow, so any constant
  offset moves the crossing a long way. Report SS as "c. 1000 CE, ±~100 yr depending on ΔT".
- **The epoch is degenerate with the meridian** (AR ≈ −19 yr per degree east; SS ≈ −55 yr/°).
  An elongation-only fit cannot separate the two; Mercier (1987) fitted both jointly.

**2. Āryabhaṭīya 553 vs Mercier 502 ± 5 / Billard ≈ 510 — reconciled.** Dating each body's MEAN
place relative to the Sun (Mercier-style; slow bodies are insensitive to the meridian):
Venus 506, Mars 515, Jupiter 543, lunar apsis 496, node 507, Moon 552, Saturn 605, Mercury 792.
Five of eight lie at 496–543, in line with Mercier and Billard; only the Moon (= elongation) gives
553. The Moon is the body most sensitive to the meridian: a reference meridian ≈ 2.2–2.7° east of
Ujjain brings the elongation epoch to 502–510. So 553 is not a contradiction, it is the elongation
date on the Ujjain meridian; the paper must say elongation alone fixes only a line in
(epoch, meridian), and quote the per-body dates beside it.

**3. Pingree–Plofker objection (minimum-error year as an artefact of integer yuga parameters).**
In a yuga text all mean positions are 0 at Kali, so the elongation error at any date is fixed by two
integers, each admissible only in steps of 4: Moon revolutions E and civil days D. One-integer tests
(years in which the printed value is the best admissible choice):

| | elongation step at epoch | printed value optimal in |
|---|---|---|
| SS Moon revolutions E | 1.37° | 284–2452 CE (uninformative) |
| SS civil days D | 0.046° | 955–1048 CE |
| AR Moon revolutions E | 1.22° | 237–948 CE (uninformative) |
| AR civil days D | 0.041° | 542–564 CE |

Pingree is right about the Moon's revolution number: alone it cannot date anything. But the day count
(equivalently the length of the year in days) tunes the elongation in 0.04° steps, and the printed
day counts are the best possible choice only within ≈ 950–1050 (SS) and ≈ 540–565 (AR). The epoch is
therefore genuinely encoded in the parameters, not an artefact of rounding. This shows the constants are
consistent with tuning near those dates; it does not by itself prove observation.

**4. Mercury bīja sign.** Burgess (−16) vs Rupa, Venugopal & Rao 2014 (+16, Makaranda-derived).
The correction needed relative to the Sun is negative at every date 5–2500 CE (−8.5 to −64.5
revolutions). With −16 the printed value is the right rounding in 1848–2105; with +16 at no date at
all, and Mercury would never be error-free. +16 is incompatible with any dating; most likely a sign
convention or transcription issue in the Makaranda-derived table — check Pingree's edition.

## R7 — Tier 2: the bīja test (2026-12-06)

Question: the bīja (Burgess & Whitney 1860, note to i.29-34, after Bentley) changes the revolutions per
mahāyuga of Mercury's and Venus's śīghroccas (−16, −12), Jupiter (−8), Saturn (+12), the lunar apsis (−4)
and node (+4). If it was fitted to the sky, when? Code: `analysis/bija.py`; model `M.load("surya_bija")`.

Fidelity: the bīja table read from the scan (p. 20) reproduces Burgess's own bīja mean places for
1 Jan 1860 to < 1.3″ for all six bodies (`validation/test_bija.py`).

Burgess's method (error relative to the Sun → date of no error), redone with modern mean elements
(Meeus Table 31.A; Sun/Moon ch. 25, 47; including the T² terms). Our dates against his 1860 table:

| Body | text: ours / Burgess | with bīja: ours / Burgess | DE441 true places, bīja |
|---|---|---|---|
| Mercury | none in 5–2500 / 3271 | 1973 / 1970 | n/a¹ |
| Venus | 947 / 941 | 1509 / 1509 | n/a¹ |
| Mars (no bīja) | 1452 / 1455 | 1452 / 1455 | 1470 |
| Jupiter | 831 / 832 | 1575 / 1575 | 1603 |
| Saturn | 852 / 857 | 1823 / 1825 | 1916 |
| Moon (no bīja) | 993 / 1067² | 993 / 1067² | 994 |
| Lunar apsis | 1244 / 1252 | 1448 / 1459 | — |
| Lunar node | 1182 / — | 1476 / 1468 | — |

¹ A yearly-mean true-place error cannot see an inner planet's śīghrocca error (it averages to the Sun's).
² Burgess used the 1860 Nautical Almanac lunar acceleration; DE441 and Meeus agree on 993.

- Reproduction: every bīja date agrees with Burgess within 11 yr (verify_claims, independent code).
- The six corrected bodies move from scattered dates (text: mean 1011, sd 190) to the 15th–20th c.
  (bīja: mean 1634, sd 214; median 1542). Burgess's 1541 is the mean over 8 bodies including Mars and
  the Moon; ours on the same 8 is 1531.
- Absolute (Citrā-frame) errors scatter more (bīja sd 391), as Burgess said: the Sun is the standard.
- **New: quantisation test.** The bīja values are multiples of 4, so each body fixes a window, not a date:
  a reviser at year t would print 4·round(Δ*(t)/4), where Δ* zeroes the error relative to the Sun.
  The printed values (and 0 for Mars and the Moon) are reproduced for **6 of 8 bodies at once in
  1405–1553 CE**: Venus, Mars, Jupiter, Moon, apsis, node. The two outliers:
  Mercury (printed −16, ideal ≈ −24 in 1500: under-corrected; Mercury is the hardest planet to observe)
  and Saturn (printed +12, ideal ≈ +8.6 from mean elements, ≈ +9.3 from DE441 true places, which
  include the great inequality: still rounds to +8, so over-corrected).
- Consequence for R2: SS's elongation epoch (≈ 994 CE) is NOT the bīja era. The bīja leaves the Sun and
  Moon untouched; the two dates measure different things (text constants vs a later revision).

Outputs: `data/grid/bija_epochs.csv`, `data/grid/bija_quantum.csv`, `analysis/figures/fig_bija.csv`.

## R6 — Tier 1: uncertainty, fidelity, sunrise, parameter vs algorithm (2026-12-06)

**1. Uncertainty** (`analysis/uncertainty.py` → `data/grid/uncertainty.csv`; 19-yr block bootstrap,
2,000 replicates; ΔT σ = 0.8·t² s, Morrison & Stephenson 2004, fully correlated across years)

| | point | sampling only | ΔT only | **combined 95%** |
|---|---|---|---|---|
| SS best-fit epoch | 994 CE | 991–998 | 965–1022 | **964–1025** (38-yr blocks: similar; replicates re-centred on the point estimate after code review, 2026-12-09) |
| AR best-fit epoch | 553 CE | 552–556 | 533–572 | **531–573** |

ΔT dominates: the error curve is shallow (SS ≈ 0.0007°/yr), so a 0.008° (54 s at 1000 CE) shift in the
reference moves the crossing ~30 yr. Report epochs WITH this interval. Agreement rates are tight
(SS tithi 90.41% [90.26, 90.53]; nakṣatra 85.2 [84.3, 86.2]; yoga 72.7 [70.2, 75.5]); eclipse recall
SS 90.5 [88.7, 92.2], precision 82.3 [80.7, 83.8]; SS eclipse timing 0.35 h [0.31, 0.41].

**2. Fidelity of the faithful engine** (`validation/test_burgess_1860.py`, `test_vs_pancanga.py`)
- Burgess's own worked example, 1 Jan 1860: mean places of 9 bodies at Ujjain midnight match to ≤ 1.1″;
  TRUE places of Sun, Moon and all five planets (midnight at Washington = Ujjain + 0.4245 d) match to
  ≤ 1.1′ (Burgess rounds to 1′ at each step). Days since creation: 714,404,108,572 vs Burgess's …573
  (counting convention; mean places prove the ahargaṇa itself identical).
- Superior planets vs the Pancanga port with its single defect corrected (mean Sun used as the planet's
  mean position): agreement to 10⁻⁹° in `pancanga` mode. Every body now has an external check.

**3. Pañcāṅga at true sunrise** (`classical/sunrise.py`, `analysis/sunrise_audit.py`; 911,297 days, Ujjain)
- Text sunrise (bhujāntara + cara, 24° obliquity) vs DE441 (disc centre, no refraction): SS median
  −0.1 min, 90% within −11.4…+9.9 min — the missing udayāntara (obliquity part of the equation of time).
  AR: −1.0 min, −19.7…+20.9 min.
- Agreement read at each source's own sunrise: SS tithi 90.39%, nakṣatra 85.23%, yoga 72.68%
  (06:00 values: 90.41 / 85.22 / 72.69) → the 06:00 simplification does not bias any headline number.
- **Kṣaya / adhika tithis** (calendar level): DE441 42,379 / 27,893 days; SS 35,378 / 20,892 (−17% / −25%);
  AR 35,235 / 20,749. Same-day match when the real calendar has one: SS 23% / 25%, AR 20% / 12%.
  Mechanism: SS tithi length σ 1.59 h vs 2.00 h real (range 21.5–26.2 h vs 20.1–26.8 h), the missing
  evection/variation again — fewer extreme tithis, so fewer skipped and repeated ones.

**4. Parameters vs algorithm** (`analysis/decompose.py`; text algorithm run on modern mean elements)

| elongation error variance share | algorithm | parameters (mean motions, epochs, apsides) |
|---|---|---|
| Sūrya Siddhānta | **90%** (σ 1.36°) | 10% (σ 0.43°, mean −0.07°) |
| Āryabhaṭīya | 63% | 37% (mean +0.91°: the drift) |

Algorithm error alone is the same for both texts (σ ≈ 1.36°) — the shared Indian lunar theory. SS's
constants are almost perfect for the synodic month; its error is structural. For Sun and Moon taken
separately, the "parameter" share is dominated by the zodiac origin (text frame vs Citrā), a frame
definition rather than a text error — report it as such.

## R5 — Independent verification of all claims (2026-12-06)
`validation/verify_claims.py` re-derives every number in R2–R4 and the web app from the raw grid,
tithi, eclipse and canon files with its own code (no `analysis/` imports): **46/46 reproduced**.
Also checked: DE441 elongation at three published syzygies (|err| < 0.005°), canon row count
12,064 = NASA's stated total, SS synodic month 29.530588 d.

**New finding — the error band is the lunar theory.** Least-squares fit of the SS elongation error
(drift removed) to sin(2D−M′), sin 2D, sin M′, sin 2M′ gives amplitudes −1.271°, −0.659°, −1.262°,
−0.213° (evection 1.274°, variation 0.658°, eq.-of-centre shortfall: SS ≈ 5.03° vs 6.289°;
2nd harmonic 0.214°) and explains ≈ 95% of the variance (residual σ 0.33°). The eq.-of-centre
shortfall ≈ evection amplitude: at syzygy evection acts as −1.27° sin M′, so the texts' undersized
equation of centre is exactly calibrated to new/full moon — which is why eclipse timing (21 min)
is far better than generic tithi timing (1.9 h).

Corrections made after verification:
- Shah (2015) studied **solar** eclipses (Tantrasaṅgraha), not lunar; wording fixed everywhere.
- Mumford (2018) is a general framework, not a test of Āryabhaṭa.
- Bentley's 1091 CE is a latest-possible date, not a composition date.
- Billard's ≈ 510 CE: only secondary sources found — verify in the book before citing.
- NASA data file is the *Catalog* (TP-2009-214173), not the *Canon* (TP-2009-214172).
- AR best-fit epoch is 553–554 across windows (not "identical for every window").
- Frame choice moves sidereal agreement by up to 14 points (AR yoga 68.8 → 82.5 with fitted offset), not 9.
- ΔT σ 140 s at 500 CE ≈ 2.3 min ("a few minutes", not "a minute").
- Pancanga 10⁻⁹° agreement covers Sun, Moon, Mercury, Venus, tithi only; superior planets unvalidated.

## R2 — Corrected after code review (2026-12-06)  ← CURRENT
Changes vs R1: (a) best-fit epoch now = zero-crossing of the centred rolling mean of yearly
circular-mean errors (data-driven), spread over windows 19/57/95/133/190 yr; the R1 quadratic-fit
roots are RETRACTED. (b) Āryabhaṭīya planets now use the text's own step order (Clark III.21-24).
(c) Grid extended to 5–2500 CE (911,300 days; DE441 excerpt 1–490 CE added) so the AR crossing
is not at the data edge.

| Metric | Sūrya Siddhānta | Āryabhaṭīya |
|---|---|---|
| **Elongation zero-crossing (best-fit epoch)** | **≈ 994 CE (991–1001)** | **≈ 553 CE (553–554)** |
| Elongation median abs error, 5–2500 CE | 0.97° | 1.43° |
| Tithi agreement, 5–2500 CE | 90.4% | 86.6% |

Interpretation:
- SS ≈ 994 CE: the 10th–11th c. (Bentley's 1091 CE is his latest-possible date, ~100 yr later;
  report as "c. 1000 CE", not as confirming Bentley exactly). [R7 correction: this is NOT the bīja
  era — the bīja leaves the Sun and Moon untouched, so the elongation epoch dates the text's own
  Moon–Sun constants; the bīja itself dates to 1405–1553, see R7.]
- AR ≈ 553 CE: ~50 yr after composition (499 CE); Billard's ≈ 510 (secondary sources only; check the book before citing) used mean longitudes of each
  body, not elongation — comparable but not identical metrics.
- Āryabhaṭa step-order fix changed AR planet errors only marginally (Mars median 2.668→2.662°).
- Both texts agree to within 0.1° around 100–300 CE, diverging afterwards (AR drifts
  ≈ +0.12°/century; SS plateaus at +0.15 ± 0.05° from 1100 CE).

## R4 — Week 7: lunar eclipses vs NASA canon (2026-12-06; protocol frozen beforehand)
Method: SS ch. IV (Burgess-verified): diameters 6500/480/1600 yojanas × true/mean motion ÷ 15,
sūci shadow, latitude 270′·sin(Moon−node), middle = true opposition. Āryabhaṭīya positions run
through the SAME SS geometry (borrowed diameters/inclination — disclosed). 29,684 oppositions
per text, 100–2500 CE; canon umbral (P+T) = 3,695, all matched to an opposition.
Files: `data/grid/eclipses_{ss,ar}.parquet`, `eclipse_summary.csv`, `fig_eclipses.*`.

| | Sūrya Siddhānta | Āryabhaṭīya |
|---|---|---|
| Recall (canon eclipses predicted) | **90.5%** (3343/3695) | 80.2% |
| Precision (predictions real) | 82.3% | 72.9% |
| False alarms / misses | 720 / 352 | 1099 / 732 |
| Type agreement (P vs T) on hits | 69.2% | 55.3% |
| Mid-time residual median abs | **0.35 h (21 min)** | 1.49 h |
| Mid-time residual p95 abs / mean | 1.74 h / +0.10 h | 5.14 h / −1.49 h |

Interpretation:
- H4 confirmed: high recall with a false-positive bias (false alarms ≈ 2× misses), like the one
  Shah (2015) found for **solar** eclipses in the Tantrasaṅgraha (a related, not identical, result).
- Eclipse timing (21 min) ≫ better than generic tithi timing (1.9 h): variation vanishes at
  syzygy and evection folds into the equation of centre there — classical lunar theory is
  effectively calibrated on eclipses.
- Per century: SS recall ≈ 97–100% for 600–1600 CE, timing ≈ 0.2 h in 1000–1500 CE;
  AR timing minimum ≈ 0.1 h near 550 CE — both consistent with the elongation epochs (R2).
- Modern-era SS misses are driven by node drift: e.g. 1999-07-28 (umbral mag 0.40) missed;
  SS node 3.9° ahead of modern mean node ⇒ ≈ 18′ latitude error. Moon longitude error only 0.06°.

## R3 — Week 6: tithi timing, ayanāṃśa sensitivity, agreement heatmap (2026-12-06)
**Tithi end-time deviation** (7,200 tithis/text, 300 per century, 100–2500 CE; DE441 end by
vectorised Newton, residual < 1e-5″): `analysis/tithi_timing.py`, `fig_tithi_timing.*`

| | median abs | p95 abs | mean (DE441 − classical) | max abs |
|---|---|---|---|---|
| Sūrya Siddhānta | 1.88 h | 5.16 h | −0.06 h | 6.93 h |
| Āryabhaṭīya | 2.78 h | 7.60 h | +2.02 h | 10.66 h |

- Median deviation crosses 0 at ≈ 1000–1100 CE (SS) and ≈ 550 CE (AR) — consistent with R2.
- AR median grows to +5 h by 2450 CE (classical tithis end progressively early).

**Ayanāṃśa sensitivity** (5–2500 CE; `grid_5_2500_s1_ayanamsa.csv`)

| text | frame | offset | Moon median abs err | nakṣatra agree | yoga agree |
|---|---|---|---|---|---|
| SS | true Citrā (Lahiri) | — | 1.75° | 85.2% | 72.7% |
| SS | **SS own trepidation** (III.9-12, 54″/yr, ±27°) | — | 1.18° | 88.0% | **81.3%** |
| SS | Citrā + fitted constant | 1.36° | 1.31° | 88.1% | 78.6% |
| AR | true Citrā | — | 2.61° | 80.7% | 68.8% |
| AR | Citrā + fitted constant | 2.42° | 1.03° | 90.4% | 82.5% |

- Judged in its OWN sidereal frame, SS yoga agreement rises 72.7% → 81.3%: the frame choice
  moves sidereal metrics by up to ~9 points — must be stated with every sidereal result.
- Tithi/karaṇa (frame-free) remain the defensible headline metrics.

**Agreement heatmap** (`fig_agreement_heatmap.*`): SS tithi 89–91% every century; yoga in
Citrā frame 45% (100s CE) → 91% (1800s CE) — rise is largely the frame converging, not the text
improving (cf. sensitivity table). Instant = 06:00 Ujjain LMT, not computed sunrise.

## R1 — Full grid, 500–2500 CE (2026-12-05)  ← SUPERSEDED by R2 (epoch method retracted)
- Grid: 730,501 daily instants at 06:00 Ujjain LMT; classical = `faithful` mode; reference = JPL DE441
  (Skyfield 1.55, apparent geocentric, true ecliptic of date); sidereal via true Citrā ayanāṃśa.
- Files: `data/grid/grid_500_2500_s1.parquet`, `..._summary.csv` (per-century stats).

| Metric (whole span) | Sūrya Siddhānta | Āryabhaṭīya |
|---|---|---|
| Elongation median abs error | 0.93° | 1.55° |
| Elongation p95 abs error | 2.71° | 3.87° |
| **Elongation zero-crossing (best-fit epoch, frame-free)** | **≈ 1088 CE** | **≈ 526 CE** |
| Tithi agreement at instant | 90.7% | 85.7% |
| Nakṣatra agreement (Citrā) | 87.4% | 81.9% |
| Yoga agreement (Citrā) | 78.8% | 74.0% |
| Moon median abs error (Citrā) | 1.46° | 2.44° |
| Venus p95 abs error | 10.1° | 17.3° |

Interpretation:
- Best-fit epochs reproduce the literature independently: SS ≈ bīja era (Bentley 1799: 1091 CE);
  Āryabhaṭa ≈ Billard's ≈ 510 CE (text composed 499 CE).
- Sidereal-longitude zero-crossings depend on the ayanāṃśa choice → NOT used for dating.
- Elongation error floor ≈ 1° even at best epoch: SS/Āryabhaṭa Moon lacks evection (1.27°) and
  variation (0.66°) — model-structure error, not parameter drift.

Figure: `analysis/figures/fig_elongation_drift.{png,pdf,csv}` — per-century mean + 5–95% band.
- AR drifts steadily ≈ +0.12°/century (≈0° at 550 → +2.2° at 2450).
- SS rises −0.33° (550) → ≈0 (1050) then plateaus at +0.15 ± 0.05° to 2500: the bīja-corrected
  Moon−Sun rate is extremely accurate. Because SS is so flat, its 1088 CE crossing is weakly
  constrained → needs a bootstrap / block-resampled confidence interval before publication.

TODO: bootstrap CI on best-fit epochs; tithi end-time deviations; Venus inferior-conjunction diagnostic;
sensitivity to ayanāṃśa (Lahiri vs SS-trepidation vs fitted offset); ΔT σ bands.
