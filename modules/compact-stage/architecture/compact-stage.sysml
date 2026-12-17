// The compact stage: its requirements, its parts, and the interfaces between
// its parts.
//
// Requirements: STG-01 to STG-15 hold for the whole stage: its size, its
// accuracy, its speed, its force and its load. A design review or a
// measurement campaign can cite each one by its short name. The servo drive
// has its own requirements in motor-drive.sysml.
//
// Rule for a pass or a fail: a bought part (a guide, a motor, an encoder)
// passes only on the deciding number in the maker's own data sheet or
// manual. A trade article, a shop page or a search result is not enough.
// See docs/mistakes/2026-09-29_loop-rate-from-a-trade-article.md.
//
// Every error value is a half band: "5 µm" means "within +/- 5 µm".
//
// Structure:
//
// The compact stage is one assembly of five parts that we make:
//
//   compact-stage
//     base             the fixed body; it mounts on the machine
//     carriage-bottom  the moving part inside the base
//     carriage-top     the moving part above the base; the load mounts on it
//     sealing-strip    a strip that closes the slot in the top of the base;
//                      six M4 screws hold it on the base
//
// The CAD of each part is in cad/parts/<part>/. The assembly is in
// cad/assemblies/compact-stage/.
//
// Rule: every pair of parts that touch has an interface. The interface is a
// port def below, a port on each part (the plain port on one side, the
// conjugate ~ port on the other), and a connection in CompactStage. The
// version is part of the name: a change that no longer fits the old part is
// a new version (_v2), not an edit of _v1.
//
// Bought parts come from the parts library in modules/stoq/. The two guide
// rails and the two magnet tracks (stators) of the linear motor are in this
// file, with their interfaces to the base. The four guide blocks and the
// forcer (the coil part of the motor) are in this file, with their
// interfaces to carriage-bottom. The linear encoder is in this file too: the
// read head on carriage-bottom, the scale on the base.
// The ten seal strip rollers are in this file, with their interface to
// the carriage halves. Each roller is an assembly of standard parts and one
// sleeve we make. See docs/decisions/2026-10-28_seal-strip-rollers-on-flanged-ball-bearings.md.
// Not modelled yet: the screws, and the interface between a roller and the
// sealing strip.
//
// Not modelled yet either: the interface between a guide block and its
// rail. It needs a choice first: which row of blocks (a or b) runs on the
// reference rail.
//
// The interfaces below say what joins what. Most hold no dimensions yet.
// Add a dimension when the CAD fixes it, and keep it the same in both.
package CompactStage {
    private import ScalarValues::*;
    private import ISQ::*;
    private import SI::*;

    // ---------------------------------------------------------------------
    // Interfaces to the outside. These are the interfaces of the whole
    // module, and okh.toml lists them too, under [[provides-interface]].
    // ---------------------------------------------------------------------

    port def BaseMountInterface_v1 {
        doc /*
         * The bottom face of the base, where the stage screws onto the
         * machine. The screw holes follow the grid of STG-14.
         *
         * Twelve M5 screws go down through the base. The clearance holes
         * are 5.5 mm, in two rows along the travel: y = 5 mm and
         * y = 205 mm, so the rows are 200 mm apart. In each row, six holes
         * sit at x = 20 mm to 420 mm, 80 mm apart. Each hole has a slot
         * from the top down to the 10 mm floor for the screw head.
         *
         * The bottom face has a 0.5 mm recess from y = 40 mm to
         * y = 170 mm. Only the two outer strips, 40 mm wide, touch the
         * machine. So the base does not rock on a surface that is not
         * perfectly flat.
         */
        attribute holePitch : LengthValue = 80 [mm];        // along the travel
        attribute rowDistance : LengthValue = 200 [mm];     // across the travel
        attribute screwCount : Natural = 12;
    }

    port def CarriageMountInterface_v2 {
        doc /*
         * The top face of carriage-top, where the load screws onto the
         * stage. The screw holes follow the grid of STG-14.
         *
         * Twelve M5 threaded holes, blind, from the top face. They sit in
         * four rows at x = -100, -80, 80 and 100 mm from the carriage
         * centre. In each row, the holes sit at y = -80 mm, 0 and 80 mm.
         * The outer rows (x = -100 and 100 mm, 200 mm apart) match the
         * base holes (BaseMountInterface_v1) of a second stage turned by
         * 90 degrees, so two stages make a cross table. The upper base
         * then sits 40 mm off the carriage centre, along its own travel.
         * The inner rows are 20 mm inside the outer rows.
         *
         * Thread depths, limited by the pockets underneath:
         * - outer rows, all three holes: 6.5 mm of thread (7.5 mm drill),
         *   because the roller pockets leave 8.5 mm of material. Since
         *   version 2 the middle roller pocket lies under the holes at
         *   y = 0 too. In version 1 these two holes had 10 mm of thread.
         * - inner rows: 10 mm of thread (11 mm drill), because a recess in
         *   the bottom face leaves 14 mm of material. Version 1: 9 mm.
         * Use M5 screws that reach no deeper than the thread.
         *
         * The middle of the top face has a 0.5 mm recess, 150 mm by
         * 150 mm. The load only touches the face around it, where the
         * screw holes are.
         */
        attribute holePitch : LengthValue = 80 [mm];        // across the travel
        attribute rowDistance : LengthValue = 200 [mm];     // outer rows, along the travel
        attribute innerRowDistance : LengthValue = 160 [mm]; // inner rows, along the travel
        attribute screwCount : Natural = 12;
    }

    port def MotorConnectorInterface_v1 {
        doc /*
         * The electrical end of the motor: the D-sub 9W4 male plug at the
         * end of the MK21 forcer cable. The cable runs through the motor
         * cable clamp; the plug hangs outside the stage. The drive electronics
         * (modules/drive-electronics) plugs a 9W4 socket onto it.
         *
         * Pins, from the Saho Robot MK21 wiring sheet of 2025-12-16
         * (docs/documentation/maxwell-mk21-motor-wiring-2025-12-16.xls):
         * A1 phase U, A2 phase V, A3 phase W, A4 protective earth (PE),
         * 1 and 2 the motor temperature sensor, 3 to 5 empty (no Hall
         * sensors). The sensor is three PTC in series, at most 30 V
         * (see MaxwellMK21 in motor-drive.sysml). The plug housing
         * carries the cable shield.
         *
         * The phases see the drive bus: about 325 V DC on 230 VAC, up to
         * 390 V DC while braking. Current: 2.0 A rms continuous, 5.9 A rms
         * for 1 s (MAXWELL MK2 data sheet).
         */
        attribute powerContactCount : Natural = 4;
        attribute signalContactCount : Natural = 5;
        attribute continuousCurrent : ElectricCurrentValue = 2.0 [A];  // rms
        attribute peakCurrent : ElectricCurrentValue = 5.9 [A];        // rms, for 1 s
    }

    port def EncoderConnectorInterface_v1 {
        doc /*
         * The electrical end of the linear encoder: a 15-pin D-sub male
         * plug (2 rows) at the end of the 0.5 m read head cable, with the
         * RSF pin layout for BiSS C unidirectional (BiSS/Cu), from the RSF
         * MC 15 catalogue, page 03:
         * 4 UP (supply), 12 sensor UP, 2 0 V, 10 sensor 0 V,
         * 5 SLO+, 13 SLO- (data), 8 MA+, 15 MA- (clock),
         * housing: shield.
         *
         * The RSF AK MC 15 B head has this plug. The LAMOTION ABS head has
         * a 9-pin plug; the adapter in modules/drive-electronics turns it into
         * this interface, so the drive side does not change.
         *
         * Supply: 5 V from the drive. RSF: typically 100 mA at 5 V.
         * LAMOTION: 5 V +-10 %, below 350 mA (data sheet V1.44, page 03).
         */
        attribute pinCount : Natural = 15;
        attribute supplyVoltage : Real = 5.0;  // V DC, from the drive encoder port
    }

    // ---------------------------------------------------------------------
    // Interfaces between the parts of the stage
    // ---------------------------------------------------------------------

    port def CarriageJointInterface_v3 {
        doc /*
         * carriage-bottom and carriage-top screw together, and move as one
         * body. carriage-bottom is screwed onto the guide blocks. It has no
         * connection with the base.
         *
         * The sealing strip runs through the carriage, over carriage-bottom
         * and under carriage-top. The strip never touches either carriage
         * half, so the strip has no interface with them. Only the rollers
         * in the carriage touch the strip. They are bought parts and come
         * later.
         *
         * The two side strips of carriage-bottom (11 mm wide) sit in the
         * two side pockets under carriage-top. The top of each strip
         * touches the ceiling of its pocket. Over the middle of
         * carriage-bottom, carriage-top stays 2 mm higher. The ends of
         * carriage-top stay 0.5 mm above the base.
         *
         * Six M4 screws go down through carriage-top into carriage-bottom:
         * three in the middle of each side strip, 58 mm apart along the
         * travel, the middle one at the centre of the carriage. Each hole
         * in carriage-top has a counterbore for the screw head. In
         * carriage-bottom the holes are threaded and blind, 9 mm deep,
         * because the base is only 0.5 mm under the strips. Use M4x12
         * screws (ISO 4762): about 8 mm of the screw goes into the thread.
         * A screw longer than 12 mm can touch the bottom of the hole.
         *
         * There is no screw in the middle of the carriage. The sealing
         * strip runs there, in the 2 mm gap between the two halves.
         *
         * Position along the travel (X) and sideways (Y) is set at the -X
         * end only (Niels Bosmans, 2026-12-16):
         * - Two M4 x 25 pull screws (ISO 4762) go along X through the -X
         *   end wall of carriage-top, 5 mm from each side face.
         * - -Y screw: 15 mm deep counterbore. It screws 8 mm into the -X end
         *   face of the -Y strip and pulls that strip against the pocket
         *   end wall. That end wall is the X reference.
         * - +Y screw: 16 mm deep counterbore. The -X end of the +Y strip is
         *   one 45 deg face over the full strip height, with a 2 mm flat at
         *   the outer side. carriage-top has the matching face. This 45 deg
         *   face is the only contact at the +Y / -X corner (Niels Bosmans,
         *   2026-12-17): the 2 mm flat has a 0.1 mm gap to the end wall,
         *   and the inner face a 0.1 mm gap to the pocket wall. The screw
         *   enters the strip through the 45 deg face and has 6 mm of thread
         *   from that face. Its pull on the 45 deg face pulls carriage-top
         *   to -X and -Y.
         * - At the +X end each strip has a 0.1 mm gap to the end wall.
         * - So the -Y pocket wall of carriage-top presses on the inner
         *   face of the -Y strip: that is the Y reference. Over its +X half
         *   the -Y wall is set back 0.1 mm (relief), so it touches at the
         *   -X end. The +Y strip is 10.9 mm wide where carriage-top reaches
         *   it (above the slopes), which gives a 0.1 mm gap on +Y.
         * The inner faces exist only above the slopes at the two ends. In
         * the middle both parts are flat at the contact plane.
         *
         * Strips: each side strip is 146 mm long. A through notch at each
         * strip end cuts the strip and the slope beside it; the notch has
         * an R 6 mm round into the slope (R 6.1 mm on +Y). On +Y at the -X
         * end one R 4 mm round runs from the notch wall into the 45 deg
         * face, so the notch has no sharp corner there. The tip of the
         * carriage-top block behind the 45 deg face has an R 0.5 mm round,
         * so it keeps 0.1 mm to the slope that this R 4 mm round leaves.
         *
         * Corners: the inside corners of the pockets in carriage-top have
         * relief cuts of R 3.5 mm, so the sharp strip corners fit. Each
         * circle passes through its sharp pocket corner. Between the 45 deg face and the end flat there is no
         * relief: carriage-top has the R 4 mm round the end mill leaves, and
         * the strip corner has an R 4 mm round, so the two clear.
         *
         * v2 (2026-12-16): the X and Y location above, the pull screws, and
         * the vertical hole pitch 66 mm (was 74.1 mm), so that the pull
         * screw threads stay 2.35 mm clear of the outer vertical holes.
         * v3 (2026-12-17): a wider 45 deg face with a 1 mm flat, the only
         * contact at the +Y / -X corner; +Y pull thread 6 mm from that
         * face; corner reliefs in carriage-top and slope reliefs in
         * carriage-bottom; vertical hole pitch 64 mm, so the +Y pull thread
         * keeps 2.39 mm to the outer vertical hole. Later the same day:
         * strips 146 mm (was 160), 2 mm end flat, R 4 mm rounds at the end
         * of the 45 deg face, rounds in the notches instead of slots,
         * vertical hole pitch 58 mm; one R 4 mm round from the +Y notch wall
         * into the 45 deg face, and an R 0.5 mm round on the carriage-top
         * wedge tip (45 deg contact 9.7 mm long). Then all corner reliefs
         * R 3.5 mm (were R 4 mm and R 4.5 mm), for more Y contact on the
         * -Y wall.
         *
         * In the CAD, the frame IF_carriage_joint sits on the contact
         * plane, at the centre of the carriage, in both parts. Z points
         * up, from carriage-bottom into carriage-top. X runs along the
         * travel, towards the start of the carriage. The two frames are
         * the same place, so the joint needs no offset.
         */
        attribute holePitch : LengthValue = 58 [mm];        // along the travel
        attribute screwCount : Natural = 6;
        attribute pullScrewCount : Natural = 2;               // along X, at the -X end
        attribute pullScrewInset : LengthValue = 5 [mm];      // from each side face
        attribute endGap : LengthValue = 0.1 [mm];            // at the +X strip ends
        attribute sideGap : LengthValue = 0.1 [mm];           // on +Y, and the -Y relief
        attribute jointFaceAngle : Real = 45.0;               // deg, +Y strip, -X end
        attribute jointEndFlat : LengthValue = 2 [mm];        // outer flat beside the 45 deg face
        attribute pullThreadPlusY : LengthValue = 6 [mm];     // from the 45 deg face
        attribute pullThreadMinusY : LengthValue = 8 [mm];    // from the -X strip end
        attribute cornerReliefRadius : LengthValue = 3.5 [mm]; // carriage-top pocket corners
        attribute jointRoundRadius : LengthValue = 4 [mm];    // milled rounds at the 45 deg face
        attribute wedgeTipRadius : LengthValue = 0.5 [mm];   // carriage-top, inner end of the 45 deg face
        attribute stripLength : LengthValue = 146 [mm];       // each side strip of carriage-bottom
    }

    port def BlockMountInterface_v4 {
        doc /*
         * A guide block screws to the bottom face of carriage-bottom. The
         * block sits in a pocket. Its top face touches the floor of the
         * pocket. Two M4 screws go down through the carriage into the
         * threaded holes of the block. Each hole has a counterbore on the
         * top face of the carriage for the screw head.
         *
         * The carriage has four blocks, in two rows along the travel.
         * Row a is at x = 35 mm in the carriage, row b at x = 173 mm.
         * "Start" is the end of the carriage where the motor cable leaves
         * (y = 21 mm), "end" is the other end (y = 159 mm). The names do
         * not say which row runs on the reference rail.
         *
         * v3 (2026-12-08): the blocks are THK SSR15XV1UU (no E2 unit).
         * The grease nipple of each block sticks out 5.5 mm past one end.
         * The nipples of all four blocks point to the centre of the
         * carriage (Niels Bosmans), so nothing sticks out past the
         * carriage ends. The hole pattern does not change: 2 x M4 x 7
         * threads 26 mm apart, at the middle of the block length.
         *
         * Reference sides: on a THK block the reference side is the side
         * opposite the THK logo (catalogue 515-3E, A1-553). The two blocks
         * on one rail face opposite ways, so their reference sides are on
         * opposite sides of the rail. THK can reverse the nipple side when
         * the order says so (A1-553). The order must say it for one block
         * on each rail, so that every reference side touches a shoulder of
         * carriage-bottom. Not confirmed with THK yet.
         *
         * v4 (2026-12-14): the shoulder of carriage-bottom against the inner
         * side of each block is at most 5.5 mm high, measured down from the
         * block top face (THK 515-3E A1-543, SSR15X: H2 = 5.5 mm). Below it
         * the pocket wall is set back 0.5 mm over the block length (40.3 mm)
         * down to the floor, because the resin layer of the block may stick
         * out 0.3 mm (D in the same table). Before v4 the wall touched the
         * block over 10 mm.
         *
         * In the CAD, the frames IF_block_a_start_mount,
         * IF_block_b_start_mount, IF_block_a_end_mount and
         * IF_block_b_end_mount sit on the floor of each pocket, at the
         * centre of the two holes. Z points down, into the block. X runs
         * along the rail, from the end of the carriage towards its
         * centre. They join the frame IF_mount_top of the block.
         */
        attribute holePitch : LengthValue = 26 [mm];        // across the rail
        attribute holesPerBlock : Natural = 2;
    }

    port def ForcerMountInterface_v1 {
        doc /*
         * The forcer of the linear motor screws to the bottom face of
         * carriage-bottom. It sits in a pocket between the rows of guide
         * blocks, with its coils facing down, towards the magnet tracks.
         * The hole pattern sits 16 mm off the centre of the carriage,
         * away from the cable end. That leaves room for a slot for the
         * motor cable.
         * Six M4 screws go down through the carriage into the threaded
         * holes of the forcer. The screw length is not chosen yet.
         *
         * The holes are in two rows along the travel. The cable end of
         * the forcer points to the start of the carriage, where the cable
         * slot is.
         *
         * In the CAD, the frame IF_forcer_mount sits on the floor of the
         * pocket, on the middle hole, halfway between the rows. Z points
         * down, into the forcer. X runs along the travel, away from the
         * cable end. It joins the frame IF_mount_top of the forcer.
         *
         * 2026-12-14: the pocket ceiling (the mount face) is 3 mm lower than
         * before, z 17 mm in carriage-bottom, because the magnet tracks lie
         * in a 3 mm pocket in the base. The air gap does not change.
         */
        attribute holePitch : LengthValue = 35 [mm];        // along the travel
        attribute rowSpacing : LengthValue = 50 [mm];
        attribute holesPerRow : Natural = 3;
    }

    port def SlotSealInterface_v1 {
        doc /*
         * The sealing strip lies in a pocket 0.15 mm deep in the top of the
         * base, so its top is level with the top of the base. It closes the
         * slot along the whole travel. Magnets in a 3 mm wide ring pocket,
         * 0.5 mm below the strip pocket, hold it down around the slot. The
         * ring is cut in two at each preload bolt.
         *
         * The pocket is 186 mm wide over the strip body, the strip 185.6 mm:
         * 0.2 mm on each side, and also 0.2 mm on each side to the 186 mm
         * slope openings of the carriage.
         */
        attribute pocketDepth : LengthValue = 0.15 [mm];
    }

    port def MagnetRingInterface_v1 {
        doc /*
         * Two slots for the magnet strips, in the floor of the strip pocket,
         * one along each long side of the slot in the base: 3 mm wide,
         * 0.5 mm deep, with round ends. One 417.5 mm strip lies in each slot,
         * adhesive face down. Its top is level with the floor of the strip
         * pocket. The ends of the strip have no magnets: the end clamps hold
         * them.
         *
         * Base frame IF_magnet_* at a corner of the adhesive face of each
         * strip, Z up, X along the strip. It joins the frame IF_end of the
         * strip. a is the low-y side.
         */
        attribute ringWidth : LengthValue = 3 [mm];
        attribute ringDepth : LengthValue = 0.5 [mm];
    }

    port def StripScrewInterface_v2 {
        doc /*
         * Preload: one eccentric bolt NBK SLEC-M4-B at each strip end,
         * upright, on the middle line, 8.25 mm from each base end (stoq
         * nbk/slec-b, EccentricScrewMountInterface 1.0). The head is 7 mm
         * across and 3 mm high and sits 0.4 mm off the screw axis. Round the
         * bolt the base end wall bulges 3.5 mm into the cavity (carriage-
         * bottom has a dent as deep, so the crash gap stays 2 mm).
         *
         * Base hole, from the top: a counterbore 8.4 mm, 2.89 mm deep (the
         * turning head keeps 0.3 mm to its wall and at least 0.2 mm to its
         * floor), then a guide bore 4.5 mm H8, 5.5 mm deep, then the M4
         * thread. The counterbore wall ends 1.05 mm before the cavity.
         *
         * Strip: one slot at each end, cut square to the flat sheet. It is
         * 7.4 mm wide along the strip, with a straight part 0.8 mm long
         * across the strip and round ends (R3.7). Its outer straight side
         * touches the head 3.5 mm outside the screw axis, where the strip
         * slopes about 20 degrees on the ramp. At mid-stroke (offset across
         * the strip) the middle of the strip is at the middle of the head
         * height. A quarter turn either way moves that strip end 0.4 mm, so
         * each bolt gives 0.8 mm and the two ends 1.6 mm. The slot ends
         * 1.02 mm before the cavity, so the strip still closes it.
         *
         * Then the end clamps are tightened and the bolts come out. At
         * mid-stroke the head stands 0.48 mm above the base top.
         */
        attribute pull : ForceValue = 270 [N];
        attribute headOffset : LengthValue = 0.4 [mm];
        attribute counterboreDiameter : LengthValue = 8.4 [mm];
        attribute guideBoreDiameter : LengthValue = 4.5 [mm];
    }

    port def PreloadBoltMountInterface_v1 {
        doc /*
         * The hole in the base that one eccentric preload bolt NBK
         * SLEC-M4-B sits in (stoq nbk/slec-b, EccentricScrewMountInterface
         * 1.0): the counterbore, the 4.5 mm H8 guide bore and the M4
         * thread of StripScrewInterface_v2.
         *
         * Base frame IF_preload_bolt_start (x 8.25 mm) and
         * IF_preload_bolt_end (8.25 mm from the far end): on the screw axis,
         * in the middle of the width, at the height of the head underside
         * at mid-stroke (preload_strip_z - preload_head_h / 2), Z up, X
         * along +Y of the base (the eccentric mark across the strip). It
         * joins the frame IF_head_bottom of the bolt.
         */
        attribute guideBoreDiameter : LengthValue = 4.5 [mm];
    }

    port def EndWiperInterface_v1 {
        doc /*
         * The brass scraper and the felt wiper at one end of carriage-top.
         * See docs/decisions/2026-12-08_felt-wiper-behind-the-brass-scraper.md.
         *
         * Carriage-top has a step 0.5 mm deep in each end face, 188.4 mm
         * wide and 10.5 mm high, with R4 top corners. The brass scraper
         * (2 mm) sits in it on four M3 button head screws ISO 7380-1 M3 x 8,
         * 60.33 mm apart, 7 mm above the underside, in M3 holes 7.5 mm deep.
         * The brass holes are round, 3.8 mm: the play sets the brass 0.2 mm
         * above the strip, with 0.5 mm of play above it.
         *
         * Behind the brass a pocket 6 mm long and 4.5 mm deep is milled up
         * into the underside, with R4 inner corners. It opens straight into
         * the two roller pockets. The printed spacer (1.42 mm) lies against
         * its ceiling, clamped 0.1 mm by the brass. The felt (MISUMI FELHA4,
         * 4 mm) is stuck under the spacer and pressed 0.5 mm on the strip.
         *
         * Carriage-top frames IF_wiper_start and IF_wiper_end: on the step
         * face, in the middle of the width, at the underside, X out of the
         * carriage. Scraper, spacer and felt frame IF_carriage_top.
         */
        attribute screwCount : Natural = 4;
    }

    port def StripClampInterface_v1 {
        doc /*
         * The printed end clamp of the seal strip on the base. At each base
         * end the base has a ramp of radius 15 mm across its whole width,
         * tangent to the strip pocket floor 10 mm from the end. The strip
         * lies on it. The clamp underside has radius 15.15 mm on the same
         * centre, so it presses the 0.15 mm strip on the ramp. The clamp top
         * is 0.2 mm below the top of the base, and its outer edge is 0.2 mm
         * from the base end.
         *
         * Six M3 countersunk screws ISO 10642 M3 x 10, 5.2 mm from the base
         * end, the first 7 mm from the low-y side, 39.2 mm apart. An 8.4 mm
         * hole over each preload bolt lets its head out. Around
         * each one the clamp has an 8 mm boss that goes through a slot in
         * the strip into an 8.4 mm pocket in the base, with an M3 tapped
         * hole 8 mm deep under it.
         *
         * Base frames IF_clamp_start and IF_clamp_end, clamp frame IF_base:
         * at the clamp origin (outer edge, 3.5 mm below the clamp top),
         * X along the clamp, Z up.
         */
        attribute screwCount : Natural = 6;
    }

    port def RailMountInterface_v3 {
        doc /*
         * A guide rail lies on the floor of the base. M4 screws go through
         * the rail from above into threaded holes in the base. The holes go
         * through the 10 mm floor. Use M4 x 16 screws. In the THK SSR15X
         * rail the screw head sits 7.2 mm above the floor (counterbore
         * 5.3 mm deep in the 12.5 mm rail, catalogue 515-3E A1-113), so an
         * M4 x 16 screw engages 8.8 mm of thread and stays inside the floor.
         * Tighten to 2.06 Nm: THK 515-3E B1-103, Table 2, M4 in aluminium.
         *
         * Changed in v3 (2026-12-08): the rails are THK SSR15X-418LY (were
         * HIWIN EGR15U418H): same width, height and hole pattern. The
         * shoulder is 3.5 mm high, the same as the pin lands. THK allows
         * at most 3.8 mm (H1 for SSR15X, A1-543). The flat side of the
         * rail runs from 0.85 to 4.38 mm above the floor. On a THK rail the
         * reference side carries a line mark (A1-553): put that side
         * against the shoulder.
         *
         * Changed in v2 (2026-12-07): the two tabs are gone. The rail away
         * from the cables (y = 36 mm) is now the reference rail. It lies
         * with its wall-side face against a shoulder that runs the full
         * length of the pocket: 3 mm high then, 3.5 mm in v3 (base Params
         * rail_shoulder_h), from the side wall to the rail. Its rail is
         * turned 180 degrees about Z. Pins on its inner side push it
         * against the shoulder (RailPinRowInterface_v2).
         *
         * The second rail (y = 174 mm, cable side) touches no shoulder.
         * Put the carriage on both rails and move it from end to end while
         * you tighten the rail screws one after the other (alignment on
         * the reference rail). Then set the pins
         * on both of its sides, at the same torque.
         *
         * The y positions are rail centres, measured from the long side of
         * the base. The rails are 138 mm apart, the same as the rows of
         * guide blocks in carriage-bottom. The rail holes are 40 mm to
         * 400 mm from the end of the base, 60 mm apart.
         *
         * The base is 210 mm wide. The pocket between the side walls is
         * 176 mm wide, so each wall is 17 mm thick.
         *
         * In the CAD, the base has the frames IF_reference_rail_mount and
         * IF_second_rail_mount, on the floor (z = 10 mm), Z up.
         * IF_second_rail_mount sits on the first hole (x = 40 mm), X along
         * +X. IF_reference_rail_mount sits on the last hole (x = 400 mm) and
         * is turned 180 degrees, so the turned rail lies on it. A Fixed
         * joint to the frame IF_mount_bottom of the rail puts the rail from
         * x = 11 mm to x = 429 mm.
         */
        attribute holePitch : LengthValue = 60 [mm];
        attribute firstHoleOffset : LengthValue = 40 [mm];
        attribute railSpacing : LengthValue = 138 [mm];
        attribute holesPerRail : Natural = 7;
        attribute screwLength : LengthValue = 16 [mm];   // M4 x 16
        attribute shoulderHeight : LengthValue = 3.5 [mm];   // THK SSR15X: at most 3.8 mm
        attribute screwTorque : TorqueValue = 2.06 [N*m];   // THK B1-103, M4 in aluminium
    }

    port def RailPinRowInterface_v2 {
        doc /*
         * A row of seven rail pins and their screws, in a land of the base
         * beside a rail (the THK needle roller layout, layout B of
         * docs/log/2026-12-07_rail-and-block-sideways-fixing-concepts.md).
         * One pin and one screw sit at each rail screw (x = 40 to 400 mm).
         *
         * Each DIN 7 (ISO 2338) pin, 3 mm (m6) x 8 mm, lies on the floor
         * against the flat side of the rail, along the rail, in the groove
         * between the rail and the land. The land is 3.5 mm high: the head
         * top of the screw is flush with it, 1 mm under the THK guide
         * blocks (block underside 4.5 mm above the floor). An ISO 10642 M4 x 10 12.9 screw goes into a tapped
         * M4 hole through the land and the floor. Its axis is 6.10 mm from
         * the rail side (base Params rail_pin_axis), so its 90 degree head
         * cone touches the pin and pushes it down and against the rail.
         * The 90 degree countersink is 9.16 mm at the land top and has no
         * cylinder: it is 0.1 mm deeper than the head at its working height
         * (rail_pin_csk_gap), so the head loads the pin before it can seat.
         * Tighten to 0.75 Nm, twice (case eccentric-insert-preload).
         *
         * Changed in v2 (2026-12-08, Niels Bosmans): the land edge on the
         * pin side lies on the screw axis (base Params rail_pin_groove_w =
         * rail_pin_axis). The half of each countersink on the pin side is
         * cut away down to the floor, so no rest of it can stop the head
         * from moving towards the pin. The far half holds the head. The
         * inner lands now run from end wall to end wall, like the outer
         * land, so they can be milled; their inside corners at the end
         * walls have r = 3 mm (rail_land_corner_r).
         *
         * Rows: on the inner side of the reference rail (y = 49.6 mm), and
         * on both sides of the second rail (y = 160.4 mm and 187.6 mm).
         * Each inner land reaches 12.5 mm from the rail side; the land on
         * the wall side of the second rail runs to the side wall.
         *
         * In the CAD, the base has a frame for the first pin of each row,
         * IF_rail_pin_<row> (on the pin axis, at the middle of the pin, Z
         * along +X), and one for the first screw, IF_rail_screw_<row> (on
         * the screw axis, at the land top, Z up). <row> is a_inner,
         * b_inner or b_outer. The other six sit 60 mm further along +X each.
         */
        attribute pinsPerRow : Natural = 7;
        attribute pitch : LengthValue = 60 [mm];
        attribute pinDiameter : LengthValue = 3 [mm];
        attribute pinLength : LengthValue = 8 [mm];
        attribute screwAxisFromRail : LengthValue = 6.10 [mm];
        attribute landHeight : LengthValue = 3.5 [mm];
        attribute countersinkDiameter : LengthValue = 9.16 [mm];
    }

    port def RailPinPushInterface_v2 {
        doc /*
         * The pins of one row push on the flat side of a rail foot, at
         * 1.5 mm above the floor, with about 273 N each at 0.75 Nm (case
         * eccentric-insert-preload). v2: the flat side of the THK SSR15X
         * rail runs from 0.85 to 4.38 mm above the floor (HIWIN rail of
         * v1: 0.7 to 2.5 mm).
         */
    }

    port def StatorMountInterface_v2 {
        doc /*
         * A magnet track (stator) of the linear motor lies with its bottom
         * face on the floor of a pocket in the floor of the base, between
         * the two guide rails. Screws go through the 5.5 mm holes of the
         * stator into threaded M5 holes in the base. The holes go through
         * the floor: 6.5 mm of thread under the pocket (z 0.5 to 7 mm; the
         * underside of the base has a 0.5 mm recess there).
         *
         * Changed in v2 (2026-12-14, Niels Bosmans): one pocket, 3 mm deep,
         * holds both stators (base StatorPocket). It is 87 mm wide (0.5 mm
         * room at each side) and reaches 2.5 mm past the slanted outer ends,
         * x 36.9 to 404.6 mm; the corners have r = 4 mm. The pocket is wider
         * than the stators: it does not locate them.
         *
         * Each stator has two rows of three holes. The rows are 74 mm
         * apart, on both sides of the centre line of the base. In a row,
         * the holes are 60 mm apart. The Maxwell data sheet drawing says
         * "A x 120" here. That is wrong: the holes are 60 mm apart.
         *
         * The two stators lie end to end, both with their N end towards
         * the start of the base. Their ends are cut at a slant, and they
         * fit into each other. The first hole of the first stator is
         * 70 mm from the start of the base. The second stator starts
         * 180 mm further on, the length LC of one stator.
         *
         * The stators are aligned with locating pins, not with milled
         * edges, so that stators of other lengths fit too. The pin holes
         * are not modelled yet. The screw length is not chosen yet.
         *
         * In the CAD, the frame IF_mount_bottom of the stator sits on its
         * first hole, at the N end, halfway between the rows. The base frames
         * IF_first_stator_mount and IF_second_stator_mount sit on the pocket
         * floor (z = 7 mm).
         */
        attribute holePitch : LengthValue = 60 [mm];
        attribute rowSpacing : LengthValue = 74 [mm];
        attribute holesPerRow : Natural = 3;
        attribute statorPitch : LengthValue = 180 [mm];
    }

    port def ReadheadMountInterface_v4 {
        doc /*
         * The read head of the linear encoder screws to the bottom of
         * carriage-bottom. It hangs in a pocket on the side of the
         * reference rail, with its scanning face towards the side wall of
         * the base. A side face of the head touches the ceiling of the
         * pocket. The cable leaves the head towards the start of the base
         * (+X), the way the pocket leaves room for it.
         *
         * Version 4: the head moved to the other side of the carriage, so
         * rail grease does not reach the scale when the stage is mounted
         * on its side. Its position is turned 180 degrees about the
         * vertical axis through the centre of carriage-bottom. Numbers
         * below are in the frame of carriage-bottom (x across, y along
         * the travel). The pocket now lies at x = 171 to 191 mm and
         * y = 81 to 119 mm, open to the step face at x = 191 mm.
         *
         * Version 3: the same carriage takes two heads. Both have two M3
         * holes 26 mm apart, 1 mm off-centre along the head and 3 mm from
         * the scanning face:
         *
         * - RSF AK MC 15 B (in the stage now): 36 x 13.5 x 14.8 mm, M3
         *   thread through the head, at least 4 mm of thread, at most
         *   1.2 Nm, gap 0.55 +/- 0.25 mm (RSF AK MC 15 mounting
         *   instructions, pages 9 and 10).
         * - Lamotion ABS: 36 x 16.5 x 18.4 mm, M3 through holes, screw at
         *   least 8 mm into the head, 0.7 to 0.9 Nm, gap 0.8 +/- 0.15 mm
         *   (Lamotion ABS datasheet V1.44, page 9). It fits the pocket and
         *   reaches 0.5 mm below the underside of the carriage.
         *
         * The two holes in the carriage are 26 mm apart, at y = 88 and
         * y = 114 mm. Their axes are 3.1 mm from the step face of the
         * carriage at x = 191 mm
         * (Params.readhead_hole_inset): halfway between the 3.0 mm the RSF
         * head needs and the 3.2 mm the Lamotion head needs. The holes are
         * 3.6 mm (Params.readhead_hole_d, ISO 273 coarse), so the head can
         * move 0.3 mm each way across the gap. The gap you can set:
         * RSF 0.35 to 0.95 mm, Lamotion 0.40 to 1.00 mm. Set it with the
         * gap foil of the head before you tighten the screws. Along the
         * travel, the midpoint of the holes is 1 mm from the middle of
         * the pocket.
         *
         * Each hole has a 6.5 x 3.4 mm counterbore on the top face
         * (Params.readhead_cbore_d, Params.readhead_cbore_depth). It takes
         * the head of an ISO 4762 M3 screw, also when the screw sits
         * 0.3 mm off-centre. The screw passes 8.1 mm of carriage. Use
         * M3 x 18 screws for both heads: 9.9 mm of thread in the head.
         * Tighten to 0.8 Nm, inside the limits of both heads.
         *
         * In the CAD, the frame IF_readhead_mount sits on the ceiling of
         * the pocket, midway between the two holes. Z points down, into
         * the head. X runs along the travel, towards the start of the
         * carriage. It joins the frame IF_mount_top of the RSF head, with
         * the joint turned 180 degrees about Z. The frame itself is turned 180
         * degrees about Z in version 4, so the cable points to +X.
         */
        attribute holePitch : LengthValue = 26 [mm];
        attribute screwCount : Natural = 2;
        attribute holeInset : LengthValue = 3.1 [mm];
        attribute holeDiameter : LengthValue = 3.6 [mm];
    }

    port def ScaleMountInterface_v3 {
        doc /*
         * The steel tape scale of the linear encoder sticks with its
         * adhesive tape to the inside face of the side wall of the base,
         * on the side of the reference rail (y = 193 mm). Version 3: it
         * moved to this wall, away from the second rail, so grease from
         * the rails does not reach it when the stage is mounted on its
         * side. It needs no end clamps. Stick it on with the RSF TMT Mx 15 MK
         * mounting tool.
         * The wall face must be flat within 0.1 mm and parallel to the
         * guide rails within 0.2 mm (RSF drawing D1158017-04).
         *
         * The tape runs towards +X: its ascending positions point to the
         * start of the base, the same way as the head cable.
         *
         * In the CAD, the frame IF_scale_mount sits on the wall face, at
         * the start of the tape. Z points out of the wall, into the
         * scale. X points to +X. It joins the frame IF_mount_bottom of
         * the scale.
         *
         * Two values of the frame are in the Params sheet of the base.
         * They follow other parts, so change them when those parts
         * change:
         *
         * - x = Params.scale_start_x (84 mm): centres the 230 mm
         *   measuring length on the path of the head sensor between the
         *   two damper contacts (x = 97.2 to 319.2 mm, measured in the
         *   assembly). The tape then lies from x = 84 to 334 mm, and the
         *   measuring length from x = 93.2 to 323.2 mm: 4 mm to spare at
         *   each end.
         * - z = Params.scale_centre_z (34 mm): the sensor line of the
         *   head, 6 mm below the ceiling of its pocket in the carriage.
         *   The tape lies from z = 30 to 38 mm, under the top of the wall
         *   at 40 mm.
         */
    }

    port def ScaleReadInterface_v2 {
        doc /*
         * The read head reads the scale without touching it. The RSF
         * drawing D1158017-04 gives the limits:
         *
         * - the air gap from the top of the tape to the scanning face of
         *   the head is 0.55 +/- 0.25 mm;
         * - the sideways offset of the tape is within +/- 1 mm;
         * - roll, pitch and yaw are each within +/- 20 mrad.
         *
         * In the CAD, the frame IF_scale of the head and the frames
         * IF_ml_start and IF_ml_end of the scale have the same height and
         * the same direction. They differ only along the travel. The
         * assembly gives a gap of 0.65 mm (inside the limits) and no
         * sideways offset. Set the real gap with the gap foil of the head.
         *
         * Over the travel between the two damper contacts (222 mm), the
         * sensor stays 4 mm inside each end of the 230 mm measuring
         * length. With the dampers fully pressed (236 mm), it runs 3 mm
         * past each end. The head does not read in the crash zone. There
         * the motor must stop anyway, and a lost position makes the drive
         * stop it.
         */
        attribute gap : LengthValue = 0.55 [mm];
        attribute gapTolerance : LengthValue = 0.25 [mm];
        attribute measuringLength : LengthValue = 230 [mm];
    }

    port def CoolingBlockInterface_v2 {
        doc /*
         * The printed cooling block lies in a 5 mm pocket in the top of
         * carriage-bottom. The pocket has a wide part over the two ends of
         * the cooling channel and an arm with smooth bends to the side face.
         * The arm crosses over the motor cable where the cable comes up.
         * Two ports go from the pocket floor into the channel. A 5 x 1.5
         * NBR 70 O-ring in the bottom of the block seals each port. Three
         * countersunk M2.5 screws come up from below, through
         * carriage-bottom, and are tapped into the block: two in the wide
         * part, one near the side face. All three sit on the centre line of
         * the block.  The motor cable slot is deeper under the arm, with
         * rounded ends, so the cable stays low there.
         *
         * In the CAD, the frame IF_cooling_block sits on the pocket floor,
         * on the axis of screw A (Hole006). Z points up, X and Y as in
         * carriage-bottom. It joins the frame IF_carriage of the block.
         * See docs/decisions/2026-11-09_cooling-block-to-the-edge-with-festo-fittings.md.
         */
        attribute portCount : Natural = 2;
        attribute portDiameter : LengthValue = 2.5 [mm];
        attribute screwCount : Natural = 3;
        attribute pocketDepth : LengthValue = 5 [mm];
        attribute armWidth : LengthValue = 12 [mm];
    }

    port def CableClampInterface_v3 {
        doc /*
         * The end of a cable slot in the top of carriage-bottom, at the
         * side face. Two printed halves with a half-round groove hold the
         * cable there and close the slot end, so almost no dirt gets in.
         * Carriage-top closes the slot. The stack of both halves and the
         * cable is 0.2 mm higher than the slot is deep, so carriage-top
         * presses the cable. Each half is 0.1 mm narrower than the slot on
         * each side, and ends flush with the side face. One for the motor
         * cable, one for the read head cable. Each clamp is 10 mm long
         * (Params.cable_clamp_l).
         *
         * Version 3: the read head cable now has its full route. Under the
         * carriage, a slot (Params.read_head_cable_slot_w, 5.2 mm, for the
         * 4.6 mm Lamotion cable) leaves the end of the head pocket, turns
         * towards -X with an 11 mm bend on the centre line, and enters the
         * cable column. It is 6.5 mm wide over its first 5 mm
         * (Params.read_head_mouth_w, read_head_mouth_l), so the RSF and the
         * Lamotion cable both leave the head straight. The cable goes up
         * the column, beside the motor cable, into the top slot. The top
         * slot runs from the wall of the motor cable slot to the side face
         * (Params.read_head_slot_l, 48.75 mm). The clamp sits in its last
         * 10 mm.
         *
         * In the CAD, the frames IF_motor_cable_clamp and
         * IF_read_head_cable_clamp sit on the slot floor, under the cable
         * axis, in the middle of the clamp length. They join the frame
         * IF_carriage of each clamp.
         */
        attribute squeeze : LengthValue = 0.2 [mm];
        attribute sideGap : LengthValue = 0.1 [mm];
    }

    port def MotorPlugPassageInterface_v1 {
        doc /*
         * The motor cable of the forcer ends in a D-sub 9W4 plug. At
         * assembly the plug goes up through a hole in carriage-bottom
         * (MotorPlugHole), from the forcer side to the top face. The cable
         * then lies in the motor cable slot to the clamp at the side face.
         *
         * The plug is 54.5 x 16.7 mm at its flange, with 1.5 mm corner
         * radii (Params.motor_plug_flange_w, motor_plug_flange_t,
         * motor_plug_corner_r). Source: a STEP model of the plug, measured.
         * Not confirmed against the maker's drawing.
         *
         * The hole is 58 x 18 mm with 4 mm corner radii, through the whole
         * carriage (Params.motor_plug_hole_l, motor_plug_hole_w,
         * motor_plug_hole_r). The plug has at least 0.5 mm of room on each
         * side (Params.motor_plug_gap): 0.5 mm at the round corners,
         * 0.65 mm at the long sides and 1.75 mm at the ends. The wall to
         * each guide block pocket is 3 mm (Params.motor_plug_hole_wall).
         *
         * There is no mounting frame: the plug only passes through.
         */
        attribute plugGap : LengthValue = 0.5 [mm];
        attribute holeLength : LengthValue = 58 [mm];
        attribute holeWidth : LengthValue = 18 [mm];
    }

    port def PortSealInterface_v1 {
        doc /*
         * O-ring groove around a cooling port in the bottom face of the
         * cooling block: 8 mm outside, 2 mm wide, 1.1 mm deep, for a 5 x 1.5
         * O-ring. In the CAD, the frames IF_oring_a and IF_oring_b of the
         * block join the frame IF_seat of the O-ring.
         */
        attribute grooveDepth : LengthValue = 1.1 [mm];
    }

    port def LubePortInterface_v1 {
        doc /*
         * The grease port on the end face of a THK SSR15XV1UU block: the
         * plain 4 mm hole of the drive-in grease nipple PB1021B. The nipple
         * has a 4 mm pin, 4.5 mm long (THK sheet A24-36). The hole axis is
         * 4.5 mm under the block top, on the centre line (N in catalogue
         * 515-3E, A1-114 and A1-115). Our own lube elbow takes the place
         * of the nipple; its pin is 4 mm x 4.5 mm, like the nipple pin. How
         * tight the pin must be in the hole is not confirmed. In the CAD,
         * the frame IF_lube_port of the block joins the frame IF_block of
         * the QZ lubricator (since 2026-12-11; before, of the lube elbow).
         */
        attribute holeDiameter : LengthValue = 4 [mm];
    }

    port def LubePortInterface_v2 {
        doc /*
         * The grease port of a guide block with a THK QZ lubricator on its
         * end: a 4 mm hole on the nipple axis, through the 9.5 mm QZ and on
         * into the 4.5 mm nipple hole of the block (catalogue 515-3E, A1-114
         * and A1-592). THK said by phone on 2026-12-11 that the port may go
         * through the QZ; this is not yet in writing. The hole size in the
         * QZ is our estimate. Changed from v1: the port is on the outer face
         * of the QZ, so the pin that goes in must be 14 mm long, not 4.5 mm.
         * In the CAD, the frame IF_lube_port of the QZ joins the frame
         * IF_block of the lube elbow.
         */
        attribute holeDiameter : LengthValue = 4 [mm];
        attribute holeDepth : LengthValue = 14 [mm];
    }

    port def LubeFittingPortInterface_v1 {
        doc /*
         * M5 tapped hole, 5.5 mm deep (tap drill 4.2 mm), in the top face
         * of the lube elbow, for the straight tube fitting Indunorm
         * Schmieranschluss-M5-G (thread 3.5 mm, hex 8 mm, Indunorm Zubehör
         * catalogue 2014, page 11). In the CAD, the frame IF_port of the
         * elbow, on its top face with Z out of the hole, joins the frame
         * IF_port of the fitting, on its seat face.
         */
        attribute threadDepth : LengthValue = 5.5 [mm];
    }

    port def LubeTubeInterface_v1 {
        doc /*
         * Push-in connection of the lube fitting for plastic tube of 4 mm
         * outside diameter, such as Indunorm Kunststoffschlauch-4x0,75
         * (Indunorm Zubehör catalogue 2014, pages 11 to 13). The frame
         * IF_tube sits on the end face of the release collar, Z out of the
         * fitting. No tube is in the CAD yet.
         */
        attribute tubeOutsideDiameter : LengthValue = 4 [mm];
    }

    port def FittingPortInterface_v1 {
        doc /*
         * M5 thread tapped in the printed head of the cooling block, 5 mm
         * deep, with 2 mm of resin around it and a flat face for the sealing
         * ring under the hex of the fitting. Tightening torque 1 Nm (Festo
         * data sheet 578334). In the CAD, the frames IF_fitting_a and
         * IF_fitting_b of the block join the frame IF_port of the fitting.
         */
        attribute threadDepth : LengthValue = 5 [mm];
    }

    port def HoseInterface_v1 {
        doc /*
         * Push-in connection for 4 mm tubing, 13 mm insertion depth (Festo
         * data sheet 578334). In the CAD, the frame IF_hose of the fitting
         * joins the frame IF_end of the hose stub.
         */
        attribute tubeOutsideDiameter : LengthValue = 4 [mm];
    }

    port def DamperMountInterface_v1 {
        doc /*
         * End face of carriage-bottom where one TA17-7 damper screws on. M4
         * stud through a 4.5 mm slot into an M4 square nut. The damper axis is
         * Params.damper_axis_z above the bottom face.
         */
    }

    port def DamperStopInterface_v1 {
        doc /*
         * The impact face of one TA17-7 damper hits the back face of a
         * pocket in an end wall of the base. Each pocket is milled from the
         * top of the base: 7 mm deep into the 10 mm wall, 24 mm wide (the
         * damper grows to 22 mm across when fully pressed, ACE manual page
         * 3), inside corners R4 mm, floor at z = 17.5 mm. The sizes are in
         * the Params sheet of the base.
         *
         * In the CAD, the frames IF_damper_a_start_stop and so on sit on
         * the back face of each pocket, on the damper axis. Z points out of
         * the wall, towards the damper.
         */
    }

    port def RollerMountInterface_v1 {
        doc /*
         * The axle of one seal strip roller in its slot in a carriage half.
         * The 2 mm pin lies against the slot wall on the roller centre, and
         * on the slot floor. Two countersunk screws clamp it there.
         *
         * In the CAD, the frames IF_roller_a_start and so on sit on the pin
         * axis, in the middle of the roller. Z points along the pin, towards
         * the b side of the stage.
         */
        attribute axleDiameter : LengthValue = 2 [mm];
        attribute rollerDiameter : LengthValue = 10 [mm];
        attribute rollerLength : LengthValue = 20 [mm];
    }

    port def RollerAxisInterface_v1 {
        doc /*
         * The axis of the roller sleeve, where the pin runs through it. The
         * pin carries the sleeve through the two bearings; it does not touch
         * the sleeve itself. Frame IF_centre on the sleeve and on the pin.
         */
    }

    port def BearingSeatInterface_v1 {
        doc /*
         * One end of the roller sleeve. The bearing sits in the 6 mm hole,
         * and its flange rests on the end face. Frame IF_end_a or IF_end_b on
         * the sleeve, IF_seat on the bearing. Z points out of the sleeve.
         */
        attribute holeDiameter : LengthValue = 6 [mm];
    }

    port def WasherFaceInterface_v1 {
        doc /*
         * The face of a bearing on its flange side, where a washer touches
         * the inner ring. The washer keeps the turning outer ring off the
         * pocket wall. Frame IF_flange_face on the bearing, IF_face on the
         * washer.
         */
    }

    // ---------------------------------------------------------------------
    // Parts. Each port says which side of an interface a part is on.
    // ---------------------------------------------------------------------

    part def Base {
        doc /* The fixed body of the stage. CAD: cad/parts/base/. */
        attribute material : String = "EN AW-7075 aluminium"; // Niels Bosmans 2026-12-14, chosen for its strength
        port machineMount : BaseMountInterface_v1;
        port slotSeal : SlotSealInterface_v1;
        port stripScrews : StripScrewInterface_v2;
        port preloadBoltStart : PreloadBoltMountInterface_v1;
        port preloadBoltEnd : PreloadBoltMountInterface_v1;
        port magnetLongA : MagnetRingInterface_v1;
        port magnetLongB : MagnetRingInterface_v1;
        port clampStart : StripClampInterface_v1;
        port clampEnd : StripClampInterface_v1;
        port referenceRailMount : RailMountInterface_v3;
        port secondRailMount : RailMountInterface_v3;
        port railPinRowAInner : RailPinRowInterface_v2;
        port railPinRowBInner : RailPinRowInterface_v2;
        port railPinRowBOuter : RailPinRowInterface_v2;
        port firstStatorMount : StatorMountInterface_v2;
        port secondStatorMount : StatorMountInterface_v2;
        port scaleMount : ScaleMountInterface_v3;
        port damperAStartStop : DamperStopInterface_v1;
        port damperBStartStop : DamperStopInterface_v1;
        port damperAEndStop : DamperStopInterface_v1;
        port damperBEndStop : DamperStopInterface_v1;
    }

    part def GuideRail {
        doc /*
         * A bought profile rail: THK SSR15X, 418 mm long, for M4 bolts
         * (SSR15X-418LY). It takes the M4 screws of the base. THK sells
         * rail and blocks as one set: SSR15XV2UU+418LY is one rail with
         * two blocks; the set name is not confirmed with THK. It comes from the parts
         * library in modules/stoq/. The stage has two.
         */
        port baseMount : ~RailMountInterface_v3;
        port pinsInner : ~RailPinPushInterface_v2;
        port pinsOuter : ~RailPinPushInterface_v2;
    }

    part def RailPinRow {
        doc /*
         * Seven DIN 7 (ISO 2338) pins 3 m6 x 8 (BOM MEC-017) and seven
         * ISO 10642 M4 x 10 12.9 screws (BOM MEC-018) beside a rail. They
         * come from the parts library in modules/stoq/. The stage has
         * three rows.
         */
        port base : ~RailPinRowInterface_v2;
        port rail : RailPinPushInterface_v2;
    }

    part def StripPreloadBolt {
        doc /*
         * Eccentric clamping screw with guide, NBK SLEC-M4-B (BOM MEC-005),
         * bought: stoq:nbk/slec-b#SLEC-M4-B. From the parts library in
         * modules/stoq/. A fitting tool: it sets the pull in the seal strip
         * and comes out after the end clamps are tight. The stage has two.
         */
        port base : ~PreloadBoltMountInterface_v1;
    }

    part def MagnetTrack {
        doc /*
         * A bought magnet track (stator) of the linear motor: Maxwell
         * MK2-180, 180 mm long. It comes from the parts library in
         * modules/stoq/. The stage has two, end to end.
         */
        port mountBottom : ~StatorMountInterface_v2;
    }

    part def CarriageBottom {
        doc /* The moving part inside the base. CAD: cad/parts/carriage-bottom/. */
        attribute material : String = "EN AW-7075 aluminium"; // Niels Bosmans 2026-12-14, chosen for its strength
        port carriageJoint : CarriageJointInterface_v3;
        port blockAStartMount : BlockMountInterface_v4;
        port blockAEndMount : BlockMountInterface_v4;
        port blockBStartMount : BlockMountInterface_v4;
        port blockBEndMount : BlockMountInterface_v4;
        port forcerMount : ForcerMountInterface_v1;
        port readheadMount : ReadheadMountInterface_v4;
        port damperAStartMount : DamperMountInterface_v1;
        port damperBStartMount : DamperMountInterface_v1;
        port damperAEndMount : DamperMountInterface_v1;
        port damperBEndMount : DamperMountInterface_v1;
        port rollerAStart : RollerMountInterface_v1;
        port rollerBStart : RollerMountInterface_v1;
        port rollerAEnd : RollerMountInterface_v1;
        port rollerBEnd : RollerMountInterface_v1;
        port coolingBlock : CoolingBlockInterface_v2;
        port motorCableClamp : CableClampInterface_v3;
        port readHeadCableClamp : CableClampInterface_v3;
        port motorPlugPassage : MotorPlugPassageInterface_v1;
    }

    part def GuideBlock {
        doc /*
         * A bought guide block: THK SSR15XV1UU, the short SSR block with
         * end seals and a grease nipple. It runs on the SSR15X rail. It
         * comes from the parts library in modules/stoq/. The stage has
         * four. Each is ordered with a THK QZ lubricator on the end that
         * faces the middle of the carriage (the QzLubricator part).
         */
        port mountTop : ~BlockMountInterface_v4;
        port lubePort : LubePortInterface_v1;
    }

    part def Forcer {
        doc /*
         * The bought forcer (the coil part) of the linear motor: Maxwell
         * MK21. It runs over the MK2 magnet tracks. It comes from the
         * parts library in modules/stoq/. The stage has one.
         */
        port mountTop : ~ForcerMountInterface_v1;
        port cablePlug : ~MotorPlugPassageInterface_v1;
        port motorConnector : MotorConnectorInterface_v1;
    }

    part def ReadHead {
        doc /*
         * The bought read head of the linear encoder: RSF AK MC 15 B,
         * absolute, BiSS C, 0.1 um, 36 x 13.5 x 14.8 mm, with a 0.5 m
         * cable out of the end and a 15-pin D-sub connector. Bought:
         * stoq:rsf/mc15-readhead#AK-MC15-B-0.5M-SUBD15. The stage has one.
         */
        port carriageMount : ~ReadheadMountInterface_v4;
        port scaleRead : ~ScaleReadInterface_v2;
        port encoderConnector : EncoderConnectorInterface_v1;
    }

    part def Scale {
        doc /*
         * The bought steel tape scale of the linear encoder: RSF MC 15 MK,
         * 230 mm measuring length, 250 mm long, with adhesive tape.
         * Bought: stoq:rsf/mc15-mk-scale#MB-MC15-MK-ML230. The stage has
         * one.
         */
        port baseMount : ~ScaleMountInterface_v3;
        port headRead : ScaleReadInterface_v2;
    }

    part def CarriageTop {
        doc /*
         * The moving part above the base. The load mounts on it.
         * CAD: cad/parts/carriage-top/.
         */
        attribute material : String = "EN AW-7075 aluminium"; // Niels Bosmans 2026-12-14, chosen for its strength
        port loadMount : CarriageMountInterface_v2;
        port carriageJoint : ~CarriageJointInterface_v3;
        port rollerAStart : RollerMountInterface_v1;
        port rollerBStart : RollerMountInterface_v1;
        port rollerAEnd : RollerMountInterface_v1;
        port rollerBEnd : RollerMountInterface_v1;
        // The middle rollers of rollers 1 and 4, on the centre line of the
        // width (log 2026-12-14_middle-roller-in-carriage-top).
        port rollerMidStart : RollerMountInterface_v1;
        port rollerMidEnd : RollerMountInterface_v1;
        port wiperStart : EndWiperInterface_v1;
        port wiperEnd : EndWiperInterface_v1;
    }

    part def SealingStrip {
        doc /*
         * Closes the slot in the top of the base. CAD: cad/parts/sealing-strip/.
         *
         * Spring steel strip, EN 1.4310 (AISI 301), 0.15 mm thick. See
         * docs/decisions/2026-10-28_seal-strip-0-15-mm.md.
         */
        attribute thickness : LengthValue = 0.15 [mm];
        port slotSeal : ~SlotSealInterface_v1;
        port stripScrews : ~StripScrewInterface_v2;
    }

    part def SealingStripClamp {
        doc /*
         * Presses the seal strip on the ramp at one base end. Printed in
         * PLA. CAD: cad/parts/sealing-strip-clamp/. Two per stage.
         */
        port base : ~StripClampInterface_v1;
    }

    // ---------------------------------------------------------------------
    // The assembly
    // ---------------------------------------------------------------------

    part def CompactStage {
        doc /*
         * The whole compact stage: one design, or one built stage. Fill in
         * the attributes from the CAD model, the data sheets and the
         * measurements. CompactStageSpecification checks them.
         * CAD: cad/assemblies/compact-stage/.
         */

        // Size
        attribute travel : LengthValue;      // usable stroke of the carriage
        attribute width : LengthValue;       // across the direction of motion
        attribute height : LengthValue;      // from the mounting face to the top of the carriage
        attribute length : LengthValue;      // largest length in the direction of motion

        // Accuracy (each value is a half band: +/- this value)
        attribute positioningError : LengthValue;           // systematic and random, uncalibrated
        attribute straightnessError : LengthValue;          // linear error motion across the motion
        attribute flatnessError : LengthValue;              // linear error motion across the motion
        attribute rollError : Real;                         // rad
        attribute pitchError : Real;                        // rad
        attribute yawError : Real;                          // rad
        attribute unidirectionalRepeatability : LengthValue;
        attribute bidirectionalRepeatability : LengthValue;

        // Motion and drive
        attribute maxSpeed : SpeedValue;
        attribute continuousForce : ForceValue;   // driving force along the motion
        attribute peakForce : ForceValue;         // driving force along the motion
        attribute maxOutputPower : PowerValue;    // mechanical: force times speed

        // Load and interfaces
        attribute lateralLoadCapacity : ForceValue;  // at the centre, in either direction
        attribute interfaceHolePitch : LengthValue;  // pitch of the screw holes at each interface

        // End stops (STG-15). No numbers yet: the largest payload is not
        // fixed, and the moving mass must come from the CAD.
        attribute movingMass : MassValue;          // carriage, forcer and read head, without payload
        attribute maxPayload : MassValue;          // largest payload on the carriage that we declare
        attribute motorPushEnergy : EnergyValue;   // limiting force of the motor times the damper stroke
        attribute endStopEnergy : EnergyValue;     // emergency rating of the end stops at one end, together

        part base : Base;
        part carriageBottom : CarriageBottom;
        part carriageTop : CarriageTop;
        part sealingStrip : SealingStrip;
        part magnetLongA : MagnetStrip;
        part magnetLongB : MagnetStrip;
        part clampStart : SealingStripClamp;
        part clampEnd : SealingStripClamp;
        part preloadBoltStart : StripPreloadBolt;
        part preloadBoltEnd : StripPreloadBolt;
        part referenceRail : GuideRail;
        part secondRail : GuideRail;
        part pinRowAInner : RailPinRow;
        part pinRowBInner : RailPinRow;
        part pinRowBOuter : RailPinRow;
        part firstStator : MagnetTrack;
        part secondStator : MagnetTrack;
        part blockAStart : GuideBlock;
        part blockAEnd : GuideBlock;
        part blockBStart : GuideBlock;
        part blockBEnd : GuideBlock;
        part forcer : Forcer;
        part readHead : ReadHead;
        part scale : Scale;
        part damperAStart : EndStopDamper;
        part damperBStart : EndStopDamper;
        part damperAEnd : EndStopDamper;
        part damperBEnd : EndStopDamper;
        part rollerBottomAStart : SealRoller;
        part rollerBottomBStart : SealRoller;
        part rollerBottomAEnd : SealRoller;
        part rollerBottomBEnd : SealRoller;
        part rollerTopAStart : SealRoller;
        part rollerTopBStart : SealRoller;
        part rollerTopAEnd : SealRoller;
        part rollerTopBEnd : SealRoller;
        part rollerTopMidStart : SealRoller;
        part rollerTopMidEnd : SealRoller;
        part coolingBlock : CoolingBlock;
        part motorCableClamp : CableClamp;
        part readHeadCableClamp : CableClamp;
        part portORingA : PortORing;
        part portORingB : PortORing;
        part fittingA : CoolingFitting;
        part fittingB : CoolingFitting;
        part hoseA : CoolingHose;
        part hoseB : CoolingHose;
        part scraperStart : EndScraper;
        part scraperEnd : EndScraper;
        part spacerStart : WiperSpacer;
        part spacerEnd : WiperSpacer;
        part feltStart : WiperFelt;
        part feltEnd : WiperFelt;
        part qzAStart : QzLubricator;
        part qzAEnd : QzLubricator;
        part qzBStart : QzLubricator;
        part qzBEnd : QzLubricator;

        // Interfaces of the whole stage
        port machineMount : BaseMountInterface_v1;
        port loadMount : CarriageMountInterface_v2;
        bind machineMount = base.machineMount;
        bind loadMount = carriageTop.loadMount;
        // Electrical interfaces of the whole stage: the two plugs
        port motorPower : MotorConnectorInterface_v1;
        port encoderSignal : EncoderConnectorInterface_v1;
        bind motorPower = forcer.motorConnector;
        bind encoderSignal = readHead.encoderConnector;

        // The carriage
        connect carriageBottom.carriageJoint to carriageTop.carriageJoint;

        // The seal
        connect base.slotSeal to sealingStrip.slotSeal;
        connect base.stripScrews to sealingStrip.stripScrews;
        connect base.preloadBoltStart to preloadBoltStart.base;
        connect base.preloadBoltEnd to preloadBoltEnd.base;

        // MagnetRing: ten magnet strips in the ring pocket hold the seal strip flat
        connect base.magnetLongA to magnetLongA.ring;
        connect base.magnetLongB to magnetLongB.ring;
        connect base.clampStart to clampStart.base;
        connect base.clampEnd to clampEnd.base;

        // The guide rails
        connect base.referenceRailMount to referenceRail.baseMount;
        connect base.secondRailMount to secondRail.baseMount;

        // RailPinRow: pins push the reference rail against its shoulder,
        // and hold the second rail from both sides
        connect base.railPinRowAInner to pinRowAInner.base;
        connect base.railPinRowBInner to pinRowBInner.base;
        connect base.railPinRowBOuter to pinRowBOuter.base;
        connect pinRowAInner.rail to referenceRail.pinsInner;
        connect pinRowBInner.rail to secondRail.pinsInner;
        connect pinRowBOuter.rail to secondRail.pinsOuter;

        // The magnet tracks of the linear motor
        connect base.firstStatorMount to firstStator.mountBottom;
        connect base.secondStatorMount to secondStator.mountBottom;

        // The guide blocks and the forcer, under the carriage
        connect carriageBottom.blockAStartMount to blockAStart.mountTop;
        connect carriageBottom.blockAEndMount to blockAEnd.mountTop;
        connect carriageBottom.blockBStartMount to blockBStart.mountTop;
        connect carriageBottom.blockBEndMount to blockBEnd.mountTop;

        // QzLubricator: one on the centre end of each guide block
        connect blockAStart.lubePort to qzAStart.block;
        connect blockAEnd.lubePort to qzAEnd.block;
        connect blockBStart.lubePort to qzBStart.block;
        connect blockBEnd.lubePort to qzBEnd.block;
        // No lube elbow or fitting on the QZ since 2026-12-12: see
        // docs/decisions/2026-12-12_no-lube-fittings-on-the-guide-blocks.md
        connect carriageBottom.forcerMount to forcer.mountTop;
        connect carriageBottom.motorPlugPassage to forcer.cablePlug;

        // The linear encoder: the head on the carriage, the scale on the base
        connect carriageBottom.readheadMount to readHead.carriageMount;
        connect base.scaleMount to scale.baseMount;
        connect scale.headRead to readHead.scaleRead;

        // DamperMount: one TA17-7 damper at each corner of the carriage ends
        connect carriageBottom.damperAStartMount to damperAStart.mount;
        connect carriageBottom.damperBStartMount to damperBStart.mount;
        connect carriageBottom.damperAEndMount to damperAEnd.mount;
        connect carriageBottom.damperBEndMount to damperBEnd.mount;

        // DamperStop: each damper hits a pocket in an end wall of the base
        connect base.damperAStartStop to damperAStart.stop;
        connect base.damperBStartStop to damperBStart.stop;
        connect base.damperAEndStop to damperAEnd.stop;
        connect base.damperBEndStop to damperBEnd.stop;

        // RollerMount: four seal strip rollers in carriage-bottom, six in carriage-top
        connect carriageBottom.rollerAStart to rollerBottomAStart.axle;
        connect carriageBottom.rollerBStart to rollerBottomBStart.axle;
        connect carriageBottom.rollerAEnd to rollerBottomAEnd.axle;
        connect carriageBottom.rollerBEnd to rollerBottomBEnd.axle;
        connect carriageTop.rollerAStart to rollerTopAStart.axle;
        connect carriageTop.rollerBStart to rollerTopBStart.axle;
        connect carriageTop.rollerAEnd to rollerTopAEnd.axle;
        connect carriageTop.rollerBEnd to rollerTopBEnd.axle;
        connect carriageTop.rollerMidStart to rollerTopMidStart.axle;
        connect carriageTop.rollerMidEnd to rollerTopMidEnd.axle;

        // EndWiper: brass scraper, printed spacer and felt at each carriage-top end
        connect carriageTop.wiperStart to scraperStart.carriageTop;
        connect carriageTop.wiperStart to spacerStart.carriageTop;
        connect carriageTop.wiperStart to feltStart.carriageTop;
        connect carriageTop.wiperEnd to scraperEnd.carriageTop;
        connect carriageTop.wiperEnd to spacerEnd.carriageTop;
        connect carriageTop.wiperEnd to feltEnd.carriageTop;

        // CoolingBlock: the printed block that brings the water from the cooling channel to the side face
        connect carriageBottom.coolingBlock to coolingBlock.carriage;
        connect coolingBlock.portSealA to portORingA.seat;
        connect coolingBlock.portSealB to portORingB.seat;
        connect coolingBlock.fittingPortA to fittingA.port;
        connect coolingBlock.fittingPortB to fittingB.port;
        connect fittingA.hose to hoseA.end;
        connect fittingB.hose to hoseB.end;

        // CableClamp: two printed halves hold each cable where it leaves carriage-bottom
        connect carriageBottom.motorCableClamp to motorCableClamp.carriage;
        connect carriageBottom.readHeadCableClamp to readHeadCableClamp.carriage;
    }

    part def CoolingBlock {
        doc /*
         * The printed cooling block (SLA resin) between the cooling channel
         * in carriage-bottom and the two hoses. Its arm runs to the side
         * face. A head outside the side face holds two Festo push-in
         * fittings NPQH-D-M5-Q4-P10 in M5 threads tapped in the print. CAD:
         * cad/parts/cooling-block/.
         */
        port carriage : ~CoolingBlockInterface_v2;
        port portSealA : PortSealInterface_v1;
        port portSealB : PortSealInterface_v1;
        port fittingPortA : FittingPortInterface_v1;
        port fittingPortB : FittingPortInterface_v1;
    }

    part def CableClamp {
        doc /*
         * A printed cable clamp in two halves with square corners, in the
         * end of a cable slot of carriage-bottom. Carriage-top presses the
         * halves onto the cable.
         * CAD: cad/parts/motor-cable-clamp/ and
         * cad/parts/read-head-cable-clamp/.
         */
        port carriage : ~CableClampInterface_v3;
    }

    part def PortORing {
        doc /*
         * Port O-Ring, bought: stoq:generic/o-ring-metric#5X1.5-NBR70. From
         * the parts library in modules/stoq/.
         */
        port seat : ~PortSealInterface_v1;
    }

    part def CoolingFitting {
        doc /*
         * Cooling Fitting, bought: stoq:festo/npqh#NPQH-D-M5-Q4-P10. From the
         * parts library in modules/stoq/.
         */
        port port : ~FittingPortInterface_v1;
        port hose : HoseInterface_v1;
    }

    part def CoolingHose {
        doc /*
         * Cooling Hose, bought: stoq:festo/pun-h#197383 (Festo
         * PUN-H-4X0,75-BL), sold by the metre. The assembly shows a 20 mm
         * stub at each fitting. From the parts library in modules/stoq/.
         */
        port end : ~HoseInterface_v1;
    }

    part def EndStopDamper {
        doc /*
         * End Stop Damper, bought: stoq:ace/ta-damper#TA17-7. From the parts
         * library in modules/stoq/.
         */
        port mount : ~DamperMountInterface_v1;
        port stop : ~DamperStopInterface_v1;
    }

    part def MagnetStrip {
        doc /*
         * Magnet Strip, bought: neodymium magnet tape 3 x 0.5 mm, cut from
         * the roll stoq:generic/ndfeb-magnet-tape#3X0.5X500. Long strip:
         * stoq:generic/ndfeb-magnet-tape#3X0.5X417.5. Short strip:
         * stoq:generic/ndfeb-magnet-tape#3X0.5X21.5. From the parts library in
         * modules/stoq/. Frame IF_end at a corner of the adhesive face.
         */
        port ring : ~MagnetRingInterface_v1;
    }

    part def SealRoller {
        doc /*
         * One seal strip roller, 10 mm across and 20 mm long. A pin is the
         * fixed axle; two flanged ball bearings carry the sleeve; a washer
         * on each side keeps the bearings off the pocket walls.
         * CAD: cad/assemblies/roller/, frame IF_axle on the pin axis.
         */
        port axle : ~RollerMountInterface_v1;

        part sleeve : RollerSleeve;
        part bearingA : RollerBearing;
        part bearingB : RollerBearing;
        part washerA : RollerWasher;
        part washerB : RollerWasher;
        part pin : RollerAxle;

        connect sleeve.endA to bearingA.seat;
        connect sleeve.endB to bearingB.seat;
        connect bearingA.flangeFace to washerA.face;
        connect bearingB.flangeFace to washerB.face;
        connect sleeve.centre to pin.centre;
    }

    part def RollerSleeve {
        doc /*
         * The sleeve of a seal strip roller: precision tube 10 x 2 mm, cut
         * to 18.4 mm, with a bearing in each end. CAD: cad/parts/roller-sleeve/.
         */
        port centre : RollerAxisInterface_v1;
        port endA : BearingSeatInterface_v1;
        port endB : BearingSeatInterface_v1;
    }

    part def RollerBearing {
        doc /*
         * Roller Bearing, bought: stoq:nsk/miniature-flanged-metric#F692ZZ.
         * From the parts library in modules/stoq/. Two in each roller.
         */
        port seat : ~BearingSeatInterface_v1;
        port flangeFace : WasherFaceInterface_v1;
    }

    part def RollerWasher {
        doc /*
         * Roller Washer, bought: stoq:iso/iso-7092#2-200HV-A2. From the parts
         * library in modules/stoq/. Two in each roller.
         */
        port face : ~WasherFaceInterface_v1;
    }

    part def RollerAxle {
        doc /*
         * Roller Axle, bought: stoq:iso/iso-8734#2X28-A, a 2 x 28 mm hardened
         * dowel pin. From the parts library in modules/stoq/. One in each
         * roller.
         */
        port centre : ~RollerAxisInterface_v1;
    }

    part def EndScraper {
        doc /*
         * Brass plate in the step of each carriage-top end face. It scrapes
         * chips off the seal strip before the felt. CAD: cad/parts/end-scraper/.
         * Two per stage.
         */
        attribute thickness : LengthValue = 2 [mm];
        port carriageTop : ~EndWiperInterface_v1;
    }

    part def WiperSpacer {
        doc /*
         * Printed strip that holds the felt at the right height in the wiper
         * pocket. Its thickness sets the felt press. CAD: cad/parts/wiper-spacer/.
         * Two per stage.
         */
        port carriageTop : ~EndWiperInterface_v1;
    }

    part def WiperFelt {
        doc /*
         * Polyamide felt with adhesive, MISUMI FELHA4, cut to 5.3 x 188 mm and
         * stuck under the spacer. It wipes the seal strip. CAD:
         * cad/parts/wiper-felt/. Two per stage.
         */
        port carriageTop : ~EndWiperInterface_v1;
    }

    part def LubeElbow {
        doc /*
         * Lube elbow, made by us: a milled brass or steel block with a pin
         * of 4 mm x 14 mm that goes through the QZ lubricator into the grease
         * nipple hole of a guide block in place of the THK nipple PB1021B,
         * and an M5 hole on top for
         * the lube fitting. A 2 mm bore joins them inside. CAD:
         * cad/parts/lube-elbow/. Not used in the stage since 2026-12-12
         * (docs/decisions/2026-12-12_no-lube-fittings-on-the-guide-blocks.md).
         * The model is kept for a later lubrication design.
         */
        port block : ~LubePortInterface_v2;
        port port : LubeFittingPortInterface_v1;
    }

    part def QzLubricator {
        doc /*
         * QZ Lubricator, bought: stoq:thk/qz-lubricator#SSR15X-QZ. THK fits
         * it on the end of the guide block that faces the middle of the
         * carriage. It feeds oil to the rail raceway, beside the grease. It
         * makes the block 9.5 mm longer (catalogue 515-3E, A1-114 and
         * A1-592). The grease port goes through it; since 2026-12-12 no
         * fitting is connected to it. The THK order code for
         * a block with a QZ on one end only is not confirmed.
         */
        port block : ~LubePortInterface_v1;
        port lubePort : LubePortInterface_v2;
    }

    part def LubeFitting {
        doc /*
         * Lube Fitting, bought:
         * stoq:indunorm/push-in-lube-fitting#Schmieranschluss-M5-G. From the
         * parts library in modules/stoq/. A straight push-in fitting for 4 mm
         * plastic tube, screwed into the top of the lube elbow. Not used in
         * the stage since 2026-12-12.
         */
        port port : ~LubeFittingPortInterface_v1;
        port tube : LubeTubeInterface_v1;
    }

    // ---------------------------------------------------------------------
    // Hard requirements. A design that fails one of these is rejected.
    // ---------------------------------------------------------------------

    package Mandatory {

        // --- Size ------------------------------------------------------------

        requirement def <'STG-01'> Width {
            doc /* The stage is at most 210 mm wide. */
            subject stage : CompactStage;
            require constraint { stage.width <= 210 [mm] }
        }

        requirement def <'STG-02'> Height {
            doc /* The stage is at most 60 mm high. */
            subject stage : CompactStage;
            require constraint { stage.height <= 60 [mm] }
        }

        requirement def <'STG-03'> Length {
            doc /*
             * The stage is at most (travel + 340 mm - 2 x height) long.
             *
             * The limit grows with the travel. A lower stage may be longer.
             * Example: a stage with 200 mm travel and 60 mm height may be
             * at most 200 + 340 - 120 = 420 mm long.
             */
            subject stage : CompactStage;
            require constraint {
                stage.length <= stage.travel + 340 [mm] - 2 * stage.height
            }
        }

        // --- Accuracy --------------------------------------------------------

        requirement def <'STG-04'> PositioningError {
            doc /*
             * The total positioning error along the motion is within
             * +/- 5 µm over the full travel. This counts the systematic and
             * the random part together, without any calibration or error
             * table in the controller.
             */
            subject stage : CompactStage;
            require constraint { stage.positioningError <= 5 [µm] }
        }

        requirement def <'STG-05'> LinearErrorMotion {
            doc /*
             * The carriage moves along a straight line within +/- 2 µm, in
             * both directions across the motion. This is the straightness
             * (sideways) and the flatness (up and down) over the full
             * travel. The positioning error along the motion is not part of
             * this requirement: see STG-04.
             */
            subject stage : CompactStage;
            require constraint {
                stage.straightnessError <= 2 [µm] and stage.flatnessError <= 2 [µm]
            }
        }

        requirement def <'STG-06'> RotationalErrorMotion {
            doc /*
             * The carriage tilts and turns by at most +/- 20 µrad over the
             * full travel, about each of the three axes: roll (about the
             * direction of motion), pitch and yaw.
             */
            subject stage : CompactStage;
            require constraint {
                stage.rollError <= 20.0E-6
                and stage.pitchError <= 20.0E-6
                and stage.yawError <= 20.0E-6
            }
        }

        requirement def <'STG-07'> UnidirectionalRepeatability {
            doc /*
             * The carriage returns to the same position within +/- 0.1 µm
             * when it always comes from the same direction.
             */
            subject stage : CompactStage;
            require constraint { stage.unidirectionalRepeatability <= 0.1 [µm] }
        }

        requirement def <'STG-08'> BidirectionalRepeatability {
            doc /*
             * The carriage returns to the same position within +/- 0.3 µm
             * when it comes from either direction. This includes the
             * backlash and the hysteresis of the stage.
             */
            subject stage : CompactStage;
            require constraint { stage.bidirectionalRepeatability <= 0.3 [µm] }
        }

        // --- Motion and drive -------------------------------------------------

        requirement def <'STG-09'> MaxSpeed {
            doc /*
             * The carriage reaches at least 10 m/min (about 0.167 m/s).
             *
             * Source: the machining cases in the sheet "System model", read
             * on 2026-12-01. Feeds go up to 5.87 m/min and rapid moves to
             * 5 m/min; Niels set 10 m/min for rapid moves on 2026-11-30.
             * Until 2026-12-01 this said 3 m/s.
             *
             * The drive requirements in motor-drive.sysml use this speed.
             * The encoder check (DRV-08, ENC-03) and the bus voltage
             * (DRV-04) follow from it.
             */
            subject stage : CompactStage;
            require constraint { stage.maxSpeed >= 0.167 [m/s] }
        }

        requirement def <'STG-10'> ContinuousForce {
            doc /*
             * The stage pushes the carriage with at least 180 N without a
             * time limit, at speeds up to 6 m/min.
             *
             * 180 N is close to the limit of the MAXWELL MK21 (181 N). The
             * worst machining case, stainless steel roughing, needs 227.7 N.
             * Niels accepted the shortfall on 2026-12-01: we lower the depth
             * of cut. With the lowest bus of DRV-04 (60 V) and a hot coil,
             * 180 N holds up to about 6 m/min; at 10 m/min it needs 65 V.
             */
            subject stage : CompactStage;
            require constraint { stage.continuousForce >= 180 [N] }
        }

        requirement def <'STG-11'> PeakForce {
            doc /*
             * The stage pushes the carriage with at least 160 N at its peak,
             * up to 10 m/min, with a drive at the lowest bus of DRV-04
             * (60 V) and a hot coil (164 N by hand calculation).
             *
             * The peak force grows with the bus voltage: about 36 N per
             * 10 V, up to 512 N (the MK21 peak, at about 160 V). The
             * machining cases ask up to 363.6 N (19 kg at 19.1 m/s² in a
             * corner); 120 V or more meets them all (DRV-P10). With 160 N,
             * aluminium cuts and rapid moves run at about half the corner
             * acceleration of the sheet. Niels accepted this on 2026-12-01.
             * Until then this said 500 N.
             */
            subject stage : CompactStage;
            require constraint { stage.peakForce >= 160 [N] }
        }

        requirement def <'STG-12'> OutputPower {
            doc /*
             * The stage gives at least 25 W of mechanical output power:
             * driving force times speed. This is the peak force of STG-11
             * at the top speed of STG-09: 164 N at 0.167 m/s is about 27 W.
             * Until 2026-12-01 this said 100 W.
             */
            subject stage : CompactStage;
            require constraint { stage.maxOutputPower >= 25 [W] }
        }

        // --- Load and interfaces ----------------------------------------------

        requirement def <'STG-13'> LateralLoad {
            doc /*
             * The carriage carries a sideways load of at least 500 N at the
             * centre of the carriage, in either direction across the motion.
             */
            subject stage : CompactStage;
            require constraint { stage.lateralLoadCapacity >= 500 [N] }
        }

        requirement def <'STG-14'> InterfaceGrid {
            doc /*
             * The screw holes at each mechanical interface fit a grid of
             * 20 mm, 40 mm or 80 mm. The hole pitch is a whole multiple of
             * 20 mm, so the stage mounts on the same grid as other parts.
             */
            subject stage : CompactStage;
            require constraint {
                stage.interfaceHolePitch == 20 [mm]
                or stage.interfaceHolePitch == 40 [mm]
                or stage.interfaceHolePitch == 80 [mm]
            }
        }

        // --- Safety -------------------------------------------------------------

        requirement def <'STG-15'> EndStopEnergy {
            doc /*
             * The end stops at each end stop the carriage with the largest
             * payload at the top speed (STG-09), while the motor still
             * pushes, within their emergency rating.
             *
             * The stage has no limit switches. The software limits of the
             * drive are not a safety function, so the end stops are the last
             * protection when the carriage runs away. The motor push is the
             * limiting force of the motor over the damper stroke: 670 N times
             * 7 mm, about 4.7 J for two ACE TA17-7.
             *
             * Today two TA17-7 per end give 18 J in an emergency. The moving
             * mass without payload is about 4.2 kg (estimate from the CAD;
             * weigh it). At the top speed of 10 m/min (since 2026-12-01) the
             * carriage with 20 kg of payload brings only about 0.3 J, so the
             * motor push decides. A drive can still run the carriage faster:
             * the table "Largest payload against the speed limit" in
             * docs/compact-stage-ce-assessment.md gives the speed limit to
             * set and lock in the drive for each payload.
             */
            subject stage : CompactStage;
            require constraint {
                0.5 * (stage.movingMass + stage.maxPayload) * stage.maxSpeed * stage.maxSpeed
                    + stage.motorPushEnergy <= stage.endStopEnergy
            }
        }
    }

    // ---------------------------------------------------------------------
    // The full set, for one stage
    // ---------------------------------------------------------------------

    requirement def CompactStageSpecification {
        doc /*
         * All requirements for one compact stage. A design passes
         * when it meets every mandatory requirement.
         */
        subject stage : CompactStage;

        requirement width : Mandatory::Width;
        requirement height : Mandatory::Height;
        requirement length : Mandatory::Length;
        requirement positioningError : Mandatory::PositioningError;
        requirement linearErrorMotion : Mandatory::LinearErrorMotion;
        requirement rotationalErrorMotion : Mandatory::RotationalErrorMotion;
        requirement unidirectionalRepeatability : Mandatory::UnidirectionalRepeatability;
        requirement bidirectionalRepeatability : Mandatory::BidirectionalRepeatability;
        requirement maxSpeed : Mandatory::MaxSpeed;
        requirement continuousForce : Mandatory::ContinuousForce;
        requirement peakForce : Mandatory::PeakForce;
        requirement outputPower : Mandatory::OutputPower;
        requirement lateralLoad : Mandatory::LateralLoad;
        requirement interfaceGrid : Mandatory::InterfaceGrid;
        requirement endStopEnergy : Mandatory::EndStopEnergy;
    }
}
