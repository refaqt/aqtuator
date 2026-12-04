# 2026-12-03 — Eccentric countersunk insert: it aligns the guide block, but gives no real sideways preload

**Role(s):** engineering, simulation

## What was asked

Niels Bosmans proposed a way to push each QEH15SA guide block against its reference shoulder in
carriage-bottom: an ISO 10642 M4 12.9 countersunk screw in an insert whose 90° countersink is off
centre by e. Does it work with 12.9, for which e? Does the screw or the thread get damaged? Does
the joint creep? Other issues?

## Result

- **It works to bring the shoulder into contact.** At a low screw force, the cone pushes the carriage
  sideways much harder than the friction under it can hold. So the carriage slides until the
  shoulder touches, if e is at least the gap s.
- **It gives no real sideways preload.** The rest, δ = e − s, bends the screw. With the present
  carriage, 12.9 reaches yield at δ ≈ 0.074 mm, with only about 100 N sideways. The finite element
  runs show that this force goes mostly into friction on the block top, not into the shoulder.
- **Window:** choose e just above the largest s. The spread of s must stay below about 0.07 mm
  (9 mm floor under the insert) or 0.035 mm (4 mm floor). With well-oiled screws (µ 0.08) the same
  5 N·m gives 7865 N, and the window falls to 0.015 mm.
- **Damage:** the screw stays elastic in the runs (local plastic strain 0.05 % at δ = 0.025 mm).
  A C45 insert yields locally under the head; a hardened insert does not.
- **Creep and settling:** no creep of the screw. Creep of 7075 under the cone: not confirmed.
  Settling costs about 20 % of the preload (settling values not confirmed).
- **Other issues:** the insert turns with the screw unless it is locked. The block has only 6 mm of
  thread (HIWIN asks for 8 mm). The pocket wall is 10 mm high; HIWIN allows 5.0 mm on the QE15
  reference side.

## What you need to do

- Decide whether a sideways preload is really needed. The clamping friction (about 1 kN per block
  after settling) holds the block; the shoulder is for position.
- If the insert is used: lock it against turning, tighten the eccentric screw first, and control
  the lubrication of the screws.
- Check the pocket wall height against the HIWIN shoulder limit.

## Where

- Case: `modules/compact-stage/simulation/cases/eccentric-insert-preload/` (re-run with
  `bash doqs.sh sim run modules/compact-stage/eccentric-insert-preload`).
- Summary: `modules/compact-stage/simulation/results/eccentric-insert-preload/summary.md`.
- Page: <https://refaqt.github.io/aqtuator/preload/> (live after the merge to `main`).

<details><summary>Technical notes</summary>

- CalculiX 2.24 `*PRE-TENSION SECTION` gave a wrong section force with C3D10 elements (bar test:
  7 MPa instead of 114 MPa, sign wrong). The model now cuts the screw with duplicated nodes and
  `*EQUATION` ties; a force on one reference node is the preload. FE axial force / target: 0.996.
- One run with the old setup also glued carriage and block together, because one Boolean cut on
  all volumes made them share nodes. Each part is now cut on its own.
- Fit: `k_struct` = 24 000 N/mm from the screw shear slope at the 9 mm floor; check on the 4 mm
  floor: FE / hand = 0.96. Finer mesh: screw shear +15 %, thread exit peak +10 %.
- Run time: about 30 min per run on 2 cores; the finer mesh run about 110 min.

</details>
