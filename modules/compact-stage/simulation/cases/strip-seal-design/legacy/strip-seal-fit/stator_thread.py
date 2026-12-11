# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""How deep can the pocket for the magnet tracks be?

The M5 screws of the two MK2-180 magnet tracks go into threads tapped through the base floor. A
pocket of depth p under the tracks takes p off that thread. This script gives the thread length
that is left, and the length that makes the thread stronger than the screw (the thread does not
strip before the screw breaks).

Run from the repository root:
    python modules/compact-stage/simulation/cases/strip-seal-fit/stator_thread.py

Plain Python, no packages. A hand estimate, not a VDI 2230 calculation.
"""
import math

# --- Inputs ------------------------------------------------------------------------------
FLOOR = 10.0     # mm, base floor under the tracks (architecture StatorMountInterface_v1)
RECESS = 0.5     # mm, recess in the base bottom face under y 40-170 (docs/log/2026-10-29_cross-table-mounting-holes.md)
THREAD_LOSS = 1.0  # mm, start of the tapped thread and its exit at the bottom; design estimate, not confirmed

D = 5.0          # mm, M5 nominal diameter (ISO 724)
P = 0.8          # mm, M5 coarse pitch (ISO 724)
D2 = D - 0.6495 * P  # mm, basic pitch diameter (ISO 724): 4.480 mm
AS = 14.2        # mm^2, stress area of M5 (ISO 898-1)

SCREW_RM = {"8.8": 800.0, "10.9": 1040.0, "12.9": 1220.0}  # MPa, minimum Rm (ISO 898-1)

# Base alloy, chosen by Niels Bosmans 2026-12-09: EN AW-7075-T651. Minimum Rm for 25-50 mm plate
# to EN 485-2, as used in the case end-stop-crash. The base is machined from 40 mm plate.
BASE = {"EN AW-7075-T651": 530.0}

SHEAR_RATIO = 0.6   # shear strength / Rm of the aluminium; common estimate, not confirmed
THREAD_FACTOR = 0.75  # loss for uneven load over the turns and thread tolerance; estimate, not confirmed

ATTRACTION = 963.0  # N, MK21 attraction to the magnet track (Maxwell MK2 data sheet, stoq parts table)
SCREWS_UNDER_FORCER = 4  # the 118 mm forcer always covers at least two hole columns (60 mm pitch), two rows


def strip_force_per_mm(rm_nut):
    """Force that shears the internal thread, per mm of engaged length (N/mm)."""
    # Shear area of the internal thread at the major diameter, per mm of length
    area = math.pi * D * (P / 2 + (D - D2) * math.tan(math.radians(30))) / P
    return area * THREAD_FACTOR * SHEAR_RATIO * rm_nut


def main():
    usable0 = FLOOR - RECESS - THREAD_LOSS
    print(f"Floor under the tracks {FLOOR - RECESS:.1f} mm; usable thread without a pocket {usable0:.1f} mm")
    print(f"Load per screw from the attraction: {ATTRACTION / SCREWS_UNDER_FORCER:.0f} N "
          f"({ATTRACTION:.0f} N over {SCREWS_UNDER_FORCER} screws)\n")
    for alloy, rm in BASE.items():
        f = strip_force_per_mm(rm)
        print(f"{alloy}: the thread strips at about {f:.0f} N per mm of thread")
        print("  screw   breaks at   thread needed   deepest pocket")
        for cls, srm in SCREW_RM.items():
            fb = srm * AS
            need = fb / f
            pmax = usable0 - need
            print(f"  {cls:<6}  {fb / 1000:6.1f} kN   {need:6.1f} mm       {pmax:5.1f} mm")
        print()
    print("Pocket depth p leaves (usable thread, floor):")
    for p in (0, 1, 2, 3, 4):
        print(f"  p = {p} mm: {usable0 - p:.1f} mm of thread, {FLOOR - RECESS - p:.1f} mm of floor")


if __name__ == "__main__":
    main()
