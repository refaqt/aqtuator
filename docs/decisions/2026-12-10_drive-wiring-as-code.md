# The drive wiring is a sub-module of the compact stage, written as WireViz files

- **Date:** 2026-12-10
- **Status:** Accepted. The module was renamed to `drive-electronics` on 2026-12-14, when it got the cabinet for up to three drives.

## Context

The Inovance SV680NS5R5I-GINT drive is on order. The cabling for the MK21 motor and the two read
heads existed only as a hand-made HTML page (`docs/sv680n-mk21-cabling.html`). GitHub shows the
source of an HTML file, not the page. Nothing checked the pins, and the page had no bill of
materials or cabinet design. doqs has no folder for electrical design. Niels Bosmans chose the
options below on 2026-12-10.

## Decision

- **Where:** a doqs sub-module, `modules/compact-stage/modules/drive-wiring/`. The stage keeps only
  its two plugs as interfaces (`MotorConnectorInterface_v1`, `EncoderConnectorInterface_v1`).
  The cables, the drive and the cabinet parts are in the sub-module's bill of materials.
- **Cables and the cabinet wiring:** WireViz YAML files (open source, GPL-3.0). `render.py` draws
  them as SVG files and writes the pin tables into the module README, so GitHub shows everything
  in the browser. A test checks the pins against tables typed in again from the data sheets.
- **The two read heads:** one feedback cable with a 15-pin D-sub socket at the stage, in the RSF
  pin layout. The LAMOTION head plugs in through a short 9-pin to 15-pin adapter.
- **IEC schematic:** QElectroTech, later, when the cabinet gets a safety relay for a customer
  machine. KiCad only if we make a circuit board.

## Consequences

- After a change to a YAML file, run `render.py` and commit the YAML, SVG and TSV files together.
  `render.py --check` fails if they do not match.
- The bench cabinet file is a wiring list, not an IEC 60617 schematic. Its emergency stop on the
  STO inputs is not a safety function.
- The HTML page stays as the first overview; the YAML files are the source.
- The doqs naming word list has no electrical words yet, so `doqs check` warns on the new bill of
  materials names. That word list lives in the doqs repository.
