# Drive Electronics

Cables, plugs and the bench cabinet that connect the compact stage (MAXWELL MK21 motor, RSF or
LAMOTION read head) to an Inovance SV680NS5R5I-GINT servo drive.

The layout follows `doqs/docs/architecture.md`. The stage ends at its two plugs: the D-sub 9W4 of
the motor and the 15-pin D-sub of the read head (interfaces `MotorConnectorInterface_v1` and
`EncoderConnectorInterface_v1` in `../../architecture/compact-stage.sysml`). Everything after
those plugs is in this module.

**Status, 2026-12-10:** design only. Nothing is built or measured. The drive is on order
(maqers PO-2026-0004). Pins come from the makers' own documents; each file names its pages.

## Overview

```mermaid
flowchart LR
    subgraph cabinet["Bench cabinet"]
        X0["X0 mains plug<br/>230 VAC, TN"] --> F1["F1 fuse<br/>12 A"]
        F1 --> Z1["Z1 EMC filter<br/>FN2090-8-06"]
        Z1 --> K1["K1 contactor<br/>LC1D09"]
        S1["S1 emergency stop"] -. "coil" .-> K1
        S2["S2 start"] -. "coil" .-> K1
        PEbar["PE bar"]
    end
    subgraph drive["A1 Inovance SV680NS5R5I-GINT"]
        main["L1, L2<br/>main circuit"]
        ctrl["L1C, L2C<br/>control power"]
        UVW["U V W PE"]
        CN8["CN8 PTC"]
        CN7["CN7 encoder"]
        CN6["CN6 STO"]
        CN5["CN5 USB-C"]
        CN3["CN3 EtherCAT"]
    end
    subgraph stage["Compact stage"]
        MK21["MAXWELL MK21<br/>D-sub 9W4 plug"]
        RSF["RSF AK MC 15 B<br/>15-pin D-sub plug"]
        LAM["LAMOTION AL26B100-05MUL<br/>9-pin D-sub plug"]
    end
    K1 --> main
    Z1 --> ctrl
    S1 -. "STO1, STO2" .-> CN6
    MK21 -- "-W1 motor power" --> UVW
    MK21 -- "-W2 PTC pair" --> CN8
    RSF -- "-W3 feedback cable" --> CN7
    LAM -- "-W4 adapter, into -W3" --> CN7
    PC["Windows laptop<br/>InoDriverShop"] -- "USB-C, max 3 m" --> CN5
    MASTER["EtherCAT master"] -- "Cat 5e shielded" --> CN3
    drive --- PEbar
```

Only one read head is connected at a time. Both use the same feedback cable `-W3`.

## Switch between the RSF and the LAMOTION read head

1. Switch the drive off. Wait 15 minutes before you touch the main circuit (User Guide p. 94).
2. Unplug the head at the 15-pin socket `X4` of the feedback cable.
3. RSF: plug its 15-pin D-sub straight into `X4`. LAMOTION: plug its 9-pin D-sub into the adapter
   `-W4`, and the adapter into `X4`.
4. Set the encoder parameters for that head in InoDriverShop, then save and restart the drive.
   Do the pole finding (commutation angle) again.

| Drive parameter | RSF AK MC 15 B | LAMOTION AL26B100-05MUL | Source |
| --- | --- | --- | --- |
| Protocol | BiSS-C on CN7 | BiSS-C on CN7 | User Guide p. 193 to 195 |
| Data length, H00.43 | 32 bits | 26 bits | RSF doc. 10794027; LAMOTION data sheet V1.44, p. 07 and p. 12 |
| Status bits, H00.44 | 2 (error, warning, low active) | 2 (error, warning, "0" active) | Same |
| CRC | 6 bit, 0x43, sent inverted | 6 bit, x⁶ + x + 1 (0x43). Inverted or not: not confirmed | Same; H00.54 sets it |
| Resolution, H00.49 | 0.1 µm | 0.1 µm (100 nm) | Same |
| Clock, H34.08 | 120 to 2 500 kHz in the drive | 250 kHz to 10 MHz in the head, so 250 to 2 500 kHz | User Guide p. 793; LAMOTION p. 07 |
| Pole pitch N-S, H00.48 | 15 mm | 15 mm | MK21: 30 mm electrical period |
| Supply on CN7 | about 100 mA at 5 V | below 350 mA at start-up; CN7 is rated below 200 mA. LAMOTION says it works (2026-12-08). Measure at the first power-up | RSF catalogue p. 03; User Guide p. 128 |

