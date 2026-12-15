# 2026-12-15 — A middle roller fits at roller 2, but not at roller 3

**Role(s):** engineering, cad

## Goal

Niels Bosmans asked if there is room for a third roller in carriage-bottom, in the middle of the
width, at rollers 2 and 3. If not: can a smaller roller pocket or smaller screw holes make it fit?

The question as understood: a third roller on the centre line of the width, with the same pocket,
axle slot and two axle screws as the edge rollers, on the same line as rollers 2 and 3. This is
the same layout as the middle roller in carriage-top (see the
[log of 2026-12-14](2026-12-14_middle-roller-in-carriage-top.md)).

## Outcome

- **The two ends of carriage-bottom are different.** The forcer pocket of the motor is not centred
  along the carriage. It runs from 43 mm to 165 mm, on a carriage 180 mm long.
- **Roller 2 (start end, cable side): it fits, with no change.** The thinnest wall is 1.0 mm,
  between the roller pocket and the forcer pocket, only in a 0.5 mm high band at the pocket floor.
  The edge rollers keep at least 1.8 mm today.
- **Roller 3 (other end): it does not fit.** The pocket floor cuts 0.5 mm into the forcer pocket
  and right through the cooling water channel over the forcer. The axle screw holes go into the
  forcer pocket.
- **A smaller pocket or smaller screw holes do not help at roller 3.** The water channel is 32 mm
  wide and lies under the whole 20 mm length of the roller. The underside of the roller itself
  hangs 0.5 mm into the height of the channel. With no room at all around the roller, it still
  cuts into the sealed channel.
- **Moving the motor does not help either.** The forcer pocket is 122 mm long. The room between
  the two middle roller pockets would be only 96 mm.
- **In the assembly nothing else is in the way.** carriage-top is 2 mm above the middle roller,
  the same as at the edge rollers. The base is far away.

![Carriage-bottom cut along the travel, through an edge roller and through the middle of the width](images/2026-12-15-03.png)

*Carriage-bottom cut along the travel, start end on the left. Top: through an edge roller. Bottom:
through the middle of the width, with the middle roller and its pocket in red. At roller 3 the
pocket reaches the forcer pocket and the cooling channel.*

## Decisions

None yet. Niels Bosmans chooses the way forward.

## Open Questions

- The roller pocket has 3 mm of room in front of the roller on the side towards the carriage
  centre. No log gives a reason for it. With 1 mm there, the wall at a middle roller 2 grows from
  1.0 to 3 mm. Is the 3 mm needed?
- Is a middle roller at roller 2 only worth it, when the strip is then held differently at the
  two ends?

## Next Steps

1. Niels Bosmans chooses: a middle roller at roller 2 only, a smaller middle roller at roller 3
   (at most about 7.5 mm across with the top at the same height, new bearings, and another way to
   hold the axle, because the M3 screws have no room for their thread), or no middle roller in
   carriage-bottom.
2. Before any CAD change: add a middle roller at rollers 2 and 3 to the seal strip design tool and
   run it. The tool has the middle roller option (`r1_middle`) only for roller 1.

## Not checked

- How the strip behaves with a middle roller at roller 2 or 3.
- The strip shape in the assembly is out of date: the edge roller at roller 3 already overlaps it
  by 9 mm³.

<details>
<summary>Technical notes</summary>

- Source: `modules/compact-stage/cad/parts/carriage-bottom/carriage-bottom.FCStd` and
  `modules/compact-stage/cad/assemblies/compact-stage/compact-stage.FCStd`, read from Git LFS with
  FreeCAD 26.3 (`freecadcmd`, no window). Nothing was saved.
- carriage-bottom coordinates: width x 0 to 208 (centre 104), travel y 0 to 180, top face z 27.5.
  Roller 2 is at y 34 (`roller_bottom_y`), roller 3 at y 146.
- The cuts of edge roller a (`Pocket004` roller pocket, `Pocket005` axle slot, `Pocket021` wide
  part, `Hole001` axle screws) were copied +70.5 mm in x. Middle pockets: x 93.5–114.5, y 28.5–42
  or 138–151.5, floor z 16.5. Roller axis z 22.5, so the roller underside is at z 17.5.
- Each copied cut was measured with `distToShape` against the tool shape of every other cut in
  the part (`Pocket001` slope and the edge roller cuts left out).
- Roller 2: 1.000 mm to `Pocket007` (forcer pocket, z 14–17, from y 43) and 2.69 mm to `Pocket006`
  (forcer pocket, z −3 to 14). Nothing else is closer than 4 mm. After the cut the part is one
  valid solid.
- Roller 3: overlaps `Pocket006`, `Pocket007` and `Pocket008` (cooling channel, x 88.15–119.85,
  y 50.8–157.2, z 17–18). 2.5 mm to the forcer screw counterbores (`Hole002`) and to the O-ring
  groove (`Pocket022`).
- Edge roller for comparison: 1.8 mm from `Hole001` to the guide block pocket (`Pocket`).
- Assembly: a cylinder 10 × 20 mm and a pin 2 × 28 mm at the middle positions, moved into the
  assembly with the placement of `carriage_bottom`. 2.0 mm to carriage-top, no overlap with the
  base, 0.23 mm from the strip at roller 2. The links to the stoq parts (motor, rails, bearings)
  did not load, because `refaqt/stoq` is not in this session. They are not near the middle
  rollers, except the forcer, which the forcer pocket stands for.
- The figure was drawn from `Body.Shape.slice` at x = 33.5 and x = 104.

</details>
