# eccentric-insert-preload — result

<!-- Write the parts below. doqs sim run keeps them, and rewrites only the generated block. -->

## Question

How do we fix the guide rails and blocks sideways, so they do not micro-slip under vibration?
The design (2026-12-07): the reference rail (the rail away from the cables) rests on a 3 mm
shoulder in the base along its full length. DIN 7 pins, Ø3 × 8 mm, push the rails, one at each
rail screw (60 mm pitch). The 90° cone of an ISO 10642 M4 12.9 countersunk screw pushes each pin.
The second rail gets pins on both sides at the same torque. The guide blocks keep their reference
shoulders in carriage-bottom. Which force does one pin put on a rail? Does this stop micro-slip
when the load pulls the carriage away from the reference shoulder? It checks STG-13
(LateralLoad, 500 N).

Results page: <https://refaqt.github.io/aqtuator/preload/> (live after the merge to `main`).

## Rail pins: method

- **Hand model** (`rail_pin.py`, plain Python, inputs in `[settings.rail_pin]` of `case.toml`).
  Preload from torque with the VDI 2230 formula. Side force from the 45° cone,
  H = V (1 − µ) / (1 + µ). Screw stress from axial force, bending and torsion. Hertz contact of
  the pin on the rail, on the 7075 floor and on the head cone (first yield from Johnson,
  Contact Mechanics).
- **Two layouts.** A: the head stands on the floor and touches only the pin. B (THK needle roller
  layout): the head sits in a countersink in the base and presses the pin and the countersink
  wall, so the side forces on the head cancel.
- **Fit** with the THK SSR15X rail and SSR15XV block (since 2026-12-08; THK 515-3E A1-113,
  A1-543): rail flat side 0.85–4.38 mm above the floor, block underside 4.5 mm above the floor,
  11.5 mm free to the base wall on the outer side of the second rail. Rail screws M4 at
  2.06 N·m (THK B1-103, aluminium base).
- **Micro-slip:** 500 N sideways in each direction. The block whose shoulder is not loaded carries
  250 N by friction; its two ISO 4762 M4 screws at 5 N·m grip 1375 N after settling
  (the HIWIN block values: the THK block screw values are not checked yet).
- No finite element run of layout B yet. That is the next check.

## Rail pins: result

Run of 2026-12-07 with M4 screws and DIN 7 pins (Ø3 × 8 mm). The M5 screw of the first run does
not fit: its countersink cuts 1.4 mm into the base wall at the second rail.

- **One pin pushes the rail with about 273 N** (M4, layout B, 0.75 N·m, µ 0.125; 229 N if the
  pin also slides on the floor). The screw force is 777 N; the screw is at 14 % of yield and
  yields only at about 5.3 N·m.
- **Design torque 0.75 N·m.** The pin starts to dent the 7075 floor at 0.83 N·m (95 % at
  0.75 N·m). The shorter pin (8 mm instead of 10 mm) lowers this limit.
- **The DIN 7 pin itself dents.** A DIN 7 (ISO 2338) pin is not hardened. With an estimated
  Rp0.2 of 300 MPa (not confirmed), the line contact on the rail reaches first yield at
  0.22 N·m (183 % at 0.75 N·m), and the point contact on the head cone at any force. A hardened
  ISO 8734 pin of the same size would stay below yield on the rail (about 50 %). The criterion for
  this fails on purpose until the pin is chosen.
- **M4 fits:** the head is 1.0 mm under the THK blocks; the screw axis is 6.1 mm from the rail side
  and the countersink (Ø9.16 mm at the land top) ends 0.8 mm before the base wall.
- **Layout A does not work:** the screw yields at 0.68 N·m.
- **The pin holds:** about 860 N before the rail pushes it back up the cone (µ 0.16), 6.9 times
  the 125 N needed per pin.
- **Equal torque on both sides of the second rail:** the two pin forces can differ by 235 N. One
  M4 rail screw at the THK torque of 2.06 N·m grips 354 N (858 N at the HIWIN 5 N·m of the first
  run), so the rail still does not shift after it is lined up (ratio 0.67).
- **Micro-slip is stopped.** Every path from the carriage to the base is a contact. The only
  friction joint is the block on the unloaded side: slip safety 5.5.
- **The head cone is a point contact** and dents at any useful force. Tighten each screw twice.

**Not confirmed:** Rp0.2 of the 40 mm 7075 base plate (470 MPa used), the strength of the DIN 7
pin (300 MPa used), the hardness of the rail side, and the VDI 2230 slip factor of 1.8 for
alternating load. The case shows "stale" in `doqs check`: the full run needs the finite element
results in `work/`, which are not in Git.

## Older concept: eccentric insert (not feasible)

Result of 2026-12-03: it lines up the block, but it gives no real preload against the
shoulder. Kept for reference.

### Question

Can an ISO 10642 M4 12.9 countersunk screw, in an insert with an off-centre (eccentric) 90°
countersink, push a QEH15SA guide block against the reference shoulder of carriage-bottom? For
which offset? Do the screw, the head, the block thread or the parts get damaged, and does the
joint creep or settle? It checks the block joint for STG-13 (LateralLoad).

