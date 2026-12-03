// SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
// SPDX-License-Identifier: GPL-3.0-or-later
//
// Analytical model of the eccentric countersunk insert joint. The same formulas
// as modules/compact-stage/simulation/cases/eccentric-insert-preload/model.py.
// check_data.mjs runs both on the same inputs and compares them.
// Units: N, mm, MPa, N*mm.
(function (root) {
  "use strict";
  const S45 = Math.sin(Math.PI / 4);

  function derive(p) {
    const q = Object.assign({}, p);
    const coneDepth = (q.cs_d - q.hole_d) / 2;
    const underCone = q.insert_h - coneDepth;
    q.clamp_len = q.floor + underCone + coneDepth / 2;
    q.l_bend = q.floor + underCone + coneDepth / 2 + q.thread_clamp_depth;
    q.torque_nmm = q.torque_nm * 1000;
    return q;
  }

  function tightening(p, muG, muK) {
    const dW = Math.min(p.dk, p.cs_d);
    const rM = (dW + p.hole_d) / 4;
    const thread = 0.16 * p.pitch + 0.58 * p.d2 * muG;
    const head = rM * muK / S45;
    const fV = p.torque_nmm / (thread + head);
    return { fV, mG: fV * thread, mK: fV * head, rM, dW };
  }

  function evaluate(p, delta, mu) {
    const muG = mu == null ? p.mu_g : mu;
    const muK = mu == null ? p.mu_k : mu;
    const t = tightening(p, muG, muK);
    const ds = p.d_s;
    const aS = Math.PI * ds * ds / 4;
    const iS = Math.PI * Math.pow(ds, 4) / 64;
    const wB = Math.PI * Math.pow(ds, 3) / 32;
    const wT = Math.PI * Math.pow(ds, 3) / 16;
    const eS = p.e_steel;
    const lB = p.l_bend;
    const guided = (p.head_end || "free") === "guided";
    const kScrew = (guided ? 12 : 3) * eS * iS / Math.pow(lB, 3);
    const kEff = 1 / (1 / kScrew + 1 / p.k_struct);
    const d = Math.max(delta, 0);
    let fLat = kEff * d;
    const wedge = t.fV * (1 - muK) / (1 + muK);
    const seated = fLat <= wedge;
    fLat = Math.min(fLat, wedge);
    const uScrew = fLat / kScrew;
    const mB = fLat * lB / (guided ? 2 : 1);
    const sigAx = t.fV / aS;
    const sigB = mB / wB;
    const tau = t.mG / wT;
    const rp = p.rp02_screw;
    const redTight = Math.sqrt(Math.pow(sigAx + sigB, 2) + 3 * tau * tau);
    const redServ = Math.sqrt(Math.pow(sigAx + sigB, 2) + 3 * Math.pow(0.5 * tau, 2));
    const aCone = Math.PI / 4 * (t.dW * t.dW - p.hole_d * p.hole_d);
    const rFloor = (p.insert_d + p.hole_d) / 4;
    const aStrip = Math.PI * p.d * p.engage * p.strip_factor;
    const fZ = p.f_z_um / 1000;
    const lK = p.clamp_len;
    const dScrew = (lK + 0.5 * p.d + 0.4 * p.d) / (eS * aS);
    const dOut = t.dW + lK * 0.6;
    const aSub = Math.PI / 4 * (dOut * dOut - p.hole_d * p.hole_d);
    const dPart = lK / (p.e_carriage * aSub);
    const lossAx = fZ / (dScrew + dPart);
    const fHead = p.f_z_head_um / 1000;
    const lossLat = d > 0 ? Math.min(fLat, kEff * fHead / S45) : 0;
    return {
      delta_mm: delta,
      preload_n: t.fV,
      thread_torque_nmm: t.mG,
      head_torque_nmm: t.mK,
      k_screw_n_per_mm: kScrew,
      k_eff_n_per_mm: kEff,
      lateral_n: fLat,
      seated,
      wedge_limit_n: wedge,
      head_offset_mm: uScrew,
      sigma_axial_mpa: sigAx,
      sigma_bending_mpa: sigB,
      tau_mpa: tau,
      sigma_red_tightening_mpa: redTight,
      sigma_red_service_mpa: redServ,
      util_tightening: redTight / rp,
      util_service: redServ / rp,
      p_cone_mpa: t.fV / aCone,
      insert_turn_ratio: t.mK / (muK * t.fV * rFloor),
      p_bore_mpa: fLat / (p.insert_d * p.insert_h),
      hole_gap_mm: (p.hole_d - p.d) / 2 - (delta + p.s) + uScrew,
      tau_strip_preload_mpa: t.fV / aStrip,
      tau_strip_break_mpa: p.f_break_10642 / aStrip,
      preload_loss_n: lossAx,
      lateral_loss_n: lossLat,
      lateral_after_settling_n: Math.max(fLat - lossLat, 0),
      slip_capacity_n: p.mu_t * (t.fV - lossAx) * p.screws_per_block,
    };
  }

  function deltaLimit(p, key, limit, mu) {
    key = key || "util_tightening";
    limit = limit == null ? 1 : limit;
    let lo = 0, hi = 1;
    if (evaluate(p, 0, mu)[key] > limit) return 0;
    for (let i = 0; i < 60; i++) {
      const mid = (lo + hi) / 2;
      if (evaluate(p, mid, mu)[key] <= limit) lo = mid; else hi = mid;
    }
    return lo;
  }

  root.PreloadModel = { derive, tightening, evaluate, deltaLimit };
})(typeof window !== "undefined" ? window : globalThis);
