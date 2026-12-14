# Drive Electronics

The drive electronics of the compact stage: the cables and plugs from the stage to its Inovance
SV680NS5R5I-GINT servo drive, and the cabinet that holds the drives. The cabinet has room for
three drives, so three stages can run on the test bench.

The layout follows `doqs/docs/architecture.md`. The stage ends at its two plugs: the D-sub 9W4 of
the motor and the 15-pin D-sub of the read head (interfaces `MotorConnectorInterface_v1` and
`EncoderConnectorInterface_v1` in `../../architecture/compact-stage.sysml`). Everything after
those plugs is in this module.

**Status, 2026-12-14:** design only. Nothing is built or measured. The drive is on order
(maqers PO-2026-0004). The cabinet is a concept: the parts are chosen one by one (see
[Parts to find](#parts-to-find)). Pins come from the makers' own documents; each file names its
pages. Before 2026-12-14 this module was named `drive-wiring`.

## Overview

```mermaid
flowchart LR
    subgraph cabinet["Cabinet (room for 3 drives)"]
        X0["X0 IEC inlet C20<br/>2-pole switch, no fuse"] --> X1["X1 L/N terminals"]
        X1 --> F1n["F11..F13 fuse 12 A<br/>one per drive"]
        F1n --> Z1n["Z11..Z13 EMC filter<br/>FN2090-10-06"]
        Z1n --> K1n["K11..K13 contactor<br/>LC1D09, 24 V DC coil"]
        X1 --> F2["F2 fuse"] --> G1["G1 24 V DC supply"]
        S1["S1 emergency stop<br/>2 NC"] -. "2 channels" .-> K2["K2 safety relay"]
        S2["S2 reset, blue"] -. "reset loop" .-> K2
        G1 -.-> K2
        K2 -. "coils" .-> K1n
        PEbar["PE bar and<br/>shield clamp rail"]
        ENTRY["Split cable entry frame<br/>bottom face"]
    end
    subgraph drive["A11 (A12, A13 later): SV680NS5R5I-GINT"]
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
    K1n --> main
    Z1n --> ctrl
    K2 -. "STO1, STO2" .-> CN6
    MK21 -- "-W1 motor power" --> ENTRY --> UVW
    MK21 -- "-W2 PTC pair" --> CN8
    RSF -- "-W3 feedback cable" --> CN7
    LAM -- "-W4 adapter, into -W3" --> CN7
    PC["Windows laptop<br/>InoDriverShop"] -- "USB-C, max 3 m" --> X3["X3 feed-through<br/>USB-C out, USB-A in"]
    X3 -- "USB-A to hub input" --> HUB["A2 USB hub<br/>own 24 V supply"]
    HUB -- "USB-A to USB-C, short" --> CN5
    MASTER["EtherCAT master"] -- "Cat 5e shielded" --> CN3
    drive --- PEbar
```

Only one read head is connected at a time. Both use the same feedback cable `-W3`.

## The cabinet

Decision: [one DIN-rail cabinet for up to three drives](../../../../docs/decisions/2026-12-14_drive-electronics-cabinet.md).

- **Cables in:** the motor, PTC and feedback cables of each stage come in through a **split cable
  entry frame** in the bottom face (icotek KEL type). The cables keep their plugs and plug straight
  into the drive. You unplug a stage at its own plugs (9W4 and 15-pin D-sub). Grommets for
  drives 2 and 3 stay closed until those drives come. The EtherCAT cable in also uses the frame.
- **Mains:** an **IEC inlet C20 with a 2-pole switch** on the left side wall. It has no fuse: no
  inlet with switch and fuse was found (2026-12-14). So every branch inside has its own 2-pole
  fuse: F11 to F13 for the drives, F2 for the 24 V supply. Switch it off and pull the cord to
  make the cabinet dead.
- **Stop:** an **emergency stop button** (red on yellow, 2 NC) and a **blue reset button** on the
  door. They go to a **safety relay** K2. Its three safety contacts switch STO1 of all drives,
  STO2 of all drives, and the coils of the three main contactors. The contactors' NC mirror
  contacts are in the reset loop, so K2 does not restart when a contactor is stuck closed.
- **Per drive:** a 2-pole fuse holder with 12 A fuses, its own EMC filter and its own contactor,
  as the Inovance User Guide asks for one S5R5 on single phase (p. 1523, 1525, 1531). One shared
  filter is allowed only on three-phase supplies (p. 1533).
- **24 V DC:** a DIN-rail supply G1, behind its own fuse F2, feeds K2, the contactor coils, the STO inputs and the USB
  hub. The drive's own 24 V on CN6 pin 2 is not used.
- **USB for InoDriverShop:** one feed-through X3 in the left side wall, with a cap: USB-C
  outside for the laptop, USB-A inside. A short cable goes from its USB-A side to the input of a
  USB hub A2 with its own 24 V supply (the hub found has a USB-B input). The hub has one short
  USB-A to USB-C cable to CN5 of each drive. You set
  up every drive with the door closed. The User Guide asks for a hub with its own power supply
  when the PC has too few ports, and for shielded USB-C cables with a ferrite ring, at most 3 m
  (p. 125).

### Sizes from the drive manual

| Value | For one S5R5 | Source |
| --- | --- | --- |
| Outline, W × H × D | 55 × 170 × 173 mm, plus 75 mm in front for the plugs | Hardware Guide B00, p. 46 (Figure 4-7) |
| Mounting | 2 × M4, 44 mm apart, 160 mm high; 1.3 kg | Same |
| Space around it | 10 mm between drives, 20 mm to the cabinet side, 80 mm above and below. Size C may also stand without a gap | Hardware Guide B00, p. 43 to 44 |
| Continuous input current | 7.9 A rms at rated output, so 23.7 A for three | User Guide B00, p. 1395 |
| Input surge current at power-on | 9.325 A | Same |
| Heat | 38.2 W main circuit at rated output, 16 W control circuit, so up to 163 W for three | Same |
| Cooling | air cooling (fan in the drive) | Same |
| RCD, if there is one | type B, at least 100 mA per drive, at least 300 mA for several | User Guide B00, p. 1527 |

### First layout (front view of the mounting plate)

A first sketch, to change once the parts are chosen. Sizes in mm.

```text
 left wall: X0 IEC inlet, X3 USB-C                             right wall: fan outlet (if needed)
 +--------------------------------------------------------------------------------+
 | cable duct 40                                                                  |
 | DIN rail: X1 | F11 K11 | F12 K12 | F13 K13 | F2 G1 | K2 | X2 | A2 | PE            |  about 90
 | cable duct 40                                                                  |
 |                          80 free above the drives                              |
 | +------+ +------+ +------+   Z11                                              |
 | | A11  | | A12  | | A13  |   Z12   EMC filters on the bare plate,             |  170
 | | 55   | | 55   | | 55   |   Z13   short wires to their drive                 |
 | +------+ +------+ +------+                                                    |
 |                          80 free below the drives                              |
 | shield clamp rail and cable duct 40                                            |
 +-------------------------[ split cable entry frame ]-----------------------------+
 door: S1 emergency stop, S2 reset
```

- Drives: 20 + 55 + 10 + 55 + 10 + 55 + 20 = 225 mm wide. The DIN rail row is about 350 mm of
  parts (estimate, to check with the data sheets). So the mounting plate is about 420 × 600 mm.
- Depth: 173 mm drive + 75 mm for the plugs in front = 248 mm from the plate to the inside of the
  door, at least.
- So the enclosure is about 500 W × 600 H × 300 D mm. This is a first estimate.

### Parts to find

Look for each part (first at conrad.be). For each one you choose, send me the maker's data sheet
(PDF) and the 3D file (STEP). I check it against the "must have" column, add it to the parts
library (refaqt/stoq), and then to the bill of materials and the 3D model. Parts already named by
the Inovance manual are marked "named".

| Tag | Part | Search words | Must have | Now (later) |
| --- | --- | --- | --- | --- |
| | Enclosure, steel, wall mount, with door and mounting plate | schakelkast staal montageplaat | Inside about 500 × 600 × 300 mm; usable depth from plate to door at least 250 mm; IP54 or better; bare (zinc-plated) steel mounting plate; bottom plate we can cut | 1 |
| | DIN rail | DIN-rail 35 mm | TS 35 × 7.5, steel, slotted | 1 |
| | Cable duct with cover | kabelgoot bedradingskanaal | Slotted, about 40 wide × 60 high | 3 m |
| X0 | IEC inlet with switch, no fuse (chosen: Schurter EC11) | apparaatstekker C20 schakelaar | C20, 16 A 250 VAC, 2-pole switch; panel mount | 1 |
| | Mains cord | netsnoer C19 | C19 to Schuko (CEE 7/7), 3 × 1.5 mm², 16 A | 1 |
| X1 | Distribution terminals L, N | doorgangsklem verdeelklem | Push-in or screw, 2.5 mm² or more, 16 A, with jumpers | 1 set |
| F11..F13 | Fuse holder, 2-pole, and fuses | zekeringhouder 10x38 2-polig | 12 A fuses; check I²t against 9.325 A surge (User Guide p. 1523) | 1 (3) |
| F2 | Fuse holder, 2-pole, and fuses for G1 | zekeringhouder 10x38 2-polig | Same holder as F11; fuse value from the G1 data sheet (input current and inrush) | 1 |
| Z11..Z13 | EMC filter (chosen: FN2090-10-06) | Schaffner FN2090-10-06 | Same filter values and case as the named FN2090-8-06 (Schaffner data sheet 2016, p. 2 and 4); 10 A at 40 °C | 1 (3) |
| K11..K13 | Contactor, named | Schneider LC1D09 24V DC | LC1D09 with 24 V DC coil; 1 NC auxiliary that is a mirror contact (check in the data sheet) | 1 (3) |
| K2 | Safety relay | veiligheidsrelais noodstop 24 V | 24 V DC; two-channel emergency stop input with cross-fault detection; monitored manual reset; feedback loop; at least 3 safety NO contacts; contacts that switch the small current of STO inputs (check the minimum load; the STO input current is asked of Inovance: do not order before the answer); PL e or SIL 3 | 1 |
| G1 | 24 V DC power supply, DIN rail | voeding 24V DIN-rail | 24 V DC, about 60 W (check the sum of the coils, K2, the USB hub and a fan) | 1 |
| X2 | 24 V and 0 V terminals | rijgklem | 0.5 to 2.5 mm², blue colours | 1 set |
| X3 | USB feed-through for the wall | USB-C inbouwdoorvoer USB-A | USB-C socket outside, USB-A socket inside, panel mount with a cap, metal body that we can earth; USB 2.0 is enough | 1 |
| A2 | USB hub with its own power supply | USB hub DIN-rail 24V | At least 3 downstream ports (one per drive); supplied from 24 V DC, best on a DIN rail; USB 2.0 or better | 1 |
| | USB cable, feed-through to hub | USB-A naar USB-B kabel | Shielded, short (about 0.3 m); USB-A plug, the other end fits the hub input | 1 |
| | USB cables, hub to drive | USB-A naar USB-C kabel afgeschermd ferriet | Shielded, with a ferrite ring (clip-on is fine), short (about 0.5 m); the hub side fits the hub's ports | 1 (3) |
| S1 | Emergency stop button | noodstop 22 mm | 22 mm hole, red mushroom on yellow, 2 NC with positive opening, twist to release | 1 |
| S2 | Reset button | drukknop blauw 22 mm | 22 mm hole, blue, 1 NO | 1 |
| PE | PE bar or PE terminals | aardklem PE rail | At least 9 points; 4 mm² for each drive | 1 |
| | Shield clamp rail and clamps | afschermklem kabelscherm | 360° clamp for the motor cable (diameter to check), the PTC cable and the feedback cable of each drive | 3 (9) |
| | Split cable entry frame and grommets | icotek KEL kabeldoorvoer | Split frame; its opening must pass the largest plug (D-sub 9W4 and D-sub 15 HD hoods); about 12 grommets for 3 drives plus EtherCAT; grommet sizes from the cable diameters | 1 |
| | Filter fan and outlet filter | filterventilator schakelkast | Only if the heat calculation of the enclosure maker asks for it | (1) |
| | Wire and ferrules | montagedraad H07V-K adereindhuls | 1.5 mm² BN/BU, 0.75 mm² BN/BU, 4 mm² GNYE, 0.5 mm² dark blue and dark blue/white | |

No parts from Israeli makers. No part is chosen because it works with the ODrive.

### How a part goes in

1. You send the data sheet and the STEP file of the part you chose.
2. I check the "must have" column in the maker's data sheet. Each line gets pass, fail or not
   confirmed.
3. I add the part to refaqt/stoq: a row in its brand family, the file addresses and checksums,
   and a FreeCAD file made from the STEP file.
4. I add the part to the bill of materials of this module and to `architecture/drive-electronics.sysml`.
5. When the parts of one zone are in, I place them in the 3D model of the cabinet and route the
   wires in their colours from `manufacturing/cabinet/cabinet.yml`.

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

1. Edit the YAML file in `manufacturing/cables/` or `manufacturing/cabinet/`. The cabinet file
   has the same block of wires for each drive place; change all three.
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
- **EN ISO 13849-1** or **IEC 62061**: the performance level of the stop through the safety
  relay. Not calculated yet, so until then it is a bench emergency stop. See
  `docs/compact-stage-ce-assessment.md`.
- **IEC 60947-5-5** (emergency stop devices) and **IEC 60947-5-1** (control switches, positive
  opening), for S1.

## Open points

- The 9W4 socket and its contacts: rated for about 325 V DC (390 V DC while braking), 2.0 A rms,
  5.9 A rms for 1 s. Not chosen.
- MK21 cable diameter (9.3, 6.8 ± 1 or 8.3 mm in three sources): sets the hood of the 9W4 socket.
- Cable lengths from the stage to the cabinet.
- CN7 plug gender: check on the real drive that CN7 is a socket.
- Colours of LAPP 0035802: DIN 47100 is assumed, not confirmed in the LAPP data sheet.
- LAMOTION CRC inverted or not, and the encoder read rate of the drive (see the table above).
- The fuse: check its I²t against the input surge current (User Guide p. 1523, p. 1395).
- The fuse F2 of the 24 V supply: take its value from the G1 data sheet.
- The wires and terminals from the inlet to the fuses (W01, W02, X1) are protected only by the
  circuit breaker of the socket circuit. Check 1.5 mm² against IEC 60204-1.
- The current rating of the Schurter EC11 inlet: not confirmed in its data sheet yet.
- The IEC inlet (16 A) may be too small for three drives at full load (23.7 A). Measure the input
  current of drive 1 under load before drive 2 is fitted.
- Is the IEC inlet with switch enough as the supply disconnecting device of IEC 60204-1? Not
  confirmed.
- Earth leakage of three filters and three drives: a 30 mA RCD in the socket circuit may trip.
  Check the leakage in the filter data sheet.
- Heat: up to 163 W for three drives. Does the enclosure need a fan?
- STO inputs: COM- of CN6 is put on the 0 V of G1. Check this against a wiring example with an
  external safety relay in the User Guide. The STO input current is not in the Inovance manuals:
  it is asked of Inovance. Each safety contact of the candidate relay (Pilz PNOZ s4) needs at
  least 3 mA. Do not order the relay before the answer.
- USB: does InoDriverShop show three drives on one hub at the same time? Not confirmed. Does
  the 3 m limit count from the laptop to the hub, through the feed-through? Keep that path at
  most 3 m until checked.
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

### Cabinet, 230 VAC to up to three SV680N drives

IEC inlet with switch; fuse, EMC filter and contactor per drive; fused 24 V supply; emergency stop through a safety relay on STO, one USB-C port and a USB hub.

![Cabinet, 230 VAC to up to three SV680N drives](manufacturing/cabinet/cabinet.svg)

Source: [`manufacturing/cabinet/cabinet.yml`](manufacturing/cabinet/cabinet.yml). Parts list: [`cabinet.bom.tsv`](manufacturing/cabinet/cabinet.bom.tsv). Open the drawing on its own to zoom in.

| From | Wire | Colour | Signal | To |
| --- | --- | --- | --- | --- |
| X0:L | W01:1 | BN | L | X1:L |
| X0:N | W01:2 | BU | N | X1:N |
| X0:PE | W01:3 | GNYE | PE | PE:mains |
| X1:L | W02:1 | BN | L | F2:1 (L in) |
| X1:N | W02:2 | BU | N | F2:3 (N in) |
| F2:2 (L out) | W09:1 | BN | L | G1:L |
| F2:4 (N out) | W09:2 | BU | N | G1:N |
| G1:PE | W09:3 | GNYE | PE | PE:G1 |
| G1:+ | W03:1 | BU | +24 V | X2:+24V |
| G1:- | W03:2 | BUWH | 0 V | X2:0V |
| X2:+24V | W04:1 | BU | +24 V | K2:A1 (+24 V) |
| X2:0V | W04:2 | BUWH | 0 V | K2:A2 (0 V) |
| X2:+24V | W04:3 | BU | STO1 feed | K2:13 (STO1 feed) |
| X2:+24V | W04:4 | BU | STO2 feed | K2:23 (STO2 feed) |
| X2:+24V | W04:5 | BU | coil feed | K2:33 (coil feed) |
| K2:S11 (ch 1 out) | W05:1 | BU | ch 1 | S1:11 (ch 1) |
| K2:S21 (ch 2 out) | W05:3 | BU | ch 2 | S1:21 (ch 2) |
| S1:12 (ch 1) | W05:2 | BU | ch 1 | K2:S12 (ch 1 in) |
| S1:22 (ch 2) | W05:4 | BU | ch 2 | K2:S22 (ch 2 in) |
| K2:S33 (reset out) | W06:1 | BU | reset | S2:13 |
| S2:14 | W06:2 | BU | loop | K11:21 (mirror NC) |
| K11:22 (mirror NC) | W06:3 | BU | loop | K12:21 (mirror NC) |
| K12:22 (mirror NC) | W06:4 | BU | loop | K13:21 (mirror NC) |
| K13:22 (mirror NC) | W06:5 | BU | loop | K2:S34 (reset in) |
| X2:+24V | W07:1 | BU | +24 V | A2:+24V (supply) |
| X2:0V | W07:2 | BUWH | 0 V | A2:0V (supply) |
| X3:inside (USB-A) | W08:1 | BK | USB | A2:UP (to X3) |
| X1:L | W11:1 | BN | L | F11:1 (L in) |
| X1:N | W11:2 | BU | N | F11:3 (N in) |
| F11:2 (L out) | W12:1 | BN | L | Z11:L (line) |
| F11:4 (N out) | W12:2 | BU | N | Z11:N (line) |
| Z11:L' (load) | W13:1 | BN | L | K11:1/L1 (main) |
| Z11:N' (load) | W13:2 | BU | N | K11:3/L2 (main) |
| K11:2/T1 (main) | W14:1 | BN | L | A11:L1 (main) |
| K11:4/T2 (main) | W14:2 | BU | N | A11:L2 (main) |
| Z11:L' (load) | W15:1 | BN | L | A11:L1C (control) |
| Z11:N' (load) | W15:2 | BU | N | A11:L2C (control) |
| Z11:PE (earth) | W16:1 | GNYE | PE | PE:Z11 |
| A11:PE (earth screw) | W16:2 | GNYE | PE | PE:A11 |
| K2:14 (STO1) | W17:1 | BU | STO1 | A11-CN6:3 (STO1) |
| K2:24 (STO2) | W17:2 | BU | STO2 | A11-CN6:4 (STO2) |
| A11-CN6:1 (COM-) | W17:3 | BUWH | COM- | X2:0V |
| K2:34 (coils) | W17:4 | BU | coil | K11:A1 (coil) |
| K11:A2 (coil) | W17:5 | BUWH | coil 0 V | X2:0V |
| A2:DN1 (drive 1) | W18:1 | BK | USB | A11-CN5:USB |
| X1:L | W21:1 | BN | L | F12:1 (L in) |
| X1:N | W21:2 | BU | N | F12:3 (N in) |
| F12:2 (L out) | W22:1 | BN | L | Z12:L (line) |
| F12:4 (N out) | W22:2 | BU | N | Z12:N (line) |
| Z12:L' (load) | W23:1 | BN | L | K12:1/L1 (main) |
| Z12:N' (load) | W23:2 | BU | N | K12:3/L2 (main) |
| K12:2/T1 (main) | W24:1 | BN | L | A12:L1 (main) |
| K12:4/T2 (main) | W24:2 | BU | N | A12:L2 (main) |
| Z12:L' (load) | W25:1 | BN | L | A12:L1C (control) |
| Z12:N' (load) | W25:2 | BU | N | A12:L2C (control) |
| Z12:PE (earth) | W26:1 | GNYE | PE | PE:Z12 |
| A12:PE (earth screw) | W26:2 | GNYE | PE | PE:A12 |
| K2:14 (STO1) | W27:1 | BU | STO1 | A12-CN6:3 (STO1) |
| K2:24 (STO2) | W27:2 | BU | STO2 | A12-CN6:4 (STO2) |
| A12-CN6:1 (COM-) | W27:3 | BUWH | COM- | X2:0V |
| K2:34 (coils) | W27:4 | BU | coil | K12:A1 (coil) |
| K12:A2 (coil) | W27:5 | BUWH | coil 0 V | X2:0V |
| A2:DN2 (drive 2) | W28:1 | BK | USB | A12-CN5:USB |
| X1:L | W31:1 | BN | L | F13:1 (L in) |
| X1:N | W31:2 | BU | N | F13:3 (N in) |
| F13:2 (L out) | W32:1 | BN | L | Z13:L (line) |
| F13:4 (N out) | W32:2 | BU | N | Z13:N (line) |
| Z13:L' (load) | W33:1 | BN | L | K13:1/L1 (main) |
| Z13:N' (load) | W33:2 | BU | N | K13:3/L2 (main) |
| K13:2/T1 (main) | W34:1 | BN | L | A13:L1 (main) |
| K13:4/T2 (main) | W34:2 | BU | N | A13:L2 (main) |
| Z13:L' (load) | W35:1 | BN | L | A13:L1C (control) |
| Z13:N' (load) | W35:2 | BU | N | A13:L2C (control) |
| Z13:PE (earth) | W36:1 | GNYE | PE | PE:Z13 |
| A13:PE (earth screw) | W36:2 | GNYE | PE | PE:A13 |
| K2:14 (STO1) | W37:1 | BU | STO1 | A13-CN6:3 (STO1) |
| K2:24 (STO2) | W37:2 | BU | STO2 | A13-CN6:4 (STO2) |
| A13-CN6:1 (COM-) | W37:3 | BUWH | COM- | X2:0V |
| K2:34 (coils) | W37:4 | BU | coil | K13:A1 (coil) |
| K13:A2 (coil) | W37:5 | BUWH | coil 0 V | X2:0V |
| A2:DN3 (drive 3) | W38:1 | BK | USB | A13-CN5:USB |

<!-- cables:end -->

## Sources

- Inovance SV680N-INT Series Servo Drive User Guide EN B00 (PS00021314), in refaqt/stoq,
  `modules/inovance/modules/sv680n/docs/datasheets/`. Page numbers are the printed numbers.
- RSF MC 15 catalogue, page 03, in refaqt/stoq, `modules/rsf/docs/datasheets/`.
- LAMOTION ABS read head data sheet V1.44, in refaqt/stoq, `modules/lamotion/docs/datasheets/`.
- Saho Robot MK21 wiring sheet of 2025-12-16: `docs/documentation/maxwell-mk21-motor-wiring-2025-12-16.xls`.
- The earlier page with the same content: [`docs/sv680n-mk21-cabling.html`](../../../../docs/sv680n-mk21-cabling.html).
  The YAML files in this module are now the source.
