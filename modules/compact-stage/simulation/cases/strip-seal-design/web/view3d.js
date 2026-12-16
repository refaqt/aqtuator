// SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
// SPDX-License-Identifier: GPL-3.0-or-later
//
// The two 3D views of the page: the seal strip in the carriage (View3D) and the strip end at
// the preload bolt (HoleView). Both use three.js from a pinned CDN address and show a note
// when it is missing.
//
// View3D input: the result field of the model (a quarter of the strip: x from in front of
// the carriage to its middle, y from the middle of the stage to the strip edge, z of the top
// face). The view mirrors it to the whole strip under one carriage and draws the eight roller
// sleeves. The reference line runs along the travel through the middle of the roller sleeves,
// but never below the base top: in front of the carriage the strip on the roller line dips
// into the open slot, and a reference that dipped with it drew the strip edge, which lies on
// the magnet strips, far above the base (screenshot of Niels Bosmans, 2026-12-15).
// The strip is drawn as: the height of the reference line at true scale, plus the height
// relative to the reference line made k times larger. The rollers and the base top are at
// true scale. Where the model holds the strip edge on the magnet strips, the view draws them.
"use strict";

const Viewer = (() => {
  function ramp(t) {                   // blue - cyan - green - yellow - red
    const stops = [[0.16, 0.28, 0.75], [0.1, 0.65, 0.85], [0.2, 0.7, 0.35], [0.95, 0.8, 0.15], [0.8, 0.12, 0.1]];
    t = Math.max(0, Math.min(1, t)) * (stops.length - 1);
    const i = Math.min(Math.floor(t), stops.length - 2), f = t - i;
    return stops[i].map((c, k) => c + f * (stops[i + 1][k] - c));
  }

  function legend(canvas) {
    const c = canvas.getContext("2d");
    for (let x = 0; x < canvas.width; x++) {
      const v = ramp(x / (canvas.width - 1));
      c.fillStyle = `rgb(${v.map((q) => Math.round(255 * q)).join(",")})`;
      c.fillRect(x, 0, 1, canvas.height);
    }
  }

  // one three.js scene in a box; cam: {pos, target, near, far}
  function make(box, label, cam) {
    if (typeof window.THREE === "undefined" || !THREE.OrbitControls) {
      box.insertAdjacentHTML("beforeend", '<p class="nolib">The 3D view needs the three.js library from the internet. ' +
        "The charts below show the same results.</p>");
      return null;
    }
    const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    box.appendChild(renderer.domElement);
    renderer.domElement.setAttribute("role", "img");
    renderer.domElement.setAttribute("aria-label", label);
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(30, 1, cam.near || 1, cam.far || 4000);
    camera.up.set(0, 0, 1);
    camera.position.set(...cam.pos);
    const controls = new THREE.OrbitControls(camera, renderer.domElement);
    controls.target.set(...cam.target);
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

  function clear(g) {
    while (g.children.length) { const o = g.children.pop(); if (o.geometry) o.geometry.dispose(); if (o.material) o.material.dispose(); }
  }

  function surface(pos, col, idx, wire) {
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    geo.setAttribute("color", new THREE.BufferAttribute(col, 3));
    geo.setIndex(idx); geo.computeVertexNormals();
    const out = [new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }))];
    if (wire) out.push(new THREE.LineSegments(new THREE.WireframeGeometry(geo), new THREE.LineBasicMaterial({ color: 0x000000, transparent: true, opacity: wire })));
    return out;
  }

  return { ramp, legend, make, clear, surface };
})();

