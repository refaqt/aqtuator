// SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
// SPDX-License-Identifier: GPL-3.0-or-later
// Rail pin part of the preload page. Reads window.PIN_DATA (pin_data.js,
// made by rail_pin.py) and fills the tiles and tables of #pins.
(() => {
  const D = window.PIN_DATA;
  const $ = (id) => document.getElementById(id);
  if (!D) {
    $("pin-tiles").textContent = "The data file pin_data.js did not load.";
    return;
  }
  const R = D.result, V = D.values, S = R.settings, sys = R.system;
  const scr = R.chosen_screw;
  const A = R.layouts[scr + "-A"], B = R.layouts[scr + "-B"];
  const f0 = (x) => Math.round(x).toLocaleString("en-GB");
  const f1 = (x) => x.toFixed(1);
  const f2 = (x) => x.toFixed(2);
  const pc = (x) => Math.round(100 * x) + " %";
  const esc = (t) => String(t).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const cls = (u, warnAt = 0.8) => (u > 1 ? "bad" : u > warnAt ? "warn" : "ok");

  const tiles = [
    { name: `Force on the rail, layout B, ${scr}, ${S.torque_design_nm} N·m`, val: f0(B.design.rail_force_n) + " N",
      verdict: "per pin", c: "ok", lim: `Screw force ${f0(B.design.preload_n)} N. Upper value; ${f0(B.design.rail_force_low_n)} N if the pin also slides on the floor.` },
    { name: "Screw, layout B", val: pc(B.design.util_screw) + " of yield", c: cls(B.design.util_screw),
      verdict: "stays straight", lim: `Yield only at ${f1(B.torque_limits_nm.util_screw)} N·m. Limit: Rp0.2 1100 MPa, ISO 898-1.` },
    { name: "Screw, layout A (head on the pin only)", val: pc(A.design.util_screw) + " of yield", c: cls(A.design.util_screw, 0.6),
      verdict: "bends", lim: `Yields at ${f2(A.torque_limits_nm.util_screw)} N·m: the pin pushes the head ${f1(A.geometry.rho_p)} mm off the axis.` },
    { name: "Pin on the 7075 floor, layout B", val: pc(B.design.util_floor) + " of first yield", c: cls(B.design.util_floor),
      verdict: "sets the torque", lim: `First yield at ${f2(B.torque_limits_nm.util_floor)} N·m. Limit 1.67 × Rp0.2 (Johnson); Rp0.2 of the 40 mm base plate not confirmed.` },
    { name: "The pin itself on the rail, layout B", val: pc(B.design.util_pin_rail) + " of first yield", c: cls(B.design.util_pin_rail),
      verdict: B.design.util_pin_rail > 1 ? "the DIN 7 pin dents" : "holds", lim: `First yield at ${f2(B.torque_limits_nm.util_pin_rail)} N·m. DIN 7 pins are not hardened: Rp0.2 ${S.rp02_pin} MPa estimated, not confirmed. A hardened ISO 8734 pin would hold.` },
    { name: `Head under the blocks, ${scr}`, val: f1(B.geometry.block_clearance) + " mm", c: B.geometry.block_clearance >= 0.3 ? "ok" : "bad",
      verdict: `${scr} fits`, lim: "Head top flush with the base land, block underside 4 mm above the floor." },
    { name: "One pin holds, before the rail pushes it back", val: f0(sys.hold_high_friction_case_n) + " N", c: V.pin_hold_to_need >= 1 ? "ok" : "bad",
      verdict: `${f1(V.pin_hold_to_need)} × the need`, lim: `Need ${f0(sys.pin_load_needed_n)} N per pin: 250 N per block shared by 2 pins. Friction 0.16.` },
    { name: "Equal torque on both sides of the second rail", val: f0(sys.pair_difference_n) + " N", c: V.pin_pair_difference_to_rail_grip <= 1 ? "ok" : "bad",
      verdict: "rail does not shift", lim: `Largest difference of the two pin forces (friction 0.08 against 0.16). One M4 rail screw grips ${f0(sys.rail_screw_grip_n)} N.` },
    { name: "Guide block joints: slip safety", val: f1(sys.block_slip_safety), c: sys.block_slip_safety >= sys.vdi_slip_factor ? "warn" : "bad",
      verdict: "no slip", lim: `${f0(sys.block_grip_n)} N grip against 250 N per block. VDI 2230 asks about ${sys.vdi_slip_factor} for alternating load: not confirmed.` },
  ];
  $("pin-tiles").innerHTML = tiles.map((t) => `<div class="tile ${t.c}"><div class="name">${esc(t.name)}</div>` +
    `<div class="val">${esc(t.val)}</div><div class="verdict">${esc(t.verdict)}</div><div class="lim">${esc(t.lim)}</div></div>`).join("");

  // Force against torque, both layouts, friction 0.125 and the spread.
  const mu = String(S.mu), lo = String(S.mu_spread[0]), hi = String(S.mu_spread[1]);
  const head = `<thead><tr><th class="num">Torque, N·m</th><th class="num">A: rail force, N</th><th class="num">A: screw</th>` +
    `<th class="num">B: rail force, N</th><th class="num">B: rail force, friction ${hi} to ${lo}, N</th><th class="num">B: screw</th><th class="num">B: pin on floor</th></tr></thead>`;
  const rows = S.torques_nm.map((t, i) => {
    const a = A.sweep[mu][i], b = B.sweep[mu][i];
    const bl = B.sweep[hi][i], bh = B.sweep[lo][i];
    const u = (x) => `<td class="num" style="color:var(--${x > 1 ? "bad" : "ink"})">${pc(x)}</td>`;
    return `<tr><td class="num">${t}</td><td class="num">${f0(a.rail_force_n)}</td>${u(a.util_screw)}` +
      `<td class="num">${f0(b.rail_force_n)}</td><td class="num">${f0(bl.rail_force_n)} to ${f0(bh.rail_force_n)}</td>${u(b.util_screw)}${u(b.util_floor)}</tr>`;
  }).join("");
  $("pin-torque-table").innerHTML = head + "<tbody>" + rows + "</tbody>";

  // Fit of the head for both screw sizes.
  const fit = Object.values(R.layouts).map((L) => {
    const g = L.geometry;
    const yes = (b) => (b ? "yes" : "<b style=\"color:var(--bad)\">no</b>");
    return `<tr><td>${esc(L.screw)}, layout ${esc(L.layout)}</td><td class="num">${f2(g.z_top)}</td><td class="num">${f2(g.block_clearance)}</td>` +
      `<td class="num">${f2(g.head_edge_y)}</td><td>${yes(g.contact_on_cone)}</td><td>${yes(g.fits_outer_side)}</td></tr>`;
  }).join("");
  $("pin-fit-table").innerHTML = `<thead><tr><th>Screw and layout</th><th class="num">Head top above floor, mm</th><th class="num">Clearance to block, mm</th>` +
    `<th class="num">Head edge from rail, mm</th><th>Pin touches the cone</th><th>Clears the base wall (outer side)</th></tr></thead><tbody>${fit}</tbody>`;
})();
