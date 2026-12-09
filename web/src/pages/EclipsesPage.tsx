import { useEffect, useState } from "react";
import { api, type EclipseEvent, type EclipseSummary } from "../api";
import { LineChart } from "../components/LineChart";
import { formatJd, pct, signedHours } from "../format";

const KIND: Record<string, string> = { T: "Total", P: "Partial", N: "None" };
const STYLE = {
  ss: { label: "Sūrya Siddhānta", color: "var(--ss)", dash: undefined },
  ar: { label: "Āryabhaṭīya", color: "var(--ar)", dash: "7 4" },
} as const;

function Small({ s, metric, title, fmt, domain }: {
  s: EclipseSummary; metric: string; title: string; fmt: (v: number) => string; domain?: [number, number];
}) {
  const series = (["ss", "ar"] as const).map((k) => ({
    key: k, ...STYLE[k],
    points: s.per_century.filter((r) => Number.isFinite(r[`${k}_${metric}`])).map((r) => ({ x: r.mid, y: r[`${k}_${metric}`] })),
  }));
  return (
    <div className="panel">
      <h3>{title}</h3>
      <LineChart series={series} yLabel="" yFormat={fmt} xDomain={[100, 2500]} yDomain={domain}
        zeroLine={false} width={380} height={230} compact ariaLabel={`${title} per century for both texts`} />
    </div>
  );
}

function Lookup() {
  const [year, setYear] = useState(1999);
  const [events, setEvents] = useState<EclipseEvent[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const load = (y: number) => {
    setError(null);
    api.eclipses(y).then((r) => setEvents(r.events)).catch((e) => setError(e.message));
  };
  useEffect(() => { load(1999); }, []);

  return (
    <section style={{ marginTop: "2.4rem" }}>
      <h2 className="section">Look up a year</h2>
      <form className="controls" onSubmit={(e) => { e.preventDefault(); load(year); }}>
        <div className="field">
          <label htmlFor="ey">Year (100–2499 CE)</label>
          <input id="ey" type="number" min={100} max={2499} value={year} onChange={(e) => setYear(Number(e.target.value))} />
        </div>
        <button type="submit">Show eclipses</button>
        <span className="hint">Full moons where the NASA catalog records an umbral eclipse or either text predicts one.</span>
      </form>
      {error && <p className="state error" role="alert">{error}</p>}
      {events && events.length === 0 && <p className="state">No umbral eclipse recorded or predicted in this year.</p>}
      {events && events.length > 0 && (
        <div className="table-scroll"><table className="data">
          <thead><tr>
            <th scope="col">Full moon (classical, UT)</th><th scope="col">NASA catalog</th><th scope="col">Umbral mag.</th>
            <th scope="col"><span className="swatch ss" />Sūrya Siddhānta</th><th scope="col">Mid-time error</th>
            <th scope="col"><span className="swatch ar" />Āryabhaṭīya</th><th scope="col">Mid-time error</th>
          </tr></thead>
          <tbody>
            {events.map((e) => (
              <tr key={e.jd_ut}>
                <td>{formatJd(e.jd_ut)}</td>
                <td>{KIND[e.canon_kind]}</td>
                <td className="n">{e.canon_um_mag ?? "—"}</td>
                <td>{KIND[e.ss_kind]}{e.ss_kind !== "N" && e.canon_kind === "N" && <span className="tag">false alarm</span>}
                  {e.ss_kind === "N" && e.canon_kind !== "N" && <span className="tag">missed</span>}</td>
                <td className="n">{e.ss_resid_hours !== null && e.ss_kind !== "N" ? signedHours(e.ss_resid_hours) : "—"}</td>
                <td>{e.ar_kind ? KIND[e.ar_kind] : "—"}{e.ar_kind && e.ar_kind !== "N" && e.canon_kind === "N" && <span className="tag">false alarm</span>}
                  {e.ar_kind === "N" && e.canon_kind !== "N" && <span className="tag">missed</span>}</td>
                <td className="n">{e.ar_resid_hours !== null && e.ar_kind !== "N" ? signedHours(e.ar_resid_hours) : "—"}</td>
              </tr>
            ))}
          </tbody>
        </table></div>
      )}
    </section>
  );
}

export function EclipsesPage() {
  const [s, setS] = useState<EclipseSummary | null>(null);
  const [error, setError] = useState<string | null>(null);
  useEffect(() => { api.eclipseSummary().then(setS).catch((e) => setError(e.message)); }, []);
  if (error) return <p className="state error" role="alert">Could not load the eclipse audit: {error}</p>;
  if (!s) return <p className="state">Loading 29,684 full moons per text…</p>;
  const ss = s.overall.find((o) => o.text === "ss")!;
  const ar = s.overall.find((o) => o.text === "ar")!;

  return (
    <>
      <h2 className="lede">
        The <span className="v">Sūrya Siddhānta</span> catches {pct(ss.recall, 0)} of lunar eclipses and times
        them to within {Math.round(ss.resid_median_abs_h * 60)} minutes.
      </h2>
      <div className="figures">
        <div className="figure"><div className="big">{ss.hits.toLocaleString()} / {ss.canon_umbral.toLocaleString()}</div>
          <div className="cap">umbral eclipses predicted by the Sūrya Siddhānta, 100–2500 CE (Āryabhaṭīya: {ar.hits.toLocaleString()})</div></div>
        <div className="figure"><div className="big">{ss.false_alarms} : {ss.misses}</div>
          <div className="cap">false alarms to misses. It errs towards predicting an eclipse, the same lean Shah (2015) found in the Tantrasaṅgraha’s solar eclipses.</div></div>
        <div className="figure"><div className="big">{pct(ss.type_agree, 0)}</div>
          <div className="cap">of correctly predicted eclipses also get partial vs total right (Āryabhaṭīya {pct(ar.type_agree, 0)})</div></div>
      </div>
      <p className="legend"><span><span className="swatch ss" />Sūrya Siddhānta</span><span><span className="swatch ar" />Āryabhaṭīya (dashed)</span></p>
      <div className="grid-3">
        <Small s={s} metric="recall" title="Hit rate (%)" fmt={(v) => `${v.toFixed(0)}%`} domain={[30, 100]} />
        <Small s={s} metric="precision" title="Precision (%)" fmt={(v) => `${v.toFixed(0)}%`} domain={[30, 100]} />
        <Small s={s} metric="timing_h" title="Median mid-time error (h)" fmt={(v) => `${v.toFixed(1)} h`} />
      </div>
      <p className="hint" style={{ marginTop: "0.8rem" }}>
        Ground truth: NASA Five Millennium Catalog of Lunar Eclipses (Espenak &amp; Meeus 2009), umbral eclipses only.
        Āryabhaṭīya positions use the Sūrya Siddhānta’s eclipse geometry (diameters, 270′ inclination).
      </p>
      <Lookup />
    </>
  );
}
