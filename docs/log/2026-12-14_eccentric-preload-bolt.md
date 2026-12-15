# 2026-12-14 — Compact stage: an eccentric bolt sets the seal strip pull

**Role(s):** engineering, cad, purchasing

## What happened

The countersunk preload screw at each end of the seal strip is replaced by an eccentric bolt,
NBK SLEC-M4-B. The base and the strip changed with it. See
[the decision](../decisions/2026-12-14_eccentric-bolt-for-strip-preload.md).

![Section through the preload bolt at the start end of the base](images/2026-12-14-04.png)

- **The bolt** (NBK catalogue page 696): head 7 mm across and 3 mm high, 0.4 mm off the screw
  axis; guide 4.5 mm g7, 5 mm long; M4 thread 7 mm long. It is still a fitting tool: it comes out
  after the end clamps are tight.
- **Base.** The screw axis stays 8.25 mm from each base end. The countersink became:
  - a counterbore 8.4 mm across and 2.89 mm deep (floor at z 37.11),
  - then a guide bore 4.5 mm, 5.5 mm deep (tolerance H8, as NBK asks),
  - then the M4 thread, 15.89 mm below the base top, and the tap drill 2 mm deeper.
  All sizes are parameters in `cad/params/default.csv` (`preload_*`) and are linked in the model.
- **Strip.** The round hole became a slot across the strip. It is 7.4 mm wide along the strip,
  with a straight part 0.8 mm long and round ends (R3.7). Its outer side touches the head.
- **Assembly.** The two countersunk preload screws and their joints are removed. The two bolts
  (`preload_bolt_start`, `preload_bolt_end`) are in, each with a fixed joint from the frame
  `IF_head_bottom` of the bolt to a new base frame, `IF_preload_bolt_start` or
  `IF_preload_bolt_end`. Those frames sit on the screw axis at the head underside at mid-stroke
  (z 37.48), with X across the strip, and are bound to the parameters. The system model has a
  matching port def, `PreloadBoltMountInterface_v1`, and a part `StripPreloadBolt`.
- **Fixes after review.** The base body showed an old state (a middle feature was saved visible,
  the Tip hidden); now only the Tip is visible. The two joints of the middle rollers of
  carriage-top were outside the `Joints` folder; they are moved in. See
  [the mistake note](../mistakes/2026-12-14_model-tree-faults-after-scripted-edits.md).
- **Library.** Our own model of the bolt, drawn from the data sheet, is in stoq
  ([refaqt/stoq#56](https://github.com/refaqt/stoq/pull/56)). The BOM row MEC-005 points at it.
  The stoq submodule points at stoq main with this model.
- **Seal strip tool.** It still models the old countersunk hole, now with a fixed 7.2 mm hole.
  The bolt is added to it later.

### How the head height is set

At mid-stroke the head offset points across the strip. The head then touches the strip 3.5 mm
outside the screw axis, at x 4.75 mm. The strip lies there on the R15 ramp, at about 20°. The
middle of the strip at that point is at z 38.98, and the middle of the head is put at the same
height. The head underside is then at z 37.48.

A quarter turn either way moves the strip end 0.4 mm along the strip, and moves the head
0.175 mm up or down (a quarter of the 0.7 mm pitch). So each bolt gives 0.8 mm of travel, and
the two ends 1.6 mm. The counterbore floor is 0.2 mm below the lowest head position.

### Will the bolt turn back under the pull?

The largest torque that the strip pull can put on the bolt is 270 N × 0.4 mm = 0.11 N·m. Thread
and head friction hold it when the friction coefficient is above about 0.07. Dry steel on steel is
higher than that, but this is an estimate, not a test. Work round mid-stroke (within about ±30°),
where the strip has the least lever arm on the head.

## Other suppliers in Europe

| Supplier | Product | Result |
| --- | --- | --- |
| NBK (Japan), sold in Europe by MISUMI | SLEC-B, M3 to M8, with a guide | **Chosen**, M4 |
| Ganter (Germany) | GN 418.3, eccentric clamping screw | Same M4 head (7 × 3 mm, 0.4 mm), no guide, length 8 mm. Second choice |
| Fabory | — | No eccentric screw found in the web shop |
| norelem | — | The product page gave no answer (404) |
| KIPP | K0031, K0036 | Other kinds of clamp |
| Halder | Eccentric clamps | Other kinds of clamp |

Sources, read on 2026-12-14:
[NBK SLEC-B](https://www.nbk1560.com/products/specialscrew/nedzicom/positioning/SLEC-B/) (catalogue
page 696, from the copy Niels Bosmans sent; the site refuses automated reads),
[MISUMI Europe](https://cz.misumi-ec.com/vona2/detail/221005153919),
[Ganter GN 418.3](https://www.ganternorm.com/en/products/2.3-Tensioning-with-eccentric-cams-and-wedge-clamps/Clamping-levers-with-eccentrical-cam/GN-418.3-Eccentric-Clamping-Screws-Steel-with-Internal-Hexalobular)
and its [data sheet](https://live-katalog.ganternorm.com/pdf/ganter/en/418_3.pdf),
[Fabory search](https://www.fabory.com/en-GB/search?text=eccentric),
[norelem](https://www.norelem.at/en/tensioning-eccentric-bolts),
[Halder](https://www.halder.com/PM/Standard-Parts/Clamping-Elements/Eccentric-Clamping-Elements/Eccentric-Clamps).

Ganter's data sheet gives a useful fitting rule: screw the bolt fully in, turn it back to the mark,
then tighten.

## Checks

- Base: valid single solid, no errors. The new guide sketch has 0 degrees of freedom. Wall from
  the counterbore to the cavity 1.05 mm; guide bore wall 3.01 mm; tap drill wall 3.6 mm.
- Strip: valid solid. The flat sketch is fully constrained. Slot outer side at x 4.72 to 4.78 mm
  from each strip end. The strip middle at x 4.75 is at z 38.90 to 39.07, so it meets the head
  middle (38.98). The slot ends 1.02 mm before the cavity, so the strip still closes it.
- Head room: 0.3 mm to the counterbore wall over a full turn, 0.2 mm to its floor at the lowest
  position, and 0.3 mm to the end clamp bosses.
- Assembly: no errors, no part moved.
- Bolts in the assembly (in FreeCAD 26.3 with a window): the solve returns 0. A bolt moved and
  turned 30° away comes back to x 8.25 / 431.75, y 105, z 37.48, with X along +Y. All other
  94 links keep the placement of the saved file. Head and guide do not touch the base; the only
  overlap is the M4 thread in its tapped hole (24.6 mm³), as for the other screws. The head
  touches the strip slot side (overlap below 0.03 mm³, from the faceted strip). The STEP file
  holds the bolt.
- stoq: `bash doqs.sh check` passed.

## Risks and open points

- **Mark on the slot edge.** The head touches a straight edge. A Hertz estimate gives 3300 to
  4250 MPa contact pressure; the seal strip tool uses a yield strength of 1975 MPa for the strip
  steel. So the edge gets a small local mark at the first pull. Now modelled: see
  [the seal tool log](2026-12-14_seal-tool-eccentric-bolt.md) (the slot stays about 0.04 mm
  longer).
- **The head lifts the strip edge.** The strip slopes 20° at the contact, so the head pushes the
  slot edge up with about 90 N while the clamp is still loose. The end clamp then presses it back.
- The head top stands 0.48 mm above the base top at mid-stroke (0.66 mm at the highest). This is
  fine for a fitting tool; the bolt must be out before the carriage runs.
- The NBK terms for CAD downloads are not found yet (the site refused automated reads).
- Not tested on real parts.
