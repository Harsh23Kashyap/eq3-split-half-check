import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface Row { benchmark: string; n_models: number; n_tasks: number; P: string; R: string; R_lo: string; R_hi: string; d: string; ma_share: string }
interface SiteData extends StudyData { rows: Row[]; pooled: Record<string, string>; source: string }

const PREFS_KEY = "split-half-check-prefs";
const CLAIM_IDS = ["C4", "C5", "C6", "C7"];
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const SVG = "http://www.w3.org/2000/svg";

function svgEl(tag: string, attrs: Record<string, string | number>, text?: string): SVGElement {
  const el = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, String(v));
  if (text !== undefined) el.textContent = text;
  return el;
}

function drawChart(rows: Row[]): SVGElement[] {
  const host = document.querySelector<HTMLElement>("#chart")!;
  host.replaceChildren();
  const W = 560, left = 140, right = 20, top = 28, rowH = 56, H = top + rowH * rows.length + 36;
  const lo = -0.6, hi = 1.0;
  const x = (v: number) => left + ((v - lo) / (hi - lo)) * (W - left - right);
  const svg = svgEl("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-labelledby": "chart-title chart-desc", class: "dumbbell" }) as SVGSVGElement;
  svg.append(svgEl("title", { id: "chart-title" }, "Eq. 3 prediction and observed split-half agreement on 4 held-out benchmarks"));
  svg.append(svgEl("desc", { id: "chart-desc" }, rows.map((r) => `${r.benchmark}: P ${r.P}, R ${r.R} (${r.R_lo} to ${r.R_hi}), d ${r.d}`).join("; ")));
  for (const t of [-0.5, 0, 0.5, 1]) {
    svg.append(svgEl("line", { x1: x(t), x2: x(t), y1: top - 8, y2: H - 30, class: t === 0 ? "zero" : "grid" }));
    svg.append(svgEl("text", { x: x(t), y: H - 12, class: "tick", "text-anchor": "middle" }, t.toFixed(1)));
  }
  const groups: SVGElement[] = [];
  rows.forEach((r, i) => {
    const y = top + rowH * i + rowH / 2;
    const g = svgEl("g", { class: "row", "data-bench": r.benchmark });
    g.append(svgEl("text", { x: left - 12, y: y + 4, class: "label", "text-anchor": "end" }, r.benchmark));
    g.append(svgEl("line", { x1: x(+r.R_lo), x2: x(+r.R_hi), y1: y, y2: y, class: "whisker" }));
    g.append(svgEl("line", { x1: x(+r.P), x2: x(+r.R), y1: y, y2: y, class: "mark" }));
    g.append(svgEl("rect", { x: x(+r.R) - 5, y: y - 5, width: 10, height: 10, class: "obs" }));
    g.append(svgEl("circle", { cx: x(+r.P), cy: y, r: 5.5, class: "pred" }));
    g.append(svgEl("text", { x: left - 12, y: y + 19, class: "dval", "text-anchor": "end" }, `d ${r.d}`));
    svg.append(g);
    groups.push(g);
  });
  host.append(svg);
  return groups;
}

function card(label: string, r: Row): HTMLElement {
  const box = document.createElement("article");
  box.className = "card";
  const h = document.createElement("h4");
  h.textContent = `${label}: ${r.benchmark}`;
  const dl = document.createElement("dl");
  dl.className = "pair-list";
  const facts: [string, string][] = [
    ["Models", String(r.n_models)], ["Tasks", String(r.n_tasks)], ["Eq. 3 prediction P", r.P],
    ["Observed R", r.R], ["R 95% interval", `${r.R_lo} to ${r.R_hi}`], ["d = R - P", r.d], ["MA share of Eq. 3 error", r.ma_share],
  ];
  for (const [k, v] of facts) {
    const dt = document.createElement("dt"); dt.textContent = k;
    const dd = document.createElement("dd"); dd.textContent = v; dd.className = "fig";
    dl.append(dt, dd);
  }
  box.append(h, dl);
  return box;
}

function render(data: SiteData): void {
  const rows = data.rows;
  const names = rows.map((r) => r.benchmark);
  const prefs = readPrefs(PREFS_KEY, { pick: "scicode", compare: "corebench_hard" });
  let pick = names.includes(prefs.pick) ? prefs.pick : names[0];
  let compare = names.includes(prefs.compare) && prefs.compare !== pick ? prefs.compare : names.find((n) => n !== pick)!;
  const groups = drawChart(rows);

  const choices = document.querySelector<HTMLElement>("#choices")!;
  choices.replaceChildren();
  for (const r of rows) {
    const label = document.createElement("label");
    label.className = "choice";
    const input = document.createElement("input");
    input.type = "radio"; input.name = "bench"; input.value = r.benchmark; input.dataset.bench = r.benchmark;
    input.checked = r.benchmark === pick;
    input.addEventListener("change", () => { pick = r.benchmark; if (compare === pick) compare = names.find((n) => n !== pick)!; update(); });
    const span = document.createElement("span");
    span.textContent = r.benchmark;
    label.append(input, span);
    choices.append(label);
  }
  const select = document.querySelector<HTMLSelectElement>("#compare")!;
  select.addEventListener("change", () => { compare = select.value; update(); });

  function update(): void {
    select.replaceChildren(...names.filter((n) => n !== pick).map((n) => new Option(n, n, false, n === compare)));
    const a = rows.find((r) => r.benchmark === pick)!;
    const b = rows.find((r) => r.benchmark === compare)!;
    document.querySelector("#result")!.replaceChildren(card("Selected", a), card("Compared", b));
    const larger = Math.abs(+a.d) >= Math.abs(+b.d) ? a : b;
    document.querySelector("#reading")!.textContent = `${larger.benchmark} has the larger gap between prediction and observation (d ${larger.d}). Its MA share is ${larger.ma_share}.`;
    groups.forEach((g) => g.classList.toggle("selected", g.getAttribute("data-bench") === pick));
    writePrefs(PREFS_KEY, { pick, compare });
  }
  update();

  document.querySelector("#export")!.addEventListener("click", () => {
    const sel = rows.find((r) => r.benchmark === pick)!;
    const cmp = rows.find((r) => r.benchmark === compare)!;
    downloadJson(`split-half-check-${pick}-vs-${compare}.json`, { source: data.source, selected: sel, compared: cmp, pooled: data.pooled }, data, CLAIM_IDS);
  });

  const claims = document.querySelector<HTMLElement>("#claims")!;
  claims.replaceChildren(...data.claims.map((c) => { const li = document.createElement("li"); li.textContent = `${c.id}. ${c.text}`; return li; }));

  const play = document.querySelector<HTMLButtonElement>("#play")!;
  const playState = document.querySelector<HTMLElement>("#playstate")!;
  const hidePlay = () => { play.hidden = reducedMotion.matches; playState.hidden = reducedMotion.matches; };
  hidePlay();
  reducedMotion.addEventListener("change", hidePlay);
  const pb = new Playback(rows.length, 900, (i) => groups.forEach((g, j) => g.classList.toggle("lit", j === i)), (s) => {
    playState.textContent = s;
    play.textContent = s === "playing" ? "Pause" : s === "done" ? "Replay" : "Play";
    if (s === "done") groups.forEach((g) => g.classList.remove("lit"));
  });
  play.addEventListener("click", () => {
    if (play.textContent === "Pause") pb.pause();
    else { if (play.textContent === "Replay") pb.reset(); pb.play(); }
  });
}

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as SiteData;
    if (!Array.isArray(data.rows) || !data.pooled) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
