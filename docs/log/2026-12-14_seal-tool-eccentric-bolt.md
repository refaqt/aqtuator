# 2026-12-14 — Seal strip tool: the eccentric preload bolt replaces the countersunk screw

**Role(s):** engineering, simulation

## What happened

The seal strip tool now checks the eccentric preload bolt (NBK SLEC-M4-B) that the CAD has used
since [this morning](2026-12-14_eccentric-preload-bolt.md). The old countersunk screw model is
gone. The 3D view of the stress and the deformation is now visible on the PC page and on the
GitHub Pages site.

![The strip end at the bolt head, 3D model, under load](images/2026-12-14-05.png)

- **3D model** (`screw3d.py`). The strip end is a solid sheet on the R15 ramp, as in the CAD. It
  slopes about 20° at the head. The slot is the CAD stadium (7.4 mm along the strip). The head is
  a rigid upright cylinder. A new input, `bolt_turn`, places it. The default is 90°, the end of
  the stroke, where the strip is pulled furthest.
- **Sheet model in 2D** (`screw_fe.py`). The head is a steel disk against the straight side of
  the slot. Without yield, its peak contact pressure is 0.96 times the Hertz formula for a
  cylinder on a flat edge. The check needs 0.9 to 1.1.
- **Web page.** It cannot run the 3D model. It shows one stored run of the default design and
  says so. When the inputs differ from that run, it says that the 3D numbers are not for them.

## Result for the default design

270 N pull, 0.25 mm strip, bolt at 90°:

| Result | Under load | After unloading |
| --- | --- | --- |
| Slot longer | 68 µm | 42 µm |
| Slot edge at the head lifted | 23 µm | 17 µm |
| Largest plastic strain | | 60 % (at the lower corner) |

The upright head touches only the lower corner of the sloping slot side, over 1.1 mm. That
corner yields: the head presses a mark into it. After the first pull the strip slackens by about
0.04 mm at each end. **Set the bolt again after the first pull.**

## Checks

- **Mesh.** With a contact mesh twice as coarse (0.06 mm instead of 0.03 mm), the slot growth,
  the lift and the contact length change by less than 2 %. The largest plastic strain is 55 %
  instead of 60 %. That number sits at a sharp corner against a rigid head, so it depends on the
  mesh. Use the slot growth and the lift, not the peak strain.
- **Hertz.** See above: ratio 0.96.
- **Pages.** Screenshots of both pages show the view (a pixel test of the 3D canvas: about 200
  colours, not one plain colour). The page checks (`web/check_model.mjs`) now also check the
  stored 3D run.
- **Sheet model grid** (24 runs, 0.15 to 0.30 mm, 70 to 430 N): the permanent strain grows with
  the pull and falls with the thickness. At 270 N: 7.2 % for 0.15 mm, 1.3 % for 0.25 mm, 0.5 % for
  0.30 mm. At 70 N no thickness yields; at 110 N only 0.15 mm does.

## Why the view was missing

- **GitHub Pages.** The simplified model of the page had no 3D result at all, so the view box
  was always hidden. Now `web/bolt_data.js` holds the stored run.
- **PC page.** Here on Linux the old full model did give a 3D view, so the cause on the PC is
  not confirmed. Two weak spots were found and fixed:
  - The page needs a few seconds after it opens to find the local server. Calculate pressed in
    that time ran the simplified model, which had no 3D view, without any warning. It happened
    in our own first browser test. Now Calculate waits for that check.
  - The local server ran the 2D model, the 3D model and the wiper as one block. When one of them
    stopped with an error, the server dropped all three. Now each part runs on its own, and the
    page shows why a part is missing.
  A browser test of the PC page now shows the view after Calculate (full model, 975 s here).

## Found on the way

- **CAD.** At mid-stroke, the lower corner of the slot side overlaps the head by about 0.026 mm
  (0.075 mm × sin 20°). The CAD places the head against the strip centre line, but the slot side
  is cut square to the sloping sheet, so its lower corner sits further in. This is small, but the
  head and the slot should be checked when the CAD is next opened.
- **Old 2D model.** It reported the von Mises stress with the in-plane parts only. The plane
  stress elements of CalculiX do not give zero stress through the thickness, so the old peak could
  be above the tensile strength. The new model uses all six parts.

## Open points

- Friction on the head is left out. It would lower the push on the corner.
- The plastic strain at the tensile strength (1 %) is an assumption, as before.
- The `.bat` start on Windows is still not tested.
