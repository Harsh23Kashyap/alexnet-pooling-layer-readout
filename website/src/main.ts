import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

interface Layer { layer: string; grid6: string; grid1: string | null; drop: string | null; paper: string | null; claim_ids: string[] }
interface Claim { id: string; text: string; display_values: string[]; label: string; evidence: string[] }

const PREFS_KEY = "zfnet-layer-readout-prefs";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);

function render(data: StudyData): void {
  const layers = data.layers as Layer[];
  const claims = new Map((data.claims as Claim[]).map((c) => [c.id, c]));
  if (!Array.isArray(layers) || layers.length !== 7 || !claims.has("C1")) throw new Error("unexpected data shape");
  // Every figure on the page is looked up in a claim's display_values, so a number cannot drift from claims.json.
  const v = (id: string, value: string) => {
    if (!claims.get(id)?.display_values.includes(value)) throw new Error(`${value} not in ${id}`);
    return `<span class="num">${esc(value)}</span>`;
  };
  const text = (id: string) => esc(claims.get(id)!.text);
  const byName = new Map(layers.map((l) => [l.layer, l]));
  const conv5 = byName.get("conv5")!, conv3 = byName.get("conv3")!, conv1 = byName.get("conv1")!;

  app.innerHTML = `
  <header>
    <p class="kicker">An independent study of Zeiler and Fergus, Table ${v("C7", "7")}</p>
    <h1>Does the conv3 to conv5 accuracy gap depend on how much spatial layout the pooled features keep?</h1>
  </header>
  <div class="hero">
    <div>
      <section aria-labelledby="h-paper" class="block">
        <h2 id="h-paper" style="margin-top:0">Paper, Table ${v("C7", "7")}: linear SVM on frozen ImageNet features, Caltech-101</h2>
        <p>Zeiler and Fergus read out each layer of their ImageNet network with a linear SVM. On Caltech-101 with ${v("C3", "30")} training images per class, accuracy rose from ${v("C7", "44.8")} at layer 1 to ${v("C7", "86.2")} at layer 5, and layer 7 gave ${v("C7", "85.5")}. Deeper layers transfer better.</p>
      </section>
      <section aria-labelledby="h-ours" class="block">
        <h2 id="h-ours">Our extension: ${v("C1", "6")}x${v("C1", "6")} grid against ${v("C1", "1")}x${v("C1", "1")} global pool, torchvision AlexNet, ${v("C1", "5")} splits</h2>
        <p>Change in the conv5 minus conv3 gap when every conv layer is pooled to one cell instead of a ${v("C1", "6")}x${v("C1", "6")} grid:</p>
        <span class="lead-number">${esc(claims.get("C1")!.display_values[2])} points</span>
        <p>95% t interval ${v("C1", "-1.90")} to ${v("C1", "+1.55")} over ${v("C1", "5")} of ${v("C1", "5")} splits, inside the sealed margin of ${v("C1", "2")} points, so the pre-registered rule gives equivalence: in this pipeline the gap does not depend on spatial layout.</p>
        <p>Control on the same splits: under the ${v("C1", "6")}x${v("C1", "6")} grid the gap is ${v("C5", "6.1")} points (conv5 ${v("C4", conv5.grid6)}, conv3 ${v("C4", conv3.grid6)}); under the ${v("C1", "1")}x${v("C1", "1")} pool it is ${v("C5", "5.9")} points.</p>
      </section>
      <section aria-labelledby="h-example" class="block">
        <h2 id="h-example">Saved example: conv1 under both grids</h2>
        <p>conv1 falls from ${v("C4", conv1.grid6)} to ${v("C4", conv1.grid1!)} percent, a drop of ${v("C6", conv1.drop!)} points. Shallow layers lose the most from global pooling; conv3 and conv5 lose about the same (${v("C6", conv3.drop!)} and ${v("C6", conv5.drop!)}), which is why their gap barely moves.</p>
        <p><a href="#inspector" class="primary-link">Open the layer inspector</a></p>
      </section>
    </div>
    <div class="tiles" aria-label="The two pooling grids compared at conv5">
      <div class="tile"><figure><div class="grid6" aria-hidden="true">${"<span></span>".repeat(36)}</div>
        <figcaption>${v("C1", "6")}x${v("C1", "6")} grid, conv5 ${v("C4", conv5.grid6)}%</figcaption></figure></div>
      <div class="tile"><figure><div class="grid1" aria-hidden="true"></div>
        <figcaption>${v("C1", "1")}x${v("C1", "1")} pool, conv5 ${v("C4", conv5.grid1!)}%</figcaption></figure></div>
    </div>
  </div>

  <section aria-labelledby="h-chart">
    <h2 id="h-chart">Measured: mean per-class accuracy by layer, our runs (${v("C1", "5")} splits) beside the paper's Table ${v("C7", "7")}</h2>
    <ul class="legend"><li><i class="k6"></i>Ours, ${v("C1", "6")}x${v("C1", "6")} grid</li><li><i class="k1"></i>Ours, ${v("C1", "1")}x${v("C1", "1")} pool</li><li><i class="kp"></i>Paper, Table ${v("C7", "7")}</li></ul>
    <div class="chart-wrap scroll-region" role="region" aria-label="Layer ladder chart, scrolls sideways on narrow screens" tabindex="0">${chart(layers)}</div>
    <p class="muted">fc6 and fc7 have no ${v("C1", "1")}x${v("C1", "1")} variant; the paper reports no fc6 row. Each split: ${v("C3", "101")} classes, ${v("C3", "3,030")} training and ${v("C3", "2,945")} test images.</p>
  </section>

  <section aria-labelledby="h-inspector" id="inspector" tabindex="-1">
    <h2 id="h-inspector">Layer inspector: our measured layers against the paper</h2>
    <div class="inspector">
      <div class="controls">
        <label>Layer to inspect<select id="pick-a">${layers.map((l) => `<option value="${l.layer}">${l.layer}</option>`).join("")}</select></label>
        <label>Compare with<select id="pick-b">${layers.map((l) => `<option value="${l.layer}">${l.layer}</option>`).join("")}</select></label>
        <button type="button" id="play">Walk the ladder</button>
        <button type="button" id="pause">Pause</button>
        <button type="button" id="export" class="primary">Export comparison (JSON)</button>
      </div>
      <p id="playstate" class="muted" aria-live="polite">Walk not started</p>
      <div class="compare" id="compare" aria-live="polite"></div>
      <h3>Evidence for these numbers</h3>
      <ul class="evidence" id="evidence"></ul>
    </div>
  </section>

  <section aria-labelledby="h-more">
    <h2 id="h-more">Details</h2>
    <details><summary>What we replicated (paper setting)</summary>
      <ul><li>${text("C7")}</li><li>${text("C4")}</li><li>${text("C12")}</li><li>${text("C11")}</li></ul></details>
    <details><summary>What we extended and measured (our setting)</summary>
      <ul><li>${text("C1")}</li><li>${text("C2")}</li><li>${text("C5")}</li><li>${text("C6")}</li></ul></details>
    <details><summary>What the inspector does</summary>
      <p>It shows the saved mean accuracy of one layer next to a second layer and the paper's value, lists the claims behind each figure, and exports the pair as JSON with the data hash and claim ids. <code>website/tools/check_export.py</code> accepts the file only if every value matches a fresh projection of claims.json and the validated results.</p></details>
    <details><summary>Methods</summary>
      <ul><li>${text("C14")}</li><li>${text("C3")}</li><li>The metric is mean per-class accuracy. Each conv layer's feature map is max-pooled to the grid before the SVM. The paper states neither its pooling for layers 1 to 4 nor its C, so both were fixed before the protocol was sealed.</li></ul></details>
    <details><summary>Limits</summary>
      <ul><li>The model is a stand-in, not the paper's network, so results speak to this pipeline only.</li><li>${text("C11")}</li><li>Only two spatial reductions and one C were tested; an effect smaller than ${v("C1", "2")} points could not be told apart from zero.</li><li>${text("C13")}</li><li>${text("C15")}</li></ul></details>
    <details><summary>Evidence and checks</summary>
      <ul><li>${text("C8")}</li><li>${text("C9")}</li><li>${text("C10")}</li><li>Data file sha256: <code class="num">${esc(data.data_sha256)}</code></li></ul></details>
    <details><summary>Sources and licenses</summary>
      <ul><li>Zeiler and Fergus, "Visualizing and Understanding Convolutional Networks", <a href="https://arxiv.org/abs/1311.2901">arXiv 1311.2901</a>, version 3.</li>
      <li>Caltech-101, <a href="https://data.caltech.edu/records/mzrjq-6wc02">CaltechDATA record</a>, CC BY 4.0.</li>
      <li>torchvision AlexNet IMAGENET1K_V1 weights through <a href="https://github.com/pytorch/vision">torchvision</a> (BSD 3-Clause code license).</li>
      <li>Design review used the unslop signs list by Damir Sokolovsky, CC BY 4.0.</li></ul></details>
  </section>`;

  const pickA = app.querySelector<HTMLSelectElement>("#pick-a")!;
  const pickB = app.querySelector<HTMLSelectElement>("#pick-b")!;
  const playBtn = app.querySelector<HTMLButtonElement>("#play")!;
  const playState = app.querySelector<HTMLElement>("#playstate")!;
  const prefs = readPrefs(PREFS_KEY, { a: "conv3", b: "conv5" });
  pickA.value = byName.has(prefs.a) ? prefs.a : "conv3";
  pickB.value = byName.has(prefs.b) ? prefs.b : "conv5";
  if (reducedMotion.matches) { playBtn.hidden = true; app.querySelector<HTMLButtonElement>("#pause")!.hidden = true; playState.textContent = "Reduced motion: the full ladder is shown at once"; }

  const card = (l: Layer, role: string) => `<div><h3>${role}: ${l.layer}</h3><dl class="pair-list">
    <dt>Ours, ${v("C1", "6")}x${v("C1", "6")} grid</dt><dd>${v("C4", l.grid6)}%</dd>
    <dt>Ours, ${v("C1", "1")}x${v("C1", "1")} pool</dt><dd>${l.grid1 ? `${v("C4", l.grid1)}%` : "not run for fc layers"}</dd>
    <dt>Drop from pooling</dt><dd>${l.drop ? `${v("C6", l.drop)} points` : "not applicable"}</dd>
    <dt>Paper, Table ${v("C7", "7")}</dt><dd>${l.paper ? `${v("C7", l.paper)}%` : "not reported"}</dd></dl></div>`;

  const update = () => {
    const a = byName.get(pickA.value)!, b = byName.get(pickB.value)!;
    app.querySelector("#compare")!.innerHTML = card(a, "Inspected") + card(b, "Compared");
    const ids = [...new Set([...a.claim_ids, ...b.claim_ids])].sort();
    app.querySelector("#evidence")!.innerHTML = ids.map((id) => { const c = claims.get(id)!; return `<li><strong>${id}</strong> (${esc(c.label)}): ${esc(c.text)} <code>${c.evidence.map(esc).join(", ")}</code></li>`; }).join("");
    app.querySelectorAll("[data-row]").forEach((g) => g.classList.toggle("on", g.getAttribute("data-row") === a.layer));
    app.querySelectorAll<SVGRectElement>(".hl").forEach((r) => r.setAttribute("opacity", r.dataset.row === a.layer ? "1" : "0"));
    writePrefs(PREFS_KEY, { a: a.layer, b: b.layer });
  };
  pickA.addEventListener("change", update);
  pickB.addEventListener("change", update);

  const walk = new Playback(layers.length, 700, (i) => { pickA.value = layers[i].layer; update(); },
    (s) => { playState.textContent = s === "playing" ? "Walk playing" : s === "paused" ? "Walk paused" : "Walk done, ended at fc7"; playBtn.setAttribute("aria-pressed", String(s === "playing")); });
  playBtn.addEventListener("click", () => walk.play());
  app.querySelector("#pause")!.addEventListener("click", () => walk.pause());

  app.querySelector("#export")!.addEventListener("click", () => {
    const a = byName.get(pickA.value)!, b = byName.get(pickB.value)!;
    const ids = [...new Set([...a.claim_ids, ...b.claim_ids])].sort();
    downloadJson(`zfnet-layer-comparison-${a.layer}-${b.layer}.json`, { kind: "layer comparison", inspected: a, compared: b }, data, ids);
  });
  update();
}

