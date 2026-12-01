import "./base.css";
import "./site.css";
import { loadData, type Case, type StudyData } from "./data";
import { drawComb, drawStrip, signed, signedDiff } from "./charts";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

const PREFS_KEY = "study-021-prefs";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

function sentence(c: Case, key: "full" | "prefix"): string {
  const a = c.arms[key];
  return `${signed(a.slowdown_sign, a.slowdown_text)}%`;
}

function caseName(c: Case): string {
  return `${c.trace}, ${c.scheduler} scheduler`;
}

function traceHtml(t: string): string {
  return `<span class="trace">${t.replace("_", "_<wbr>")}</span>`;
}

function sheetBody(c: Case): string {
  const rows: [string, string, string][] = [
    ["Dominant reuse, requests", c.arms.full.dominant_reuse_text, c.arms.prefix.dominant_reuse_text],
    ["Candidates", c.arms.full.num_candidates_text, c.arms.prefix.num_candidates_text],
    ["Trials to its best candidate", c.arms.full.trials_text, c.arms.prefix.trials_text],
    ["Chosen period, requests", c.arms.full.chosen_period_text, c.arms.prefix.chosen_period_text],
    ["Slowdown from the reference best", sentence(c, "full"), sentence(c, "prefix")],
  ];
  const body = rows.map(([k, f, p]) => `<tr><th scope="row">${k}</th><td data-label="Full trace">${f}</td><td data-label="First 10%">${p}</td></tr>`).join("");
  return `<table class="values" aria-label="Values for ${caseName(c)}">
      <thead><tr><th scope="col">Measure</th><th scope="col">Full trace</th><th scope="col">First 10%</th></tr></thead><tbody>${body}</tbody></table>
    <dl class="pair-list facts">
      <dt>Prefix minus full trace</dt><dd class="fig">${c.d_sign} ${c.d_text} points</dd>
      <dt>Reference best period</dt><dd class="fig">${c.best_period_text} requests</dd>
      <dt>Trace length</dt><dd class="fig">${c.n_requests_text} requests</dd>
      <dt>Evidence</dt><dd>Claim C16, separately implemented local validation</dd>
    </dl>`;
}

function compareHtml(a: Case, b: Case): string {
  const rows: [string, (c: Case) => string][] = [
    ["Difference, points", (c) => signedDiff(c.d_sign, c.d_text)],
    ["Full trace slowdown", (c) => sentence(c, "full")],
    ["First 10% slowdown", (c) => sentence(c, "prefix")],
    ["Full trace trials", (c) => c.arms.full.trials_text],
    ["First 10% trials", (c) => c.arms.prefix.trials_text],
  ];
  const body = rows.map(([k, f]) => `<tr><th scope="row">${k}</th><td data-label="${a.trace}">${f(a)}</td><td data-label="${b.trace}">${f(b)}</td></tr>`).join("");
  return `<table class="values compare-table" aria-label="${caseName(a)} against ${caseName(b)}">
    <thead><tr><th scope="col">Measure</th><th scope="col">${traceHtml(a.trace)} ${a.scheduler}</th><th scope="col">${traceHtml(b.trace)} ${b.scheduler}</th></tr></thead><tbody>${body}</tbody></table>`;
}

function exportCase(c: Case): object {
  const arm = (k: "full" | "prefix") => {
    const a = c.arms[k];
    return { dominant_reuse: a.dominant_reuse_text, candidates: a.num_candidates_text, trials: a.trials_text, chosen_period: a.chosen_period_text, slowdown_from_best_pct: signed(a.slowdown_sign, a.slowdown_text) };
  };
  return { id: c.id, trace: c.trace, scheduler: c.scheduler, best_period: c.best_period_text, n_requests: c.n_requests_text,
    difference_points: signed(c.d_sign, c.d_text), full_trace: arm("full"), first_10_percent: arm("prefix") };
}

