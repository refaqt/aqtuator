"""Fit checks for the brass scraper and the felt wiper. Returns a dict of values and a list of
failures."""
from design import *  # noqa: F401,F403


def overlap(a, b):
    return round(vol(common(a, b)), 3)


def void_near(shape, x0, y0, z0, x1, y1, z1):
    """Empty space of a part inside a box: the box minus the part."""
    return cut(box(x0, y0, z0, x1, y1, z1), shape)


def run(top2=None):
    top2 = top2 if top2 is not None else carriage_top_new()
    br, sp, fe, fe_p = brass(), spacer(), felt(), felt(pressed=True)
    sc, rol = screws(), rollers()
    v, fail = {}, []

    def check(name, value, ok):
        v[name] = value
        if not ok:
            fail.append(f'{name} = {value}')

    # Overlaps that must be zero
    for name, a in [('brass', br), ('spacer', sp), ('felt (pressed)', fe_p)]:
        o = overlap(a, top2)
        check(f'{name} overlaps carriage-top (with the new pocket and holes) [mm³]', o, o < 1e-3)
        o = overlap(a, BOT)
        check(f'{name} overlaps carriage-bottom [mm³]', o, o < 1e-3)
        o = sum(overlap(a, r) for r in rol)
        check(f'{name} overlaps a top roller [mm³]', round(o, 3), o < 1e-3)
    for name, a in [('brass', br), ('spacer', sp), ('felt (pressed)', fe_p)]:
        o = overlap(a, BASE) + overlap(a, STRIP)
        check(f'{name} overlaps the base or the strip [mm³]', round(o, 3), o < 1e-3)
    o = sum(overlap(s, top2) + overlap(s, sp) + overlap(s, fe) for s in sc)
    check('screws overlap carriage-top, spacer or felt [mm³]', round(o, 3), o < 1e-3)
    o = overlap(br, sp) + overlap(br, fe) + overlap(sp, fe)
    check('brass, spacer and felt overlap each other [mm³]', round(o, 3), o < 1e-3)

    # Gaps
    v['brass underside above the strip [mm]'] = round(dist(br, STRIP), 3)
    v['brass underside above the base [mm]'] = round(dist(br, BASE), 3)
    v['play above the brass, to the step top [mm]'] = round(Z_STEP_TOP - Z_BR_TOP, 2)
    v['screw positions y (evenly spaced) [mm]'] = SCREW_Y
    v['felt free bottom below the strip top (press-in) [mm]'] = PRESS_IN
    v['spacer thickness for FELHA4 [mm]'] = SPACER_T
    v['brass to a top roller [mm]'] = round(min(dist(br, r) for r in rol), 2)
    v['felt to a top roller [mm]'] = round(min(dist(fe, r) for r in rol), 2)
    v['spacer to a top roller [mm]'] = round(min(dist(sp, r) for r in rol), 2)
    v['felt to carriage-bottom [mm]'] = round(dist(fe, BOT), 2)
    v['screw head outside the end face [mm]'] = round(BR_T - BR_STEP + HEAD_K, 2)
    v['brass outside the end face [mm]'] = round(BR_T - BR_STEP, 2)

    # Walls next to the new holes and pockets
    walls = []
    for y in SCREW_Y:
        hole = cyl_x(BR_X[1], y, SCREW_Z, TAP_D / 2, DRILL_DEPTH)
        vd = void_near(top2, X(0.6), y - 6, Z_UNDER + 0.01, X(BR_X[1] + DRILL_DEPTH + 4), y + 6, Z_TOPFACE - 0.01)
        vd = cut(vd, cyl_x(BR_X[1] - 1, y, SCREW_Z, TAP_D / 2 + 0.01, DRILL_DEPTH + 1.2))
        walls.append((y, round(dist(hole, vd), 2)))
    for y, w in walls:
        check(f'M3 tapped hole at y = {y} mm: thinnest wall to a pocket or hole [mm]', w, w >= 1.0)
    pk = prism(pocket_plan(), Z_UNDER, Z_CEIL)
    for y in M5_Y:
        # the hole only: its void inside a Ø4.3 cylinder on the hole axis, above the roller pockets
        # (they reach z 51.5 at y 25 and 185 and start 0.33 mm inside that cylinder)
        z0 = Z_CEIL + 0.01 if y == 105.0 else 51.6
        c = BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(X(M5_XR), y, z0), gp_Dir(0, 0, 1)), 2.15, Z_TOPFACE - 0.01 - z0).Shape()
        vd = cut(c, TOP)
        w = round(dist(pk, vd), 2)
        v[f'spacer pocket to the M5 cross-table hole at y = {y:.0f} mm [mm]'] = w
        if w < 0.5:
            fail.append(f'M5 hole at y {y:.0f} too close to the pocket: {w} mm')
    op = opening_plan()
    rp = roller_pockets_plan()
    v['roller pocket opened up: new cut in plan per side [mm²]'] = round(op.difference(rp).area / 2, 1)
    v['wall between the roller pockets and the spacer pocket before opening [mm]'] = round(
        rp.distance(sbox(-2, POCKET_Y[0], POCKET_XR, POCKET_Y[1])), 2)

    # End of travel: felt over the strip ramp and the printed clamp (section at y = 70)
    for case, xe in CARRIAGE_END_X.items():
        v[f'felt over the base at the {case}: x from the base end [mm]'] = [round(xe + FELT_X[0], 2),
                                                                           round(xe + FELT_X[1], 2)]
    v['clamp top below the base top [mm]'] = round(Z_STRIP - bbox(CLAMP)[5], 2)
    return v, fail


if __name__ == '__main__':
    import json
    v, fail = run()
    print(json.dumps(v, indent=1, ensure_ascii=False))
    print('FAILED' if fail else 'all checks pass', fail)
