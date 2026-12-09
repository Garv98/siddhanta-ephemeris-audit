import { useEffect, useState } from "react";
import { api, LABEL, SOURCES, type City, type Panchanga, type SourceKey } from "../api";
import { NakshatraDial } from "../components/NakshatraDial";
import { SkyStrip } from "../components/SkyStrip";
import { clock, dms, formatIsoDate, signedDeg, signedHours } from "../format";

const today = () => {
  const n = new Date();   // the user's local calendar date, not UTC
  return `${n.getFullYear()}-${String(n.getMonth() + 1).padStart(2, "0")}-${String(n.getDate()).padStart(2, "0")}`;
};

function Lede({ d }: { d: Panchanga }) {
  const e = d.sources.ss.error!.moon;
  const arcmin = Math.round(Math.abs(e) * 60);
  return (
    <h2 className="lede">
      On <span className="v">{formatIsoDate(d.date)}</span>, the <span className="ss">Sūrya Siddhānta</span> puts
      the Moon {arcmin < 60 ? `${arcmin}′` : `${Math.abs(e).toFixed(1)}°`} {e >= 0 ? "ahead of" : "behind"} where
      it really was.
    </h2>
  );
}

type RowSpec = { label: string; render: (k: SourceKey, d: Panchanga) => React.ReactNode; differs?: (k: SourceKey, d: Panchanga) => boolean };

const ROWS: RowSpec[] = [
  { label: "Tithi", render: (k, d) => <><span className="name">{d.sources[k].tithi_name}</span> <span className="muted">· {d.sources[k].paksha}</span></>,
    differs: (k, d) => d.sources[k].tithi !== d.sources.de441.tithi },
  { label: "Tithi ends", render: (k, d) => <>
      <span className="num">{clock(d.sources[k].tithi_end_local_hours)}</span>
      {k !== "de441" && <span className="delta">{signedHours(d.sources[k].error!.tithi_end_hours)} vs DE441</span>}
    </> },
  { label: "Nakṣatra", render: (k, d) => <span className="name">{d.sources[k].nakshatra_name}</span>,
    differs: (k, d) => d.sources[k].nakshatra !== d.sources.de441.nakshatra },
  { label: "Yoga", render: (k, d) => <span className="name">{d.sources[k].yoga_name}</span>,
    differs: (k, d) => d.sources[k].yoga !== d.sources.de441.yoga },
  { label: "Karaṇa", render: (k, d) => <span className="name">{d.sources[k].karana}</span>,
    differs: (k, d) => d.sources[k].karana !== d.sources.de441.karana },
  { label: "Moon", render: (k, d) => <>
      <span className="num">{dms(d.sources[k].moon)}</span> <span className="muted skt">{d.sources[k].moon_rashi}</span>
      {k !== "de441" && <span className="delta">{signedDeg(d.sources[k].error!.moon)}</span>}
    </> },
  { label: "Sun", render: (k, d) => <>
      <span className="num">{dms(d.sources[k].sun)}</span> <span className="muted skt">{d.sources[k].sun_rashi}</span>
      {k !== "de441" && <span className="delta">{signedDeg(d.sources[k].error!.sun)}</span>}
    </> },
  { label: "Moon − Sun", render: (k, d) => <>
      <span className="num">{d.sources[k].elongation.toFixed(2)}°</span>
      {k !== "de441" && <span className="delta">{signedDeg(d.sources[k].error!.elongation)}</span>}
    </> },
  { label: "Vāra", render: (k, d) => <span className="name">{d.sources[k].vara}</span> },
];

function Compare({ d }: { d: Panchanga }) {
  return (
    <div className="table-scroll">
    <table className="compare">
      <caption className="sr-only">Pañcāṅga by source</caption>
      <thead>
        <tr>
          <th scope="col"><span className="sr-only">Element</span></th>
          {SOURCES.map((k) => <th key={k} scope="col"><span className={`swatch ${k}`} />{LABEL[k]}</th>)}
        </tr>
      </thead>
      <tbody>
        {ROWS.map((r) => (
          <tr key={r.label}>
            <th scope="row">{r.label}</th>
            {SOURCES.map((k) => {
              const diff = k !== "de441" && r.differs?.(k, d);
              return (
                <td key={k} className={k === "de441" ? "ref" : undefined}>
                  <span className={diff ? "differs" : undefined}>{r.render(k, d)}</span>
                  {diff && <span className="tag">differs</span>}
                </td>
              );
            })}
          </tr>
        ))}
      </tbody>
    </table>
    </div>
  );
}

