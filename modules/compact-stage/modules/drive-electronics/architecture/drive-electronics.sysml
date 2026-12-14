// The drive electronics of the compact stage: the cables and plugs between the
// stage and its servo drive, and the bench cabinet around the drive.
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

    part def BenchCabinet {
        doc /*
         * Fuse, EMC filter, contactor with start and stop, emergency stop
         * on STO, PE bar (manufacturing/cabinet/bench-cabinet.yml). The
         * emergency stop is for the bench only: not a safety function.
         */
        port mains : ~MainsInterface_v1;
    }

    part def DriveElectronics {
        doc /*
         * One set of drive electronics for one compact stage. The feedback
         * cable takes either read head: the first directly, the second
         * through the adapter.
         */
        part motorPowerCable : MotorPowerCable;
        part thermalSensorCable : ThermalSensorCable;
        part feedbackCable : FeedbackCable;
        part encoderAdapter : EncoderAdapter;
        part benchCabinet : BenchCabinet;

        port motorPower : ~MotorConnectorInterface_v1;
        port encoderSignal : ~EncoderConnectorInterface_v1;
        port mains : ~MainsInterface_v1;
        bind motorPower = motorPowerCable.stageEnd;
        bind encoderSignal = feedbackCable.stageEnd;
        bind mains = benchCabinet.mains;
    }
}
