// Requirements for the linear encoder of the compact stage.
//
// The encoder is a job, not a brand. These requirements hold for any
// encoder we buy for this job. A search checks each candidate against them
// and cites each requirement by its short name, for example ENC-03.
//
// An encoder has two parts: a scale (a strip fixed to the base) and a
// reading head (fixed to the carriage). The size limits apply to each.
//
// Rule for a pass or a fail: read the deciding number in the maker's own
// data sheet or manual. A trade article, a shop page or a search result is
// not enough. If the data sheet cannot be opened, the encoder is "not
// confirmed". See docs/mistakes/2026-09-29_loop-rate-from-a-trade-article.md.
//
// Every error value is a half band: "5 µm" means "within +/- 5 µm".
//
// Links to the rest of the stage:
//
// - ENC-03 uses the top speed of the stage (STG-09). Both say 10 m/min
//   (about 0.167 m/s). Until 2026-12-01 both said 3 m/s.
// - ENC-04 allows any output that the chosen servo drive reads directly
//   (DRV-08, EncoderSignal in motor-drive.sysml). For an absolute encoder,
//   BiSS-C, EnDat 2.2 and other serial protocols are all allowed.
// - ENC-02 is the same size as the positioning error of the stage (STG-04).
//   The encoder alone uses the whole budget. See the log entry of
//   2026-10-02.
package LinearEncoderRequirements {
    private import ScalarValues::*;
    private import ISQ::*;
    private import SI::*;

    // ---------------------------------------------------------------------
    // What we know about a candidate encoder
    // ---------------------------------------------------------------------

    enum def EncoderOutput {
        doc /* The kinds of output signal an encoder may have. */
        enum sinCos1Vpp;   // 1 Vpp sine and cosine (analog), usually incremental
        enum bissC;        // BiSS-C (digital, serial), usually absolute
        enum endat22;      // EnDat 2.2 (digital, serial), usually absolute
        enum otherSerial;  // another serial protocol, for example SSI or a drive maker's own
        enum other;
    }

    part def EncoderCandidate {
        doc /*
         * One candidate encoder, as its maker's data sheet describes it.
         * Fill in one of these per encoder in a search.
         */

        // Measuring performance
        attribute resolution : LengthValue;            // smallest step it reports
        attribute accuracy : LengthValue;              // half band, over accuracyLength
        attribute accuracyLength : LengthValue;        // the length that the accuracy holds for
        attribute periodicError : LengthValue;         // half band, within one signal period
        attribute maxSpeed : SpeedValue;               // highest speed at which it still reports
        attribute output : EncoderOutput;
        attribute chosenDriveReadsOutput : Boolean;    // ENC-04: the chosen drive reads this output directly

        // Reading head size
        attribute headWidth : LengthValue;             // across the direction of motion
        attribute headHeight : LengthValue;            // from the scale to the top of the head
        attribute headLength : LengthValue;            // in the direction of motion

        // Scale size
        attribute scaleHeight : LengthValue;           // thickness, with any carrier or tape
        attribute scaleWidth : LengthValue;            // across the direction of motion

        // Allowed angle of the reading head against the scale (half bands, rad)
        attribute allowedRoll : Real;                  // about the direction of motion
        attribute allowedPitch : Real;                 // about the axis across the motion, in the plane of the scale
        attribute allowedYaw : Real;                   // about the axis normal to the scale
    }

    part def HeadMounting {
        doc /*
         * How far the reading head can sit out of line with the scale in our
         * stage. It is the sum of the mounting error and the rotational
         * error motion of the carriage (STG-06). The three values have no
         * number yet. Fill them in from the CAD tolerances, or from a
         * measurement. Half bands, in radians.
         */
        attribute rollDeviation : Real;
        attribute pitchDeviation : Real;
        attribute yawDeviation : Real;
    }

    // ---------------------------------------------------------------------
    // Hard requirements. An encoder that fails one of these is rejected.
    // ---------------------------------------------------------------------
    package Mandatory {

        // --- Measuring performance --------------------------------------------

        requirement def <'ENC-01'> Resolution {
            doc /*
             * The encoder reports steps smaller than 0.2 µm.
             *
             * Resolution is the step size of the output. It is not the
             * accuracy. Use the resolution at the output we use (the
             * position word of the serial protocol, or the resolution that
             * the drive reaches from the 1 Vpp signal), not the resolution
             * of a separate interpolation box.
             */
            subject encoder : EncoderCandidate;
            require constraint { encoder.resolution < 0.2 [µm] }
        }

        requirement def <'ENC-02'> Accuracy {
            doc /*
             * The position error of the encoder is within +/- 5 µm over a
             * length of 200 mm, without any error table in the controller.
             * The data sheet must state the accuracy for 200 mm, or for a
             * longer scale that includes it.
             */
            subject encoder : EncoderCandidate;
            require constraint {
                encoder.accuracy <= 5 [µm] and encoder.accuracyLength >= 200 [mm]
            }
        }

        requirement def <'ENC-03'> MaxSpeed {
            doc /*
             * The encoder keeps reporting the position at speeds above
             * 10 m/min (about 0.167 m/s), the top speed of STG-09. Read the
             * speed that holds at the resolution of ENC-01. A data sheet
             * often gives a lower speed at a finer resolution. Until
             * 2026-12-01 this said 3 m/s; encoders checked before then meet
             * the new value too.
             */
            subject encoder : EncoderCandidate;
            require constraint { encoder.maxSpeed > 0.167 [m/s] }
        }

        requirement def <'ENC-04'> OutputSignal {
            doc /*
             * The chosen servo drive for the linear motor reads the output
             * of the encoder directly, with no converter box in between.
             * This is the only rule for the output. The drive must read
             * the same signal (DRV-08).
             *
             * - 1 Vpp sine and cosine, usually incremental. The drive
             *   reads the signal and divides each period into steps.
             * - A serial protocol, usually absolute. The drive reads the
             *   position as a digital frame. We do not limit ourselves to
             *   BiSS-C. EnDat 2.2 is allowed. Any other protocol is also
             *   allowed, if the drive reads it.
             *
             * Incremental or absolute are both allowed. An incremental
             * encoder needs a reference run after power on. For a serial
             * protocol, the drive must read the full position word of the
             * encoder. Check this by hand against the encoder data sheet
             * and the drive manual.
             *
             * Until the drive is chosen, check the encoder against each
             * drive that is still a candidate. Write down which drives
             * read it.
             */
            subject encoder : EncoderCandidate;
            require constraint { encoder.chosenDriveReadsOutput }
        }

        requirement def <'ENC-05'> PeriodicError {
            doc /*
             * The error that repeats with every signal period is within
             * +/- 0.3 µm. Some makers call it subdivisional error (SDE) or
             * interpolation error. It limits the smoothness of the speed
             * and the stiffness of the position loop.
             */
            subject encoder : EncoderCandidate;
            require constraint { encoder.periodicError <= 0.3 [µm] }
        }

        // --- Reading head size ------------------------------------------------

        requirement def <'ENC-06'> HeadWidth {
            doc /* The reading head is less than 15 mm wide. */
            subject encoder : EncoderCandidate;
            require constraint { encoder.headWidth < 15 [mm] }
        }

        requirement def <'ENC-07'> HeadHeight {
            doc /* The reading head is less than 18 mm high. */
            subject encoder : EncoderCandidate;
            require constraint { encoder.headHeight < 18 [mm] }
        }

        requirement def <'ENC-08'> HeadLength {
            doc /* The reading head is less than 40 mm long. */
            subject encoder : EncoderCandidate;
            require constraint { encoder.headLength < 40 [mm] }
        }

        // --- Scale size -------------------------------------------------------

        requirement def <'ENC-09'> ScaleHeight {
            doc /*
             * The scale is less than 1 mm high, including any carrier or
             * adhesive tape that comes with it.
             */
            subject encoder : EncoderCandidate;
            require constraint { encoder.scaleHeight < 1 [mm] }
        }

        requirement def <'ENC-10'> ScaleWidth {
            doc /* The scale is less than 12 mm wide. */
            subject encoder : EncoderCandidate;
            require constraint { encoder.scaleWidth < 12 [mm] }
        }

        // --- Angle of the reading head against the scale ------------------------

        requirement def <'ENC-11'> AngularTolerance {
            doc /*
             * The reading head may sit out of line with the scale by the
             * angle that our stage gives, in all three directions. The
             * encoder data sheet gives the allowed angle for each:
             *
             * - roll: rotation about the direction of motion
             * - pitch: rotation about the axis across the motion, in the
             *   plane of the scale
             * - yaw: rotation about the axis normal to the scale
             *
             * Makers use other names for the same angles. Map them by the
             * axis, not by the name. Each allowed angle must be at least
             * the angle that the stage gives (HeadMounting).
             *
             * No number is set yet. The stage values in HeadMounting are
             * open. Until they are filled in, this requirement cannot
             * pass or fail: write "not confirmed" and keep the data sheet
             * values for later.
             */
            subject encoder : EncoderCandidate;
            in part mounting : HeadMounting;
            require constraint {
                encoder.allowedRoll >= mounting.rollDeviation
                and encoder.allowedPitch >= mounting.pitchDeviation
                and encoder.allowedYaw >= mounting.yawDeviation
            }
        }
    }

    // ---------------------------------------------------------------------
    // The full set, for one encoder
    // ---------------------------------------------------------------------

    requirement def LinearEncoderSpecification {
        doc /*
         * All requirements for the linear encoder of one compact stage. A
         * candidate passes when it meets every mandatory requirement.
         */
        subject encoder : EncoderCandidate;

        requirement resolution : Mandatory::Resolution;
        requirement accuracy : Mandatory::Accuracy;
        requirement maxSpeed : Mandatory::MaxSpeed;
        requirement outputSignal : Mandatory::OutputSignal;
        requirement periodicError : Mandatory::PeriodicError;
        requirement headWidth : Mandatory::HeadWidth;
        requirement headHeight : Mandatory::HeadHeight;
        requirement headLength : Mandatory::HeadLength;
        requirement scaleHeight : Mandatory::ScaleHeight;
        requirement scaleWidth : Mandatory::ScaleWidth;
        requirement angularTolerance : Mandatory::AngularTolerance;
    }
}