The LAMOTION head gives a new position every 40 µs at most (data sheet p. 07). Check at the first
power-up that the drive reads it no faster than that: not confirmed in the User Guide.

## Software to install (Windows)

Run the commands in PowerShell, one line at a time, from the repository root.

1. **Python 3.** You already use it for the repository tests. Check: `python --version`
2. **Graphviz** draws the pictures for WireViz. Install it with
   `winget install --id Graphviz.Graphviz -e`, or with the installer from graphviz.org. In the
   installer, choose "Add Graphviz to the system PATH". Open a new PowerShell window. Check:
   `dot -V`
3. **WireViz** turns each YAML file into a drawing and a parts list:
   `pip install -r modules/compact-stage/modules/drive-electronics/requirements.txt`
   Check: `wireviz --version` (this module uses 0.4.1).
4. **A text editor for YAML.** VS Code is fine. Optional: the "YAML" extension by Red Hat.
5. **Later, for the IEC schematic: QElectroTech** (qelectrotech.org, free, Windows installer).
   It is not needed for the files in this module today. We need it when the cabinet gets a safety
   relay for a customer machine. It has no command-line export, so export an SVG by hand
   (File, Export) next to the `.qet` file, so that GitHub can show it.

## Change a cable or the cabinet

1. Edit the YAML file in `manufacturing/cables/` or `manufacturing/cabinet/`.
2. Draw again: `python modules/compact-stage/modules/drive-electronics/render.py`
   It writes the `.svg` drawing and the `.bom.tsv` parts list next to each YAML file, and the
   sections below between the two marker lines.
3. Before a pull request: `python modules/compact-stage/modules/drive-electronics/render.py --check`
   and the pin tests:
   `python -m unittest discover -s modules/compact-stage/modules/drive-electronics/tests -v`
   The tests compare every pin with tables typed in again from the data sheets. When you change a
   pin on purpose, change the test too, from the data sheet.
4. Commit the YAML, SVG and TSV files together. GitHub shows the SVG drawings and this page in
   the browser.

## Standards

Check the current edition of each standard before you cite it in a technical file.

- **IEC 60204-1**, electrical equipment of machines: protective earth, wire colours, wire sizes,
  documents. The main standard for the cabinet and the cables.
- **IEC 81346-1 and -2**, reference designations: `-W` for a cable, `-X` for a plug, `-F` for a
  fuse, `-K` for a contactor, `-S` for a button, `-A` for the drive.
- **IEC 60445**, conductor marking: PE green-yellow.
- **IEC 60617** (symbols) and **IEC 61082-1** (how to make electrical documents), for the later
  QElectroTech schematic.
- **EN IEC 61800-3** (drive EMC: filter, shields) and **EN 61800-5-1** (drive electrical safety).
  The Inovance User Guide install rules apply on top.
- **EN ISO 13849-1** or **IEC 62061**, when STO becomes a real safety function in a customer
  machine. The bench emergency stop here is not one. See `docs/compact-stage-ce-assessment.md`.

## Open points

- The 9W4 socket and its contacts: rated for about 325 V DC (390 V DC while braking), 2.0 A rms,
  5.9 A rms for 1 s. Not chosen.
- MK21 cable diameter (9.3, 6.8 ± 1 or 8.3 mm in three sources): sets the hood of the 9W4 socket.
- Cable lengths from the stage to the cabinet.
- CN7 plug gender: check on the real drive that CN7 is a socket.
- Colours of LAPP 0035802: DIN 47100 is assumed, not confirmed in the LAPP data sheet.
- LAMOTION CRC inverted or not, and the encoder read rate of the drive (see the table above).
- The fuse: check its I²t against the input surge current (User Guide p. 1523, p. 1395).
- A qualified electrician checks the cabinet before the first power-up.