function chart(layers: Layer[]): string {
  const W = 640, left = 64, right = 24, rowH = 36, top = 16, H = top + layers.length * rowH + 32;
  const x = (p: string) => left + (parseFloat(p) / 100) * (W - left - right);
  const ticks = [0, 25, 50, 75, 100].map((t) => `<line class="grid-line" x1="${x(String(t))}" x2="${x(String(t))}" y1="${top}" y2="${H - 28}"/><text x="${x(String(t))}" y="${H - 10}" text-anchor="middle">${t}%</text>`).join("");
  const rows = layers.map((l, i) => {
    const y = top + i * rowH + rowH / 2;
    const joint = l.grid1 ? `<line class="joint" x1="${x(l.grid1)}" x2="${x(l.grid6)}" y1="${y}" y2="${y}"/>` : "";
    const m1 = l.grid1 ? `<rect class="m1" x="${x(l.grid1) - 6}" y="${y - 6}" width="12" height="12"><title>${l.layer} 1x1 pool ${l.grid1}%</title></rect>` : "";
    const mp = l.paper ? `<circle class="mp" cx="${x(l.paper)}" cy="${y}" r="7"><title>${l.layer} paper ${l.paper}%</title></circle>` : "";
    return `<g data-row="${l.layer}"><rect class="hl" data-row="${l.layer}" x="0" y="${y - rowH / 2}" width="${W}" height="${rowH}" opacity="0"/>
      <text class="row-label" x="8" y="${y + 4}">${l.layer}</text>${joint}${m1}${mp}
      <circle class="m6" cx="${x(l.grid6)}" cy="${y}" r="6"><title>${l.layer} 6x6 grid ${l.grid6}%</title></circle></g>`;
  }).join("");
  const desc = layers.map((l) => `${l.layer}: 6x6 ${l.grid6}%${l.grid1 ? `, 1x1 ${l.grid1}%` : ""}${l.paper ? `, paper ${l.paper}%` : ""}`).join("; ");
  return `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Mean accuracy by layer. ${desc}">${ticks}${rows}</svg>`;
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  app.hidden = true;
  try {
    const data = await loadData();
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
