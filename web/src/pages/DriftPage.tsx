import { useEffect, useState } from "react";
import { api, type Drift, type Row } from "../api";
import { LineChart, type Series } from "../components/LineChart";
import { LunarTerms } from "../components/LunarTerms";
import { BijaWindows, signed } from "../components/BijaWindows";

const STYLE = {
  ss: { label: "Sūrya Siddhānta", color: "var(--ss)", dash: undefined },
  ar: { label: "Āryabhaṭīya", color: "var(--ar)", dash: "7 4" },
} as const;

function toSeries(rows: Row[]): Series[] {
  return (["ss", "ar"] as const).map((k) => ({
    key: k, ...STYLE[k],
    points: rows.map((r) => ({ x: r.mid, y: r[`${k}_center`], lo: r[`${k}_p5`], hi: r[`${k}_p95`] })),
  }));
}

export function DriftPage() {
  const [d, setD] = useState<Drift | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [view, setView] = useState<"elongation" | "tithi">("elongation");
  useEffect(() => { api.drift().then(setD).catch((e) => setError(e.message)); }, []);

  if (error) return <p className="state error" role="alert">Could not load drift data: {error}</p>;
  if (!d) return <p className="state">Loading 911,300 days of comparisons…</p>;

  const ep = d.epochs;
  const markers = (["ss", "ar"] as const).filter((k) => ep[k].year !== null).map((k) => ({
    x: ep[k].year!, color: STYLE[k].color, lo: ep[k].range?.[0], hi: ep[k].range?.[1],
    label: `${STYLE[k].label}: zero drift ≈ ${ep[k].year} CE`,
  }));

  return (
    <>
      <h2 className="lede">
        Each text was right once. The <span className="v">Sūrya Siddhānta</span> around {ep.ss.year} CE,
        the <span className="v">Āryabhaṭīya</span> around {ep.ar.year} CE.
      </h2>
      <div className="figures">
        <div className="figure"><div className="big">{ep.ss.year} CE</div>
          <div className="cap">Sūrya Siddhānta best-fit epoch{ep.ss.ci95 ? `; 95% interval ${ep.ss.ci95[0]}–${ep.ss.ci95[1]} CE` : ""}{ep.ss.dt_models ? `, but ${ep.ss.dt_models[0]}–${ep.ss.dt_models[1]} CE across ΔT models: about 1000 CE, uncertain by a century` : ""}</div></div>
        <div className="figure"><div className="big">{ep.ar.year} CE</div>
          <div className="cap">Āryabhaṭīya best-fit epoch{ep.ar.ci95 ? `; 95% interval ${ep.ar.ci95[0]}–${ep.ar.ci95[1]} CE` : ""}{ep.ar.dt_models ? ` (${ep.ar.dt_models[0]}–${ep.ar.dt_models[1]} across ΔT models)` : ""}. The text dates to 499 CE</div></div>
        <div className="figure"><div className="big">≈ 0.13°</div>
          <div className="cap">Āryabhaṭīya drift per century in Moon − Sun elongation</div></div>
      </div>

      <div className="controls" role="group" aria-label="Measure">
        <button type="button" className={view === "elongation" ? "" : "ghost"} aria-pressed={view === "elongation"}
          onClick={() => setView("elongation")}>Elongation error (°)</button>
        <button type="button" className={view === "tithi" ? "" : "ghost"} aria-pressed={view === "tithi"}
          onClick={() => setView("tithi")}>Tithi end-time error (h)</button>
      </div>

      <div className="panel">
        {view === "elongation" ? (
          <LineChart series={toSeries(d.elongation)} markers={markers}
            yLabel="Moon − Sun elongation, classical − DE441 (°) · mean and 5–95% band"
            yFormat={(v) => `${v.toFixed(1)}°`} xDomain={[100, 2500]}
            ariaLabel="Mean elongation error per century for both texts, 100 to 2500 CE" />
        ) : (
          <LineChart series={toSeries(d.tithi_timing)}
            yLabel="Tithi end, DE441 − classical (hours) · median and 5–95% band; positive = classical ends early"
            yFormat={(v) => `${v.toFixed(0)} h`} xDomain={[100, 2500]}
            ariaLabel="Median tithi end-time error per century for both texts" />
        )}
      </div>


      <div className="prose" style={{ marginTop: "1.6rem" }}>
        <h3>How to read this</h3>
        <p>Each point is one century. A text’s mean motions are tuned to the sky at some date; the line crosses zero
          there. Away from that date the error accumulates: steadily for the Āryabhaṭīya, while the Sūrya Siddhānta’s
          Moon–Sun rate is so close to the true one that its error stays within about 0.2° from 1100 CE onwards.</p>
        <p>The best-fit epoch is the zero crossing of a centred rolling mean of yearly errors. Its 95% interval combines
          two sources: short-period lunar structure (a 19-year block bootstrap, worth only a few years) and the uncertainty
          in Earth’s rotation, ΔT (Morrison &amp; Stephenson 2004), which dominates because the error curve is shallow. That interval assumes one ΔT model. Swapping in other
          published models (Espenak &amp; Meeus 2006; the long-term parabolas of Morrison &amp; Stephenson 2004 and
          Stephenson et al. 2016) barely moves the Āryabhaṭīya but moves the Sūrya Siddhānta by up to 160 years,
          because its curve is so flat. Each body dated on its own puts the Āryabhaṭīya near 500 CE, as Mercier found;
          553 CE is the Moon’s date on the Ujjain meridian.</p>
      </div>
      <section className="split" style={{ marginTop: "3rem" }}>
        <div className="prose">
          <h2 className="section">The band is the lunar theory</h2>
          <p>Tuning a text to the sky removes its drift, but the ±2.5° band never narrows. Fitting the day-by-day
            error to the terms the classical Moon lacks shows why. Evection and variation are missing outright.
            The equation of centre is 1.26° too small, almost exactly evection’s amplitude: at new and full
            moon, evection takes that much off the real equation of centre, so the texts’ value is right at syzygy. That is why eclipses are timed to
            21 minutes while ordinary tithi ends are off by about 2 hours.</p>
          <p className="hint">Least-squares fit to 911,300 daily errors, drift removed (10-year running mean).
            Amplitudes match modern theory: evection 1.274°, variation 0.658°.</p>
        </div>
        <div className="panel"><LunarTerms rows={d.lunar_terms ?? []} /></div>
      </section>

      {d.bija && (() => {
        const b = d.bija, [lo, hi] = b.window;
        const mer = b.bodies.find((r) => r.body === "mercury"), sat = b.bodies.find((r) => r.body === "saturn");
        return (
          <section className="split" style={{ marginTop: "3rem" }}>
            <div className="prose">
              <h2 className="section">A second hand: the bīja, <span style={{ whiteSpace: "nowrap" }}>{lo}–{hi}</span></h2>
              <p>Later copies of the Sūrya Siddhānta carry a <em>bīja</em>: small changes to how many times six bodies go
                round in a great age, each a multiple of four (Burgess &amp; Whitney 1860, after Bentley). It leaves the Sun
                and Moon alone, so the elongation epoch above cannot see it. The planets can.</p>
              <p>Burgess dated the bīja by asking when each corrected body agreed with the Sun. Redone with modern
                elements, his dates come back within about ten years. Because every correction was rounded to a
                multiple of four, each body pins down a span of years rather than one year. {b.n_fit} of {b.n_bodies} spans
                overlap in {lo}–{hi} CE, including Mars and the Moon, which needed no change then.</p>
              {mer && sat && (
                <p>The two that miss are telling. Mercury’s correction falls short ({signed(mer.printed)} printed, about
                  {" "}{signed(Math.round(mer.needed))} needed); Mercury is the hardest planet to observe. Saturn’s overshoots
                  ({signed(sat.printed)} against about {signed(Math.round(sat.needed))}).</p>
              )}
              <p className="hint">Dates are where the error relative to the Sun crosses zero, from mean elements
                (Meeus 1998); Mercury and Venus through their śīghroccas. The bīja values reproduce Burgess’s own
                1860 positions to 1.3″. This is also why the Sūrya Siddhānta’s epoch above, ≈ {ep.ss.year} CE, is not
                the bīja’s date: the two measure different things.</p>
            </div>
            <div className="panel"><BijaWindows data={b} /></div>
          </section>
        );
      })()}
    </>
  );
}
