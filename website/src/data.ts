// Loads public/data.json, which build/project_data.py writes from validated results only.
export interface Arm {
  dominant_reuse: number;
  dominant_reuse_text: string;
  num_candidates_text: string;
  trials_text: string;
  chosen_period: number;
  chosen_period_text: string;
  slowdown: number;
  slowdown_text: string;
  slowdown_sign: string;
  comb: number[];
}

export interface Case {
  id: string;
  trace: string;
  scheduler: "predictive" | "reactive";
  n_requests: number;
  n_requests_text: string;
  best_period: number;
  best_period_text: string;
  d_pp: number;
  d_text: string;
  d_sign: "minus" | "plus";
  arms: { full: Arm; prefix: Arm };
}

export interface Primary {
  n_traces: number;
  mean_pp: number;
  ci90_low_pp: number;
  ci90_high_pp: number;
  margin_pp: number;
  verdict: string;
  mean_text: string;
  low_text: string;
  high_text: string;
  margin_text: string;
}

export interface StudyData {
  schema: number;
  package_version: string;
  data_sha256: string;
  claims: { id: string; text: string; display_values: string[] }[];
  labels: Record<string, string>;
  cases: Case[];
  saved_case: string;
  primary: Primary;
}

export async function loadData(): Promise<StudyData> {
  const res = await fetch(new URL("data.json", document.baseURI), { cache: "no-store" });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  const data = (await res.json()) as StudyData;
  if (data.schema !== 1 || !Array.isArray(data.claims) || !Array.isArray(data.cases) || !data.primary) throw new Error("unexpected data shape");
  return data;
}