const View3D = (() => {
  let three = null, last = null;
  const Z0 = 40;                       // base top: heights are drawn from here
  const xMid = 105;

  // height of the quarter field at y = yc for each x (linear between lattice lines)
  function refLine(f, yc) {
    let j = 0;
    while (j < f.y.length - 2 && f.y[j + 1] < yc) j++;
    const s = Math.min(1, Math.max(0, (yc - f.y[j]) / (f.y[j + 1] - f.y[j])));
    return f.z.map((row) => row[j] * (1 - s) + row[j + 1] * s);
  }
  // the reference line of the view: the roller line, but never below the base top
  const reference = (f, inputs) => refLine(f, inputs.roller_y + inputs.roller_len / 2).map((z) => Math.max(z, Z0));

  // value of a field on another lattice (x along, y across), 0 outside
  function sample(src, x, y) {
    const loc = (a, v) => { if (v < a[0] || v > a[a.length - 1]) return null; let i = 0; while (i < a.length - 2 && v > a[i + 1]) i++; return [i, (v - a[i]) / (a[i + 1] - a[i] || 1)]; };
    const lx = loc(src.x, x), ly = loc(src.y, y);
    if (!lx || !ly) return 0;
    const [i, s] = lx, [j, t] = ly, v = src.push;
    return (1 - s) * ((1 - t) * v[i][j] + t * v[i][j + 1]) + s * ((1 - t) * v[i + 1][j] + t * v[i + 1][j + 1]);
  }

  // quarter field -> whole strip under one carriage: mirror about the carriage middle and the stage middle
  function whole(f, vals) {
    const xs = f.x.concat(f.x.slice(0, -1).reverse().map((x) => 2 * xMid - x));
    const ys = f.y.slice(1).reverse().map((y) => -y).concat(f.y);
    const row = (r) => r.slice(1).reverse().concat(r);
    const grid = (a) => { const h = a.map(row); return h.concat(h.slice(0, -1).reverse()); };
    const out = { xs, ys };
    for (const k in vals) out[k] = vals[k] ? grid(vals[k]) : null;
    return out;
  }

  // opts: {k: enlargement of the relative height, colour: rel|height|stress|wiper, rollers, wiper (view data)}
  function draw(box, field, inputs, opts, strip) {
    last = [box, field, inputs, opts, strip];
    if (!three) three = Viewer.make(box, "3D view of the bent seal strip. Drag to turn, scroll to zoom.",
      { pos: [-260, -330, 230], target: [105, 0, 12] });
    if (!three) return null;
    const g = three.group, k = opts.k;
    Viewer.clear(g);
    const yc = inputs.roller_y + inputs.roller_len / 2;
    const ref = reference(field, inputs), roll = refLine(field, yc);
    const rel = field.z.map((row, i) => row.map((z) => z - ref[i]));
    let wip = null;
    if (opts.colour === "wiper" && opts.wiper) wip = field.x.map((x) => field.y.map((y) => sample(opts.wiper, x, y)));
    const w = whole(field, { z: field.z, rel, s: field.stress || null, wip, ref: field.z.map((row, i) => row.map(() => ref[i])) });
    const nx = w.xs.length, ny = w.ys.length;
    const pick = { rel: w.rel, height: w.z, stress: w.s, wiper: w.wip }[opts.colour] || w.rel;
    const val = pick || w.rel;
    let lo = Infinity, hi = -Infinity;
    for (const r of val) for (const v of r) { if (v < lo) lo = v; if (v > hi) hi = v; }
    if (opts.colour === "rel") { const m = Math.max(Math.abs(lo), Math.abs(hi)); lo = -m; hi = m; }   // 0 in the middle of the scale
    const pos = new Float32Array(nx * ny * 3), col = new Float32Array(nx * ny * 3), idx = [];
    for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) {
      const n = (i * ny + j) * 3;
      pos[n] = w.xs[i]; pos[n + 1] = w.ys[j]; pos[n + 2] = (w.ref[i][j] - Z0) + k * w.rel[i][j];
      const c = Viewer.ramp((val[i][j] - lo) / Math.max(1e-9, hi - lo));
      col[n] = c[0]; col[n + 1] = c[1]; col[n + 2] = c[2];
    }
    for (let i = 0; i < nx - 1; i++) for (let j = 0; j < ny - 1; j++) {
      const a = i * ny + j, b = a + ny;
      idx.push(a, b, a + 1, b, b + 1, a + 1);
    }
    for (const o of Viewer.surface(pos, col, idx, 0.06)) g.add(o);
    // the roller line (both sides), on the strip as drawn, a little above it so it stays visible
    const lineMat = new THREE.LineBasicMaterial({ color: 0x111111 });
    const wr = whole(field, { r: field.z.map((row, i) => row.map(() => roll[i])) }).r;
    for (const s of [-1, 1]) {
      const pts = w.xs.map((x, i) => new THREE.Vector3(x, s * yc, w.ref[i][0] - Z0 + k * (wr[i][0] - w.ref[i][0]) + 0.15));
      g.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), lineMat));
    }
    // the magnet strips where the model holds the strip edge: from the end clamp (the view
    // starts 40 mm in front of the carriage) to the carriage end face, at both carriage ends.
    // Drawn through the strip (no depth test): the held edge lies on them.
    const hd = field.hold;
    if (hd && hd.held) {
      const magMat = new THREE.LineBasicMaterial({ color: 0xd61f9e, depthTest: false, transparent: true });
      const x0 = w.xs[0], x1 = hd.x_to, [y0, y1] = hd.magnet_y;
      for (const [a, b] of [[x0, x1], [2 * xMid - x1, 2 * xMid - x0]]) for (const s of [-1, 1]) {
        const pts = [[a, y0], [b, y0], [b, y1], [a, y1], [a, y0]].map(([x, y]) => new THREE.Vector3(x, s * y, 0.05));
        const o = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), magMat);
        o.renderOrder = 10;
        g.add(o);
      }
    }
    if (opts.rollers) {
      const r = inputs.roller_d / 2, len = inputs.roller_len;
      const x2 = 49.0 + inputs.r2_dx, z1 = inputs.r1_bottom + r, z2 = 51.5 - Z0 + inputs.r2_dz - r;
      const places = [[inputs.r1_x, z1, 0x3b4a5a], [x2, z2, 0x8a5a2b], [2 * xMid - x2, z2, 0x8a5a2b], [2 * xMid - inputs.r1_x, z1, 0x3b4a5a]];
      for (const [x, z, colour] of places) for (const s of [-1, 1]) {
        const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, len, 32), new THREE.MeshLambertMaterial({ color: colour, transparent: true, opacity: 0.85 }));
        m.position.set(x, s * yc, z);   // true scale: the cylinder axis is y
        g.add(m);
      }
      // the middle sleeve of rollers 1 and 4, and of rollers 2 and 3
      const mids = (inputs.r1_middle ? [places[0], places[3]] : []).concat(inputs.r2_middle ? [places[1], places[2]] : []);
      for (const [x, z, colour] of mids) {
        const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, len, 32), new THREE.MeshLambertMaterial({ color: colour, transparent: true, opacity: 0.85 }));
        m.position.set(x, 0, z);
        g.add(m);
      }
    }
    // the place of the highest stress (and its mirror images)
    if (strip && strip.stress_peak_at) {
      const [xp, yp] = strip.stress_peak_at, ya = yp - xMid;
      let i = 0; while (i < field.x.length - 2 && field.x[i + 1] < xp) i++;
      let j = 0; while (j < field.y.length - 2 && field.y[j + 1] < ya) j++;
      const zp = ref[i] - Z0 + k * rel[i][j] + 0.4;
      for (const [sx, sy] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) {
        const m = new THREE.Mesh(new THREE.SphereGeometry(0.9, 16, 12), new THREE.MeshBasicMaterial({ color: 0xd0021b }));
        m.position.set(sx > 0 ? xp : 2 * xMid - xp, sy * ya, zp);
        g.add(m);
      }
    }
    return { lo, hi, colour: pick ? opts.colour : "rel" };
  }

  return { draw, legend: Viewer.legend, ramp: Viewer.ramp, refLine, reference, redraw: () => last && draw(...last) };
})();

