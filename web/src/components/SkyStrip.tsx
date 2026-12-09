import { useEffect, useState } from "react";
import { LABEL, type Panchanga, type SourceKey } from "../api";
import { signedDeg } from "../format";

const NAKSHATRA = ["Aśvinī", "Bharaṇī", "Kṛttikā", "Rohiṇī", "Mṛgaśirā", "Ārdrā", "Punarvasu",
  "Puṣya", "Āśleṣā", "Maghā", "Pūrva Phalgunī", "Uttara Phalgunī", "Hasta", "Citrā", "Svātī", "Viśākhā",
  "Anurādhā", "Jyeṣṭhā", "Mūla", "Pūrva Āṣāḍhā", "Uttara Āṣāḍhā", "Śravaṇa", "Dhaniṣṭhā", "Śatabhiṣā",
  "Pūrva Bhādrapadā", "Uttara Bhādrapadā", "Revatī"];
const NK = 360 / 27;
const MOON_DIAM = 0.518;                 // mean apparent diameter of the Moon, degrees
const W = 1200, H = 300, CX = W / 2, BASE = 170, BOW = 0.00010;

const STROKE: Record<SourceKey, string> = { ss: "var(--sky-ss)", ar: "var(--sky-ar)", de441: "var(--moonlight)" };

/** Lit part of a Moon disc of radius r at elongation e (deg), Sun to the right when waxing. */
function litPath(r: number, e: number) {
  const c = Math.cos((e * Math.PI) / 180);
  const rx = Math.abs(c) * r;
  const gibbous = c < 0;
  return `M0 ${-r} A${r} ${r} 0 0 1 0 ${r} A${rx} ${r} 0 0 ${gibbous ? 1 : 0} 0 ${-r}Z`;
}

