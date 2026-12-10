// SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
// SPDX-License-Identifier: GPL-3.0-or-later
// Page of the wiper-strip-deflection case. It talks only to app.py on this PC.
"use strict";

const $ = (id) => document.getElementById(id);
let DEF = null;          // defaults from app.py
let LAST = null;         // last result
const MAX_WIPERS = 4;
const STORE = "wiper-strip-deflection.inputs";

// put a set of inputs on the form: the defaults of app.py, or the last run kept in this browser
function fill(set) {
  const st = set.strip;
  if ([...$("s-material").options].some((o) => o.value === st.material)) $("s-material").value = st.material;
  $("s-t").value = st.t; $("s-pull").value = st.pull_n; $("s-front").value = st.front;
  if (st.mesh) $("s-mesh").value = st.mesh;
  $("wipers").innerHTML = "";
  for (const w of set.wipers.slice(0, MAX_WIPERS)) addWiper(w, false);
}

function markStale() {
  if (LAST && !$("out").hidden) { $("out").classList.add("stale"); $("stale").hidden = false; }
}

function offline() {
  $("offline").hidden = false;
  $("main").hidden = true;
  $("server").textContent = "app.py is not running";
}

async function init() {
  if (location.protocol === "file:") return offline();
  try {
    const r = await fetch("/api/defaults");
    DEF = await r.json();
    if (!r.ok) throw new Error(DEF.error || r.statusText);
  } catch (e) {
    return offline();
  }
  $("server").textContent = "Connected to app.py on this PC";
  $("main").hidden = false;
  const st = DEF.strip;
  const sm = $("s-material");
  for (const [k, m] of Object.entries(DEF.materials)) {
    if ((m.kind || "elastic") === "elastic" && Number(m.E) > 100000 && k !== "steel") sm.add(new Option(m.name, k));
  }
  $("strip-hint").textContent = `Default: ${st.t} mm (the CAD uses 0.15 mm). Pull from the parameter strip_pull. `
    + `The strip top stays level with the base for every thickness.`;
  let saved = null;
  try { saved = JSON.parse(localStorage.getItem(STORE) || "null"); } catch (e) { saved = null; }
  try { fill(saved || { strip: st, wipers: DEF.wipers }); } catch (e) { fill({ strip: st, wipers: DEF.wipers }); }
  $("add").onclick = () => addWiper(DEF.wipers[0], true);
  $("reset").onclick = () => { localStorage.removeItem(STORE); fill({ strip: st, wipers: DEF.wipers }); markStale(); };
  $("form").addEventListener("input", markStale);
  $("form").addEventListener("change", markStale);
  $("cancel").onclick = async () => {
    $("cancel").disabled = true; $("cancel").textContent = "Stopping…";
    try { await fetch("/api/cancel", { method: "POST" }); } catch (e) { /* the poll reports a dead app.py */ }
  };
  $("form").onsubmit = (ev) => { ev.preventDefault(); go("/api/run"); };
  $("check").onclick = () => go("/api/check");
  $("show-worst").onclick = () => showCross(false);
  $("show-all").onclick = () => showCross(true);
  $("dl-svg").onclick = () => save("strip-cross-section.svg", $("fig-cross").innerHTML, "image/svg+xml");
  $("dl-csv").onclick = () => save("strip-push-down.csv", csv(), "text/csv");
}

// ---------------------------------------------------------------- wiper cards

