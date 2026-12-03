// SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
// SPDX-License-Identifier: GPL-3.0-or-later
//
// Results page of modules/compact-stage/simulation/cases/eccentric-insert-preload.
// Data: preload_data.js (window.PRELOAD_DATA), fem_fields.js (window.FEM_FIELDS),
// model: preload_model.js (window.PreloadModel). Works when opened from disk.
(function () {
  "use strict";
  const D = window.PRELOAD_DATA;
  const F = window.FEM_FIELDS || {};
  const M = window.PreloadModel;
  const $ = (id) => document.getElementById(id);
  const css = (v) => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
  const status = $("status");
  if (!D || !M) {
    status.textContent = "The data files did not load. Open the page from its folder, next to preload_data.js.";
    return;
  }
  status.textContent = "";
  const S = D.settings;
  const V = D.values;
  const P0 = D.params;

  const f0 = (x) => (x == null || !isFinite(x) ? "–" : Math.round(x).toLocaleString("en"));
  const f1 = (x) => (x == null || !isFinite(x) ? "–" : x.toFixed(1));
  const f3 = (x) => (x == null || !isFinite(x) ? "–" : x.toFixed(3));
  const um = (mm) => (mm == null || !isFinite(mm) ? "–" : Math.round(mm * 1000) + " µm");
  const pct = (x) => (x == null || !isFinite(x) ? "–" : Math.round(100 * x) + " %");
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

  function tile(t) {
    return `<div class="tile ${t.cls}"><div class="name">${t.name}</div><div class="val">${t.val}</div>` +
      `<div class="verdict">${t.verdict}</div><div class="lim">${t.lim}</div></div>`;
  }
  const runs = D.fea_runs;
  const runByTag = Object.fromEntries(runs.map((r) => [r.tag, r]));
  const ref = runByTag["hardened_e025um_floor9"];
  const screwPeeq = (r) => Math.max(r.screw_thread.peeq, r.screw_exit.peeq, r.screw_shank.peeq, r.screw_head.peeq);
  const screwVm = (r) => Math.max(r.screw_thread.vm_mpa, r.screw_exit.vm_mpa, r.screw_shank.vm_mpa, r.screw_head.vm_mpa);

  // ---------------------------------------------------------------- answer
  const dMax = V.delta_max_mm;
  const p9 = P0;
  const muLo = D.analytical.mu_spread[0], muHi = D.analytical.mu_spread[1];
  const runC45 = runByTag["c45_e025um_floor9"];
  $("answer-text").innerHTML = `
    <p><b>It works as a way to pull the carriage over until the shoulder touches the block. It does not give a real sideways preload.</b>
    While the screw is still loose, the cone pushes the carriage sideways much harder than the friction under it can hold, so the carriage
    slides until the shoulder touches. The offset left after that, δ = e − s, can only bend the screw. With the present carriage, the 12.9
    screw reaches its yield point at δ ≈ <b>${um(dMax)}</b> (hand model, HIWIN torque ${S.torque_nm} N·m, friction ${S.mu_g}). At that point
    the screw pushes sideways with only about <b>${f0(V.lateral_at_delta_max_n)} N</b>.</p>
    <p>The FE runs show that this small force does not even reach the shoulder: it goes into the friction between carriage and block top.
    The shoulder is pressed with about ${f0(V.fea_shoulder_force_e025_n)} N at δ = 25 µm, and with ${f0(V.fea_shoulder_force_e0_n)} N when
    there is no offset at all. The clamping of the carriage causes that force, not the eccentric countersink. The holding force against
    sideways load is the friction from the clamping: about ${f0(M.evaluate(p9, 0).slip_capacity_n)} N for the two screws of a block, after settling.</p>
    <p>So choose <i>e</i> just larger than the largest gap <i>s</i> that the tolerances allow, and keep the spread of <i>s</i>
    below about ${um(dMax)}. Watch the friction: with well-oiled screws (µ ${muLo.mu}) the same torque gives ${f0(muLo.preload_n)} N, and the window
    shrinks to ${um(muLo.delta_max_mm)}. The screw thread in the block, the cone pressure and a hardened insert are not the problem.
    Settling of the joint and an insert that turns with the screw are.</p>`;

  const m025 = M.evaluate(p9, 0.025);
  const tiles = [
    { name: "Allowed δ = e − s (12.9 below yield)", val: um(dMax), cls: dMax >= 0.02 ? "warn" : "bad",
      verdict: dMax >= 0.02 ? "Narrow window" : "Too narrow", lim: `At tightening, with torsion, Rp0.2 ${S.rp02_screw} MPa (ISO 898-1). After the torsion relaxes: ${um(V.delta_max_service_mm)}.` },
    { name: "FE screw plastic strain at δ = 25 µm", val: (100 * V.fea_screw_peeq_e025).toFixed(2) + " %", cls: V.fea_screw_peeq_e025 <= 0.002 ? "ok" : (V.fea_screw_peeq_e025 < 0.01 ? "warn" : "bad"),
      verdict: V.fea_screw_peeq_e025 <= 0.002 ? "Elastic, or nearly" : "Screw yields locally", lim: "Hardened insert, 9 mm floor. Limit 0.2 % (the meaning of Rp0.2)." },
    { name: "Shoulder force at δ = 25 µm", val: f0(V.fea_shoulder_force_e025_n) + " N", cls: "info",
      verdict: `Screw shear ${f0(V.fea_screw_shear_e025_n)} N (FE), ${f0(V.model_lateral_e025_n)} N (hand)`, lim: `With no offset: ${f0(V.fea_shoulder_force_e0_n)} N. The clamping causes it; the screw shear goes into friction on the block top.` },
    { name: "Preload from 5 N·m", val: f0(V.preload_n) + " N", cls: "ok",
      verdict: `${pct(m025.util_tightening - (m025.sigma_bending_mpa > 0 ? 0 : 0))} of Rp0.2 at δ = 25 µm`, lim: `The 90° cone adds head friction, so the preload is lower than with a cap screw. FE axial force / target: ${f3(V.fea_axial_to_preload)}.` },
    { name: "Settling loss of preload", val: f0(V.preload_loss_settling_n) + " N", cls: "warn",
      verdict: pct(V.preload_loss_settling_n / V.preload_n) + " of the preload", lim: "VDI 2230 settling values from a secondary source: not confirmed. Short M4 joints lose a large share." },
    { name: "Insert turns with the screw?", val: "ratio " + f3(V.insert_turn_ratio), cls: V.insert_turn_ratio >= 0.8 ? "bad" : "ok",
      verdict: V.insert_turn_ratio >= 1 ? "Yes, unless it is locked" : "Close to turning", lim: "Head friction torque / friction torque under the insert, same friction. Above 1 the eccentricity turns away." },
  ];
  $("tiles").innerHTML = tiles.map(tile).join("");

  // ---------------------------------------------------------------- try it
  const opts = S.insert_options;
  const sel = $("in-insert");
  sel.innerHTML = Object.entries(opts).map(([k, o]) => `<option value="${k}">${esc(o.label)}</option>`).join("");
  const ids = ["in-e", "in-s", "in-floor", "in-mu", "in-insert"];
  function params() {
    const q = M.derive(Object.assign({}, P0, { floor: +$("in-floor").value, s: +$("in-s").value }));
    return q;
  }
  let plotsReady = typeof window.Plotly !== "undefined";
  function layout(xTitle, yTitle, y2Title) {
    const ink = css("--ink"), grid = css("--grid"), muted = css("--muted");
    const l = {
      margin: { l: 58, r: y2Title ? 58 : 14, t: 10, b: 46 }, paper_bgcolor: "rgba(0,0,0,0)", plot_bgcolor: "rgba(0,0,0,0)",
      font: { family: css("--sans"), color: ink, size: 12 }, showlegend: true,
      legend: { orientation: "h", y: -0.28, font: { color: muted } },
      xaxis: { title: xTitle, gridcolor: grid, zerolinecolor: grid, color: muted },
      yaxis: { title: yTitle, gridcolor: grid, zerolinecolor: grid, color: muted, rangemode: "tozero" },
    };
    if (y2Title) l.yaxis2 = { title: y2Title, overlaying: "y", side: "right", color: muted, showgrid: false, rangemode: "tozero" };
    return l;
  }
  function update() {
    const e = +$("in-e").value, s = +$("in-s").value, mu = +$("in-mu").value, fl = +$("in-floor").value;
    $("out-e").textContent = um(e);
    $("out-s").textContent = um(s);
    $("out-floor").textContent = fl.toFixed(1) + " mm (screw bending length " + f1(fl + 1.75 + 1.125 + P0.thread_clamp_depth) + " mm)";
    $("out-mu").textContent = mu.toFixed(3);
    const ins = opts[sel.value];
    const q = params();
    const delta = e - s;
    const r = M.evaluate(q, delta, mu);
    const lim = M.deltaLimit(q, "util_tightening", 1, mu);
    const contact = delta >= 0;
    const t = [];
    t.push({ name: "Shoulder", val: contact ? "touches" : "gap " + um(-delta), cls: contact ? "ok" : "bad",
      verdict: contact ? "δ = " + um(delta) : "e is smaller than s", lim: "Contact needs e ≥ s." });
    t.push({ name: "Screw use (tightening)", val: pct(r.util_tightening), cls: r.util_tightening <= 0.9 ? "ok" : r.util_tightening <= 1 ? "warn" : "bad",
      verdict: r.util_tightening <= 1 ? "Below yield" : "Yields: preload is lost", lim: `Axial ${f0(r.sigma_axial_mpa)}, bending ${f0(r.sigma_bending_mpa)}, torsion ${f0(r.tau_mpa)} MPa. Allowed δ here: ${um(lim)}.` });
    t.push({ name: "Sideways force", val: f0(r.lateral_n) + " N", cls: "info",
      verdict: "after settling about " + f0(r.lateral_after_settling_n) + " N", lim: `Screw stiffness ${f0(r.k_screw_n_per_mm)} N/mm, with the parts ${f0(r.k_eff_n_per_mm)} N/mm.` });
    t.push({ name: "Preload", val: f0(r.preload_n) + " N", cls: "info", verdict: "from " + S.torque_nm + " N·m", lim: "Friction coefficient " + mu.toFixed(3) + " for thread and head." });
    const pOk = r.p_cone_mpa < 0.8 * ins.rp02;
    t.push({ name: "Cone pressure (full seat)", val: f0(r.p_cone_mpa) + " MPa", cls: pOk ? "ok" : "warn",
      verdict: pOk ? "Below the insert yield" : "Close to the insert yield", lim: `${esc(ins.label)}: Rp0.2 ${ins.rp02} MPa. A one-sided seat raises the local pressure; see the FE runs.` });
    t.push({ name: "Shank in the carriage hole", val: um(r.hole_gap_mm), cls: r.hole_gap_mm > 0.05 ? "ok" : r.hole_gap_mm > 0 ? "warn" : "bad",
      verdict: r.hole_gap_mm > 0 ? "Free" : "Touches the hole wall", lim: `Hole Ø${S.hole_d} mm, screw Ø${S.d} mm: the carriage may move at most ${um((S.hole_d - S.d) / 2)}.` });
    $("try-tiles").innerHTML = t.map(tile).join("");
    if (!plotsReady) return;
    const ds = [], util = [], lat = [];
    for (let i = 0; i <= 80; i++) { const d = i * 0.0015; const x = M.evaluate(q, d, mu); ds.push(d * 1000); util.push(100 * x.util_tightening); lat.push(x.lateral_n); }
    Plotly.react("plot-delta", [
      { x: ds, y: util, name: "screw use, % of Rp0.2", line: { color: css("--s2"), width: 2.5 } },
      { x: ds, y: lat, name: "sideways force, N", yaxis: "y2", line: { color: css("--s1"), width: 2.5 } },
      { x: [ds[0], ds[ds.length - 1]], y: [100, 100], name: "yield", mode: "lines", line: { color: css("--bad"), dash: "dash", width: 1.5 } },
      { x: [delta * 1000], y: [100 * r.util_tightening], name: "your δ", mode: "markers", marker: { size: 11, color: css("--ink") } },
    ], layout("δ = e − s, µm", "screw use, %", "sideways force, N"), { displayModeBar: false, responsive: true });
    const fls = [], dm = [], dms = [];
    for (let fl2 = 1; fl2 <= 15.001; fl2 += 0.5) {
      const q2 = M.derive(Object.assign({}, P0, { floor: fl2 }));
      fls.push(fl2); dm.push(1000 * M.deltaLimit(q2, "util_tightening", 1, mu)); dms.push(1000 * M.deltaLimit(q2, "util_service", 1, mu));
    }
    Plotly.react("plot-floor", [
      { x: fls, y: dm, name: "at tightening (torsion in the screw)", line: { color: css("--s2"), width: 2.5 } },
      { x: fls, y: dms, name: "after the torsion relaxes", line: { color: css("--s3"), width: 2.5, dash: "dot" } },
      { x: [fl], y: [1000 * lim], name: "your floor", mode: "markers", marker: { size: 11, color: css("--ink") } },
    ], layout("carriage floor under the insert, mm", "largest δ, µm"), { displayModeBar: false, responsive: true });
  }
  ids.forEach((id) => $(id).addEventListener("input", update));
  if (!plotsReady) {
    $("plot-delta").innerHTML = $("plot-floor").innerHTML = '<p class="muted">The chart library did not load (no network?). The numbers above still work.</p>';
  }
  update();

  // ---------------------------------------------------------------- FE table
  const label = (r) => `${opts[r.run.insert].label.split(",")[0]}, e ${Math.round(r.run.e * 1000)} µm, floor ${r.run.floor} mm` +
    (r.run.mesh_fine ? `, fine mesh ${r.run.mesh_fine} mm` : "");
  const order = runs.slice().sort((a, b) => (a.run.mesh_fine ? 1 : 0) - (b.run.mesh_fine ? 1 : 0) || a.run.floor - b.run.floor || a.run.insert.localeCompare(b.run.insert) || a.run.e - b.run.e);
  const head = `<tr><th>Run</th><th class="num">axial force, N</th><th class="num">screw shear, N</th><th class="num">shoulder, N</th>
    <th class="num">screw peak vM, MPa</th><th class="num">screw plastic strain</th><th class="num">insert peak vM</th>
    <th class="num">carriage peak vM</th><th class="num">head contact pressure max</th><th class="num">head offset</th></tr>`;
  $("fe-table").innerHTML = head + order.map((r) => `<tr><td>${esc(label(r))}</td><td class="num">${f0(r.axial_force_n)}</td>
    <td class="num">${f0(r.screw_shear_n)}</td><td class="num">${f0(r.shoulder_force_n)}</td><td class="num">${f0(screwVm(r))}</td>
    <td class="num">${(100 * screwPeeq(r)).toFixed(2)} %</td><td class="num">${f0(r.insert.vm_mpa)}</td><td class="num">${f0(r.carriage.vm_mpa)}</td>
    <td class="num">${f0(r.max_pressure.HEAD)} MPa</td><td class="num">${um(r.head_ux_mm)}</td></tr>`).join("");

  // ---------------------------------------------------------------- 3D view
  const runSel = $("fe-run");
  const fieldTags = Object.keys(F);
  runSel.innerHTML = fieldTags.map((t) => `<option value="${t}">${esc(runByTag[t] ? label(runByTag[t]) : t)}</option>`).join("");
  let field = "vm";
  function dec(b64, Type) {
    const bin = atob(b64); const buf = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) buf[i] = bin.charCodeAt(i);
    return new Type(buf.buffer);
  }
  function ramp(t) { // blue - cyan - green - yellow - red
    const stops = [[0.16, 0.28, 0.75], [0.1, 0.65, 0.85], [0.2, 0.7, 0.35], [0.95, 0.8, 0.15], [0.8, 0.12, 0.1]];
    t = Math.max(0, Math.min(1, t)) * (stops.length - 1);
    const i = Math.min(Math.floor(t), stops.length - 2), f = t - i;
    return stops[i].map((c, k) => c + f * (stops[i + 1][k] - c));
  }
  const lg = $("legend").getContext("2d");
  for (let x = 0; x < 260; x++) { const c = ramp(x / 259); lg.fillStyle = `rgb(${c.map((v) => Math.round(255 * v)).join(",")})`; lg.fillRect(x, 0, 1, 14); }
  const viewer = $("viewer");
  let three = null;
  if (typeof window.THREE === "undefined" || !THREE.OrbitControls || !fieldTags.length) {
    viewer.insertAdjacentHTML("beforeend", '<div class="nolib">The 3D view needs the three.js library from the internet, and fem_fields.js. The table above has the numbers.</div>');
  } else {
    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    viewer.appendChild(renderer.domElement);
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(30, 1, 0.1, 500);
    camera.up.set(0, 0, 1);
    camera.position.set(-10, -55, 30);
    const controls = new THREE.OrbitControls(camera, renderer.domElement);
    controls.target.set(0, 0, 4);
    scene.add(new THREE.HemisphereLight(0xffffff, 0x8899aa, 0.8));
    const dl = new THREE.DirectionalLight(0xffffff, 0.5); dl.position.set(-30, -60, 80); scene.add(dl);
    const group = new THREE.Group(); scene.add(group);
    three = { renderer, scene, camera, controls, group };
    const resize = () => { const w = viewer.clientWidth, h = viewer.clientHeight; renderer.setSize(w, h); camera.aspect = w / h; camera.updateProjectionMatrix(); };
    window.addEventListener("resize", resize); resize();
    (function loop() { controls.update(); renderer.setClearColor(new THREE.Color(css("--digital") || "#eef4f5")); renderer.render(scene, camera); requestAnimationFrame(loop); })();
  }
  function draw() {
    if (!three) return;
    const tag = runSel.value, d = F[tag];
    const xyz = dec(d.xyz, Float32Array), u = dec(d.u, Float32Array), val = dec(d[field], Float32Array);
    const scale = +$("fe-scale").value;
    $("fe-scale-out").textContent = scale;
    let vmax = 0;
    for (let i = 0; i < val.length; i++) vmax = Math.max(vmax, val[i]);
    const top = field === "vm" ? Math.max(200, Math.ceil(vmax / 100) * 100) : Math.max(0.002, vmax);
    while (three.group.children.length) { const c = three.group.children.pop(); c.geometry.dispose(); c.material.dispose(); }
    const pos = new Float32Array(xyz.length), col = new Float32Array(xyz.length);
    for (let i = 0; i < val.length; i++) {
      for (let k = 0; k < 3; k++) pos[3 * i + k] = xyz[3 * i + k] + scale * u[3 * i + k];
      const c = ramp(val[i] / top); col[3 * i] = c[0]; col[3 * i + 1] = c[1]; col[3 * i + 2] = c[2];
    }
    for (const [part, b64] of Object.entries(d.tris)) {
      const g = new THREE.BufferGeometry();
      g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
      g.setAttribute("color", new THREE.BufferAttribute(col, 3));
      g.setIndex(new THREE.BufferAttribute(dec(b64, Uint32Array), 1));
      g.computeVertexNormals();
      const mat = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide, transparent: part === "carriage", opacity: part === "carriage" ? 0.55 : 1 });
      three.group.add(new THREE.Mesh(g, mat));
    }
    $("legend-min").textContent = "0";
    $("legend-max").textContent = field === "vm" ? top + " MPa" : (100 * top).toFixed(2) + " %";
    $("legend-note").textContent = field === "vm" ? "von Mises stress at the nodes" : "equivalent plastic strain (0 = elastic)";
    const r = runByTag[tag];
    $("viewer-overlay").innerHTML = r ? `<b>${esc(label(r))}</b><br>Screw peak ${f0(screwVm(r))} MPa, plastic strain ${(100 * screwPeeq(r)).toFixed(2)} %.<br>The carriage is drawn see-through. Drag to turn, scroll to zoom.` : "";
  }
  runSel.addEventListener("change", draw);
  $("fe-scale").addEventListener("input", draw);
  document.querySelectorAll(".seg button").forEach((b) => b.addEventListener("click", () => {
    field = b.dataset.field;
    document.querySelectorAll(".seg button").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
    draw();
  }));
  if (fieldTags.length) draw();

  // ---------------------------------------------------------------- checks
  const m0 = M.evaluate(p9, 0);
  const rows = [
    ["Screw at tightening, δ = 0", pct(m0.util_tightening) + " of Rp0.2", "ok", "VDI 2230 form, torsion included. 12.9 is not needed for the preload alone."],
    ["Screw, allowed δ (present carriage)", um(dMax), dMax >= 0.02 ? "warn" : "bad", "Hand model, fitted to the FE runs (see method)."],
    ["Screw in the FE model at δ = 25 µm", (100 * V.fea_screw_peeq_e025).toFixed(2) + " % plastic strain", V.fea_screw_peeq_e025 <= 0.002 ? "ok" : "bad", "Peak at the thread exit or under the head. A local peak at a sharp corner of the model is not a failure; a strain over 0.2 % across the section is."],
    ["Friction scatter, µ " + muLo.mu + " to " + muHi.mu, f0(muLo.preload_n) + " to " + f0(muHi.preload_n) + " N preload", muLo.util_at_zero <= 0.9 ? "ok" : "warn", "Same torque " + S.torque_nm + " N·m. At µ " + muLo.mu + " the screw is at " + pct(muLo.util_at_zero) + " of Rp0.2 without any offset, and the allowed δ is only " + um(muLo.delta_max_mm) + ". Lubricate the same way every time, or tighten by angle."],
    ["Head of the countersunk screw", "breaking load " + f0(S.f_break_10642) + " N", "ok", "ISO 10642 Table 3: 80 % of ISO 898-1 because of the head shape. Preload " + f0(V.preload_n) + " N is " + pct(V.preload_n / S.f_break_10642) + " of it."],
    ["Thread in the block", f0(m0.tau_strip_preload_mpa) + " MPa shear at the preload", "warn", "6 mm engaged; HIWIN asks for 8 mm (2 × d). Block material and strength: not confirmed. At the screw breaking load: " + f0(m0.tau_strip_break_mpa) + " MPa."],
    ["Cone pressure, full seat", f0(m0.p_cone_mpa) + " MPa", "ok", "Below 7075-T6 (" + S.rp02_carriage + " MPa) even without an insert. The FE peak at a one-sided seat is in the table above."],
    ["Insert material at the cone (FE, δ = 25 µm)", "C45+N: " + (runC45 ? (100 * runC45.insert.peeq).toFixed(2) : "–") + " % plastic strain", runC45 && runC45.insert.peeq > 0 ? "warn" : "ok", "A soft C45 insert yields at the edge of the head contact and loses a little preload by that. Hardened 1.2842 and a cone cut straight into 7075 stay elastic in the FE runs (local peaks)."],
    ["Insert turning while tightening", "ratio " + f3(V.insert_turn_ratio), V.insert_turn_ratio >= 0.8 ? "bad" : "ok", "Needs a flat, a pin or a press fit, or the eccentric direction is lost."],
    ["Settling (preload loss)", f0(V.preload_loss_settling_n) + " N", "warn", "About " + pct(V.preload_loss_settling_n / V.preload_n) + ". Settling values not confirmed (VDI 2230 Part 1 Table 5.4 not opened)."],
    ["Creep of the screw", "none at room temperature", "ok", "Steel 12.9 at 20 to 40 °C."],
    ["Creep of 7075 under the cone", "not confirmed", "warn", "No maker data found. Pressures stay below yield at a full seat; a one-sided seat (δ too large) puts the edge into yield, and that part relaxes."],
    ["Shank against the carriage hole", um((S.hole_d - S.d) / 2) + " room", "warn", "e must stay well below 0.25 mm, minus the hole position tolerance."],
    ["Shoulder height", "10 mm in carriage-bottom", "warn", "HIWIN Table 12.9: max 5.0 mm on the block reference side for QE15. Check the present pocket wall against the block (relief needed?)."],
  ];
  $("checks-table").innerHTML = "<tr><th>Check</th><th>Result</th><th>Verdict</th><th>Note and source</th></tr>" +
    rows.map((r) => `<tr><td>${r[0]}</td><td class="mono">${r[1]}</td><td><span class="badge ${r[2]}">${{ ok: "pass", warn: "watch", bad: "fail" }[r[2]]}</span></td><td>${r[3]}</td></tr>`).join("");

  // ---------------------------------------------------------------- issues
  const issues = [
    "<b>The insert turns with the screw.</b> The head friction torque is about as large as the friction torque under the insert. Lock it with a flat, a dowel pin or a press fit, and mark the direction of <i>e</i>.",
    "<b>The tolerance of s decides everything.</b> s is the gap between shoulder and block before tightening. It comes from the pocket wall position, the hole positions, the M4 thread position in the block, and the insert fit in the counterbore. The spread of s must be below the allowed δ, about " + um(dMax) + ". Otherwise some joints do not touch and others bend the screw too far.",
    "<b>Tightening order.</b> Tighten the eccentric screw first and the second block screw last. If the second screw is tight first, the carriage cannot slide, and all of <i>e</i> bends the eccentric screw.",
    "<b>Only 6 mm of thread in the block.</b> HIWIN asks for 8 mm (2 × d) for the 5 N·m torque. Ask HIWIN for the block material at the threads and the allowed torque for 6 mm.",
    "<b>Settling and vibration.</b> A short M4 joint in aluminium loses a large share of its preload by settling. Under milling vibration, a carriage that slips sideways on the block can loosen the screw. Check the preload after a run-in, or use a thread-locking compound.",
    "<b>Head size spread.</b> ISO 10642 allows the head diameter from 7.53 to 8.96 mm for M4. A small head seats deeper. Size the countersink so the head never stands proud.",
    "<b>Shoulder height.</b> The present pocket wall is 10 mm high. HIWIN gives 5.0 mm as the largest shoulder height on the block reference side (QE15). Check for a collision with the block below 5 mm.",
    "<b>Alternatives with a real spring.</b> If a defined sideways preload is needed, a push screw or a wedge from the side, or a flexure in the shoulder, gives a force that depends far less on tolerances.",
  ];
  $("issues-list").innerHTML = issues.map((i) => `<li>${i}</li>`).join("");

  // ---------------------------------------------------------------- method
  const fine = runs.find((r) => r.run.mesh_fine);
  $("method-text").innerHTML = `
    <h3>Hand model</h3>
    <p>Preload from the torque with the VDI 2230 thread formula. The head bears on a 90° cone, so its friction torque is larger by
    1 / sin 45°. The screw is a bar of the stress diameter (${S.d_s} mm), clamped in the block thread ${S.thread_clamp_depth} mm below the
    block top. The FE runs show that the head tilts in the cone, so the screw acts as a cantilever: its sideways stiffness is 3 E I / L³,
    in series with ${f0(S.k_struct)} N/mm for the rest of the joint (fitted to the FE runs). The largest bending moment is F L, at the
    thread. The combined stress uses the full tightening torsion (at tightening) or half of it (after relaxing).</p>
    <div class="eq">F_V = M_A / (0.16 P + 0.58 d2 µ_G + r_m µ_K / sin 45°)
k = 3 E I / L³,   F = k_eff δ,   M = F L
σ_red = √((F_V/A_s + M/W)² + 3 τ²)  ≤  Rp0.2</div>
    <h3>FE model</h3>
    <p>Gmsh (second order tetrahedra) and CalculiX. ${runs.length} runs, ${f0(ref.nodes)} nodes for the reference run.
    Elastic-plastic screw (12.9), carriage (7075-T6) and insert; elastic block. Contact with friction ${S.mu_k} everywhere. The thread is
    bonded to the block over ${S.engage - 0.5} mm, so the stress in the first thread turns is not modelled; the hand model covers it.
    Mesh check: the run with a finer mesh changes the screw shear force by ${pct(V.mesh_check_shear_change)} and the peak stress at the
    thread exit by ${pct(V.mesh_check_exit_vm_change)}.</p>
    <p>The hand model was fitted on the 9 mm floor runs (the slope of the screw shear from e = 0 to 50 µm), and checked on the
    4 mm floor run: FE / hand = ${f3(V.fea_to_model_lateral_ratio)}. The screw is loaded by a cut in the shank whose two faces are tied
    by equations; one extra node carries the opening, and the preload is a force on that node. FE axial force / target:
    ${f3(V.fea_axial_to_preload)}.</p>
    <p>The split of the screw shear between the shoulder and the friction on the block top depends on the stick stiffness of the
    friction model (a numerical setting). The total stays small either way: at most the screw shear in the table.</p>
    <h3>Sources</h3>
    <ul>
      <li>HIWIN GW-06-2-EN-2610-MA, section 5.5, Table 5.4: 5.0 N·m for M4 12.9, µ 0.125, thread depth 2 × d. Table 12.9: shoulder heights QE15.</li>
      <li>QEH15SA: M4 × 6 mounting threads, 26 mm apart (parts library, HIWIN GW-13-1-EN-2606-K).</li>
      <li>ISO 10642:1997, Tables 1 and 3: head 7.53 to 8.96 mm, 12.9 breaking load 8 560 N for M4.</li>
      <li>ISO 898-1 class 12.9: Rp0.2 1 100 MPa, Rm 1 220 MPa (Bossard property class sheet, 01/2025).</li>
      <li>EN AW-7075 T651, 12.5 to 25 mm: Rp0.2 470 MPa, Rm 540 MPa, E 72 GPa (BIKAR data sheet, EN 485-2 table).</li>
      <li>C45+N, 16 to 100 mm: Rp0.2 305 MPa (Saarstahl C45 sheet). 1.2842 hardened: about 60 HRC; compressive yield not confirmed (taken 1 800 MPa).</li>
      <li>Settling values: VDI 2230 Part 1 table via a secondary source. Not confirmed.</li>
    </ul>
    <h3>What this study does not check</h3>
    <ul>
      <li>Fatigue of the screw under milling vibration.</li>
      <li>The real thread, and the strength of the block material at the thread.</li>
      <li>Machining tolerances: s is an input.</li>
      <li>The sliding phase itself (the FE runs start with the shoulder touching).</li>
    </ul>`;
})();
