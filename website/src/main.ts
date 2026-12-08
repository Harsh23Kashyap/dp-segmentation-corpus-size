import "./base.css";
import "./style.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

interface Run { gap: string; BP: string; BR: string; multiword: string; F: string }
interface SeedCase { seed: string; D: string; S: Run; L: Run }
interface Dpseg extends StudyData {
  seeds: SeedCase[];
  paper: { BP: string; BR: string; gap: string };
}

const PREFS_KEY = "dpseg-size-prefs";
const SVG = "http://www.w3.org/2000/svg";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

let data: Dpseg;
let chosen = 0;
let playback: Playback | undefined;

function el<K extends keyof HTMLElementTagNameMap>(tag: K, text?: string, cls?: string): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (cls) node.className = cls;
  return node;
}

function svg(tag: string, attrs: Record<string, string | number>): SVGElement {
  const node = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  return node;
}

function drawRuler(): void {
  const host = document.querySelector<HTMLElement>("#ruler")!;
  host.replaceChildren();
  const w = 360, rowH = 40, top = 16, left = 64, right = 16, max = 40;
  const h = top + rowH * data.seeds.length + 32;
  const x = (v: number) => left + ((w - left - right) * v) / max;
  const chart = svg("svg", { viewBox: `0 0 ${w} ${h}`, role: "img", "aria-labelledby": "ruler-caption", class: "ruler" });
  for (const t of [0, 10, 20, 30, 40]) {
    chart.append(svg("line", { x1: x(t), x2: x(t), y1: top - 4, y2: h - 28, class: "grid" }));
    const label = svg("text", { x: x(t), y: h - 10, "text-anchor": "middle", class: "axis" });
    label.textContent = String(t);
    chart.append(label);
  }
  const paper = Number(data.paper.gap);
  chart.append(svg("line", { x1: x(paper), x2: x(paper), y1: top - 8, y2: h - 28, class: "paper" }));
  data.seeds.forEach((s, i) => {
    const y = top + rowH * i + rowH / 2;
    const g = svg("g", { class: i === chosen ? "row chosen" : "row" });
    g.append(svg("rect", { x: 4, y: y - rowH / 2 + 4, width: w - 8, height: rowH - 8, rx: 4, class: "row-bg" }));
    const name = svg("text", { x: 12, y: y + 4, class: "axis" });
    name.textContent = `seed ${s.seed}`;
    const a = x(Number(s.S.gap)), b = x(Number(s.L.gap));
    g.append(name, svg("line", { x1: a, x2: b, y1: y, y2: y, class: "span" }));
    g.append(svg("rect", { x: a - 3, y: y - 9, width: 6, height: 18, class: "tick-s" }));
    g.append(svg("rect", { x: b - 3, y: y - 9, width: 6, height: 18, class: "tick-l" }));
    chart.append(g);
  });
  host.append(chart);
  const table = el("table", undefined, "ruler-table");
  const head = el("tr");
  for (const t of ["Seed", "1,000 trained", "8,790 trained", "D"]) { const th = el("th", t); th.scope = "col"; head.append(th); }
  table.append(el("caption", "Values drawn above, in points"), el("thead"), el("tbody"));
  table.tHead!.append(head);
  for (const s of data.seeds) {
    const tr = el("tr");
    const th = el("th", s.seed); th.scope = "row";
    tr.append(th, el("td", s.S.gap), el("td", s.L.gap), el("td", s.D));
    table.tBodies[0].append(tr);
  }
  const wrap = el("div", undefined, "scroll-region");
  wrap.setAttribute("role", "region");
  wrap.setAttribute("aria-label", "Gap per seed as a table");
  wrap.tabIndex = 0;
  wrap.append(table);
  host.append(wrap);
}

function runCard(title: string, run: Run, kind: "s" | "l"): HTMLElement {
  const card = el("article", undefined, `run run-${kind}`);
  card.append(el("h3", title));
  const dl = el("dl", undefined, "pair-list");
  const rows: [string, string][] = [
    ["Boundary precision", run.BP],
    ["Boundary recall", run.BR],
    ["BP minus BR", run.gap],
    ["Multiword tokens, percent", run.multiword],
    ["Token F", run.F],
  ];
  for (const [k, v] of rows) dl.append(el("dt", k), el("dd", v, "fig"));
  card.append(dl);
  return card;
}

function renderCase(): void {
  const s = data.seeds[chosen];
  document.querySelectorAll<HTMLButtonElement>("#seeds button").forEach((b, i) => b.setAttribute("aria-pressed", String(i === chosen)));
  document.querySelector("#compare")!.replaceChildren(
    runCard(`Seed ${s.seed}, 1,000 training utterances`, s.S, "s"),
    runCard(`Seed ${s.seed}, 8,790 training utterances`, s.L, "l"),
  );
  document.querySelector("#verdict")!.textContent =
    `Seed ${s.seed}: the gap widened by ${s.D} points with more training data (${s.S.gap} to ${s.L.gap}). The paper's gap on all 9,790 utterances was ${data.paper.gap} (BP ${data.paper.BP}, BR ${data.paper.BR}).`;
  drawRuler();
}

function choose(i: number, save = true): void {
  chosen = i;
  renderCase();
  if (save) writePrefs(PREFS_KEY, { seed: data.seeds[i].seed });
}

function render(): void {
  const seeds = document.querySelector<HTMLElement>("#seeds")!;
  seeds.replaceChildren();
  data.seeds.forEach((s, i) => {
    const b = el("button", `Seed ${s.seed}`);
    b.type = "button";
    b.dataset.seed = s.seed;
    b.addEventListener("click", () => { playback?.pause(); choose(i); });
    seeds.append(b);
  });
  const saved = readPrefs(PREFS_KEY, { seed: data.seeds[0].seed });
  const idx = data.seeds.findIndex((s) => s.seed === String(saved.seed));
  choose(idx >= 0 ? idx : 0, false);

  const play = document.querySelector<HTMLButtonElement>("#play")!;
  const state = document.querySelector<HTMLElement>("#playstate")!;
  play.hidden = reducedMotion.matches;
  state.hidden = reducedMotion.matches;
  playback = new Playback(data.seeds.length, 900, (i) => choose(i, false), (st) => {
    state.textContent = st;
    play.textContent = st === "playing" ? "Pause" : "Play through seeds";
  });
  play.onclick = () => { if (state.textContent === "playing") playback!.pause(); else { if (state.textContent === "done") playback!.reset(); playback!.play(); } };

  document.querySelector<HTMLButtonElement>("#export")!.onclick = () => {
    const s = data.seeds[chosen];
    downloadJson(`dpseg-seed-${s.seed}.json`, { kind: "seed-case", scored_utterances: "1,001 to 2,000", case: s, paper: data.paper }, data, ["C2", "C8", "C14", "C15", "C16"]);
    document.querySelector("#export-note")!.textContent = `Exported seed ${s.seed}. The file carries the data hash and claim ids; tools/check_export.py in the source checks it against the saved results.`;
  };
}

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const loaded = (await loadData()) as Dpseg;
    if (!Array.isArray(loaded.seeds) || !loaded.paper) throw new Error("unexpected data shape");
    data = loaded;
    render();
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
