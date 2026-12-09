export type SourceKey = "ss" | "ar" | "de441";
export const CLASSICAL: SourceKey[] = ["ss", "ar"];
export const SOURCES: SourceKey[] = ["ss", "ar", "de441"];

export const LABEL: Record<SourceKey, string> = {
  ss: "Sūrya Siddhānta",
  ar: "Āryabhaṭīya",
  de441: "JPL DE441",
};

export interface City { id: string; name: string; lat: number; lon: number }

export interface SourcePanchanga {
  sun: number; moon: number; elongation: number;
  tithi: number; tithi_name: string; paksha: string;
  nakshatra: number; nakshatra_name: string;
  yoga: number; yoga_name: string; karana: string;
  sun_rashi: string; moon_rashi: string; vara: string;
  tithi_end_local_hours: number;
  error?: { sun: number; moon: number; elongation: number; tithi_end_hours: number };
}

export interface Panchanga {
  date: string; time: string; city: City; jd_ut: number; year: number;
  citra_ayanamsa: number; calendar: "Julian" | "Gregorian";
  sources: Record<SourceKey, SourcePanchanga>;
}

export type Row = Record<string, number>;
export interface Epoch { year: number | null; range: [number, number] | null; ci95?: [number, number] | null; dt_models?: [number, number] | null }
export interface LunarTerm {
  text: "ss" | "ar"; step: number; term: string; argument: string;
  amplitude_deg: number | null; sd_deg: number; p05: number; p95: number; variance_explained: number;
}
export interface BijaBody {
  body: string; label: string; group: "fit" | "untouched" | "misfit";
  printed: number; needed: number; text_epoch: number | null; bija_epoch: number | null;
  burgess: number | null; window: [number, number] | null;
}
export interface Bija { window: [number, number]; n_fit: number; n_bodies: number; needed_at: number; bodies: BijaBody[] }
export interface Drift {
  elongation: Row[]; tithi_timing: Row[]; lunar_terms: LunarTerm[]; epochs: Record<"ss" | "ar", Epoch>;
  bija: Bija | null;
}

export interface EclipseOverall {
  text: "ss" | "ar"; oppositions: number; canon_umbral: number; predicted: number;
  hits: number; misses: number; false_alarms: number; recall: number; precision: number;
  type_agree: number; resid_median_abs_h: number; resid_p95_abs_h: number; resid_mean_h: number;
}
export interface EclipseSummary { per_century: Row[]; overall: EclipseOverall[] }

export interface EclipseEvent {
  jd_ut: number; canon_kind: "N" | "P" | "T"; canon_um_mag: number | null;
  ss_kind: "N" | "P" | "T"; ss_resid_hours: number | null;
  ar_kind: "N" | "P" | "T" | null; ar_resid_hours: number | null;
}

async function get<T>(path: string, params?: Record<string, string | number>): Promise<T> {
  const qs = params ? "?" + new URLSearchParams(Object.entries(params).map(([k, v]) => [k, String(v)])) : "";
  const res = await fetch(`/api${path}${qs}`);
  if (!res.ok) {
    let detail = `${res.status} ${res.statusText}`;
    try {
      const body = await res.json();
      if (typeof body.detail === "string") detail = body.detail;
    } catch { /* non-JSON error body */ }
    throw new Error(detail);
  }
  return res.json() as Promise<T>;
}

export const api = {
  cities: () => get<City[]>("/cities"),
  panchanga: (date: string, time: string, city: string) => get<Panchanga>("/panchanga", { date, time, city }),
  drift: () => get<Drift>("/drift"),
  eclipseSummary: () => get<EclipseSummary>("/eclipses/summary"),
  eclipses: (year: number) => get<{ year: number; events: EclipseEvent[] }>("/eclipses", { year }),
};
