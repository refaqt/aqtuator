# 2026-12-09 — Thicker seal strip: the magnet tracks in a pocket make 0.25 mm possible

**Role(s):** engineering, simulation

## Goal

Niels Bosmans wants a seal strip of 0.2 or 0.25 mm instead of 0.15 mm, so the wiper cannot push it
down so easily. Two problems stop this: a thicker strip touches carriage-top, and a higher pull can
damage the strip at the preload screw holes. His idea: sink the magnet tracks into a pocket in the
base, so the forcer, the middle of carriage-bottom and rollers 2 and 3 go down, and the strip slope
gets lower. Questions: how deep can the pocket be? How far can rollers 2 and 3 move inward? What
else blocks a thicker strip?

## Outcome

- **The pocket can be 3 mm deep.** The base is EN AW-7075-T651 (decided by Niels Bosmans today).
  The floor under the magnet tracks is 9.5 mm. With a 3 mm pocket, the M5 screws keep 5.5 mm of
  thread, which is stronger than the screw for 8.8, 10.9 and 12.9 screws. With 8.8 screws, the
  pocket could go to 5 mm. These are estimates, not a VDI 2230 calculation.
- **A 0.25 mm strip works at today's pull of 270 N**, in one of two layouts:
  - a pocket 2 mm deep, with rollers 2 and 3 each 4 mm further inward (47 % fatigue margin);
  - a pocket 3 mm deep: rollers 2 and 3 and the flat top 3 mm lower, not moved inward (40 % margin).
  A 0.2 mm strip needs a pocket of 1 to 2 mm.
- **No higher pull is needed.** At 270 N the stress at the strip end is 40 % lower with 0.25 mm
  than today. The preload screw and the hole stay as they are.
- **Carriage-top keeps its ceiling.** The arch of the strip over rollers 2 and 3 sets the limit.
- **Rollers 2 and 3 can move about 8 mm inward at most.** The motor cable slot in carriage-bottom
  stops roller 2. Plan for 4 mm.
- **Blocker: the roller bearings.** The NSK F692ZZ has a static rating of 98 N. Each bearing of
  rollers 1 and 4 carries about 95 N today, and 123 to 161 N with a 0.25 mm strip. The rollers
  need a stronger bearing. This also concerns today's design.

## Follow-up: the strip seal page, and two other layouts

- **The strip seal page was right.** Niels Bosmans ran it for 0.25 mm at 270 N in its default
  layout: the arch rose 3.07 mm above rollers 2 and 3 and hit carriage-top. The same solver gives
  the same result. The study's "OK" was for rollers 2 and 3 *3 mm lower* in the pocket layout, not
  for today's height. The earlier wording "rollers where they are" was misleading and is corrected.
  A drawing of six layouts now shows this
  ([`thickness_strip.svg`](../../modules/compact-stage/simulation/results/strip-seal-fit/thickness_strip.svg)).
- **Rollers at today's height, only moved inward, do not work.** The strip touches the ceiling until
  about 18 mm inward. The motor cable slot allows about 8 mm.
- **Rollers outward and down along today's slope, with carriage-bottom kept, do not work.** The strip
  lies on carriage-bottom. A rounded edge (R 40 to 80 mm) and a cut-back lower slope free it, but the
  fatigue margin is below zero for 0.25 mm, and only 13 to 16 % for 0.2 mm.
- So the rollers and the flat top must go down together: the magnet track pocket stays the way.
  A small radius (about 5 mm) on the edge of the flat top is still worth adding.

## Work done

- Added `thickness.mjs` to the case
  [`strip-seal-fit`](../../modules/compact-stage/simulation/cases/strip-seal-design/legacy/strip-seal-fit/README.md): a sweep
  over strip thickness (0.15, 0.2, 0.25 mm), pocket depth (0 to 4 mm) and inward shift of rollers 2
  and 3 (0 to 12 mm), with the solver and the choice rule of the 2026-10-29 study. It reproduces
  today's point (200 to 340 N, 32 % margin at 270 N).
- Added `stator_thread.py`: thread left and thread needed for the M5 magnet track screws.
- Read the room for the rollers and the heights of all parts from the assembly fingerprint.
- Wrote the results into the case README (section "Thicker strip") and the results summary.

## Open questions

- **Base floor bend.** A 6.5 mm floor bends about 3 times more under the 963 N forcer attraction.
  Hand estimate: 54 µm instead of 17 µm, ends clamped. Needs a finite element check against the
  straightness and tilt targets (STG-05, STG-06).
- **Which bearing for the rollers?** It must come from the maker's own table. The roller forces
  come from a model with an estimated magnet bed, so they must be checked too.
- **How much does 0.25 mm really help against the wiper?** Over the open slot, the pull gives most
  of the stiffness. The bending stiffness of the thicker strip must be added to the wiper estimate.
- **Dampers.** Carriage-bottom must keep a wall over the end-stop dampers (top at z 38). They can
  go down with the magnet tracks.
- The magnet track holes in the base CAD are plain 5.5 mm holes; the architecture says threaded M5.

## Next steps

1. Niels Bosmans picks the strip and the layout (pocket 2 mm and 4 mm inward, or pocket 3 mm).
2. Choose a roller bearing with enough static rating, and check the roller forces.
3. Check the base floor with a finite element model.
4. Then change the parameters, the base, carriage-bottom, the strip pocket and the interfaces in
   the CAD and the architecture.

<details>
<summary>Technical notes</summary>

- Heights from `cad/assemblies/compact-stage/compact-stage.fingerprint.json`: floor top z 10, magnet
  tracks z 10 to 19.6, forcer z 20.3 to 44, carriage-bottom top z 51.5, carriage-top ceiling z 53.5.
  The `.FCStd` files are Git LFS pointers in this checkout, so the fingerprints were used.
- Model settings: carriage-top ceiling and both 19.44° slopes kept; `stick23 = 0`; the drop lowers
  `dz` only; the shift adds to `a` and takes 2 × shift off `b`. Pull steps of 20 N.
- Thread shear: ISO 724 M5, shear area at the major diameter, τ = 0.6 Rm, factor 0.75 (both not
  confirmed). Screw strength from ISO 898-1 minimum Rm and As 14.2 mm².
- Floor estimate: beam 150 mm wide, 138 mm span, 963 N at mid-span, E 71 GPa, F L³ / (192 E I).
- `doqs sim list` reports this case as "old" (no `case.toml`); it was extended in its own style.

</details>