function addWiper(w, copy) {
  const list = $("wipers");
  if (list.children.length >= MAX_WIPERS) return;
  const node = $("wiper-tpl").content.firstElementChild.cloneNode(true);
  const n = list.children.length + 1;
  node.querySelector("legend").textContent = `Wiper ${n}`;
  const f = (k) => node.querySelector(`[data-k="${k}"]`);
  // give every input a unique id, so labels and errors stay tied together
  node.querySelectorAll("[data-k]").forEach((el) => { el.id = `w${Date.now() % 100000}${n}-${el.dataset.k}`; });
  const ms = f("material_key");
  for (const [k, m] of Object.entries(DEF.materials)) {
    if (m.kind === "rubber" || m.kind === "felt") ms.add(new Option(m.name, k));
  }
  ms.add(new Option("Custom material…", "custom"));
  const s = w.section;
  f("name").value = copy ? `${w.name}-${n}` : w.name;
  f("shape").value = s.shape;
  f("w").value = s.w ?? 4; f("h").value = s.h ?? 4;
  const hb = DEF.sections.hemw_b1;
  for (const k of ["H", "S", "W", "T", "lip_root_u", "body_cut_v", "tip_face_h"]) f(k).value = (s.shape === "hemw_b" ? s : hb)[k];
  f("insert_u").value = (s.shape === "hemw_b" ? s : hb).insert_u.join(" ");
  f("insert_v").value = (s.shape === "hemw_b" ? s : hb).insert_v.join(" ");
  const ex = DEF.sections.example_polygon;
  const poly = s.shape === "polygon" ? s : ex;
  f("points").value = poly.points.map((p) => p.join(" ")).join("\n");
  f("clamped").value = poly.clamped.map((e) => e.flat().join(" ")).join("\n");
  ms.value = [...ms.options].some((o) => o.value === w.material_key) ? w.material_key : ms.options[0].value;
  f("press").value = w.press; f("mu").value = w.mu;
  f("x0").value = s.x0 ?? 0; f("dir").value = String(s.dir ?? 1);
  const sync = () => {
    node.querySelectorAll(".shape").forEach((d) => { d.hidden = !d.classList.contains(f("shape").value); });
    const custom = ms.value === "custom";
    node.querySelector(".custom").hidden = !custom;
    node.querySelectorAll(".c").forEach((d) => { d.hidden = !d.classList.contains(f("c_kind").value); });
    const m = DEF.materials[ms.value];
    node.querySelector(".mat-note").textContent = custom ? "Custom material: not confirmed by any data sheet."
      : (m ? `${m.source || ""}` : "");
  };
  f("shape").onchange = sync; ms.onchange = sync; f("c_kind").onchange = sync;
  node.querySelector(".remove").onclick = () => { node.remove(); renumber(); };
  f("name").addEventListener("input", checkList);
  list.appendChild(node);
  sync();
  renumber();
  if (copy) f("name").focus();
}

function renumber() {
  const cards = [...$("wipers").children];
  cards.forEach((c, i) => { c.querySelector("legend").textContent = `Wiper ${i + 1}`; c.querySelector(".remove").hidden = cards.length === 1; });
  $("add").disabled = cards.length >= MAX_WIPERS;
  checkList();
}

// the list next to "Check": one entry per wiper, kept in step with the names
function checkList() {
  const sel = $("check-which");
  const keep = sel.value;
  sel.innerHTML = "";
  [...$("wipers").children].forEach((c, i) => {
    const name = c.querySelector('[data-k="name"]').value.trim() || `wiper-${i + 1}`;
    sel.add(new Option(`Wiper ${i + 1}: ${name}`, String(i)));
  });
  if ([...sel.options].some((o) => o.value === keep)) sel.value = keep;
}

// ---------------------------------------------------------------- collect

function nums(text, per) {
  const rows = text.split("\n").map((l) => l.trim()).filter(Boolean).map((l) => l.split(/[\s,;]+/).map(Number));
  if (rows.some((r) => r.length !== per || r.some((v) => !Number.isFinite(v)))) throw new Error(`each line needs ${per} numbers`);
  return rows;
}

