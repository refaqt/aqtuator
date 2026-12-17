// The drive electronics of the compact stage: the cables and plugs between the
// stage and its servo drive, and the cabinet that holds up to three drives.
//
// The stage ends at its two plugs (MotorConnectorInterface_v1 and
// EncoderConnectorInterface_v1 in ../../architecture/compact-stage.sysml).
// This module starts there. The drive in the current design is named in
// README.md; its ports below use the names of its manual (CN7, CN8, ...).
//
// The wire-by-wire design is in manufacturing/cables/*.yml and
// manufacturing/cabinet/*.yml (WireViz). This file says only what joins
// what. Tags follow IEC 81346: -W cable, -X plug.
package DriveElectronics {
    private import ScalarValues::*;
    private import ISQ::*;
    private import SI::*;
    private import '../../../architecture/compact-stage.sysml'::CompactStage::*;

    // ---------------------------------------------------------------------
    // Interfaces on the drive side
    // ---------------------------------------------------------------------

    port def DriveMotorTerminalInterface_v1 {
        doc /* Motor terminal of the drive: U, V, W, PE (spring plug). */
    }

    port def DriveThermalInputInterface_v1 {
        doc /*
         * CN8 of the drive: pin 1 PTC, pin 2 COM- (drive 24 V return). The
         * input trips between 1.8 and 3.85 kOhm (User Guide p. 132 to 134).
         */
    }

    port def DriveEncoderPortInterface_v1 {
        doc /*
         * CN7 of the drive, 15-pin high density D-sub: 14/15 clock,
         * 5/10 data, 8 +5 V (below 200 mA), 9 GND, housing PE
         * (User Guide p. 128).
         */
    }

    port def AltEncoderConnectorInterface_v1 {
        doc /*
         * The 9-pin D-sub male plug of the second read head option
         * ("-M" pin layout): 4 and 5 +5 V, 8 and 9 0 V, 2/3 MA+/-,
         * 6/7 SLO+/-, housing shield (LAMOTION ABS data sheet V1.44,
         * page 06). The adapter W4 turns it into
         * EncoderConnectorInterface_v1.
         */
    }

    port def MainsInterface_v1 {
        doc /* 230 VAC single phase, TN system, with PE. */
    }

    port def MainsInterface_v2 {
        doc /*
         * IEC 60320 C20 inlet with a 2-pole switch, 16 A 250 VAC, on the
         * side wall of the cabinet. No fuse in the inlet: each branch
         * inside has its own. 230 VAC single phase,
         * TN system only (User Guide p. 94). Replaces v1 (a mains plug on
         * a fixed cord) from 2026-12-14. Three drives at rated output draw
         * 23.7 A (p. 1395), more than this inlet: see the open points.
         */
    }

    port def CommissioningInterface_v1 {
        doc /*
         * One USB-C socket (feed-through X3, USB-A inside) in the left side
         * wall of the cabinet, with a cap. Inside, a USB hub with its own
         * 24 V supply reaches CN5 of every drive. Shielded USB-C cable with a ferrite
         * ring, at most 3 m (User Guide p. 125). For InoDriverShop on a
         * Windows laptop.
         */
    }

    port def StoInterface_v1 {
        doc /*
         * CN6 of the drive used with an outside safety relay: pin 3 STO1
         * and pin 4 STO2 get 24 V only through the relay's safety
         * contacts; pin 1 COM- on the 0 V of the 24 V supply; pin 2 (the
         * drive's own 24 V) not used (User Guide p. 126). Wires 0.3 to
         * 0.8 mm2, at most 30 m (p. 127).
         */
    }

    // ---------------------------------------------------------------------
    // Parts
    // ---------------------------------------------------------------------

    part def MotorPowerCable {
        doc /* -W1: 4 x 1 mm2, shielded. X1 (9W4 socket) to the motor terminal. */
        port stageEnd : ~MotorConnectorInterface_v1;
        port driveEnd : ~DriveMotorTerminalInterface_v1;
    }

    part def ThermalSensorCable {
        doc /* -W2: one shielded pair, from X1 pins 1 and 2 to CN8 pins 1 and 2. */
        port stageEnd : ~MotorConnectorInterface_v1;
        port driveEnd : ~DriveThermalInputInterface_v1;
    }

    part def FeedbackCable {
        doc /* -W3: 4 twisted pairs, 0.25 mm2, shielded. X4 (15-pin socket) to X5 (CN7 plug). */
        port stageEnd : ~EncoderConnectorInterface_v1;
        port driveEnd : ~DriveEncoderPortInterface_v1;
    }

    part def EncoderAdapter {
        doc /* -W4: X6 (9-pin socket) to X7 (15-pin plug, into X4). */
        port headEnd : ~AltEncoderConnectorInterface_v1;
        port cableEnd : EncoderConnectorInterface_v1;
    }

    part def DriveSupplyBranch {
        doc /*
         * One drive place in the cabinet: 2-pole fuse holder with 12 A
         * fuses (F1n), EMC filter FN2090-10-06 (Z1n) and contactor LC1D09
         * with a 24 V DC coil (K1n). Control power L1C, L2C comes from the
         * filter, before the contactor (manufacturing/cabinet/cabinet.yml).
         */
    }

    part def SafetyStop {
        doc /*
         * Emergency stop button S1 (2 NC), blue reset button S2 and safety
         * relay K2. K2 switches STO1 and STO2 of every drive and the
         * contactor coils; the contactor mirror contacts are in its reset
         * loop. Performance level not calculated yet. One STO port per
         * drive place, to CN6 of that drive. The STO input current must be
         * above the minimum contact load of K2: asked of Inovance.
         */
        port sto : StoInterface_v1[3];
    }

    part def Cabinet {
        doc /*
         * Steel enclosure with DIN rail, room for three drives. IEC inlet
         * X0 (switch, no fuse), distribution X1, 24 V supply G1 behind its
         * own fuse F2, one supply branch per
         * drive, the safety stop, a USB-C feed-through X3 with a USB hub
         * A2, PE bar, shield clamp rail and a split cable entry frame in
         * the bottom face. Decision:
         * docs/decisions/2026-12-14_drive-electronics-cabinet.md.
         */
        part branch : DriveSupplyBranch[3];
        part safetyStop : SafetyStop;
        port mains : ~MainsInterface_v2;
        port commissioning : CommissioningInterface_v1;
    }

    part def DriveElectronics {
        doc /*
         * The drive electronics: the cabinet and one set of cables for one
         * compact stage (each later stage gets its own set). The feedback
         * cable takes either read head: the first directly, the second
         * through the adapter.
         */
        part motorPowerCable : MotorPowerCable;
        part thermalSensorCable : ThermalSensorCable;
        part feedbackCable : FeedbackCable;
        part encoderAdapter : EncoderAdapter;
        part cabinet : Cabinet;

        port motorPower : ~MotorConnectorInterface_v1;
        port encoderSignal : ~EncoderConnectorInterface_v1;
        port mains : ~MainsInterface_v2;
        bind motorPower = motorPowerCable.stageEnd;
        bind encoderSignal = feedbackCable.stageEnd;
        bind mains = cabinet.mains;
    }
}