Results page: <https://refaqt.github.io/aqtuator/preload/> (live after the merge to `main`).

### Method

- **Hand model** (`model.py`): preload from 5.0 N·m with the VDI 2230 formula, the head friction
  on the 90° cone. The screw is a beam clamped 2 mm below the block top. The head tilts in the
  cone, so the screw acts as a cantilever (3 E I / L³), in series with 24 000 N/mm for the rest of
  the joint. Combined stress with the full tightening torsion. Sweep of δ = e − s from 0 to
  0.1 mm, and of the floor under the insert from 1 to 15 mm.
- **Finite element model** (`fea.py`): Gmsh and CalculiX 2.24, half model, 10-node tetrahedra,
  about 32 000 nodes. Contact with friction 0.125 at the head, the block top and the block side.
  Elastic-plastic screw, carriage and insert. The thread is bonded to the block. The screw is cut
  in the shank and the two faces are tied by equations; a force on one extra node is the preload.
  (The CalculiX pre-tension section gave a wrong force with these elements: 7 MPa instead of
  114 MPa on a test bar.) The shoulder touches at the start, so δ = e. Eight runs, see the table.
- **Fit and check:** `k_struct` comes from the slope of the screw shear at the 9 mm floor (e = 0
  to 0.05 mm). The 4 mm floor run then checks the hand model: FE / hand = 0.96.

| Run (floor 9 mm unless noted) | Axial, N | Screw shear, N | Shoulder, N | Screw plastic strain |
| --- | ---: | ---: | ---: | ---: |
| Hardened insert, e = 0 | 5354 | 13 | 202 | 0.01 % |
| Hardened, e = 0.010 mm | 5352 | 24 | 202 | 0.02 % |
| Hardened, e = 0.025 mm | 5351 | 43 | 203 | 0.05 % |
| Hardened, e = 0.050 mm | 5351 | 81 | 212 | 0.12 % |
| C45+N insert, e = 0.025 mm | 5351 | 43 | 203 | 0.05 % (insert 0.14 %) |
| No insert (cone in 7075), e = 0.025 mm | 5351 | 45 | 244 | 0.05 % |
| Hardened, e = 0.025 mm, floor 4 mm | 5353 | 108 | 96 | 0.16 % |
| Hardened, e = 0.025 mm, finer mesh | 5361 | 49 | 201 | 0.11 % |

Target preload: 5375 N. The plastic strains are local peaks at the thread exit or at the edge of
the head contact, not across the section.

### Result

- **It works as a way to bring the shoulder into contact.** At a low screw force, the cone pushes
  the carriage sideways with up to about 0.78 times the screw force. The friction under the
  carriage holds only 0.125 times it. So the carriage slides until the shoulder touches, if e ≥ s.
- **It gives no real sideways preload.** After contact, the rest δ = e − s bends the screw. With the
  present carriage (9 mm floor under the insert), 12.9 reaches yield at δ ≈ 0.074 mm, with only
  about 100 N sideways. The FE runs show that this force goes mostly into friction on the block top,
  not into the shoulder. The shoulder force (about 200 N) is the same with e = 0: the clamping
  causes it.
- **Window for e:** choose e just above the largest s. Keep the spread of s below about 0.07 mm at
  a 9 mm floor, 0.035 mm at a 4 mm floor. Friction matters a lot: at µ 0.08 the same torque gives
  7865 N and the window falls to 0.015 mm.
- **Damage:** the screw stays elastic at δ = 0.025 mm (plastic strain 0.05 %, local). The head
  load is 63 % of the ISO 10642 breaking load (8560 N). A C45 insert yields locally at the head
  contact; a hardened insert or a cone straight in 7075 does not.
- **Creep and settling:** the screw does not creep at room temperature. Creep of 7075 under the
  cone: not confirmed. Settling costs about 1070 N of preload (20 %), with settling values from a
  secondary source (not confirmed).
- **Other issues:** the insert turns with the screw (torque ratio 1.09) unless it is locked. The
  block has 6 mm of thread; HIWIN asks for 8 mm. The pocket wall is 10 mm high; HIWIN allows
  5.0 mm on the QE15 reference side.

**Not checked:** fatigue under milling vibration, the real thread and the strength of the block
material, machining tolerances (s is an input), and the sliding phase itself. The split of the
screw shear between shoulder and friction depends on the stick stiffness of the friction model
(a numerical setting). The finer mesh changes the screw shear by 15 % and the peak stress at the
thread exit by 10 %.

<!-- sim-results:start (generated by doqs sim run) -->

Run: 2026-12-03T20:18:49Z, stage `all`, model `default`, commit `088b73f3bc`.

| Criterion | Result | Limit | Requirement | Pass |
| --------- | ------ | ----- | ----------- | ---- |
| Screw stays elastic at 0.025 mm (FE, hardened insert) | 0.000451 | max 0.002 | STG-13 | yes |
| Analytical delta window with 12.9 below yield (current 13 mm carriage) | 0.0742 | min 0.02 | STG-13 | yes |
| Analytical and FE sideways force agree | 0.9626 | min 0.8, max 1.25 |  | yes |

<!-- sim-results:end -->