function collect() {
  const bad = [];
  const num = (el, what) => {
    const v = Number(el.value);
    const ok = el.value !== "" && Number.isFinite(v) && (el.min === "" || v >= Number(el.min)) && (el.max === "" || v <= Number(el.max));
    el.setAttribute("aria-invalid", ok ? "false" : "true");
    if (!ok) bad.push(`${what}: ${el.value === "" ? "empty" : el.value}` + (el.min !== "" ? ` (allowed ${el.min} to ${el.max})` : ""));
    return v;
  };
  const strip = { material: $("s-material").value, t: num($("s-t"), "Strip thickness"), pull_n: num($("s-pull"), "Strip pull"),
    front: num($("s-front"), "Strip in front"), mesh: $("s-mesh").value };
  const wipers = [...$("wipers").children].map((node, i) => {
    const f = (k) => node.querySelector(`[data-k="${k}"]`);
    const name = f("name").value.trim() || `wiper-${i + 1}`;
    const what = `Wiper ${i + 1}`;
    const shape = f("shape").value;
    const sec = { shape, x0: num(f("x0"), `${what} position`), dir: Number(f("dir").value) };
    try {
      if (shape === "rect") { sec.w = num(f("w"), `${what} width`); sec.h = num(f("h"), `${what} height`); }
      if (shape === "hemw_b") {
        for (const k of ["H", "S", "W", "T", "lip_root_u", "body_cut_v", "tip_face_h"]) sec[k] = num(f(k), `${what} ${k}`);
        sec.insert_u = nums(f("insert_u").value, 2)[0]; sec.insert_v = nums(f("insert_v").value, 2)[0];
      }
      if (shape === "polygon") {
        sec.points = nums(f("points").value, 2);
        sec.clamped = nums(f("clamped").value, 4).map((r) => [[r[0], r[1]], [r[2], r[3]]]);
      }
    } catch (e) { bad.push(`${what} section: ${e.message}`); }
    const out = { name, section: sec, material_key: f("material_key").value, press: num(f("press"), `${what} press-in`),
      mu: num(f("mu"), `${what} friction`) };
    if (out.material_key === "custom") {
      const kind = f("c_kind").value;
      out.material = { kind, shore_a: f("c_shore").value, E: f("c_E").value, nu: f("c_nu").value };
      if (kind === "felt") {
        try { const t = nums(f("c_table").value, 2); out.material.strain = t.map((r) => r[0]); out.material.stress_kpa = t.map((r) => r[1]); }
        catch (e) { bad.push(`${what} felt table: ${e.message}`); }
      }
    }
    return out;
  });
  return { bad, body: { strip, wipers } };
}

// ---------------------------------------------------------------- run

