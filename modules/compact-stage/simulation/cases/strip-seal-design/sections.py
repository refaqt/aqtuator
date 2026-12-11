# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Cross-sections of wipers.

A section is drawn in its own frame: u along the travel, v up. The lowest point
of the free section is at v = 0, where it first touches the strip. Every
section returns:

    {"regions": [{"points": [(u, v), ...], "material": key}, ...],   # outer region first
     "clamped": [((u0, v0), (u1, v1)), ...],                           # edges held by the carriage
     "label": text}

Regions after the first are inserts inside the first one (for example a steel
insert in a rubber body). The material key "body" means the material chosen
for the wiper; any other key names a material in case.toml.
"""


def rect(w, h, clamp="top", **_):
    """A rectangle w along the travel and h high, held on its top face (felt
    glued under the spacer)."""
    pts = [(0.0, 0.0), (w, 0.0), (w, h), (0.0, h)]
    clamped = [((0.0, h), (w, h))]
    if clamp == "top_and_sides":
        clamped += [((0.0, 0.0), (0.0, h)), ((w, 0.0), (w, h))]
    return {"regions": [{"points": pts, "material": "body"}], "clamped": clamped,
            "label": f"Rectangle {w:g} x {h:g} mm"}


def hemw_b(H, S, W, T, body_cut_v, tip_face_h, lip_root_u, insert_u, insert_v, **_):
    """Hennig HEMW B molded wiper. H, S, W and T are from the Hennig table
    (Wiper Systems USA, page 7). The drawing is not to scale, so the rest is an
    estimate from it (see case.toml):

    - body_cut_v: height where the back of the body ends and the lip starts (front side);
    - tip_face_h: height of the short vertical face at the tip;
    - lip_root_u: where the lower edge of the lip leaves the body bottom;
    - insert_u, insert_v: the steel insert (u range, v range).

    The lip points to +u. The body (0 <= u <= W, v >= H - S) is held by the carriage
    on its top and its two side faces."""
    v_body = H - S
    pts = [(0.0, H), (0.0, v_body), (lip_root_u, v_body), (T, 0.0), (T, tip_face_h),
           (W, body_cut_v), (W, H)]
    insert = [(insert_u[0], insert_v[0]), (insert_u[1], insert_v[0]), (insert_u[1], insert_v[1]),
              (insert_u[0], insert_v[1])]
    clamped = [((0.0, H), (W, H)), ((0.0, v_body), (0.0, H)), ((W, body_cut_v), (W, H))]
    return {"regions": [{"points": pts, "material": "body"}, {"points": insert, "material": "steel"}],
            "clamped": clamped, "label": "Hennig HEMW B (shape estimated from the drawing)"}


def polygon(points, clamped, inserts=(), **_):
    """Any section: points [(u, v), ...] counter-clockwise, clamped edges as
    pairs of points on the outline, inserts as {points, material}."""
    v0 = min(v for _, v in points)
    shift = lambda p: (p[0], p[1] - v0)
    regions = [{"points": [shift(p) for p in points], "material": "body"}]
    for ins in inserts:
        regions.append({"points": [shift(p) for p in ins["points"]], "material": ins["material"]})
    return {"regions": regions, "clamped": [(shift(a), shift(b)) for a, b in clamped],
            "label": "Custom section"}


SHAPES = {"rect": rect, "hemw_b": hemw_b, "polygon": polygon}


def make(spec):
    """A section from its case.toml entry: {shape = ..., other sizes}."""
    spec = dict(spec)
    shape = spec.pop("shape")
    if shape not in SHAPES:
        raise ValueError(f"unknown section shape '{shape}': use one of {sorted(SHAPES)}")
    sec = SHAPES[shape](**spec)
    _check(sec)
    return sec


def _check(sec):
    pts = sec["regions"][0]["points"]
    if len(pts) < 3:
        raise ValueError("a section needs at least three points")
    area = 0.5 * sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
                     for i in range(len(pts)))
    if area <= 0:
        raise ValueError("give the section points counter-clockwise (u to the right, v up)")
    if not sec["clamped"]:
        raise ValueError("a section needs at least one clamped edge")