function TithiTimeline({ d }: { d: Panchanga }) {
  const ends = SOURCES.map((k) => ({ k, h: d.sources[k].tithi_end_local_hours }));
  const lo = Math.floor(Math.min(...ends.map((e) => e.h), 0) / 6) * 6;
  const hi = Math.ceil(Math.max(...ends.map((e) => e.h), 24) / 6) * 6;
  const W = 760, x = (h: number) => 20 + ((h - lo) / (hi - lo)) * (W - 40);
  const now = parseInt(d.time.slice(0, 2)) + parseInt(d.time.slice(3)) / 60;
  const y: Record<SourceKey, number> = { de441: 30, ss: 56, ar: 82 };
  const color: Record<SourceKey, string> = { ss: "var(--ss)", ar: "var(--ar)", de441: "var(--ink)" };
  return (
    <div className="timeline">
      <h3>When does the current tithi end?</h3>
      <p className="hint" style={{ marginTop: 0 }}>Local mean time at {d.city.name}, from midnight of the selected date.</p>
      <svg viewBox={`0 0 ${W} 120`} role="img"
        aria-label={ends.map((e) => `${LABEL[e.k]} ${clock(e.h)}`).join(", ")}>
        <line x1={x(lo)} x2={x(hi)} y1={100} y2={100} stroke="var(--ink)" />
        {Array.from({ length: (hi - lo) / 3 + 1 }, (_, i) => lo + i * 3).map((h) => (
          <g key={h}>
            <line x1={x(h)} x2={x(h)} y1={100} y2={h % 6 === 0 ? 108 : 104} stroke="var(--ink)" />
            {h % 6 === 0 && <text x={x(h)} y={119} textAnchor="middle">{clock(h).replace(/ \(.*\)/, "")}{h >= 24 ? "⁺¹" : ""}</text>}
          </g>
        ))}
        <line x1={x(now)} x2={x(now)} y1={14} y2={100} stroke="var(--slate)" strokeDasharray="2 3" />
        <text x={x(now) + 4} y={12} className="lbl" style={{ fill: "var(--slate)" }}>selected time</text>
        {ends.map(({ k, h }) => (
          <g key={k}>
            <line x1={x(now)} x2={x(h)} y1={y[k]} y2={y[k]} stroke={color[k]} strokeWidth={k === "de441" ? 1.4 : 2.4} opacity={0.35} />
            <circle cx={x(h)} cy={y[k]} r={5} fill={color[k]} />
            <text x={x(h) > W * 0.7 ? x(h) - 9 : x(h) + 9} y={y[k] + 4} textAnchor={x(h) > W * 0.7 ? "end" : "start"} className="lbl">{`${LABEL[k]} · ${clock(h)}`}</text>
          </g>
        ))}
      </svg>
    </div>
  );
}

export function PanchangaPage() {
  const [cities, setCities] = useState<City[]>([]);
  const [date, setDate] = useState(today());
  const [time, setTime] = useState("06:00");
  const [city, setCity] = useState("ujjain");
  const [data, setData] = useState<Panchanga | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => { api.cities().then(setCities).catch((e) => setError(e.message)); }, []);
  useEffect(() => {
    let live = true;
    setLoading(true);
    api.panchanga(date, time, city)
      .then((d) => { if (live) { setData(d); setError(null); } })
      .catch((e) => { if (live) setError(e.message); })
      .finally(() => { if (live) setLoading(false); });
    return () => { live = false; };
  }, [date, time, city]);

  return (
    <>
      <section className="night bleed">
        <div className="night-inner">
          {data ? <Lede d={data} /> : <h2 className="lede">Reading the sky…</h2>}
          <form className="controls" onSubmit={(e) => e.preventDefault()}>
            <div className="field">
              <label htmlFor="date">Date (CE, 5–2500)</label>
              <input id="date" type="date" min="0005-01-01" max="2500-12-31" value={date} onChange={(e) => e.target.value && setDate(e.target.value)} />
            </div>
            <div className="field">
              <label htmlFor="time">Local mean time</label>
              <input id="time" type="time" value={time} onChange={(e) => e.target.value && setTime(e.target.value)} />
            </div>
            <div className="field">
              <label htmlFor="city">Place</label>
              <select id="city" value={city} onChange={(e) => setCity(e.target.value)}>
                {cities.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
              </select>
            </div>
            <button type="button" className="ghost" onClick={() => setDate(today())}>Today</button>
            <button type="button" className="ghost" onClick={() => { setDate("0499-03-21"); setCity("pataliputra"); }}>Āryabhaṭa’s year, 499 CE</button>
            <span className="hint" aria-live="polite">
              {loading ? "Computing…" : data ? `${data.calendar} calendar · Citrā ayanāṃśa ${dms(data.citra_ayanamsa)}` : ""}
            </span>
          </form>
          {data && <SkyStrip data={data} />}
        </div>
      </section>
      {error && <p className="state error" role="alert">Could not compute this pañcāṅga: {error}</p>}
      {data && (
        <div className="instrument">
          <div className="dial-wrap">
            <NakshatraDial data={data} />
            <p className="legend">
              {SOURCES.map((k) => <span key={k}><span className={`swatch ${k}`} />{LABEL[k]}</span>)}
              <span>● Moon&ensp;○ Sun</span>
            </p>
          </div>
          <div>
            <Compare d={data} />
            <TithiTimeline d={data} />
            <p className="hint" style={{ marginTop: "1.2rem" }}>
              Classical positions are computed on the Ujjain meridian from each text’s own constants.
              DE441 longitudes are sidereal in the Citrā frame (Spica at 180°). Errors are classical − DE441.
              “Differs” marks an element that disagrees with DE441 at this instant. Dates before
              15 October 1582 are read as Julian calendar dates.
            </p>
          </div>
        </div>
      )}
    </>
  );
}