function render(data: StudyData): void {
  const order = [...data.cases].sort((a, b) => (a.scheduler === b.scheduler ? a.trace.localeCompare(b.trace) : a.scheduler === "predictive" ? -1 : 1));
  const byId = new Map(order.map((c) => [c.id, c]));
  const saved = byId.get(data.saved_case)!;
  const prefs = readPrefs(PREFS_KEY, { selected: saved.id, compare: "bptree_100k-history" });
  let selected = byId.has(String(prefs.selected)) ? String(prefs.selected) : saved.id;
  let compare = byId.has(String(prefs.compare)) && prefs.compare !== selected ? String(prefs.compare) : order.find((c) => c.id !== selected)!.id;

  const slots = { saved: $("#saved-comb"), sheet: $("#sheet-comb"), strip: $("#strip") };
  const widths = { saved: slots.saved.clientWidth, sheet: slots.sheet.clientWidth, strip: slots.strip.clientWidth };
  const list = $("#case-list");
  list.innerHTML = (["predictive", "reactive"] as const).map((s) => `<h3 class="group-title">${s === "predictive" ? "Predictive" : "Reactive"} scheduler, 6 units</h3>
    <div class="group" role="group" aria-label="${s} scheduler">${order.filter((c) => c.scheduler === s).map((c) =>
      `<button type="button" class="case" data-case="${c.id}" aria-pressed="false">${traceHtml(c.trace)}<span class="fig">${signedDiff(c.d_sign, c.d_text)}</span></button>`).join("")}</div>`).join("");
  const buttons = [...list.querySelectorAll<HTMLButtonElement>("button.case")];
  const select = $<HTMLSelectElement>("#compare-with");


  const update = (save = true) => {
    const c = byId.get(selected)!;
    buttons.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.case === selected)));
    $("#sheet-head").innerHTML = `<h3 class="sheet-title">${traceHtml(c.trace)}, ${c.scheduler} scheduler</h3>`;
    drawComb(slots.sheet, c, widths.sheet);
    $("#sheet-body").innerHTML = sheetBody(c);
    select.innerHTML = order.filter((o) => o.id !== selected).map((o) => `<option value="${o.id}"${o.id === compare ? " selected" : ""}>${o.trace}, ${o.scheduler}</option>`).join("");
    if (compare === selected) compare = select.value;
    $("#compare").innerHTML = compareHtml(c, byId.get(compare)!);
    if (save) writePrefs(PREFS_KEY, { selected, compare });
  };

  buttons.forEach((b, i) => {
    b.addEventListener("click", () => { selected = b.dataset.case!; update(); });
    b.addEventListener("keydown", (e) => {
      const step = e.key === "ArrowDown" || e.key === "ArrowRight" ? 1 : e.key === "ArrowUp" || e.key === "ArrowLeft" ? -1 : 0;
      if (!step) return;
      e.preventDefault();
      const next = buttons[(i + step + buttons.length) % buttons.length];
      selected = next.dataset.case!;
      update();
      next.focus();
    });
  });
  select.addEventListener("change", () => { compare = select.value; update(); });

  const play = $<HTMLButtonElement>("#play");
  const pause = $<HTMLButtonElement>("#pause");
  const playstate = $("#playstate");
  const playback = new Playback(order.length, 1200, (i) => { selected = order[i].id; if (compare === selected) compare = order[(i + 1) % order.length].id; update(false); },
    (s) => { playstate.textContent = s; pause.disabled = s !== "playing"; play.disabled = s === "playing"; });
  const syncMotion = () => { $("#playback").hidden = reducedMotion.matches; if (reducedMotion.matches) playback.pause(); };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  play.addEventListener("click", () => { if (playstate.textContent === "done") playback.jump(0); playback.play(); });
  pause.addEventListener("click", () => playback.pause());
  $("#reset").addEventListener("click", () => playback.reset());

  $("#export").addEventListener("click", () => {
    const a = byId.get(selected)!;
    const b = byId.get(compare)!;
    downloadJson(`study-021-${a.id}-vs-${b.id}.json`, { kind: "case-comparison", cases: [exportCase(a), exportCase(b)] }, data, ["C16"]);
  });

  $("#claim-list").innerHTML = data.claims.map((c) => `<li><span class="fig">${c.id}</span> ${data.labels[c.id]}</li>`).join("");

  const draw = { saved: () => drawComb(slots.saved, saved, widths.saved), sheet: () => drawComb(slots.sheet, byId.get(selected)!, widths.sheet), strip: () => drawStrip(slots.strip, data.cases, data.primary, widths.strip) };
  update(false);
  draw.saved();
  draw.strip();
  const observer = new ResizeObserver((entries) => {
    for (const e of entries) {
      const key = (Object.keys(slots) as (keyof typeof slots)[]).find((k) => slots[k] === e.target)!;
      const w = Math.round(e.contentRect.width);
      if (w > 0 && w !== Math.round(widths[key])) { widths[key] = w; draw[key](); }
    }
  });
  Object.values(slots).forEach((slot) => observer.observe(slot));
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    app.hidden = false;
    render(data);
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    app.hidden = true;
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
