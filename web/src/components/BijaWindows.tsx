import type { Bija, BijaBody } from "../api";

const X0 = 750, X1 = 2150;
const GROUP: Record<BijaBody["group"], string> = {
  fit: "Corrected by the bīja",
  untouched: "Left alone",
  misfit: "Corrected, but not to this date",
};
export const signed = (v: number) => (v > 0 ? `+${v}` : v === 0 ? "0" : `−${Math.abs(v)}`);

/**
 * One row per body on a year axis.
 *  bar   – years in which a reviser rounding to multiples of 4 revolutions would print exactly this bīja
 *  grey  – the text's own date of no error (relative to the Sun), before the bīja
 *  blue  – the same date with the bīja applied; ring – Burgess's 1860 value
 * The shaded column is where the bars of most bodies overlap.
 */
export function BijaWindows({ data }: { data: Bija }) {
  const W = 760, L = 130, R = 96, ROW = 30, GAP = 26, TOP = 40;
  const x = (y: number) => L + ((Math.min(Math.max(y, X0), X1) - X0) / (X1 - X0)) * (W - L - R);
  const groups = (["fit", "untouched", "misfit"] as const).map((g) => data.bodies.filter((b) => b.group === g));
  let y = TOP;
  const rows: { b: BijaBody; y: number; head?: string; headY?: number }[] = [];
  groups.forEach((list, gi) => {
    list.forEach((b, i) => {
      if (i === 0) { y += gi === 0 ? 0 : GAP; rows.push({ b, y: y + 20, head: GROUP[b.group], headY: y }); y += 20; }
      else rows.push({ b, y });
      y += ROW;
    });
  });
  const H = y + 28;
  const [wl, wh] = data.window;

  return (
    <figure className="terms bija" style={{ margin: 0 }}>
      <svg viewBox={`0 0 ${W} ${H}`} role="img"
        aria-label={`Years in which each printed bīja correction is reproduced. ${data.n_fit} of ${data.n_bodies} bodies agree on ${wl}–${wh} CE; Mercury and Saturn do not.`}>
        <rect x={x(wl)} width={x(wh) - x(wl)} y={TOP - 18} height={H - TOP - 6} className="b-band" />
        <text x={(x(wl) + x(wh)) / 2} y={TOP - 24} textAnchor="middle" className="b-band-label">{`${wl}–${wh}`}</text>
        {[750, 1000, 1250, 1500, 1750, 2000].map((v) => (
          <g key={v}>
            <line x1={x(v)} x2={x(v)} y1={TOP - 18} y2={H - 22} className="t-grid" />
            <text x={x(v)} y={H - 6} textAnchor="middle" className="t-axis">{v}</text>
          </g>
        ))}
        <text x={W} y={TOP - 24} textAnchor="end" className="t-arg">printed · needed</text>
        <text x={W} y={TOP - 11} textAnchor="end" className="t-arg">in {data.needed_at}</text>
        {rows.map(({ b, y: ry, head, headY }) => {
          const [lo, hi] = b.window ?? [null, null];
          const moved = b.text_epoch !== null && b.bija_epoch !== null && b.text_epoch !== b.bija_epoch;
          const off = b.group === "misfit";
          return (
            <g key={b.body}>
              {head && <text x={0} y={headY! + 2} className="b-head">{head}</text>}
              <text x={0} y={ry + 5} className="t-term">{b.label}</text>
              {lo !== null && hi !== null && (
                <rect x={x(lo)} width={Math.max(2, x(hi) - x(lo))} y={ry - 5} height={10} rx={5}
                  className={off ? "b-win off" : "b-win"}>
                  <title>{`${b.label}: printing ${signed(b.printed)} is the right rounding for any revision in ${lo}–${hi} CE`}</title>
                </rect>
              )}
              {lo !== null && lo < X0 && <text x={x(X0) - 4} y={ry + 4} textAnchor="end" className="t-arg">◂</text>}
              {hi !== null && hi > X1 && <text x={x(X1) + 4} y={ry + 4} className="t-arg">▸</text>}
              {moved && (
                <line x1={x(b.text_epoch!)} x2={x(b.bija_epoch!)} y1={ry} y2={ry} className="b-move"
                  markerEnd="url(#b-arrow)" />
              )}
              {b.text_epoch !== null && moved && (
                <circle cx={x(b.text_epoch)} cy={ry} r={3.5} className="b-text">
                  <title>{`${b.label}, text as written: no error relative to the Sun in ${b.text_epoch} CE`}</title>
                </circle>
              )}
              {b.burgess !== null && (
                <circle cx={x(b.burgess)} cy={ry} r={7.5} className="b-burgess">
                  <title>{`Burgess & Whitney (1860): ${b.burgess} CE`}</title>
                </circle>
              )}
              {b.bija_epoch !== null && (
                <circle cx={x(b.bija_epoch)} cy={ry} r={4.5} className="b-dot">
                  <title>{`${b.label}${b.printed ? " with bīja" : ""}: no error relative to the Sun in ${b.bija_epoch} CE (DE441-era mean elements)`}</title>
                </circle>
              )}
              <text x={W} y={ry + 5} textAnchor="end" className={off ? "t-val b-off" : "t-val"}>
                {`${signed(b.printed)} · ${b.needed > 0 ? "+" : b.needed < 0 ? "−" : ""}${Math.abs(b.needed).toFixed(1)}`}
              </text>
            </g>
          );
        })}
        <defs>
          <marker id="b-arrow" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto">
            <path d="M0,0 L8,4 L0,8" className="b-arrowhead" />
          </marker>
        </defs>
      </svg>
      <figcaption className="legend">
        <span><span className="b-key win" />Years this bīja is the right rounding</span>
        <span><span className="b-key text" />Text as written</span>
        <span><span className="swatch ss" />With bīja</span>
        <span><span className="b-key ring" />Burgess 1860</span>
      </figcaption>
      <details className="b-table">
        <summary>Show as a table</summary>
        <table className="data">
          <thead><tr><th>Body</th><th>Bīja printed</th><th>Needed in {data.needed_at}</th><th>Right rounding in</th>
            <th>No error: text</th><th>With bīja</th><th>Burgess 1860</th></tr></thead>
          <tbody>
            {data.bodies.map((b) => (
              <tr key={b.body}>
                <td>{b.label}</td><td>{signed(b.printed)}</td><td>{b.needed.toFixed(1)}</td>
                <td>{b.window ? `${b.window[0]}–${b.window[1]}` : "—"}</td>
                <td>{b.text_epoch ?? "none in 5–2500"}</td><td>{b.bija_epoch ?? "—"}</td><td>{b.burgess ?? "—"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </details>
    </figure>
  );
}
