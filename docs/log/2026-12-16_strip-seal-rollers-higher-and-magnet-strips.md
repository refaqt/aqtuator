# 2026-12-16 — Seal strip tool: rollers 1/4 searched up to 1 mm, and the two magnet strips

**Role(s):** engineering, simulation, software

## Goal

Niels Bosmans asked for three things in the seal strip tool:

- Search the height of rollers 1 and 4 up to 1 mm (it was 0.5 mm).
- Keep the third roller in the middle at rollers 2 and 3 as an option, off by default.
- Check that the magnet limit counts the magnet strips on both sides of the carriage.

## Outcome

- **The search may now raise rollers 1 and 4 up to 1 mm, but it keeps them at about 0.5 mm.** At
  the best design, a higher position needs more magnet pull, not less. This agrees with the height
  sweep of 2026-12-15: the magnet pull is lowest at about 0.6 to 0.75 mm on the default design,
  and it rises fast above about 0.8 mm
  ([log of 2026-12-15](2026-12-15_strip-seal-magnet-limits.md)).
- **Carriage-top in front of rollers 1 now moves up with rollers 1 and 4** (new input
  `top_follows_r1`, on by default). Without this, carriage-top stops the strip above 0.5 mm: at
  0.75 mm the strip pressed on carriage-top with 359 N (coarse grid). The design file gives the
  new height of the underside in the row `top_room` (1.03 mm at the best design, was 0.5 mm).
- **The magnet limit still fails: 5.9 times what the magnet strip gives** (6.6 times in the search
  of 2026-12-15). The room to carriage-top passes now (0.31 mm), because carriage-top in front of
  rollers 1 is higher.
- **The magnet strips on both sides were already counted.** The model is a quarter of the strip:
  half the width and one carriage end. The other strip edge and the other carriage end are mirror
  images. Each strip edge lies on its own magnet strip (the base groove at y 14 to 17 mm, and its
  mirror at 193 to 196 mm). So the tool compares the pull that one strip edge needs with what one
  magnet strip gives (0.045 N per mm). Adding the strip on the other side would count it twice.
- **The middle roller at rollers 2 and 3 is back as an option** (input `r2_middle`, off by
  default). The default design has no middle roller there.

Best design of the search (0.25 mm strip, room wanted 0.1 mm, pull 50 to 470 N, rollers 1 and 4
0 to 1 mm):

| Result | 2026-12-16 (to 1 mm) | 2026-12-15 (to 0.5 mm) |
| --- | --- | --- |
| Pull | 450 N | 470 N |
| Rollers 2/3 along / up | +4.62 / −0.50 mm | +4.38 / −0.56 mm |
| Rollers 1/4 above the base top | 0.53 mm | 0.49 mm |
| Underside of carriage-top in front of rollers 1 | 1.03 mm | 0.5 mm |
| Magnet pull needed / given | 5.9 (fail) | 6.6 (fail) |
| Strip edge above the base under the carriage | 0.018 mm (pass) | 0.012 mm (pass) |
| Room to carriage-top / carriage-bottom | 0.31 (pass) / −0.005 mm (fail) | −0.004 / −0.006 mm (both fail) |
| Force per sleeve: roller 1 / middle roller 1 / roller 2 | 56 / 53 / 56 N | 49 / 43 / 53 N |
| Fatigue (with margin 1.1) | 1.000 (at the limit) | 0.999 |

## Not confirmed

- The 1.5 N per cm² of the magnet strip comes from Niels Bosmans. No data sheet is in the
  repository.
- The CAD of carriage-top was not checked: can the underside in front of rollers 1 go up by the
  height of rollers 1 and 4 (here 0.53 mm), and is there room for the higher roller axles?
- The magnet number depends on the grid, by up to about 2 times (see the log of 2026-12-15).
- The page on the PC was not run with the new inputs. The web page loads without errors, the new
  inputs show, and the model checks pass.

## Next Steps

1. Find the real pull of the magnet strip: data sheet or a pull test. With 1.5 N per cm², no
   design in the range holds the strip edge.
2. Check in the CAD whether carriage-top can be raised in front of rollers 1.
3. Decide whether a pull above 470 N is allowed. The search ends near that limit.

<details>
<summary>Technical notes</summary>

- Results: `modules/compact-stage/simulation/results/strip-seal-design/magnet-limits-high-rollers-t0.25/`.
- Command:
  `python run.py --optimize --strip-only --no-checks --set t=0.25 --set gap_min=0.1 --range pull=-220,200`.
  150 runs, 59 of them with the full model, 13 minutes.
- Code: `design.top_room()` (the underside of carriage-top with `top_follows_r1`), `optimize.py`
  (`DEFAULT_RANGE["r1_bottom"] = (0, 1)`, first step 0.25 mm), `web/model.js` (same range). Tool
  version 1.6.
- Coarse grid, default design, room under carriage-top in front of rollers 1 at 0.5 mm fixed:
  rollers 1 and 4 at 0.75 mm or 1 mm push the strip on carriage-top with 359 to 364 N, and the
  magnet number rises from 9.5 (at 0.5 mm) to 12.5 times.
- The magnet band is `magnet_y = [193, 196]` in `case.toml`; the model cut is at `y_mid = 105`.
- Checks: `web/check_model.mjs` all pass; `checks.paper()`, `checks.hold()`, `checks.server()`
  pass; page load in Chromium without errors.

</details>
