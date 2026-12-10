# strip-seal-fit: summary

Rollers 2 and 3 go 0.5 mm down; the seal strip is pulled to 270 N. Then the 0.15 mm strip touches
neither carriage half, and its fatigue life is infinite with 32 % margin on the extrapolated
fatigue limit of 903 MPa. Pulls from 190 to 350 N also meet both goals with 20 % margin. A drop
of 1 mm or more puts the strip on the flat top of carriage-bottom.

The preload screw sits 6.5 mm from the base end, with the magnet ring cut in two around it. The
strip end then carries the 270 N with a factor of 2.7 to yield. At 4.5 mm it would yield.

Case: [`cases/strip-seal-fit/`](../../cases/strip-seal-design/legacy/strip-seal-fit/).

## Thicker strip (2026-12-09)

A 0.25 mm strip works at today's pull of 270 N when the magnet tracks sit in a pocket 2 mm deep
and rollers 2 and 3 move 4 mm inward (pulls 120 to 560 N work, 47 % fatigue margin at 270 N), or
in a pocket 3 mm deep, with rollers 2 and 3 and the flat top 3 mm lower but not moved inward (80 to 500 N, 40 %). A 0.2 mm strip needs a pocket of 1 to 2 mm.
Carriage-top keeps its ceiling. In EN AW-7075-T651 the M5 magnet track screws keep enough thread
with a 3 mm pocket, for every screw class.

Blocker: the NSK F692ZZ roller bearings (C0r 98 N) already carry about 95 N each today, and 123 to
161 N with a 0.25 mm strip. Not checked yet: the base floor bend, the CAD collisions and the bend
of carriage-bottom. Data: `thickness_sweep.csv`, `thickness.json`. Details: the case README,
section "Thicker strip". Drawing: `thickness_strip.svg`.

Two other layouts do not work for 0.25 mm (`alternatives.json`). Rollers at today's height, only
moved inward: the strip touches the ceiling until about 18 mm inward, and the cable slot allows about
8 mm. Rollers outward and down along today's slope, with carriage-bottom kept: the strip lies on
carriage-bottom. With the edge rounded and the lower slope cut back it is free, but the fatigue margin
is below zero.

## Rollers 2 and 3 with the top face of carriage-bottom kept (2026-12-10)

Magnet tracks and forcer 3 mm lower, carriage-top unchanged, top face of carriage-bottom kept at
z 51.5, only its slope free (edge at most 2 mm inward), strip 0.25 mm. Objective: the lowest bearing
load. With a 10 % fatigue margin and 1 mm of material over every cut, the best layout is: roller 2
0.56 mm inward and 1.0 mm down, pull 299 N (300 to 340 N pass), slope 20.0° with the edge 1.95 mm
inward, 178 N per bearing (180 N with the pull held to ±10 N; nothing works with ±20 N). The INA
HK0306-TV-A needle sleeve (C0r 840 N) carries this. With a 20 % margin, no layout with 1 mm walls
worked; with the outer flanges of carriage-bottom cut open, 164 N per bearing at 277 N.
With 0.1 mm room instead of 0.2 mm (1 mm walls, 10 % margin): roller 2 0.25 mm inward and 1.2 mm
down, pull 270 N (250 to 300 N pass, so ±20 N is enough), slope 19.9°, 175 N per bearing.
Data: `roller_position_*.json`, `carriage_limits.json`, `carriage_check_*.json`. Drawing:
`roller_position.svg`. Details: the case README, section "Rollers 2 and 3 with the magnet tracks
3 mm lower".
