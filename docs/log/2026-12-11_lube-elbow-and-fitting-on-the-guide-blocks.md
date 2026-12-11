# 2026-12-11 — Our own lube elbow and an Indunorm fitting on each guide block

**Role(s):** mechanical engineering, purchasing

## What changed

- **The Indunorm adapter is gone from the stage.** It put the fitting 11 mm in front of the block.
  In the CAD only 5.8 mm is free there before carriage-bottom, so no fitting fitted.
- **New part we make: the lube elbow** (`cad/parts/lube-elbow/`). It is a milled block, 8 mm high,
  9 mm wide and 11 mm long. Its pin, 4 mm × 4.5 mm, goes into the grease nipple hole in place of
  the THK nipple PB1021B. The M5 hole on top takes the fitting. A 2 mm bore joins the two inside.
  Its top stays 0.5 mm under the block top. Every size is in `cad/params/default.csv` with its
  source.
- **New bought part: Indunorm Schmieranschluss-M5-G** (BOM row MEC-021, four pieces). It is a
  straight push-in fitting for 4 mm plastic tube, screwed into the top of the elbow. Its model is
  new in STOQ, from catalogue page 11.
- **The fitting points up, into carriage-bottom.** The user asked for this, to see the space first.
  Carriage-bottom is not changed yet.
- The assembly, the STEP file, the system model, the BOM and the README now show the elbow and the
  fitting.

![One guide block with its rail, the lube elbow (brass colour) and the fitting.](images/2026-12-11-1.png)

![Side view with carriage-bottom see-through: the fitting reaches into the plate.](images/2026-12-11-2.png)

![The same block from above, with carriage-bottom see-through.](images/2026-12-11-3.png)

## Why it matters

Carriage-bottom needs a pocket or a channel above each elbow before the stage can be greased
through tubes. The pictures show how much room the fitting and the tube need.

## What you need to do

Decide how carriage-bottom makes room: a pocket over each fitting, and a way for the 4 mm tube to
leave it. Then ask Indunorm and THK the open questions:

- How tight must the pin be in the nipple hole of the SSR15XV, and how do you take the THK nipple
  out (or order blocks without it)?
- What pressure does the fitting hold?

## How it was checked

- The pin sizes are from THK sheet A24-36 (PB1021B pin 4 mm × 4.5 mm). The nipple axis is 4.5 mm
  under the block top (catalogue 515-3E, A1-114). The fitting sizes are from the Indunorm
  catalogue, page 11. The lengths of its hex, flange and collar are estimates from the drawing.
- In the solved assembly, each fitting axis points straight up (+Z), on all four blocks. The fitting
  seat is at z = 33.5 mm, the top of the fitting at z = 46 mm. The block top, where carriage-bottom
  starts, is at z = 34 mm. So the fitting reaches 12 mm into carriage-bottom: 495 mm³ of overlap
  for each fitting.
- Other overlaps: the elbow pin overlaps its own block (164 mm³), and the fitting thread overlaps
  the block by 9.7 mm³. Both are the THK nipple, which is still drawn in the THK block model. In the
  real stage the nipple comes out.
- The hex corners of the fitting stay 0.9 mm from the block end face.
- `bash doqs.sh check`: all gates pass.
