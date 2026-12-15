# 2026-12-15 — New base frames outside the Part, and four sliders on one carriage

## What happened

Niels Bosmans opened the compact-stage assembly in FreeCAD 26.3 and found two faults:

- **The two preload bolt joints were broken.** `Joint_preload_bolt_start` and
  `Joint_preload_bolt_end` said "The property Reference1 … is bad", and the joint editor stopped
  with `'NoneType' object has no attribute 'Label'`. Their base frames, `IF_preload_bolt_start`
  (`Frame019`) and `IF_preload_bolt_end` (`Frame020`), were added on 2026-12-14
  (commit `6ed159e`) at the top of the base document, not inside its Part container.
- **The assembly was over-constrained.** Each of the four guide blocks had a Slider joint on its
  rail and a Fixed joint to the carriage. FreeCAD marked `Joint`, `Joint008` and
  `Joint013`–`Joint016` as redundant and conflicting.

## Why it went wrong

- The assembly links the base through its Part (`base#Part`). A joint reference such as
  `Frame020.XY_Plane022.` is looked up inside that Part. A frame outside the Part is not found.
- When FreeCAD opens a part only because an assembly links it, it loads the document partly: only
  the Part and what the Part needs. So the frames outside the Part were not even in memory. The
  window showed `base` with 217 objects, the file had 233.
- The check of 2026-12-14 ("the solve returns 0") ran in a session where `base` was fully open,
  so the references still worked there. `doqs check` only tests that the frame exists in the file
  with an `IF_` label, not that the linked Part holds it.
- `solve()` returns 0 for consistent redundant joints. The redundancy shows only in the window
  (Assembly, Select Redundant Constraints), so no script saw it.
- One carriage on four blocks needs one Slider. The other three Sliders close loops through the
  carriage and the two rails.

Fix: both frames moved into the Part (no move: the Part placement is zero); Sliders `Joint009`,
`Joint010` and `Joint012` removed. `Joint011` (block on the reference rail) and the four Fixed
joints stay. No part moved; the carriage still slides along the rails only.

## Prevention rule

**A frame lives inside the Part, every joint reference resolves, and the assembly has no
redundant joints.** Create frames with `frame()` from `cad_build` or `part.addObject(...)`, then
check `frame.getParentGeoFeatureGroup().Name == "Part"`. Test an assembly in a fresh window that
opens only the assembly file (so linked parts load partly): `UtilsAssembly.getObject(ref)` is not
`None` for every reference, and Assembly, Select Redundant Constraints selects nothing. A body
that moves gets one motion joint; other guide blocks are only fixed to it.

## Related

- [Two model-tree faults after scripted edits](2026-12-14_model-tree-faults-after-scripted-edits.md)
- `docs/log/2026-12-14_eccentric-preload-bolt.md`