/** The ecliptic as seen facing south: longitude increases to the LEFT (east). */
export function SkyStrip({ data }: { data: Panchanga }) {
  const ref = data.sources.de441.moon;
  const err = (k: "ss" | "ar") => data.sources[k].error!.moon;
  const half = Math.max(3.2, Math.abs(err("ss")) + 1.4, Math.abs(err("ar")) + 1.4);
  const k = (W - 120) / (2 * half);                         // px per degree
  const xOf = (d: number) => CX - d * k;                    // d = offset from DE441 Moon, east = left
  const yOf = (x: number) => BASE + BOW * (x - CX) ** 2;   // gentle arc of the ecliptic
  const r = (MOON_DIAM / 2) * k;
  const wrap = (x: number) => ((x + 540) % 360) - 180;

  const [settled, setSettled] = useState(false);
  useEffect(() => {
    setSettled(false);
    const id = requestAnimationFrame(() => requestAnimationFrame(() => setSettled(true)));
    return () => cancelAnimationFrame(id);
  }, [data.jd_ut]);

  // degree ticks and nakṣatra boundaries inside the window
  const lo = Math.floor(ref - half - 1), hi = Math.ceil(ref + half + 1);
  const ticks = [];
  for (let L = lo; L <= hi; L++) {
    const x = xOf(wrap(L - ref));
    if (x < 20 || x > W - 20) continue;
    const major = ((L % 5) + 5) % 5 === 0;
    const y = yOf(x);
    ticks.push(<line key={`t${L}`} x1={x} x2={x} y1={y + 6} y2={y + (major ? 18 : 11)} className="sky-tick" />);
    if (major) ticks.push(<text key={`l${L}`} x={x} y={y + 32} textAnchor="middle" className="sky-deg">{`${((L % 360) + 360) % 360}°`}</text>);
  }
  const bounds = [];
  for (let b = Math.floor((ref - half - NK) / NK); b <= Math.ceil((ref + half + NK) / NK); b++) {
    const L = b * NK;
    const x = xOf(wrap(L - ref));
    const name = NAKSHATRA[((b % 27) + 27) % 27];
    const xm = xOf(wrap(L + NK / 2 - ref));
    if (x > 20 && x < W - 20) {
      bounds.push(<line key={`b${b}`} x1={x} x2={x} y1={yOf(x) - 60} y2={yOf(x) + 62} className="sky-bound" />);
    }
    if (xm > 70 && xm < W - 70) {
      bounds.push(<text key={`n${b}`} x={xm} y={yOf(xm) + 62} textAnchor="middle" className="sky-nk">{name}</text>);
    }
  }
  // Citrā = Spica: the sidereal frame is defined by it sitting at 180°; ecliptic latitude −2.05°
  const spX = xOf(wrap(180 - ref));
  const spica = spX > 30 && spX < W - 30
    ? (<g transform={`translate(${spX} ${yOf(spX) + 2.05 * k})`} className="spica">
        <path d="M0 -9 L2 -2 L9 0 L2 2 L0 9 L-2 2 L-9 0 L-2 -2Z" />
        <text x={12} y={4}>Citrā · Spica, fixed at 180°</text>
      </g>) : null;

  const moons: { key: SourceKey; d: number }[] = [
    { key: "ar", d: err("ar") }, { key: "ss", d: err("ss") }, { key: "de441", d: 0 },
  ];
  // stack labels so neighbours never collide
  const order = [...moons].sort((a, b) => xOf(a.d) - xOf(b.d));
  const level: Record<string, number> = {};
  order.forEach((m, i) => {
    const prev = order[i - 1];
    level[m.key] = prev && xOf(m.d) - xOf(prev.d) < 190 ? (level[prev.key] + 1) % 3 : 0;
  });
  const e = data.sources.de441.elongation;
  const waning = e > 180;
  const gap = Math.abs(err("ss")) / MOON_DIAM;

  return (
    <figure className="sky" aria-label={`Moon positions along the ecliptic. ${LABEL.ss} ${signedDeg(err("ss"))}, ${LABEL.ar} ${signedDeg(err("ar"))} from JPL DE441.`}>
      <svg viewBox={`0 36 ${W} ${H - 36}`} role="img">
        <path d={`M20 ${yOf(20)} Q ${CX} ${2 * BASE - yOf(20)} ${W - 20} ${yOf(W - 20)}`} className="ecliptic" />
        {bounds}
        {ticks}
        {spica}
        {moons.map(({ key, d }) => {
          const x = settled ? xOf(d) : CX;
          const y = yOf(xOf(d));
          const lv = level[key];
          const ly = -r - 18 - lv * 28;
          return (
            <g key={key} className={`moon moon-${key}`} style={{ transform: `translate(${x}px, ${y}px)` }}>
              <circle r={r} className="moon-dark" style={key === "de441" ? undefined : { stroke: STROKE[key] }} />
              <path d={litPath(r, e)} transform={waning ? "scale(-1 1)" : undefined}
                className={key === "de441" ? "moon-lit" : "moon-lit ghost"} style={key === "de441" ? undefined : { fill: STROKE[key] }} />
              <line x1={0} x2={0} y1={-r - 4} y2={ly + 6} className="moon-leader" style={{ stroke: STROKE[key] }} />
              <text y={ly} textAnchor="middle" className="moon-label">
                {LABEL[key]}{key !== "de441" && <tspan className="moon-err">{`  ${signedDeg(d)}`}</tspan>}
              </text>
            </g>
          );
        })}
        <text x={W - 24} y={H - 12} textAnchor="end" className="sky-note">east ←  longitude increases leftward, as seen facing south · Moon drawn to scale</text>
      </svg>
      <figcaption className="sky-caption">
        The Sūrya Siddhānta’s Moon is <strong>{gap.toFixed(1)} Moon-widths</strong> from the real one; the Āryabhaṭīya’s is {(Math.abs(err("ar")) / MOON_DIAM).toFixed(1)}.
      </figcaption>
    </figure>
  );
}