// The strip end at the preload screw: the outer faces of the 3D model near the hole (half
// model; mirrored here about the pull line), the screw cone as a ghost, and the edges of
// the base under the strip (countersink and cavity) as lines.
const HoleView = (() => {
  let three = null, last = null, aimed = null;

  // The strip end round the slot of the eccentric preload bolt (screw3d.py view_data): the
  // whole crop, no mirroring. opts: {state: "load"|"unload", colour: "vm"|"peeq", k: deformation
  // drawn k times larger}
  function draw(box, v, opts) {
    last = [box, v, opts];
    const t = v.target, cam = { pos: [t[0] - 14, t[1] - 22, t[2] + 17], target: t, near: 0.05, far: 400 };
    if (!three) three = Viewer.make(box, "3D view of the strip end at the eccentric preload bolt. Drag to turn, scroll to zoom.", cam);
    if (!three) return null;
    // aim at the contact once per new result (a new design can move it); keep the user's view otherwise
    const key = t.join(",");
    if (aimed !== key) {
      three.camera.position.set(...cam.pos); three.controls.target.set(...t); three.controls.update();
      aimed = key;
    }
    const g = three.group;
    Viewer.clear(g);
    const U = opts.state === "unload" ? v.u_unload : v.u_load;
    const val = opts.colour === "peeq" ? v.peeq.map((q) => 100 * q) : v.vm;
    let lo = 0, hi = -Infinity;
    for (const q of val) if (q > hi) hi = q;
    const n = v.xyz.length;
    const pos = new Float32Array(n * 3), col = new Float32Array(n * 3), idx = [];
    for (let i = 0; i < n; i++) {
      const p = v.xyz[i], u = U[i];
      for (let j = 0; j < 3; j++) pos[3 * i + j] = p[j] + opts.k * u[j];
      const c = Viewer.ramp((val[i] - lo) / Math.max(1e-9, hi - lo));
      col[3 * i] = c[0]; col[3 * i + 1] = c[1]; col[3 * i + 2] = c[2];
    }
    for (const q of v.quads) idx.push(q[0], q[1], q[2], q[0], q[2], q[3]);
    for (const o of Viewer.surface(pos, col, idx, 0.12)) g.add(o);
    // the bolt head: an upright cylinder, see-through
    const h = v.head;
    const head = new THREE.Mesh(new THREE.CylinderGeometry(h.r, h.r, h.z1 - h.z0, 64, 1, false),
      new THREE.MeshLambertMaterial({ color: 0x6b7a88, transparent: true, opacity: 0.3, side: THREE.DoubleSide, depthWrite: false }));
    head.rotation.x = Math.PI / 2;                    // three.js cylinders stand on y; ours on z
    head.position.set(h.x, h.y, (h.z0 + h.z1) / 2);
    g.add(head);
    // the screw axis, and the base edges under the strip
    // the base edges lie under the strip: drawn through it (no depth test), so they show where
    // the strip has no support from below
    const line = (pts, colour, through) => {
      const o = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts.map((q) => new THREE.Vector3(...q))),
        new THREE.LineBasicMaterial({ color: colour, depthTest: !through, transparent: through }));
      if (through) o.renderOrder = 10;
      g.add(o);
    };
    line([[h.axis_x, 0, h.z0 - 1], [h.axis_x, 0, h.z1 + 1]], 0x6b7a88, false);
    line(v.support.cbore, 0x8a5a2b, true);
    line(v.support.cavity, 0x8a5a2b, true);
    return { lo, hi };
  }

  return { draw, redraw: () => last && draw(...last) };
})();
