# One DIN-rail cabinet for up to three drives, with a split cable entry, an IEC inlet and a safety relay

- **Date:** 2026-12-14
- **Status:** Accepted

## Context

The drive electronics of the compact stage (module
`modules/compact-stage/modules/drive-electronics/`, before 2026-12-14 named `drive-wiring`) had a
wiring list for one bench cabinet and one Inovance SV680NS5R5I-GINT drive, but no real cabinet.
The test bench will get up to three stages, so up to three drives. Niels Bosmans chose the options
below on 2026-12-14. The parts are chosen one by one later: Niels finds them (first at conrad.be),
and each part goes into the parts library refaqt/stoq before it goes into the 3D model.

## Decision

- **One steel cabinet** with a mounting plate and DIN rails holds all the electronics. It has room
  for three drives from the start; drive 1 is fitted now.
- **Motor and encoder cables enter through a split cable entry frame** with grommets (the icotek
  KEL type) in the bottom face. The ready-made cables pass with their plugs on and plug straight
  into the drives. The stage is unplugged at its own plugs (9W4 motor, 15-pin D-sub encoder). Why:
  this is the usual practice for drive cabinets, it needs the fewest parts, and the encoder signal
  passes no extra plug. Unused grommets stay closed until drives 2 and 3 come.
- **Mains enters through an IEC appliance inlet with a switch and a fuse** on a side wall. Its
  rating must carry the sum of the drives (see Consequences). *Changed the same day:* no inlet
  with switch and fuse was found at the shops, so the inlet has a 2-pole switch only, and the
  24 V supply gets its own fuse F2 (see the
  [supplier check](../log/2026-12-14_drive-electronics-supplier-check.md)).
- **The emergency stop goes into a safety relay.** One button with two NC contacts feeds two
  channels of the relay. The relay's safety contacts switch STO1 and STO2 of every drive and the
  coils of the main contactors. A blue reset button restarts it. The contactors' mirror contacts
  are in the relay's feedback loop. This replaces the bench-only stop of 2026-12-10, which put the
  button straight on STO and on a 230 VAC coil.
- **24 V DC from a DIN-rail power supply** for the relay, the contactor coils and the STO inputs.
  The drive's own 24 V on CN6 pin 2 is no longer used.
- **One fuse, one EMC filter and one contactor per drive**, as the Inovance User Guide names them
  for one S5R5 on single phase (Tables 23-1, 23-3, 23-9). One shared filter is not allowed here:
  the User Guide allows it only for three-phase supplies (section 23.2.8.2, p. 1533).
- **One USB-C port for setting up all drives.** A USB-C feed-through in the side wall, and inside
  a USB hub with its own 24 V supply, with one short cable to CN5 of each drive. So the drives are
  set up with the door shut. The User Guide recommends a hub with its own power supply when the
  PC has too few ports (p. 125). Niels chose this after the first version of this decision.
- **CAD is built headless first** (FreeCADCmd in the cloud session). Niels opens and saves the
  result in FreeCAD with a window. If headless fails, we connect his computer through Remote
  Control.

## Consequences

- **The inlet may be too small for three drives at full load.** One S5R5 on single phase draws
  7.9 A rms continuous at its rated output (User Guide p. 1395). Three draw 23.7 A, more than an
  IEC C20 inlet (16 A). With the MK21 motor (2.0 A rms continuous, against 5.5 A rms rated for the
  drive) the real current is lower, but that is an estimate, not a value from a data sheet.
  Measure the input current of drive 1 under load before drive 2 is fitted. If three drives need
  more than 16 A, the IEC inlet is replaced by a fixed cord, a cable gland and a lockable isolator.
- **Is the IEC inlet with switch enough as the "supply disconnecting device" of IEC 60204-1 for a
  plug-connected bench machine?** Not confirmed. Check in the standard before the technical file.
- **Earth leakage:** three EMC filters and three drives leak current to PE. The User Guide asks
  for a type B RCD of at least 100 mA per drive or 300 mA for several (p. 1527). A normal socket
  circuit may have a 30 mA RCD that trips. Check the leakage in the filter data sheet.
- **Heat:** each drive makes 38.2 W in the main circuit at rated output and 16 W in the control
  circuit (p. 1395), so up to 163 W for three. The cabinet probably needs a filter fan. Check with
  the cabinet maker's heat calculation.
- The cabinet wiring file is now `manufacturing/cabinet/cabinet.yml`, for three drives. The tests
  check the safety structure in it.
- The safety relay makes a real safety function possible. Its performance level is not
  calculated yet (EN ISO 13849-1). Until then, call it a bench emergency stop.
