# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Read the CalculiX result (.frd) of the joint model and reduce it to numbers.

Only the last result of each kind is kept: the end of the last step.
"""
import math


def read_frd(path):
    """Return {block name: {node: [values]}} for the last block of each name."""
    blocks = {}
    name, data = None, None
    with open(path, errors="replace") as f:
        for line in f:
            if line.startswith(" -4"):
                name = line[5:13].strip()
                data = {}
                blocks[name] = data
            elif line.startswith(" -1") and data is not None:
                node = int(line[3:13])
                vals = [float(line[13 + 12 * i:25 + 12 * i]) for i in range((len(line.rstrip()) - 13) // 12)]
                data[node] = vals
            elif line.startswith(" -3"):
                data = None
    return blocks


def von_mises(s):
    sxx, syy, szz, sxy, syz, szx = s[:6]
    return math.sqrt(0.5 * ((sxx - syy) ** 2 + (syy - szz) ** 2 + (szz - sxx) ** 2)
                     + 3 * (sxy ** 2 + syz ** 2 + szx ** 2))


def integrate_pressure(nodes, elems, faces, pressure):
    """Integral of the nodal contact pressure over quadratic triangle faces.

    faces: (element id, face number). The midside values carry the weight A/3,
    which is exact for a quadratic field on a flat triangle.
    """
    from fea import TET_FACES
    mids = {1: (4, 5, 6), 2: (7, 8, 4), 3: (8, 9, 5), 4: (9, 7, 6)}
    total = 0.0
    area = 0.0
    for eid, fnum in faces:
        conn = elems[eid - 1][1]
        c = [nodes[conn[i]] for i in TET_FACES[fnum]]
        ux, uy, uz = (c[1][k] - c[0][k] for k in range(3))
        vx, vy, vz = (c[2][k] - c[0][k] for k in range(3))
        a = 0.5 * math.sqrt((uy * vz - uz * vy) ** 2 + (uz * vx - ux * vz) ** 2 + (ux * vy - uy * vx) ** 2)
        pm = [pressure.get(conn[i], 0.0) for i in mids[fnum]]
        total += a / 3 * sum(pm)
        area += a
    return total, area
