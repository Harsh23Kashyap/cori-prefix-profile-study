import type { Case, Primary } from "./data";

const NS = "http://www.w3.org/2000/svg";
const AXIS_MIN = 1000;
const AXIS_MAX = 500000;
const AXIS_TICKS: [number, string][] = [[1000, "1,000"], [10000, "10,000"], [100000, "100,000"]];

function el<K extends keyof SVGElementTagNameMap>(name: K, attrs: Record<string, string | number>, parent?: Element): SVGElementTagNameMap[K] {
  const node = document.createElementNS(NS, name);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  if (parent) parent.appendChild(node);
  return node;
}

function text(parent: Element, x: number, y: number, value: string, cls: string, anchor = "start"): void {
  const t = el("text", { x, y, class: cls, "text-anchor": anchor }, parent);
  t.textContent = value;
}

export function signed(sign: string, value: string): string {
  return sign === "minus" && value !== "0.00" ? `-${value}` : value;
}

export function signedDiff(sign: string, value: string): string {
  return sign === "minus" ? `-${value}` : `+${value}`;
}

function width(measured: number): number {
  return Math.max(280, Math.round(measured || 600));
}

// The candidate comb: every candidate period of each arm on one log request axis, the chosen one filled,
// the reference best as a dashed notch through both rows.
export function drawComb(slot: HTMLElement, c: Case, measured: number): void {
  const w = width(measured);
  const h = 184;
  const left = 4;
  const right = w - 8;
  const x = (v: number) => left + ((Math.log10(v) - Math.log10(AXIS_MIN)) / (Math.log10(AXIS_MAX) - Math.log10(AXIS_MIN))) * (right - left);
  const svg = el("svg", { viewBox: `0 0 ${w} ${h}`, width: w, height: h, role: "img", class: "comb" });
  svg.setAttribute("aria-label", `${c.trace}, ${c.scheduler} scheduler. Reference best ${c.best_period_text} requests. Full trace: dominant reuse ${c.arms.full.dominant_reuse_text}, ${c.arms.full.num_candidates_text} candidates, chosen ${c.arms.full.chosen_period_text}. First 10%: dominant reuse ${c.arms.prefix.dominant_reuse_text}, ${c.arms.prefix.num_candidates_text} candidates, chosen ${c.arms.prefix.chosen_period_text}.`);
  const axisY = 156;
  const bx = x(c.best_period);
  el("line", { x1: bx, x2: bx, y1: 24, y2: axisY, class: "notch" }, svg);
  text(svg, bx, 16, `best ${c.best_period_text}`, "notch-label", bx > w * 0.72 ? "end" : bx < w * 0.28 ? "start" : "middle");
  const rows: [keyof Case["arms"], string, number][] = [["full", "Full trace", 68], ["prefix", "First 10%", 124]];
  for (const [key, name, y] of rows) {
    const arm = c.arms[key];
    text(svg, left, y - 20, name, `row-label ${key}`);
    el("line", { x1: left, x2: right, y1: y, y2: y, class: "row-base" }, svg);
    for (const p of arm.comb) if (p <= AXIS_MAX) el("line", { x1: x(p), x2: x(p), y1: y - 8, y2: y + 8, class: `tooth ${key}` }, svg);
    el("circle", { cx: x(arm.chosen_period), cy: y, r: 6, class: `chosen ${key}` }, svg);
    const dx = x(arm.dominant_reuse);
    const nearRight = dx > right - 96;
    text(svg, nearRight ? right : Math.max(dx, left + 88), y - 20, `DR ${arm.dominant_reuse_text}`, `dr-label ${key}`, nearRight ? "end" : "start");
  }
  el("line", { x1: left, x2: right, y1: axisY, y2: axisY, class: "axis" }, svg);
  for (const [v, lab] of AXIS_TICKS) {
    el("line", { x1: x(v), x2: x(v), y1: axisY, y2: axisY + 5, class: "axis" }, svg);
    text(svg, x(v), axisY + 20, lab, "tick", v === AXIS_MIN ? "start" : "middle");
  }
  text(svg, right, axisY + 20, "requests", "tick", "end");
  slot.replaceChildren(svg);
}