## Drawings and pin tables

<!-- cables:start (generated by render.py, do not edit by hand) -->

### Feedback cable, read head to SV680N CN7 (-W3)

15-pin D-sub socket for the RSF plug (or the LAMOTION adapter) to the CN7 encoder port.

![Feedback cable, read head to SV680N CN7 (-W3)](manufacturing/cables/feedback-cable.svg)

Source: [`manufacturing/cables/feedback-cable.yml`](manufacturing/cables/feedback-cable.yml). Parts list: [`feedback-cable.bom.tsv`](manufacturing/cables/feedback-cable.bom.tsv). Open the drawing on its own to zoom in.

| From | Wire | Colour | Signal | To |
| --- | --- | --- | --- | --- |
| X4:8 (MA+) | W3:1 | WH | MA+ | X5:14 (PS2+/CLK+) |
| X4:15 (MA-) | W3:2 | BN | MA- | X5:15 (PS2-/CLK-) |
| X4:5 (SLO+) | W3:3 | GN | SLO+ | X5:5 (PS1+/DATA+) |
| X4:13 (SLO-) | W3:4 | YE | SLO- | X5:10 (PS1-/DATA-) |
| X4:4 (UP) | W3:5 | GY | 5V | X5:8 (+5V) |
| X4:12 (Sensor UP) | W3:6 | PK | 5V sense | X5:8 (+5V) |
| X4:2 (0V) | W3:7 | BU | 0V | X5:9 (GND) |
| X4:10 (Sensor 0V) | W3:8 | RD | 0V sense | X5:9 (GND) |
| X4:Hood (Shield) | W3:shield |  | shield | X5:Housing (PE) |

### LAMOTION adapter, 9-pin to 15-pin D-sub (-W4)

LAMOTION ABS head plug (DE-9 male) to the 15-pin D-sub socket X4 of the feedback cable.

![LAMOTION adapter, 9-pin to 15-pin D-sub (-W4)](manufacturing/cables/lamotion-adapter.svg)

Source: [`manufacturing/cables/lamotion-adapter.yml`](manufacturing/cables/lamotion-adapter.yml). Parts list: [`lamotion-adapter.bom.tsv`](manufacturing/cables/lamotion-adapter.bom.tsv). Open the drawing on its own to zoom in.

| From | Wire | Colour | Signal | To |
| --- | --- | --- | --- | --- |
| X6:2 (MA+) | W4:1 | GY | MA+ | X7:8 (MA+) |
| X6:3 (MA-) | W4:2 | VT | MA- | X7:15 (MA-) |
| X6:6 (SLO+) | W4:3 | BN | SLO+ | X7:5 (SLO+) |
| X6:7 (SLO-) | W4:4 | GN | SLO- | X7:13 (SLO-) |
| X6:4 (5V) | W4:5 | RD | 5V | X7:4 (UP) |
| X6:5 (5V) | W4:6 | RD | 5V | X7:12 (Sensor UP) |
| X6:8 (0V) | W4:7 | BK | 0V | X7:2 (0V) |
| X6:9 (0V) | W4:8 | WH | 0V | X7:10 (Sensor 0V) |
| X6:Hood (Shield) | W4:shield |  | shield | X7:Hood (Shield) |

### Motor cable, MK21 to SV680N (-W1, -W2)

MAXWELL MK21 D-sub 9W4 plug to the motor terminal and CN8 of the Inovance SV680NS5R5I-GINT.

![Motor cable, MK21 to SV680N (-W1, -W2)](manufacturing/cables/motor-cable.svg)

Source: [`manufacturing/cables/motor-cable.yml`](manufacturing/cables/motor-cable.yml). Parts list: [`motor-cable.bom.tsv`](manufacturing/cables/motor-cable.bom.tsv). Open the drawing on its own to zoom in.

