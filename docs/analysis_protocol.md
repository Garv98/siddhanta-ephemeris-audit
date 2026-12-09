# Analysis protocol (frozen 2026-12-06, before any eclipse result was computed)

Purpose: fix the analysis choices in advance so results cannot be tuned after seeing them.
Any later change must be logged below under "Deviations", with reason and date, and the
original result kept alongside.

## Primary vs secondary metrics
| Role | Metric |
|---|---|
| **Primary** | Moon−Sun elongation error; tithi agreement; tithi end-time deviation (frame-free) |
| **Primary (dating)** | Elongation zero-crossing of centred rolling mean of yearly circular means, window 95 yr; spread = windows 19/57/95/133/190 yr |
| Secondary | Sidereal longitudes, nakṣatra, yoga — **primary frame = true Citrā (Spica 180°)**. SS-trepidation and fitted-constant frames are SENSITIVITY ONLY, never headline |
| Secondary | Planets (Mercury–Saturn) longitudes in Citrā frame |

## Fixed settings
- Classical engine: `faithful` mode; Āryabhaṭīya uses its own step order (Clark III.21–24).
- Reference: JPL DE441 via Skyfield 1.55, apparent geocentric, true ecliptic of date; ΔT = Skyfield
  built-in (Morrison–Stephenson–Hohenkerk).
- Instants: 06:00 Ujjain LMT daily (labelled as such; NOT computed sunrise).
- Span: 5–2500 CE grid; figures 100–2500 CE (whole centuries).

## Eclipse audit (RQ4) — fixed before computing
- Ground truth: NASA Five Millennium Canon of Lunar Eclipses (Espenak & Meeus 2009).
- Events compared: **umbral eclipses (types P, T)** only. Penumbral (N) eclipses count as
  "no eclipse", since the classical texts do not predict penumbral contact.
- Span: 100–2500 CE.
- Classical candidate: every classical opposition (true elongation = 180°) in the span.
  Predicted eclipse ⇔ text's own condition (|latitude| < ½(Moon + shadow diameters)), per
  SS ch. IV (formulas verified against Burgess before use).
- Matching: classical prediction ↔ canon eclipse if |time difference| < 2 days.
- Metrics: hit rate (recall), false-alarm rate, precision; for hits: mid-eclipse time
  residual (classical middle − canon greatest eclipse, both in UT using the canon's ΔT),
  and type agreement (partial/total).
- Āryabhaṭīya: same geometry with Āryabhaṭa positions and parameters where the text
  gives them; any SS parameter borrowed is listed explicitly.

## Deviations log
| Date | Change | Reason | Effect |
|---|---|---|---|
| 2026-12-06 | Epoch method quadratic → rolling-mean zero-crossing | Code review: quadratic misfit | SS 1088→994, AR 526→553 (R1 kept, marked superseded) |
