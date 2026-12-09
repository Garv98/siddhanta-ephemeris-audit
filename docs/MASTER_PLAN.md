# MASTER PLAN: "Computational Assessment of Classical Indian Astronomical Models: Accuracy and Long-Term Drift Against Modern Ephemerides"
(Recommended subtitle variant if the venue allows: "...Accuracy and Long-Term Drift of the Sūrya Siddhānta and Āryabhaṭīya Against Modern Ephemerides")

## Context
- **Project:** an IKS project plus a research paper. The title above is fixed.
- **Status:** the `iks/` folder is empty, so this is greenfield work.
- **Basis:** this plan replaces the original methodology. It draws on 3 deep-research tracks: prior literature, existing implementations and texts, and ground-truth data.
- **Goal:** a defensible, reproducible audit paper, an open-source engine, and a demo app, built in about 10 weeks.

---

## 1. Positioning (from the literature track)
**Already done (cite it; don't claim it):**
- **Billard (1971), *L'astronomie indienne*.** Fits mean longitudes against modern theory and finds the epoch where the error is smallest (Āryabhaṭa ≈ 510 CE).
- **Mercier (1987).** Least-squares fit of the epoch and the meridian.
- **Mumford (2018) and Shah (2015).** Mumford: a synthetic-eclipse framework for testing ancient predictions (general; not a test of Āryabhaṭa). Shah: applied it to the Tantrasaṅgraha's **solar** eclipses and found a false-positive bias. *(Corrected 2026-12-06 after verification.)*
- **Rao, Uma et al. (IJHS and JAHH).** Worked comparisons.
- **Critiques to acknowledge:** Pingree and Plofker, on parameters coming from yuga constraints rather than observation.

**Gaps no prior work fills (the novelty claims):**
1. **Open, reproducible code.** No prior study publishes code; Billard, Mercier and Rao give only tables.
2. **Tithi-level audit** over centuries against JPL DE441: boundary-time error distributions, kṣaya and adhika tithi mismatches, and festival-date disagreements.
3. **Catalogue-level eclipse audit** against the NASA Five Millennium Canon. Prior work used synthetic eclipses only.
4. **Common protocol across texts:** SS and Āryabhaṭīya compared with an explicit ΔT and frame treatment.

**Framing rules:**
- Never write "first to compare SS with modern astronomy". Bentley (1799) and Billard came first.
- Don't argue for observational origin.
- Separate parameter error from algorithm error, such as the equation of centre and the 24-sine table.
- State which SS text you use. We use the text as Burgess translates it and Pancanga 3.14 implements it,
  WITHOUT the bīja; the bīja-corrected variant (`surya_bija`) is analysed separately (results_log R7).

**Why the title holds:** "Models" (plural) is earned by assessing **SS plus the Āryabhaṭīya** (core scope). "Long-Term Drift" is delivered by RQ3, the drift curves and best-fit epochs, which is the headline result. "Assessment" is delivered by the scorecard: criteria, evidence, findings.

---

## 2. Research questions and hypotheses
| RQ | Question | Hypothesis (from the literature) |
|---|---|---|
| RQ1 Fidelity | Does our engine reproduce the published SS results? | Tithi end-times match Pancanga 3.14 to within minutes |
| RQ2 Accuracy | What are the errors in the Sun, Moon, elongation and 5 planets? How often do tithi, nakṣatra and yoga at sunrise agree with Drik? | Sun ≲ 0.5°, Moon ≈ 1–2° (no evection or variation), so tithi ends off by several hours; Mercury and Venus worst |
| RQ3 Drift | How does the error change from 500 to 2500 CE? What is each text's minimum-error epoch? | SS minimum ≈ 1000–1100 CE (the bīja era; Bentley's 1091 CE is a latest-possible date, not a composition date); Āryabhaṭa ≈ 500 CE (Billard) |
| RQ4 Eclipses | For lunar eclipses against the canon: hit, miss and false-alarm rates, and the error in mid-eclipse time | High hit rate, with a false-positive bias like Shah's finding |
| RQ5 Texts | SS vs Āryabhaṭīya under the same protocol | Each text is better near its own epoch |

**Audit scorecard (headline table):** one row per quantity × text, with the metric, the median and 95th-percentile error, the agreement %, the best-fit epoch, and a verdict.

---

## 3. Method (decisions already made)
**Frames**
- **Headline metric: Moon − Sun elongation.** It is frame-free, and so are tithi and karaṇa.
- Sidereal quantities (nakṣatra, yoga, longitudes) are reported 3 ways:
  - against a fitted constant offset;
  - against `SE_SIDM_SURYASIDDHANTA` (21);
  - against Lahiri (1), as a sensitivity check.
- Bonus: SS trepidation ayanāṃśa against real precession.

**Time**
- Convert ahargaṇa (Kali epoch, JD 588465.5, Ujjain midnight) to Ujjain local mean time, then to UT, then to TT.
- Do the geometric comparisons in **TT** at fixed instants, so ΔT uncertainty doesn't enter.
- Quantities tied to sunrise (pañcāṅga at sunrise) carry a **ΔT σ band**:

| Year | ΔT σ | Equivalent angle |
|---|---|---|
| 500 CE | 140 s | ≈ 0.6° |
| 1000 CE | 55 s | — |
| 1500 CE | 20 s | — |

- Sunrise uses `SE_BIT_HINDU_RISING`: disc centre, no refraction. That is the SS convention.

**Reference ephemeris**
- **Primary: Skyfield plus JPL DE441.** Its licence is unrestricted. DE441 comes in two parts and you need both; use `jplephem excerpt` to cut a file covering 500–2500 CE. Use the Julian calendar for dates before 1582.
- **Cross-check: pyswisseph with the `.se1` files.** Moshier mode is not good enough for the Moon (about 3″). Also use it for `rise_trans` and `lun_eclipse_when`.
- **Licence:** pyswisseph is AGPL-3.0, so **license the whole repo AGPL-3.0**. That also covers the public API (AGPL §13).

**Sampling**
- A daily grid at Ujjain from 500 to 2500 CE is about 730k days. Vectorised NumPy handles that in seconds.
- Tithi end-times are found by root finding (Brent's method) on both sides.

**Eclipses**
- Ground truth: the **Five Millennium Canon of lunar eclipses**, fixed-width txt from eclipsewise.com: TD of greatest eclipse, type, gamma, umbral magnitude.
- Compare in **TD**, which avoids ΔT.
- Follow Mumford's protocol. Solar eclipses (parallax: lambana and nati) are a stretch goal only.

---

## 4. Sources for validating the engine (RQ1)
| Source | Use |
|---|---|
| Burgess & Whitney (1860), ch. I vv. 29–44, ch. II (archive.org) | Parameters and algorithms. **Check every constant against the scan** |
| Bāpū Deva Śāstrī & Wilkinson (1861) | A second translation for ambiguous verses |
| **Pancanga 3.14** (Yano & Fushimi, Perl, kyoto-su.ac.jp) | Gold-standard reference implementation of SS; valid after 500 CE |
| **`panchanga` on PyPI** (MIT, a Python port of Pancanga 3.14) | Automated test oracle in pytest |
| Sewell & Dikshit (1896); van Wijk's decimal tables | Spot-checks for tithi and saṅkrānti |
| Reingold & Dershowitz, *Calendrical Calculations*, Hindu chapters | Sample-date test vectors |
| Wikipedia "Kali ahargana" (1 Jan 2024 = 1,871,845) | Unit test for the ahargaṇa |
| Shukla & Sarma (1976), Āryabhaṭīya | Āryabhaṭa parameters (1,577,917,500 civil days) |
| Rao, *Indian Astronomy: Concepts and Procedures* | Worked procedure examples |
| Drik baseline: `drik-panchanga` (bdsatish, AGPL) | Sanity check on the modern side |

---

## 5. Architecture (`iks/`)
```
iks/
  classical/
    params/surya.yaml, aryabhata.yaml   # one engine, many texts
    ahargana.py  mean.py  true_.py  ayanamsa.py  sine_table.py
    panchanga.py  eclipse.py  sunrise.py
  modern/  skyfield_ref.py  swe_ref.py  deltat.py
  data/    5MKLEcatalog.txt (+ parser), de441_excerpt.bsp
  validation/  test_ahargana.py, test_vs_pancanga.py, test_sewell.py
  analysis/    build_grid.py, errors.py, drift_fit.py, eclipses.py, figures/
  api/ (FastAPI)   web/ (React + Vite)   paper/ (LaTeX, IJHS template)   deck/
  LICENSE (AGPL-3.0)  CITATION.cff  README.md
```

---

## 6. Timeline (10 weeks)
| Wk | Work | Exit criterion |
|---|---|---|
| 1 | Read Burgess I–II and IV, Billard via secondary sources, Mumford. Write `docs/formula_spec.md` with every constant checked against the scan. Set up the repo, CI and licence. Install Pancanga and the `panchanga` port. | Spec is signed off |
| 2 | `ahargana`, `mean`, `sine_table`, with unit tests | Mean longitudes match the `panchanga` port to 1″ |
| 3 | `true_` (manda for Sun and Moon, then śīghra for the planets), `ayanamsa`, `sunrise` | True Sun and Moon match Pancanga |
| 4 | `panchanga.py` plus **RQ1 fidelity report** | ≥ 99% tithi match with Pancanga; Sewell & Dikshit spot-checks pass |
| 5 | Reference side: DE441 excerpt, Swiss Ephemeris cross-check, ΔT; build the full grid; add the Āryabhaṭa parameter file | Skyfield and Swiss Ephemeris agree to < 1″; grid parquet files exist |
| 6 | **RQ2 and RQ3:** error distributions, sunrise agreement, drift curves, best-fit epochs | Figures 1–5, scorecard draft |
| 7 | **RQ4:** lunar eclipses against the canon. **RQ5:** SS vs Āryabhaṭa | Confusion matrix, timing histogram |
| 8 | FastAPI (`/panchanga`, `/compare`, `/eclipses`, `/drift`) and a React frontend (changed from Streamlit at user request) | Runs locally and in Docker |
| 9 | Paper draft (IJHS format). Deploy the app | Full draft |
| 10 | Revise, Zenodo DOI, arXiv preprint, deck, rehearsal | Submit |

**Cut order if behind:** React (never planned) → Docker → solar eclipses → planets beyond the Sun and Moon. **Never cut** RQ1 fidelity or the Āryabhaṭa comparison, because the title depends on them.

---

## 7. Paper outline (title as given)
1. Introduction: the IKS context and the research questions.
2. Related work: Bentley, Burgess, Billard, Mercier, Pingree and Plofker, Mumford and Shah, Rao and Uma; the gap.
3. The classical models: SS (as written; bīja variant in §7) and the Āryabhaṭīya.
4. Audit protocol: frames, time scales and ΔT, the reference ephemeris, sampling, metrics.
5. Engine fidelity (RQ1).
6. Findings (RQ2–RQ5), plus the **audit scorecard**.
7. Discussion: what SS got remarkably right (mean synodic month, mean Moon), the missing lunar inequalities, the bīja corrections.
8. Limitations: ΔT, readings of the text, ayanāṃśa ambiguity, the Pingree critique.
9. Conclusion and code and data availability (GitHub, Zenodo DOI).

**Figures:**
1. Pipeline
2. Error vs time per body
3. Elongation-error histogram
4. Tithi end-time deviation
5. Sunrise-agreement heatmap by century
6. Best-fit epoch, SS vs Āryabhaṭa
7. Eclipse confusion matrix and timing residuals

**Venues:**
1. **IJHS** (Springer/INSA, best fit).
2. **JAHH** (open access, no fees, welcomes computational heritage work).
3. **arXiv physics.hist-ph** plus Zenodo, right away. Check whether endorsement is needed.

---

## 8. Skills to use during execution
| Phase | Skill | Purpose |
|---|---|---|
| Wk 1 | `pdf` / `pdf-viewer:open` | Read and annotate the Burgess and Sewell & Dikshit scans for the spec |
| Wk 6–7 | `dataviz` | Consistent, accessible paper figures and app charts |
| Wk 8 | `frontend-design` | Distinctive UI for the React app |
| Each module | `code-review`, `simplify` | Catch bugs before results go into the paper |
| Wk 9 | `docx` | Paper draft for the guide or reviewer (LaTeX for the journal) |
| Wk 10 | `pptx` | 12-slide defence deck |
| Wk 10 | `deep-research` (again) | Final check of related work before submission |

---

## 9. Presentation deck (12 slides)
1. Title, unchanged
2. Hook: "Was a 1,500-year-old text right about tonight's Moon?"
3. IKS background: SS and Āryabhaṭīya
4. Prior work and the gap
5. Research questions and hypotheses
6. Epicycle model diagram
7. Audit protocol pipeline
8. Fidelity validation
9. Expected metrics, stated honestly (degrees, hours)
10. Timeline
11. Risks and mitigations
12. Deliverables: paper, AGPL engine, API, app, DOI

---

## 10. Risks
| Risk | Mitigation |
|---|---|
| Wrong constants (Burgess values quoted from memory) | Check each one against the scan and test against the Pancanga port |
| Ambiguous verses | Cross-read Bāpū Deva Śāstrī and follow Pancanga's choices; record each choice in the spec |
| DE441 is 3 GB | Use `jplephem excerpt` to cut out the 500–2500 CE range |
| AGPL obligations | License the repo AGPL-3.0 from day 1 |
| ΔT uncertainty before 1000 CE | Do geometric comparisons in TT; show σ bands |
| Overclaiming novelty | Use the framing rules in §1 |

---

## 11. Verification
- `pytest validation/`:
  - ahargaṇa test vectors;
  - mean, true and tithi values against the `panchanga` port across 1,000 random dates from 500 to 2000 CE;
  - Sewell & Dikshit spot-checks.
- Reference cross-check: Skyfield DE441 vs Swiss Ephemeris `.se1` for the Moon, under 1″.
- Sanity checks:
  - the SS synodic month from the parameters ≈ 29.530588 d;
  - the mean elongation error ≈ 0 near the best-fit epoch;
  - known eclipses (e.g. the 28 Jul 1999 lunar eclipse) are detected.
- End to end: `/compare?date=2026-12-05&city=Ujjain` returns SS, Āryabhaṭa and DE441 columns side by side. Spot-check the modern column against drik-panchanga.

## Next step after approval
Scaffold `iks/` (repo layout, AGPL licence, CI, pinned dependencies). Then write `docs/formula_spec.md` from the Burgess scan, and `ahargana.py` plus `mean.py` with their first tests against the `panchanga` port.