async function go(url) {
  const { bad, body } = collect();
  const err = $("form-error");
  if (bad.length) {
    err.textContent = "Please fix: " + bad.join("; "); err.hidden = false;
    const first = document.querySelector('[aria-invalid="true"]');
    if (first) { first.focus({ preventScroll: true }); first.scrollIntoView({ block: "center" }); }
    return;
  }
  err.hidden = true;
  if (url === "/api/run") try { localStorage.setItem(STORE, JSON.stringify(body)); } catch (e) { /* private mode: not kept */ }
  let title = "Running…";
  if (url === "/api/check") {
    const i = Number($("check-which").value) || 0;
    body.wipers = [body.wipers[i]];
    title = `Checking ${body.wipers[0].name} with a full non-linear strip run…`;
  }
  setBusy(true, title);
  try {
    const r = await fetch(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
    const j = await r.json();
    if (!r.ok) throw new Error(j.error || r.statusText);
    poll(j.job, url === "/api/check");
  } catch (e) {
    fail(e.message.includes("fetch") ? "app.py does not answer. Is it still running?" : e.message, []);
  }
}

function setBusy(on, title) {
  $("run").disabled = on; $("check").disabled = on; $("check-which").disabled = on;
  $("run").textContent = on ? "Running…" : "Run";
  $("busy").hidden = !on;
  $("cancel").disabled = false; $("cancel").textContent = "Cancel";
  if (on) { $("empty").hidden = true; $("failed").hidden = true; $("busy-title").textContent = title; $("log").textContent = ""; setBar(0); $("busy-text").textContent = "Starting…"; }
}

function setBar(frac) {
  const p = Math.round(100 * Math.max(0, Math.min(1, frac)));
  $("bar-fill").style.width = p + "%";
  document.querySelector(".bar").setAttribute("aria-valuenow", String(p));
}

// Progress from the messages: each wiper counts 1, the strip counts 4 (laying it in is slow).
function progress(log, nWipers) {
  let wDone = 0, strip = 0, nPatch = 0, step = 0, cached = false, layf = 0;
  for (const l of log) {
    if (/wiper section: (done|from the cache)/.test(l)) wDone++;
    const m = l.match(/strip: (\d+) load patches/); if (m) nPatch = Number(m[1]);
    const s = l.match(/strip step (\d+)/); if (s) step = Number(s[1]);
    const lp = l.match(/strip lay progress ([\d.]+)/); if (lp) layf = Number(lp[1]);
    if (/strip laid in: from the cache/.test(l)) layf = 1;
    if (/strip: (done|from the cache)/.test(l)) cached = true;
  }
  if (cached) strip = 1; else if (step >= 4 && nPatch) strip = 0.8 + 0.2 * (step - 4) / nPatch; else strip = 0.8 * layf;
  return { frac: (wDone + 4 * strip) / (nWipers + 4), step, nPatch };
}

function poll(id, isCheck) {
  const t0 = Date.now();
  const n = $("wipers").children.length;
  const tick = async () => {
    let j;
    try { j = await (await fetch(`/api/job/${id}`)).json(); } catch (e) { return fail("app.py stopped answering.", []); }
    $("log").textContent = j.log.join("\n");
    const pr = progress(j.log, isCheck ? 1 : n);
    setBar(pr.frac);
    const s = (Date.now() - t0) / 1000;
    let text = `${Math.round(s)} s so far. ` + (j.log.length ? j.log[j.log.length - 1].replace(/^\s*\d+ s\s+/, "") : "");
    if (s > 10 && pr.frac > 0.05) text += ` About ${Math.round(s * (1 - pr.frac) / pr.frac / 60)} min left (rough).`;
    $("busy-text").textContent = text;
    if (j.state === "done") {
      setBusy(false);
      if (isCheck) return showCheck(j.result);
      show(j.result);
      if (window.innerWidth < 900) $("out").scrollIntoView({ behavior: "smooth" });
      return;
    }
    if (j.state === "error") { setBusy(false); return fail(j.error, j.log); }
    setTimeout(tick, 1000);
  };
  tick();
}

function fail(msg, log) {
  setBusy(false);
  $("failed").hidden = false;
  $("failed-text").textContent = msg;
  $("failed-log").textContent = (log || []).join("\n");
  if (!LAST) $("empty").hidden = true;
}

// ---------------------------------------------------------------- results

const f3 = (v) => (v == null ? "–" : v.toFixed(3));

function show(res) {
  LAST = res;
  $("out").hidden = false; $("empty").hidden = true; $("failed").hidden = true;
  $("out").classList.remove("stale"); $("stale").hidden = true;
  const cards = $("cards"); cards.innerHTML = "";
  for (const r of res.runs) {
    const worst = Object.values(r.jobs).filter((v) => v.push_max != null).sort((a, b) => b.push_max - a.push_max)[0];
    const d = document.createElement("article");
    d.className = "res";
    const pass = r.pass;
    d.innerHTML = `<h3></h3><p class="hint"></p>
      <div class="big">${f3(r.push_max)} mm</div><p>largest push-down</p>
      <p class="verdict ${!pass ? "bad" : worst && worst.beyond_reach ? "warn" : "ok"}">${!pass ? "✗ Above the " + res.limit + " mm limit"
        : worst && worst.beyond_reach ? "⚠ Within the " + res.limit + " mm limit, but extrapolated: not confirmed" : "✓ Within the " + res.limit + " mm limit"}</p>
      <dl><dt>Where (y)</dt><dd>${worst ? worst.push_max_y.toFixed(0) + " mm" : "–"}</dd>
      <dt>Force</dt><dd>${worst ? worst.force_per_wiper.toFixed(1) + " N" : "–"}</dd>
      <dt>Friction, max</dt><dd>${Math.max(...Object.values(r.jobs).map((v) => v.friction_per_wiper || 0)).toFixed(1)} N</dd>
      <dt>Touches</dt><dd>${worst && worst.touch_y ? "y " + worst.touch_y[0].toFixed(0) + " mm to edge" : "no"}</dd>
      <dt title="Gap between the strip and the brass scraper underside, across the slot">Brass gap</dt><dd>${worst ? worst.gap_brass_min.toFixed(2) + "–" + worst.gap_brass_max.toFixed(2) + " mm" : "–"}</dd></dl>`;
    const sw = document.createElement("span");
    sw.className = "swatch"; sw.setAttribute("aria-hidden", "true");
    sw.style.setProperty("--c", r.color); sw.style.setProperty("--cd", r.color_dark);
    d.querySelector("h3").append(sw, document.createTextNode(r.name));
    d.querySelector(".hint").textContent = `${r.label}; press-in ${r.press} mm, friction ${r.mu}`;
    if (worst && worst.beyond_reach) {
      const w = document.createElement("p");
      w.className = "hint";
      w.textContent = `The wiper model stopped at ${worst.reach.toFixed(2)} mm press-in in this direction; the force beyond it is a straight-line guess.`;
      d.querySelector(".verdict").after(w);
    }
    cards.appendChild(d);
  }
  showCross(false);
  View3D.show(res.view3d);
  const per = $("per-run"); per.innerHTML = "";
  for (const r of res.runs) {
    const det = document.createElement("details");
    det.className = "fig";
    det.innerHTML = `<summary></summary><div class="tablewrap"><table><thead><tr><th scope="col">Strip moves</th>
      <th scope="col">Push-down (mm)</th><th scope="col">Force per wiper (N)</th><th scope="col">Friction (N)</th>
      <th scope="col">Roller 1, half (N)</th><th scope="col">Note</th></tr></thead><tbody></tbody></table></div>
      <div class="svgbox w"></div><div class="svgbox t"></div>`;
    det.querySelector("summary").textContent = `${r.name}: each direction, the wiper section and the view from above`;
    const tb = det.querySelector("tbody");
    for (const [k, v] of Object.entries(r.jobs)) {
      const tr = document.createElement("tr");
      if (v.push_max == null) { tr.innerHTML = `<td></td><td colspan="5"></td>`; tr.children[0].textContent = v.label; tr.children[1].textContent = v.error || "no result"; }
      else {
        const note = [];
        if (v.beyond_reach) note.push(`needs more press-in than the wiper model reached (${v.reach.toFixed(2)} mm): extrapolated`);
        if (v.wiper_error) note.push(`wiper model stopped at ${v.reach.toFixed(2)} mm (the lip jams or folds)`);
        tr.innerHTML = `<td></td><td class="n">${v.push_max.toFixed(4)}</td><td class="n">${v.force_per_wiper.toFixed(2)}</td>
          <td class="n">${v.friction_per_wiper.toFixed(2)}</td><td class="n">${v.roller1_n.toFixed(1)}</td><td></td>`;
        tr.children[0].textContent = v.label; tr.children[5].textContent = note.join("; ");
      }
      tb.appendChild(tr);
    }
    det.querySelector(".w").innerHTML = r.fig_wiper;
    det.querySelector(".t").innerHTML = r.fig_top;
    per.appendChild(det);
  }
  $("out").scrollIntoView({ behavior: "smooth", block: "start" });
}

function showCross(all) {
  if (!LAST) return;
  $("fig-cross").innerHTML = all ? LAST.fig_cross_all : LAST.fig_cross;
  $("show-all").setAttribute("aria-pressed", String(all));
  $("show-worst").setAttribute("aria-pressed", String(!all));
}

function showCheck(r) {
  const p = $("check-out");
  p.hidden = false;
  p.textContent = (r.ratio == null ? "✗ The check could not run. " : r.ok ? "✓ Check passed. "
    : "✗ Check outside 0.95 to 1.05. ") + r.text;
  if ($("out").hidden) { $("out").hidden = false; $("empty").hidden = true; $("cards").innerHTML = ""; $("fig-cross").innerHTML = ""; }
  p.scrollIntoView({ behavior: "smooth" });
}

function csv() {
  if (!LAST) return "";
  const y = LAST.y;              // the whole width: the half model mirrored
  const cols = [];
  for (const r of LAST.runs) for (const [k, v] of Object.entries(r.jobs)) if (v.push_line) {
    cols.push({ name: `${r.name} ${k}`, vals: [...v.push_line].reverse().concat(v.push_line.slice(1)) });
  }
  const head = ["y_mm"].concat(cols.map((c) => `push_down_mm ${c.name}`));
  const rows = y.map((v, i) => [v.toFixed(3)].concat(cols.map((c) => c.vals[i].toFixed(6))).join(","));
  return head.join(",") + "\n" + rows.join("\n") + "\n";
}

function save(name, text, type) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([text], { type }));
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}

init();
