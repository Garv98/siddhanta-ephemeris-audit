import { useRef } from "react";
import { LABEL, SOURCES, type Panchanga, type SourceKey } from "../api";
import { dms } from "../format";

const NAKSHATRA = ["Aśvinī", "Bharaṇī", "Kṛttikā", "Rohiṇī", "Mṛgaśirā", "Ārdrā", "Punarvasu",
  "Puṣya", "Āśleṣā", "Maghā", "P.Phalgunī", "U.Phalgunī", "Hasta", "Citrā", "Svātī", "Viśākhā",
  "Anurādhā", "Jyeṣṭhā", "Mūla", "P.Āṣāḍhā", "U.Āṣāḍhā", "Śravaṇa", "Dhaniṣṭhā", "Śatabhiṣā",
  "P.Bhādra", "U.Bhādra", "Revatī"];
const RASHI = ["Meṣa", "Vṛṣabha", "Mithuna", "Karkaṭa", "Siṃha", "Kanyā", "Tulā", "Vṛścika",
  "Dhanus", "Makara", "Kumbha", "Mīna"];

const COLOR: Record<SourceKey, string> = { ss: "var(--ss)", ar: "var(--ar)", de441: "var(--ink)" };

// Sidereal longitude λ → screen point. 0° Meṣa at top, longitude increasing counter-clockwise.
const pt = (lam: number, r: number) => {
  const t = (lam * Math.PI) / 180;
  return [-r * Math.sin(t), -r * Math.cos(t)] as const;
};

/** Keep rotation continuous across 360°→0° so needles never spin the long way round. */
function useUnwrapped(key: string, value: number) {
  const prev = useRef<Record<string, number>>({});
  const p = prev.current[key];
  let v = value;
  if (p !== undefined) {
    const d = ((value - p + 540) % 360) - 180;
    v = p + d;
  }
  prev.current[key] = v;
  return v;
}

function TangentText({ lam, r, className, children }: { lam: number; r: number; className: string; children: string }) {
  const [x, y] = pt(lam, r);
  const flip = lam > 90 && lam < 270;
  const rot = -lam + (flip ? 180 : 0);
  return (
    <text x={x} y={y} className={className} textAnchor="middle" dominantBaseline="middle"
      transform={`rotate(${rot} ${x} ${y})`}>
      {children}
    </text>
  );
}

function Needle({ id, lam, length, color, width, tip }: {
  id: string; lam: number; length: number; color: string; width: number; tip: "moon" | "sun";
}) {
  const a = useUnwrapped(id, lam);
  return (
    <g className="needle" style={{ transform: `rotate(${-a}deg)` }}>
      <line x1={0} y1={-34} x2={0} y2={-length} stroke={color} strokeWidth={width} strokeLinecap="round" />
      {tip === "moon"
        ? <circle cx={0} cy={-length} r={4.2} fill={color} stroke="var(--slab)" strokeWidth={1.5} />
        : <circle cx={0} cy={-length} r={4.6} fill="var(--slab)" stroke={color} strokeWidth={2} />}
    </g>
  );
}

export function NakshatraDial({ data }: { data: Panchanga }) {
  const R = 250, NK_IN = 186, NK_OUT = 222, RS_IN = 150;
  const ticks = [];
  for (let d = 0; d < 360; d++) {
    const len = d % 10 === 0 ? 11 : d % 5 === 0 ? 7 : 3.5;
    const [x1, y1] = pt(d, R - 1);
    const [x2, y2] = pt(d, R - 1 - len);
    ticks.push(<line key={d} x1={x1} y1={y1} x2={x2} y2={y2} className={d % 5 === 0 ? "tick" : "tick minor"} strokeWidth={d % 10 === 0 ? 1 : 0.6} />);
  }
  const de = data.sources.de441;
  const order: SourceKey[] = ["ar", "ss", "de441"]; // reference drawn last, on top
  const aria = `Sidereal dial. ${SOURCES.map((k) => `${LABEL[k]}: Moon ${dms(data.sources[k].moon)}, Sun ${dms(data.sources[k].sun)}`).join(". ")}.`;

  return (
    <svg className="dial" viewBox="-262 -262 524 524" role="img" aria-label={aria}>
      <circle r={R} className="rim" />
      {ticks}
      {[0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330].map((d) => (
        <TangentText key={`dl${d}`} lam={d} r={R - 20} className="deg-label">{`${d}°`}</TangentText>
      ))}
      <circle r={NK_OUT} className="track" />
      <circle r={NK_IN} className="track" />
      <circle r={RS_IN} className="track" />
      {NAKSHATRA.map((n, i) => {
        const a = (i * 360) / 27;
        const [x1, y1] = pt(a, NK_IN);
        const [x2, y2] = pt(a, NK_OUT);
        return (
          <g key={n}>
            <line x1={x1} y1={y1} x2={x2} y2={y2} className="tick" strokeWidth={0.8} />
            <TangentText lam={a + 180 / 27} r={(NK_IN + NK_OUT) / 2} className="nk-label">{n}</TangentText>
          </g>
        );
      })}
      {RASHI.map((n, i) => {
        const a = i * 30;
        const [x1, y1] = pt(a, RS_IN);
        const [x2, y2] = pt(a, NK_IN);
        return (
          <g key={n}>
            <line x1={x1} y1={y1} x2={x2} y2={y2} className="tick minor" strokeWidth={1} />
            <TangentText lam={a + 15} r={(RS_IN + NK_IN) / 2} className="rs-label">{n}</TangentText>
          </g>
        );
      })}
      {order.map((k) => (
        <Needle key={`sun-${k}`} id={`sun-${k}`} lam={data.sources[k].sun} length={138} color={COLOR[k]}
          width={k === "de441" ? 1.4 : 2} tip="sun" />
      ))}
      {order.map((k) => (
        <Needle key={`moon-${k}`} id={`moon-${k}`} lam={data.sources[k].moon} length={NK_OUT - 4} color={COLOR[k]}
          width={k === "de441" ? 1.4 : 2.2} tip="moon" />
      ))}
      <circle r={58} fill="var(--slab)" stroke="var(--ink)" strokeWidth={1} />
      <text y={-6} textAnchor="middle" className="hub-title">{de.tithi_name}</text>
      <text y={12} textAnchor="middle" className="hub-sub">{`${de.paksha} · tithi ${de.tithi}`}</text>
      <text y={26} textAnchor="middle" className="hub-sub">DE441</text>
    </svg>
  );
}