// The primary endpoint: one row per trace with a dot per scheduler on a common points scale, the sealed
// tie margin as a band and the 90% interval of the mean over traces as a bar.
export function drawStrip(slot: HTMLElement, cases: Case[], p: Primary, measured: number): void {
  const w = width(measured);
  const traces = [...new Set(cases.map((c) => c.trace))];
  const meanOf = (t: string) => cases.filter((c) => c.trace === t).reduce((s, c) => s + c.d_pp, 0);
  traces.sort((a, b) => meanOf(a) - meanOf(b));
  const rowH = 28;
  const top = 16;
  const labelW = 112;
  const left = labelW + 12;
  const right = w - 12;
  const lo = -16;
  const hi = 6;
  const x = (v: number) => left + ((v - lo) / (hi - lo)) * (right - left);
  const meanY = top + traces.length * rowH + 16;
  const axisY = meanY + 24;
  const h = axisY + 32;
  const svg = el("svg", { viewBox: `0 0 ${w} ${h}`, width: w, height: h, role: "img", class: "strip" });
  const outside = cases.filter((c) => Math.abs(c.d_pp) > p.margin_pp).map((c) => `${c.trace} ${c.scheduler} ${signed(c.d_sign, c.d_text)}`).join(", ");
  svg.setAttribute("aria-label", `Prefix minus full-trace slowdown from the reference best, 12 units. Outside the tie margin: ${outside}. Mean over ${p.n_traces} traces ${signed("minus", p.mean_text)} points, 90% interval ${signed("minus", p.low_text)} to ${p.high_text}. Tie margin plus or minus ${p.margin_text}.`);
  el("rect", { x: x(-p.margin_pp), y: top - 8, width: x(p.margin_pp) - x(-p.margin_pp), height: axisY - top + 8, class: "band" }, svg);
  el("line", { x1: x(0), x2: x(0), y1: top - 8, y2: axisY, class: "zero" }, svg);
  traces.forEach((t, i) => {
    const y = top + i * rowH + rowH / 2;
    text(svg, labelW, y + 4, t, "row-name", "end");
    el("line", { x1: left, x2: right, y1: y, y2: y, class: "guide" }, svg);
    for (const c of cases.filter((u) => u.trace === t)) {
      el("circle", { cx: x(c.d_pp), cy: y, r: c.scheduler === "predictive" ? 5 : 6, class: c.scheduler === "predictive" ? "dot filled" : "dot ring" }, svg);
      if (Math.abs(c.d_pp) > p.margin_pp) text(svg, x(c.d_pp) + 12, y + 4, signed(c.d_sign, c.d_text), "dot-label");
    }
  });
  text(svg, labelW, meanY + 4, "mean", "row-name strong", "end");
  el("line", { x1: x(p.ci90_low_pp), x2: x(p.ci90_high_pp), y1: meanY, y2: meanY, class: "interval" }, svg);
  for (const v of [p.ci90_low_pp, p.ci90_high_pp]) el("line", { x1: x(v), x2: x(v), y1: meanY - 6, y2: meanY + 6, class: "interval" }, svg);
  el("rect", { x: x(p.mean_pp) - 5, y: meanY - 5, width: 10, height: 10, class: "mean" }, svg);
  el("line", { x1: left, x2: right, y1: axisY, y2: axisY, class: "axis" }, svg);
  for (const v of [-15, -10, -5, 0, 5]) {
    el("line", { x1: x(v), x2: x(v), y1: axisY, y2: axisY + 5, class: "axis" }, svg);
    text(svg, x(v), axisY + 20, v < 0 ? `-${-v}` : v > 0 ? `+${v}` : "0", "tick", "middle");
  }
  text(svg, right, axisY - 6, "points", "tick", "end");
  slot.replaceChildren(svg);
}
