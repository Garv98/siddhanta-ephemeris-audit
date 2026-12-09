import { useMemo, useRef, useState } from "react";

export interface Series {
  key: string;
  label: string;
  color: string;
  dash?: string;
  points: { x: number; y: number; lo?: number; hi?: number }[];
}

interface Props {
  series: Series[];
  yLabel: string;
  yFormat?: (v: number) => string;
  xDomain?: [number, number];
  yDomain?: [number, number];
  zeroLine?: boolean;
  markers?: { x: number; label: string; color: string; lo?: number; hi?: number }[];
  height?: number;
  width?: number;
  compact?: boolean;
  ariaLabel: string;
}

const WIDE = { top: 18, right: 120, bottom: 34, left: 52 };
const COMPACT = { top: 12, right: 82, bottom: 30, left: 44 };

function niceTicks(lo: number, hi: number, n = 5) {
  const span = hi - lo || 1;
  const step0 = span / n;
  const mag = 10 ** Math.floor(Math.log10(step0));
  const step = [1, 2, 2.5, 5, 10].map((m) => m * mag).find((s) => s >= step0) ?? mag * 10;
  const out = [];
  for (let v = Math.ceil(lo / step) * step; v <= hi + 1e-9; v += step) out.push(+v.toFixed(10));
  return out;
}

export function LineChart({ series, yLabel, yFormat = (v) => String(v), xDomain, yDomain, zeroLine = true,
  markers = [], height = 320, width = 760, compact = false, ariaLabel }: Props) {
  const W = width, H = height, M = compact ? COMPACT : WIDE;
  const ref = useRef<SVGSVGElement>(null);
  const [hover, setHover] = useState<number | null>(null);

  const all = series.flatMap((s) => s.points);
  const [x0, x1] = xDomain ?? [Math.min(...all.map((p) => p.x)), Math.max(...all.map((p) => p.x))];
  const [y0, y1] = useMemo(() => {
    if (yDomain) return yDomain;
    const ys = all.flatMap((p) => [p.y, p.lo ?? p.y, p.hi ?? p.y]);
    const lo = Math.min(...ys, zeroLine ? 0 : Infinity), hi = Math.max(...ys, zeroLine ? 0 : -Infinity);
    const pad = (hi - lo) * 0.06;
    return [lo - pad, hi + pad];
  }, [all, yDomain, zeroLine]);

  const sx = (x: number) => M.left + ((x - x0) / (x1 - x0)) * (W - M.left - M.right);
  const sy = (y: number) => M.top + (1 - (y - y0) / (y1 - y0)) * (H - M.top - M.bottom);
  const xs = [...new Set(all.map((p) => p.x))].sort((a, b) => a - b);

  const onMove = (e: React.PointerEvent<SVGSVGElement>) => {
    const svg = ref.current;
    if (!svg) return;
    const pt = svg.createSVGPoint();
    pt.x = e.clientX; pt.y = e.clientY;
    const loc = pt.matrixTransform(svg.getScreenCTM()?.inverse());
    const xv = x0 + ((loc.x - M.left) / (W - M.left - M.right)) * (x1 - x0);
    let best = xs[0], d = Infinity;
    for (const x of xs) if (Math.abs(x - xv) < d) { d = Math.abs(x - xv); best = x; }
    setHover(best);
  };

  const tip = hover === null ? null : series.map((s) => ({ s, p: s.points.find((p) => p.x === hover) })).filter((t) => t.p);
  const tipLeftPct = hover === null ? 0 : (sx(hover) / W) * 100;
  const tipTopPct = tip && tip.length ? (sy(Math.max(...tip.map((t) => t.p!.y))) / H) * 100 : 0;

  return (
    <div className="chart">
      <svg ref={ref} viewBox={`0 0 ${W} ${H}`} role="img" aria-label={ariaLabel}
        onPointerMove={onMove} onPointerLeave={() => setHover(null)}>
        <g className="grid">
          {niceTicks(y0, y1).map((t) => <line key={t} x1={M.left} x2={W - M.right} y1={sy(t)} y2={sy(t)} />)}
        </g>
        {markers.map((m, i) => (
          <g key={m.label}>
            {m.lo !== undefined && m.hi !== undefined && m.hi > m.lo && (
              <rect x={sx(m.lo)} width={sx(m.hi) - sx(m.lo)} y={M.top} height={H - M.top - M.bottom} fill={m.color} opacity={0.1} />
            )}
            <line x1={sx(m.x)} x2={sx(m.x)} y1={M.top} y2={H - M.bottom} stroke={m.color} strokeDasharray="2 3" />
            <text x={sx(m.x) + 5} y={M.top + 12 + i * 15} className="annot">{m.label}</text>
          </g>
        ))}
        {series.map((s) => (
          s.points.some((p) => p.lo !== undefined) && (
            <path key={`b${s.key}`} fill={s.color} opacity={0.12}
              d={`M${s.points.map((p) => `${sx(p.x)},${sy(p.hi ?? p.y)}`).join("L")}L${[...s.points].reverse().map((p) => `${sx(p.x)},${sy(p.lo ?? p.y)}`).join("L")}Z`} />
          )
        ))}
        {zeroLine && y0 < 0 && y1 > 0 && <line className="zero" x1={M.left} x2={W - M.right} y1={sy(0)} y2={sy(0)} />}
        {series.map((s) => (
          <g key={s.key}>
            <path fill="none" stroke={s.color} strokeWidth={2} strokeDasharray={s.dash}
              d={`M${s.points.map((p) => `${sx(p.x)},${sy(p.y)}`).join("L")}`} />
            {s.points.map((p) => (
              <circle key={p.x} cx={sx(p.x)} cy={sy(p.y)} r={hover === p.x ? 5 : 3.2} fill={s.color} stroke="var(--slab)" strokeWidth={1.2} />
            ))}
            <text className="series-label" x={sx(s.points[s.points.length - 1].x) + 10}
              y={sy(s.points[s.points.length - 1].y)} dominantBaseline="middle">{s.label}</text>
          </g>
        ))}
        <g className="axis">
          <line x1={M.left} x2={W - M.right} y1={H - M.bottom} y2={H - M.bottom} />
          {niceTicks(x0, x1, 6).map((t) => (
            <text key={t} x={sx(t)} y={H - M.bottom + 18} textAnchor="middle">{t}</text>
          ))}
          {niceTicks(y0, y1).map((t) => (
            <text key={t} x={M.left - 8} y={sy(t)} textAnchor="end" dominantBaseline="middle">{yFormat(t)}</text>
          ))}
          <text x={M.left} y={M.top - 6} style={{ fontFamily: "var(--body)", fontSize: 11.5 }}>{yLabel}</text>
        </g>
        {hover !== null && <line className="hover-line" x1={sx(hover)} x2={sx(hover)} y1={M.top} y2={H - M.bottom} />}
        <rect x={M.left} y={M.top} width={W - M.left - M.right} height={H - M.top - M.bottom} fill="transparent" />
      </svg>
      {tip && tip.length > 0 && (
        <div className="tooltip" style={{ left: `${tipLeftPct}%`, top: `${tipTopPct}%` }}>
          <div>{hover! - 50}–{hover! + 49} CE</div>
          {tip.map(({ s, p }) => (
            <div key={s.key}><span className="swatch" style={{ background: s.color }} />{s.label}: <span className="num">{yFormat(p!.y)}</span></div>
          ))}
        </div>
      )}
    </div>
  );
}
