// SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
// SPDX-License-Identifier: GPL-3.0-or-later
// 3D view of the seal strip: the strip as laid in over the rollers, coloured by the wiper
// push-down (or by its height), with the push-down drawn larger by a chosen factor.
// Data: result.view3d of app.py (half width; mirrored here about y_mid).
// The viewer pattern is the one of simulation/cases/eccentric-insert-preload-results/page.js.
"use strict";

const View3D = (() => {
  const $ = (id) => document.getElementById(id);
  const css = (v) => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
  let D = null;            // result.view3d
  let three = null;        // renderer, scene, camera, controls, group
  let mode = "push";       // "push" or "height"

  function ramp(t) { // blue - cyan - green - yellow - red
    const stops = [[0.16, 0.28, 0.75], [0.1, 0.65, 0.85], [0.2, 0.7, 0.35], [0.95, 0.8, 0.15], [0.8, 0.12, 0.1]];
    t = Math.max(0, Math.min(1, t)) * (stops.length - 1);
    const i = Math.min(Math.floor(t), stops.length - 2), f = t - i;
    return stops[i].map((c, k) => c + f * (stops[i + 1][k] - c));
  }

  // half width to full width: y about y_mid, and each row mirrored the same way
  const mirrorRow = (row) => row.slice().reverse().concat(row.slice(1));

  function legend() {
    const lg = $("v3-legend").getContext("2d");
    for (let x = 0; x < 260; x++) {
      const c = ramp(x / 259);
      lg.fillStyle = `rgb(${c.map((v) => Math.round(255 * v)).join(",")})`;
      lg.fillRect(x, 0, 1, 14);
    }
  }

  function setup() {
    const box = $("v3-viewer");
    if (typeof window.THREE === "undefined" || !THREE.OrbitControls) {
      box.insertAdjacentHTML("beforeend", '<p class="nolib">The 3D view needs the three.js library from the internet. '
        + "The figure above has the same numbers.</p>");
      return null;
    }
    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    box.appendChild(renderer.domElement);
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(30, 1, 1, 2000);
    camera.up.set(0, 0, 1);
    const controls = new THREE.OrbitControls(camera, renderer.domElement);
    scene.add(new THREE.HemisphereLight(0xffffff, 0x777777, 0.75));
    const dl = new THREE.DirectionalLight(0xffffff, 0.55); dl.position.set(-60, -120, 200); scene.add(dl);
    const group = new THREE.Group(); scene.add(group);
    const resize = () => {
      const w = box.clientWidth, h = box.clientHeight;
      if (!w || !h) return;
      renderer.setSize(w, h); camera.aspect = w / h; camera.updateProjectionMatrix();
    };
    window.addEventListener("resize", resize);
    new ResizeObserver(resize).observe(box);
    (function loop() {
      if (box.offsetParent !== null) {          // draw only while the panel is on screen
        controls.update();
        renderer.setClearColor(new THREE.Color(css("--surface") || "#191919"));
        renderer.render(scene, camera);
      }
      requestAnimationFrame(loop);
    })();
    return { renderer, scene, camera, controls, group };
  }

  // fixed views: "3d" (oblique), "side" (along the width: the strip over the rollers),
  // "top" (from above: where the wiper pushes)
  function setView(name) {
    if (!three || !D) return;
    const xs = D.xs, xc = 0.5 * (xs[0] + xs[xs.length - 1]), zc = 4;
    const at = { "3d": [xc - 150, -230, 150], side: [xc, -200, zc], top: [xc, -0.01, 330] }[name] || [xc - 150, -230, 150];
    three.controls.target.set(xc, 0, name === "side" ? zc : 0);
    three.camera.position.set(...at);
    three.controls.update();
    document.querySelectorAll("#v3-view button").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.view === name)));
  }

  function clear() {
    const g = three.group;
    while (g.children.length) {
      const c = g.children.pop();
      if (c.geometry) c.geometry.dispose();
      if (c.material) c.material.dispose();
    }
  }

  // the chosen run and direction: {run, job}
  function chosen() {
    const [ri, k] = $("v3-run").value.split("|");
    const run = D.runs[+ri];
    return { run, kind: k, job: run && run.jobs[k] };
  }

  function scale() {
    return Math.round(Math.pow(10, +$("v3-scale").value));
  }

  function draw() {
    if (!three || !D) return;
    const { run, job } = chosen();
    if (!job) return;
    const s = scale();
    const xs = D.xs, yh = D.ys, ym = D.y_mid;
    const ys = yh.slice().reverse().map((y) => 2 * ym - y).concat(yh.slice(1)).map((y) => y - ym);
    const Z = D.z_base.map(mirrorRow), P = job.field.map(mirrorRow);
    const nx = xs.length, ny = ys.length;
    let lo = Infinity, hi = -Infinity;
    for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) {
      const v = mode === "push" ? P[i][j] : Z[i][j];
      lo = Math.min(lo, v); hi = Math.max(hi, v);
    }
    if (mode === "push") lo = 0;
    const span = Math.max(hi - lo, 1e-9);
    clear();

    // the strip: a surface on the output grid; push-down is positive down
    const pos = new Float32Array(nx * ny * 3), col = new Float32Array(nx * ny * 3);
    for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) {
      const n = i * ny + j;
      pos[3 * n] = xs[i]; pos[3 * n + 1] = ys[j]; pos[3 * n + 2] = Z[i][j] - s * P[i][j];
      const c = ramp(((mode === "push" ? P[i][j] : Z[i][j]) - lo) / span);
      col[3 * n] = c[0]; col[3 * n + 1] = c[1]; col[3 * n + 2] = c[2];
    }
    const idx = [];
    for (let i = 0; i < nx - 1; i++) for (let j = 0; j < ny - 1; j++) {
      const a = i * ny + j, b = a + 1, c = a + ny, d = c + 1;
      idx.push(a, c, b, b, c, d);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    g.setAttribute("color", new THREE.BufferAttribute(col, 3));
    g.setIndex(idx);
    g.computeVertexNormals();
    three.group.add(new THREE.Mesh(g, new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide })));

    // the rollers (grey), both halves of the width
    const grey = css("--line") || "#8a8a8a";
    for (const r of D.rollers) {
      const len = r.y[1] - r.y[0], yc = 0.5 * (r.y[0] + r.y[1]) - ym;
      for (const sgn of [1, -1]) {
        const cyl = new THREE.Mesh(new THREE.CylinderGeometry(r.r, r.r, len, 40),
          new THREE.MeshLambertMaterial({ color: grey }));
        cyl.position.set(r.x, sgn * yc, r.z);       // CylinderGeometry runs along y already
        three.group.add(cyl);
      }
    }

    // the base top (z 0), see-through, under the strip outside the carriage
    const bw = ys[ny - 1] - ys[0], bx0 = xs[0], bx1 = 0;
    if (bx1 > bx0) {
      const plane = new THREE.Mesh(new THREE.PlaneGeometry(bx1 - bx0, bw),
        new THREE.MeshBasicMaterial({ color: grey, transparent: true, opacity: 0.18, side: THREE.DoubleSide, depthWrite: false }));
      plane.position.set(0.5 * (bx0 + bx1), 0, 0);
      three.group.add(plane);
    }

    // the wiper line: across the width at the middle of the contact, on the strip
    if (job.x_contact) {
      const xw = 0.5 * (job.x_contact[0] + job.x_contact[1]);
      let i = 0;
      while (i < nx - 2 && xs[i + 1] < xw) i++;
      const f = Math.max(0, Math.min(1, (xw - xs[i]) / (xs[i + 1] - xs[i])));
      const pts = [];
      for (let j = 0; j < ny; j++) {
        const z = (1 - f) * (Z[i][j] - s * P[i][j]) + f * (Z[i + 1][j] - s * P[i + 1][j]);
        pts.push(new THREE.Vector3(xw, ys[j], z + 0.15));
      }
      three.group.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts),
        new THREE.LineBasicMaterial({ color: css("--t1") || "#efefef" })));
    }

    // legend and text
    const unit = (v) => v.toFixed(mode === "push" ? 4 : 2) + " mm";
    $("v3-min").textContent = unit(lo);
    $("v3-max").textContent = unit(hi);
    $("v3-note").textContent = mode === "push"
      ? "Colour: push-down by the wiper (down is positive)."
      : "Colour: height of the laid-in strip above the base top (negative: below it).";
    $("v3-scale-out").textContent = "×" + s;
    $("v3-caption").textContent = `${run.name}, ${job.label}. Largest push-down at the wiper line `
      + `${job.push_max.toFixed(4)} mm (the colour scale runs to the largest value anywhere on the strip), `
      + `drawn ${s} times larger (${(s * job.push_max).toFixed(2)} mm on screen). The laid-in shape over the rollers `
      + "is true to scale. White line: the wiper. Grey: the rollers and the base top.";
  }

  function show(view) {
    D = view || null;
    $("v3").hidden = !D || !D.runs.length;
    if (!D || !D.runs.length) return;
    const sel = $("v3-run");
    sel.innerHTML = "";
    let best = null;
    D.runs.forEach((r, ri) => {
      for (const [k, j] of Object.entries(r.jobs)) {
        const o = new Option(`${r.name}: ${j.label}${k === r.worst ? " (worst)" : ""}`, `${ri}|${k}`);
        sel.add(o);
        if (!best || j.push_max > best.v) best = { v: j.push_max, key: o.value };
      }
    });
    if (best) sel.value = best.key;
    fitScale();
    if (!three) { three = setup(); legend(); }
    setView("3d");
    draw();
  }

  // a factor that draws the largest push-down of the chosen job about 2 mm large
  function fitScale() {
    const { job } = chosen();
    if (!job) return;
    const s = Math.min(1000, Math.max(1, 2 / Math.max(job.push_max, 1e-6)));
    $("v3-scale").value = Math.log10(s).toFixed(2);
  }

  function init() {
    $("v3-run").addEventListener("change", () => { fitScale(); draw(); });
    $("v3-scale").addEventListener("input", draw);
    document.querySelectorAll("#v3-view button").forEach((b) => b.addEventListener("click", () => setView(b.dataset.view)));
    document.querySelectorAll("#v3-mode button").forEach((b) => b.addEventListener("click", () => {
      mode = b.dataset.mode;
      document.querySelectorAll("#v3-mode button").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
      draw();
    }));
  }

  return { init, show };
})();

document.addEventListener("DOMContentLoaded", View3D.init);
