import type { LunarTerm } from "../api";

const COLOR = { ss: "var(--ss)", ar: "var(--ar)" } as const;
const NAME = { ss: "Sūrya Siddhānta", ar: "Āryabhaṭīya" } as const;

/** Funnel of 5–95% error ranges as each missing lunar term is fitted and removed. */
export function LunarTerms({ rows }: { rows: LunarTerm[] }) {
  if (!rows.length) return null;
  const steps = [...new Set(rows.map((r) => r.step))].sort((a, b) => a - b);
  const W = 760, L = 210, R = 140, ROW = 46, H = steps.length * ROW + 40;
  const span = 3;
  const x = (v: number) => L + ((v + span) / (2 * span)) * (W - L - R);
  const get = (t: "ss" | "ar", s: number) => rows.find((r) => r.text === t && r.step === s)!;

  return (
    <figure className="terms" style={{ margin: 0 }}>
      <svg viewBox={`0 0 ${W} ${H}`} role="img"
        aria-label={`Elongation error 5–95% range for the Sūrya Siddhānta falls from ±${get("ss", 0).p95.toFixed(1)}° to ±${get("ss", 4).p95.toFixed(1)}° after removing four lunar terms.`}>
        {[-3, -2, -1, 0, 1, 2, 3].map((v) => (
          <g key={v}>
            <line x1={x(v)} x2={x(v)} y1={14} y2={H - 22} className={v === 0 ? "t-zero" : "t-grid"} />
            <text x={x(v)} y={H - 6} textAnchor="middle" className="t-axis">{`${v > 0 ? "+" : ""}${v}°`}</text>
          </g>
        ))}
        {steps.map((s, i) => {
          const y = 24 + i * ROW;
          const ss = get("ss", s);
          return (
            <g key={s}>
              <text x={0} y={y + 6} className="t-term">{s === 0 ? "As computed" : `− ${ss.term}`}</text>
              {s > 0 && <text x={0} y={y + 22} className="t-arg">{`${ss.argument} · ${ss.amplitude_deg!.toFixed(2)}°`}</text>}
              {(["ss", "ar"] as const).map((t, j) => {
                const r = get(t, s);
                return (
                  <rect key={t} x={x(r.p05)} width={x(r.p95) - x(r.p05)} y={y - 4 + j * 12} height={8} rx={4}
                    fill={COLOR[t]}>
                    <title>{`${NAME[t]}: 5–95% ${r.p05.toFixed(2)}° to +${r.p95.toFixed(2)}°, σ ${r.sd_deg.toFixed(2)}°`}</title>
                  </rect>
                );
              })}
              <text x={W} y={y + 6} textAnchor="end" className="t-val">{`σ ${ss.sd_deg.toFixed(2)}°`}</text>
              {s > 0 && <text x={W} y={y + 22} textAnchor="end" className="t-arg">{`${Math.round(ss.variance_explained * 100)}% explained`}</text>}
            </g>
          );
        })}
      </svg>
      <figcaption className="legend">
        <span><span className="swatch ss" />Sūrya Siddhānta (upper bar, numbers at right)</span>
        <span><span className="swatch ar" />Āryabhaṭīya ({Math.round(get("ar", 4).variance_explained * 100)}% explained by the same four terms)</span>
      </figcaption>
    </figure>
  );
}
