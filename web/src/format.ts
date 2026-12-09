const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
  "September", "October", "November", "December"];

/** JD → calendar date (Julian before JD 2299161 = 1582-10-15, Gregorian after). */
export function jdToDate(jd: number): { y: number; m: number; d: number; h: number } {
  const z = Math.floor(jd + 0.5);
  const f = jd + 0.5 - z;
  let a = z;
  if (z >= 2299161) {
    const alpha = Math.floor((z - 1867216.25) / 36524.25);
    a = z + 1 + alpha - Math.floor(alpha / 4);
  }
  const b = a + 1524;
  const c = Math.floor((b - 122.1) / 365.25);
  const dd = Math.floor(365.25 * c);
  const e = Math.floor((b - dd) / 30.6001);
  const dayFrac = b - dd - Math.floor(30.6001 * e) + f;
  const m = e < 14 ? e - 1 : e - 13;
  const y = m > 2 ? c - 4716 : c - 4715;
  const d = Math.floor(dayFrac);
  return { y, m, d, h: (dayFrac - d) * 24 };
}

export function formatJd(jd: number): string {
  const { y, m, d, h } = jdToDate(jd);
  return `${d} ${MONTHS[m - 1]} ${y} · ${clock(h)} UT`;
}

export function formatIsoDate(iso: string): string {
  const [y, m, d] = iso.split("-").map(Number);
  return `${d} ${MONTHS[m - 1]} ${y} CE`;
}

/** Hours (may exceed 24) → "HH:MM" with "+1 day" suffix where needed. */
export function clock(hours: number): string {
  const day = Math.floor(hours / 24);
  const h = ((hours % 24) + 24) % 24;
  const hh = Math.floor(h);
  let mm = Math.round((h - hh) * 60);
  let H = hh;
  if (mm === 60) { mm = 0; H += 1; }
  const s = `${String(H % 24).padStart(2, "0")}:${String(mm).padStart(2, "0")}`;
  return day > 0 ? `${s} (+${day} d)` : day < 0 ? `${s} (${day} d)` : s;
}

export function dms(deg: number): string {
  const x = ((deg % 360) + 360) % 360;
  const d = Math.floor(x);
  const m = Math.floor((x - d) * 60);
  return `${d}° ${String(m).padStart(2, "0")}′`;
}

export function signedDeg(deg: number, digits = 2): string {
  const s = deg >= 0 ? "+" : "−";
  return `${s}${Math.abs(deg).toFixed(digits)}°`;
}

export function signedHours(h: number): string {
  const s = h >= 0 ? "+" : "−";
  const a = Math.abs(h);
  const hh = Math.floor(a);
  const mm = Math.round((a - hh) * 60);
  return `${s}${hh} h ${String(mm).padStart(2, "0")} m`;
}

export const pct = (x: number, digits = 1) => `${(x * 100).toFixed(digits)}%`;
