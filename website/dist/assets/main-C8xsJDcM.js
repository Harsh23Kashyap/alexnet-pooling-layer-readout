(function(){const r=document.createElement("link").relList;if(r&&r.supports&&r.supports("modulepreload"))return;for(const a of document.querySelectorAll('link[rel="modulepreload"]'))e(a);new MutationObserver(a=>{for(const o of a)if(o.type==="childList")for(const n of o.addedNodes)n.tagName==="LINK"&&n.rel==="modulepreload"&&e(n)}).observe(document,{childList:!0,subtree:!0});function l(a){const o={};return a.integrity&&(o.integrity=a.integrity),a.referrerPolicy&&(o.referrerPolicy=a.referrerPolicy),a.crossOrigin==="use-credentials"?o.credentials="include":a.crossOrigin==="anonymous"?o.credentials="omit":o.credentials="same-origin",o}function e(a){if(a.ep)return;a.ep=!0;const o=l(a);fetch(a.href,o)}})();async function O(){const s=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!s.ok)throw new Error(`HTTP ${s.status}`);const r=await s.json();if(r.schema!==1||!Array.isArray(r.claims))throw new Error("unexpected data shape");return r}function A(s,r,l,e){const a={schema:1,package_version:l.package_version,data_sha256:l.data_sha256,claim_ids:e,exported_at:new Date().toISOString(),...r},o=new Blob([JSON.stringify(a,null,1)],{type:"application/json"}),n=document.createElement("a");n.href=URL.createObjectURL(o),n.download=s,n.click(),URL.revokeObjectURL(n.href)}const E=window.matchMedia("(prefers-reduced-motion: reduce)");class M{constructor(r,l,e,a){this.steps=r,this.intervalMs=l,this.onStep=e,this.onState=a,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(E.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(r){this.step=Math.max(0,Math.min(r,this.steps-1)),this.onStep(this.step)}stop(r){window.clearInterval(this.timer),this.timer=void 0,this.onState(r)}}function q(s,r){try{const l=localStorage.getItem(s);if(!l)return r;const e=JSON.parse(l);return typeof e=="object"&&e!==null?{...r,...e}:r}catch{return r}}function T(s,r){try{localStorage.setItem(s,JSON.stringify(r))}catch{}}const k="zfnet-layer-readout-prefs",v=document.querySelector("#status"),L=document.querySelector("#error"),c=document.querySelector("#app"),m=s=>s.replace(/[&<>"]/g,r=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[r]);function _(s){const r=s.layers,l=new Map(s.claims.map(t=>[t.id,t]));if(!Array.isArray(r)||r.length!==7||!l.has("C1"))throw new Error("unexpected data shape");const e=(t,d)=>{if(!l.get(t)?.display_values.includes(d))throw new Error(`${d} not in ${t}`);return`<span class="num">${m(d)}</span>`},a=t=>m(l.get(t).text),o=new Map(r.map(t=>[t.layer,t])),n=o.get("conv5"),u=o.get("conv3"),f=o.get("conv1");c.innerHTML=`
  <header>
    <p class="kicker">An independent study of Zeiler and Fergus, Table ${e("C7","7")}</p>
    <h1>Does the conv3 to conv5 accuracy gap depend on how much spatial layout the pooled features keep?</h1>
  </header>
  <div class="hero">
    <div>
      <section aria-labelledby="h-paper" class="block">
        <h2 id="h-paper" style="margin-top:0">Paper, Table ${e("C7","7")}: linear SVM on frozen ImageNet features, Caltech-101</h2>
        <p>Zeiler and Fergus read out each layer of their ImageNet network with a linear SVM. On Caltech-101 with ${e("C3","30")} training images per class, accuracy rose from ${e("C7","44.8")} at layer 1 to ${e("C7","86.2")} at layer 5, and layer 7 gave ${e("C7","85.5")}. Deeper layers transfer better.</p>
      </section>
      <section aria-labelledby="h-ours" class="block">
        <h2 id="h-ours">Our extension: ${e("C1","6")}x${e("C1","6")} grid against ${e("C1","1")}x${e("C1","1")} global pool, torchvision AlexNet, ${e("C1","5")} splits</h2>
        <p>Change in the conv5 minus conv3 gap when every conv layer is pooled to one cell instead of a ${e("C1","6")}x${e("C1","6")} grid:</p>
        <span class="lead-number">${m(l.get("C1").display_values[2])} points</span>
        <p>95% t interval ${e("C1","-1.90")} to ${e("C1","+1.55")} over ${e("C1","5")} of ${e("C1","5")} splits, inside the sealed margin of ${e("C1","2")} points, so the pre-registered rule gives equivalence: in this pipeline the gap does not depend on spatial layout.</p>
        <p>Control on the same splits: under the ${e("C1","6")}x${e("C1","6")} grid the gap is ${e("C5","6.1")} points (conv5 ${e("C4",n.grid6)}, conv3 ${e("C4",u.grid6)}); under the ${e("C1","1")}x${e("C1","1")} pool it is ${e("C5","5.9")} points.</p>
      </section>
      <section aria-labelledby="h-example" class="block">
        <h2 id="h-example">Saved example: conv1 under both grids</h2>
        <p>conv1 falls from ${e("C4",f.grid6)} to ${e("C4",f.grid1)} percent, a drop of ${e("C6",f.drop)} points. Shallow layers lose the most from global pooling; conv3 and conv5 lose about the same (${e("C6",u.drop)} and ${e("C6",n.drop)}), which is why their gap barely moves.</p>
        <p><a href="#inspector" class="primary-link">Open the layer inspector</a></p>
      </section>
    </div>
    <div class="tiles" aria-label="The two pooling grids compared at conv5">
      <div class="tile"><figure><div class="grid6" aria-hidden="true">${"<span></span>".repeat(36)}</div>
        <figcaption>${e("C1","6")}x${e("C1","6")} grid, conv5 ${e("C4",n.grid6)}%</figcaption></figure></div>
      <div class="tile"><figure><div class="grid1" aria-hidden="true"></div>
        <figcaption>${e("C1","1")}x${e("C1","1")} pool, conv5 ${e("C4",n.grid1)}%</figcaption></figure></div>
    </div>
  </div>

  <section aria-labelledby="h-chart">
    <h2 id="h-chart">Measured: mean per-class accuracy by layer, our runs (${e("C1","5")} splits) beside the paper's Table ${e("C7","7")}</h2>
    <ul class="legend"><li><i class="k6"></i>Ours, ${e("C1","6")}x${e("C1","6")} grid</li><li><i class="k1"></i>Ours, ${e("C1","1")}x${e("C1","1")} pool</li><li><i class="kp"></i>Paper, Table ${e("C7","7")}</li></ul>
    <div class="chart-wrap scroll-region" role="region" aria-label="Layer ladder chart, scrolls sideways on narrow screens" tabindex="0">${N(r)}</div>
    <p class="muted">fc6 and fc7 have no ${e("C1","1")}x${e("C1","1")} variant; the paper reports no fc6 row. Each split: ${e("C3","101")} classes, ${e("C3","3,030")} training and ${e("C3","2,945")} test images.</p>
  </section>

  <section aria-labelledby="h-inspector" id="inspector" tabindex="-1">
    <h2 id="h-inspector">Layer inspector: our measured layers against the paper</h2>
    <div class="inspector">
      <div class="controls">
        <label>Layer to inspect<select id="pick-a">${r.map(t=>`<option value="${t.layer}">${t.layer}</option>`).join("")}</select></label>
        <label>Compare with<select id="pick-b">${r.map(t=>`<option value="${t.layer}">${t.layer}</option>`).join("")}</select></label>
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
      <ul><li>${a("C7")}</li><li>${a("C4")}</li><li>${a("C12")}</li><li>${a("C11")}</li></ul></details>
    <details><summary>What we extended and measured (our setting)</summary>
      <ul><li>${a("C1")}</li><li>${a("C2")}</li><li>${a("C5")}</li><li>${a("C6")}</li></ul></details>
    <details><summary>What the inspector does</summary>
      <p>It shows the saved mean accuracy of one layer next to a second layer and the paper's value, lists the claims behind each figure, and exports the pair as JSON with the data hash and claim ids. <code>website/tools/check_export.py</code> accepts the file only if every value matches a fresh projection of claims.json and the validated results.</p></details>
    <details><summary>Methods</summary>
      <ul><li>${a("C14")}</li><li>${a("C3")}</li><li>The metric is mean per-class accuracy. Each conv layer's feature map is max-pooled to the grid before the SVM. The paper states neither its pooling for layers 1 to 4 nor its C, so both were fixed before the protocol was sealed.</li></ul></details>
    <details><summary>Limits</summary>
      <ul><li>The model is a stand-in, not the paper's network, so results speak to this pipeline only.</li><li>${a("C11")}</li><li>Only two spatial reductions and one C were tested; an effect smaller than ${e("C1","2")} points could not be told apart from zero.</li><li>${a("C13")}</li><li>${a("C15")}</li></ul></details>
    <details><summary>Evidence and checks</summary>
      <ul><li>${a("C8")}</li><li>${a("C9")}</li><li>${a("C10")}</li><li>Data file sha256: <code class="num">${m(s.data_sha256)}</code></li></ul></details>
    <details><summary>Sources and licenses</summary>
      <ul><li>Zeiler and Fergus, "Visualizing and Understanding Convolutional Networks", <a href="https://arxiv.org/abs/1311.2901">arXiv 1311.2901</a>, version 3.</li>
      <li>Caltech-101, <a href="https://data.caltech.edu/records/mzrjq-6wc02">CaltechDATA record</a>, CC BY 4.0.</li>
      <li>torchvision AlexNet IMAGENET1K_V1 weights through <a href="https://github.com/pytorch/vision">torchvision</a> (BSD 3-Clause code license).</li>
      <li>Design review used the unslop signs list by Damir Sokolovsky, CC BY 4.0.</li></ul></details>
  </section>`;const y=c.querySelector("#pick-a"),$=c.querySelector("#pick-b"),i=c.querySelector("#play"),C=c.querySelector("#playstate"),p=q(k,{a:"conv3",b:"conv5"});y.value=o.has(p.a)?p.a:"conv3",$.value=o.has(p.b)?p.b:"conv5",E.matches&&(i.hidden=!0,c.querySelector("#pause").hidden=!0,C.textContent="Reduced motion: the full ladder is shown at once");const b=(t,d)=>`<div><h3>${d}: ${t.layer}</h3><dl class="pair-list">
    <dt>Ours, ${e("C1","6")}x${e("C1","6")} grid</dt><dd>${e("C4",t.grid6)}%</dd>
    <dt>Ours, ${e("C1","1")}x${e("C1","1")} pool</dt><dd>${t.grid1?`${e("C4",t.grid1)}%`:"not run for fc layers"}</dd>
    <dt>Drop from pooling</dt><dd>${t.drop?`${e("C6",t.drop)} points`:"not applicable"}</dd>
    <dt>Paper, Table ${e("C7","7")}</dt><dd>${t.paper?`${e("C7",t.paper)}%`:"not reported"}</dd></dl></div>`,g=()=>{const t=o.get(y.value),d=o.get($.value);c.querySelector("#compare").innerHTML=b(t,"Inspected")+b(d,"Compared");const x=[...new Set([...t.claim_ids,...d.claim_ids])].sort();c.querySelector("#evidence").innerHTML=x.map(h=>{const S=l.get(h);return`<li><strong>${h}</strong> (${m(S.label)}): ${m(S.text)} <code>${S.evidence.map(m).join(", ")}</code></li>`}).join(""),c.querySelectorAll("[data-row]").forEach(h=>h.classList.toggle("on",h.getAttribute("data-row")===t.layer)),c.querySelectorAll(".hl").forEach(h=>h.setAttribute("opacity",h.dataset.row===t.layer?"1":"0")),T(k,{a:t.layer,b:d.layer})};y.addEventListener("change",g),$.addEventListener("change",g);const w=new M(r.length,700,t=>{y.value=r[t].layer,g()},t=>{C.textContent=t==="playing"?"Walk playing":t==="paused"?"Walk paused":"Walk done, ended at fc7",i.setAttribute("aria-pressed",String(t==="playing"))});i.addEventListener("click",()=>w.play()),c.querySelector("#pause").addEventListener("click",()=>w.pause()),c.querySelector("#export").addEventListener("click",()=>{const t=o.get(y.value),d=o.get($.value),x=[...new Set([...t.claim_ids,...d.claim_ids])].sort();A(`zfnet-layer-comparison-${t.layer}-${d.layer}.json`,{kind:"layer comparison",inspected:t,compared:d},s,x)}),g()}function N(s){const n=16+s.length*36+32,u=i=>64+parseFloat(i)/100*552,f=[0,25,50,75,100].map(i=>`<line class="grid-line" x1="${u(String(i))}" x2="${u(String(i))}" y1="16" y2="${n-28}"/><text x="${u(String(i))}" y="${n-10}" text-anchor="middle">${i}%</text>`).join(""),y=s.map((i,C)=>{const p=16+C*36+18,b=i.grid1?`<line class="joint" x1="${u(i.grid1)}" x2="${u(i.grid6)}" y1="${p}" y2="${p}"/>`:"",g=i.grid1?`<rect class="m1" x="${u(i.grid1)-6}" y="${p-6}" width="12" height="12"><title>${i.layer} 1x1 pool ${i.grid1}%</title></rect>`:"",w=i.paper?`<circle class="mp" cx="${u(i.paper)}" cy="${p}" r="7"><title>${i.layer} paper ${i.paper}%</title></circle>`:"";return`<g data-row="${i.layer}"><rect class="hl" data-row="${i.layer}" x="0" y="${p-36/2}" width="640" height="36" opacity="0"/>
      <text class="row-label" x="8" y="${p+4}">${i.layer}</text>${b}${g}${w}
      <circle class="m6" cx="${u(i.grid6)}" cy="${p}" r="6"><title>${i.layer} 6x6 grid ${i.grid6}%</title></circle></g>`}).join(""),$=s.map(i=>`${i.layer}: 6x6 ${i.grid6}%${i.grid1?`, 1x1 ${i.grid1}%`:""}${i.paper?`, paper ${i.paper}%`:""}`).join("; ");return`<svg viewBox="0 0 640 ${n}" role="img" aria-label="Mean accuracy by layer. ${$}">${f}${y}</svg>`}async function j(){v.setAttribute("aria-busy","true"),v.textContent="Loading saved results",L.hidden=!0,c.hidden=!0;try{const s=await O();_(s),c.hidden=!1,c.setAttribute("data-ready",""),v.setAttribute("aria-busy","false"),v.textContent="Saved results loaded"}catch{v.setAttribute("aria-busy","false"),v.textContent="",L.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{j()});j();