| From | Wire | Colour | Signal | To |
| --- | --- | --- | --- | --- |
| X1:A1 (U) | W1:1 | BK | U | X2:U |
| X1:A2 (V) | W1:2 | BK | V | X2:V |
| X1:A3 (W) | W1:3 | BK | W | X2:W |
| X1:A4 (PE) | W1:4 | GNYE | PE | X2:PE |
| X1:Hood (Shield) | W1:shield |  | shield | SH: Shield clamp on the drive earth (PE) |
| X1:1 (PTC) | W2:1 | WH | PTC | X3:1 (PTC) |
| X1:2 (PTC) | W2:2 | BN | PTC | X3:2 (COM-) |
| X1:Hood (Shield) | W2:shield |  | shield | SH: Shield clamp on the drive earth (PE) |

### Bench cabinet, 230 VAC to the SV680N (-W10 to -W17)

Mains plug, fuse, EMC filter, contactor with start and stop, emergency stop on STO, PE bar.

![Bench cabinet, 230 VAC to the SV680N (-W10 to -W17)](manufacturing/cabinet/bench-cabinet.svg)

Source: [`manufacturing/cabinet/bench-cabinet.yml`](manufacturing/cabinet/bench-cabinet.yml). Parts list: [`bench-cabinet.bom.tsv`](manufacturing/cabinet/bench-cabinet.bom.tsv). Open the drawing on its own to zoom in.

| From | Wire | Colour | Signal | To |
| --- | --- | --- | --- | --- |
| X0:L | W10:1 | BN | L | F1:1 (L in) |
| X0:N | W10:2 | BU | N | F1:3 (N in) |
| X0:PE | W10:3 | GNYE | PE | PE:1 (mains) |
| F1:2 (L out) | W11:1 | BN | L | Z1:L (line) |
| F1:4 (N out) | W11:2 | BU | N | Z1:N (line) |
| Z1:L' (load) | W12:1 | BN | L | K1:1/L1 (main) |
| Z1:N' (load) | W12:2 | BU | N | K1:3/L2 (main) |
| K1:2/T1 (main) | W13:1 | BN | L | A1:L1 (main) |
| K1:4/T2 (main) | W13:2 | BU | N | A1:L2 (main) |
| Z1:L' (load) | W14:1 | BN | L | A1:L1C (control) |
| Z1:N' (load) | W14:2 | BU | N | A1:L2C (control) |
| Z1:L' (load) | W15:1 | RD | L | S1:31 (coil) |
| S1:32 (coil) | W15:2 | RD | stop | S2:13 |
| S2:14 | W15:3 | RD | start | K1:A1 (coil) |
| S1:32 (coil) | W15:4 | RD | hold | K1:13 (aux NO) |
| K1:14 (aux NO) | W16:2 | RD | hold | K1:A1 (coil) |
| K1:A2 (coil) | W16:1 | BU | N | Z1:N' (load) |
| Z1:PE (earth) | W16:3 | GNYE | PE | PE:2 (filter) |
| A1:PE (earth screw) | W16:4 | GNYE | PE | PE:3 (drive) |
| CN6:2 (24 V) | W17:1 | BU | 24 V | S1:11 (STO1 ch) |
| S1:12 (STO1 ch) | W17:2 | BU | STO1 | CN6:3 (STO1) |
| CN6:2 (24 V) | W17:3 | BU | 24 V | S1:21 (STO2 ch) |
| S1:22 (STO2 ch) | W17:4 | BU | STO2 | CN6:4 (STO2) |

<!-- cables:end -->

## Sources

- Inovance SV680N-INT Series Servo Drive User Guide EN B00 (PS00021314), in refaqt/stoq,
  `modules/inovance/modules/sv680n/docs/datasheets/`. Page numbers are the printed numbers.
- RSF MC 15 catalogue, page 03, in refaqt/stoq, `modules/rsf/docs/datasheets/`.
- LAMOTION ABS read head data sheet V1.44, in refaqt/stoq, `modules/lamotion/docs/datasheets/`.
- Saho Robot MK21 wiring sheet of 2025-12-16: `docs/documentation/maxwell-mk21-motor-wiring-2025-12-16.xls`.
- The earlier page with the same content: [`docs/sv680n-mk21-cabling.html`](../../../../docs/sv680n-mk21-cabling.html).
  The YAML files in this module are now the source.
