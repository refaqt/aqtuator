// SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
// SPDX-License-Identifier: GPL-3.0-or-later
//
// 3D view of the seal strip in the carriage. Input: the result field of the model (a
// quarter of the strip: x from in front of the carriage to its middle, y from the middle
// of the stage to the strip edge, z of the top face). The view mirrors it to the whole
// strip under one carriage and draws the eight roller sleeves. Heights are drawn larger
// by a chosen factor. The viewer pattern is the one of the other pages (three.js from a
// pinned CDN address, a note when it is missing).
"use strict";

const View3D = (() => {
  let three = null, last = null;
  const Z0 = 40;                       // base top: heights are drawn from here

  function ramp(t) {                   // blue - cyan - green - yellow - red
    const stops = [[0.16, 0.28, 0.75], [0.1, 0.65, 0.85], [0.2, 0.7, 0.35], [0.95, 0.8, 0.15], [0.8, 0.12, 0.1]];
    t = Math.max(0, Math.min(1, t)) * (stops.length - 1);
    const i = Math.min(Math.floor(t), stops.length - 2), f = t - i;
    return stops[i].map((c, k) => c + f * (stops[i + 1][k] - c));
  }

  function setup(box) {
    if (typeof window.THREE === "undefined" || !THREE.OrbitControls) {
      box.insertAdjacentHTML("beforeend", '<p class="nolib">The 3D view needs the three.js library from the internet. ' +
        "The two charts below show the same shape.</p>");
      return null;
    }
    const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    box.appendChild(renderer.domElement);
    renderer.domElement.setAttribute("role", "img");
    renderer.domElement.setAttribute("aria-label", "3D view of the bent seal strip. Drag to turn, scroll to zoom.");
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(30, 1, 1, 4000);
    camera.up.set(0, 0, 1);
    camera.position.set(-260, -330, 230);
    const controls = new THREE.OrbitControls(camera, renderer.domElement);
    controls.target.set(105, 0, 20);
    scene.add(new THREE.HemisphereLight(0xffffff, 0x777777, 0.8));
    const dl = new THREE.DirectionalLight(0xffffff, 0.5); dl.position.set(-60, -120, 200); scene.add(dl);
    const group = new THREE.Group(); scene.add(group);
    const resize = () => {
      const w = box.clientWidth, h = box.clientHeight;
      if (!w || !h) return;
      renderer.setSize(w, h); camera.aspect = w / h; camera.updateProjectionMatrix();
    };
    window.addEventListener("resize", resize);
    if (window.ResizeObserver) new ResizeObserver(resize).observe(box);
    resize();
    (function loop() {
      if (box.offsetParent !== null) { controls.update(); renderer.render(scene, camera); }
      requestAnimationFrame(loop);
    })();
    return { renderer, scene, camera, controls, group };
  }

  // quarter field -> whole strip under one carriage: mirror about the carriage middle and the stage middle
  function whole(f, xMid) {
    const xs = f.x.concat(f.x.slice(0, -1).reverse().map((x) => 2 * xMid - x));
    const ys = f.y.slice(1).reverse().map((y) => -y).concat(f.y);
    const row = (r) => r.slice(1).reverse().concat(r);
    const grid = (a) => { const h = a.map(row); return h.concat(h.slice(0, -1).reverse()); };
    return { xs, ys, z: grid(f.z), c: f.stress ? grid(f.stress) : null };
  }

  function draw(box, field, inputs, opts) {
    last = [box, field, inputs, opts];
    if (!three) three = setup(box);
    if (!three) return;
    const g = three.group, k = opts.scale, xMid = 105;
    while (g.children.length) { const o = g.children.pop(); if (o.geometry) o.geometry.dispose(); if (o.material) o.material.dispose(); }
    const w = whole(field, xMid), nx = w.xs.length, ny = w.ys.length;
    const byStress = opts.colour === "stress" && w.c;
    const val = byStress ? w.c : w.z;
    let lo = Infinity, hi = -Infinity;
    for (const r of val) for (const v of r) { if (v < lo) lo = v; if (v > hi) hi = v; }
    const pos = new Float32Array(nx * ny * 3), col = new Float32Array(nx * ny * 3), idx = [];
    for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) {
      const n = (i * ny + j) * 3;
      pos[n] = w.xs[i]; pos[n + 1] = w.ys[j]; pos[n + 2] = (w.z[i][j] - Z0) * k;
      const c = ramp((val[i][j] - lo) / Math.max(1e-9, hi - lo));
      col[n] = c[0]; col[n + 1] = c[1]; col[n + 2] = c[2];
    }
    for (let i = 0; i < nx - 1; i++) for (let j = 0; j < ny - 1; j++) {
      const a = i * ny + j, b = a + ny;
      idx.push(a, b, a + 1, b, b + 1, a + 1);
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    geo.setAttribute("color", new THREE.BufferAttribute(col, 3));
    geo.setIndex(idx); geo.computeVertexNormals();
    g.add(new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide })));
    const wire = new THREE.LineSegments(new THREE.WireframeGeometry(geo), new THREE.LineBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.08 }));
    g.add(wire);
    if (opts.rollers) {
      const r = inputs.roller_d / 2, len = inputs.roller_len, yc = inputs.roller_y + len / 2;
      const x2 = 49.0 + inputs.r2_dx, z1 = inputs.r1_bottom + r, z2 = 51.5 - Z0 + inputs.r2_dz - r;
      const places = [[inputs.r1_x, z1, 0x3b4a5a], [x2, z2, 0x8a5a2b], [2 * xMid - x2, z2, 0x8a5a2b], [2 * xMid - inputs.r1_x, z1, 0x3b4a5a]];
      for (const [x, z, colour] of places) for (const s of [-1, 1]) {
        const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, len, 24), new THREE.MeshLambertMaterial({ color: colour }));
        m.scale.set(1, 1, k);            // the cylinder axis is y; its height direction (z of the scene) is stretched as the strip
        m.position.set(x, s * yc, z * k);
        g.add(m);
      }
    }
    return { lo, hi, byStress };
  }

  function legend(canvas) {
    const c = canvas.getContext("2d");
    for (let x = 0; x < canvas.width; x++) {
      const v = ramp(x / (canvas.width - 1));
      c.fillStyle = `rgb(${v.map((q) => Math.round(255 * q)).join(",")})`;
      c.fillRect(x, 0, 1, canvas.height);
    }
  }

  return { draw, legend, ramp, redraw: () => last && draw(...last) };
})();
