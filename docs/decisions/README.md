# Decisions

Architecture decision records, one file per decision, per the doqs convention
`docs/decisions/YYYY-MM-DD_topic.md`.

Template: [`.agents/templates/adr.md`](../../.agents/templates/adr.md).

| Date | Entry |
| ---- | ----- |
| 2026-03-23 | [Blocking serial during real-time operation](2026-03-23_blocking-serial-during-real-time-operation.md) |
| 2026-03-23 | [Configure ODrive cyclic CAN capture by interval](2026-03-23_configure-odrive-cyclic-can-capture-by-interval.md) |
| 2026-03-23 | [Controllino GPIO label to Arduino pin mapping](2026-03-23_controllino-gpio-label-to-arduino-pin-mapping.md) |
| 2026-03-23 | [Defensive ODrive cleanup on exit](2026-03-23_defensive-odrive-cleanup-on-exit.md) |
| 2026-03-23 | [Handshake framing via READY/ACK/NACK and DATA_END](2026-03-23_handshake-framing-via-ready-ack-nack-and-data-end.md) |
| 2026-03-23 | [Use CSD/Welch for transfer estimates](2026-03-23_use-csd-welch-for-transfer-estimates.md) |
| 2026-03-25 | [Replace CAN torque with PWM->GPIO1 analog mapping](2026-03-25_replace-can-torque-with-pwm-to-gpio1-analog-mapping.md) |
| 2026-03-26 | [Runtime control-mode prompt with step/dir gating](2026-03-26_runtime-control-mode-prompt-with-step-dir-gating.md) |
| 2026-03-26 | [Spindle controller: pure discrete integrator with hold anti-windup](2026-03-26_spindle-integrator-anti-windup.md) |
| 2026-03-30 | [Hold 0 Nm at idle and gate ODrive analog endpoint](2026-03-30_hold-0-nm-at-idle-and-gate-odrive-analog-endpoint.md) |
| 2026-03-31 | [Add runtime-selectable PWM debug strategies](2026-03-31_add-runtime-selectable-pwm-debug-strategies.md) |
| 2026-03-31 | [Treat ODrive GPIO1 mode as a runtime invariant](2026-03-31_treat-odrive-gpio1-mode-as-a-runtime-invariant.md) |
| 2026-03-31 | [Update RP2040 PWM compare from timer ISR](2026-03-31_update-rp2040-pwm-compare-from-timer-isr.md) |
| 2026-04-17 | [Fix CANSimple node-id decode and store fresh torque+position pairs](2026-04-17_cansimple-node-id-decode-fix.md) |
| 2026-05-29 | [Workflow B acquisition via on-device high-rate capture](2026-05-29_workflow-b-acquisition-via-on-device-high-rate-capture.md) |
| 2026-08-27 | [Unify agent kit via refaqt-agents](2026-08-27_unify-agent-kit-via-refaqt-agents.md) |
| 2026-09-16 | [A session hook checks out the tooling submodules](2026-09-16_cloud-session-submodule-hook.md) |
| 2026-09-17 | [One doqs command, and the hook stays committed](2026-09-17_adopt-the-doqs-command.md) |
| 2026-09-18 | [Stage families are modules of AQTUATOR, not separate repositories](2026-09-18_stage-families-as-modules.md) |
| 2026-09-22 | [Strip seal material and roller size](2026-09-22_strip-seal-material-and-roller-size.md) |
| 2026-09-22 | [The first step lives in CLAUDE.md](2026-09-22_first-step-lives-in-claude-md.md) |
| 2026-09-22 | [Hide the tooling gitlinks from `git status`](2026-09-22_hide-the-tooling-gitlinks.md) |
| 2026-09-28 | [Tune each drive case with the same rule](2026-09-28_tune-each-drive-case-with-the-same-rule.md) |
| 2026-09-28 | [Robust tuning rules for the drive cases](2026-09-28_robust-tuning-rules-for-the-drive-cases.md) |
| 2026-09-30 | [Try the Servotronix polynomial velocity controller](2026-09-30_try-the-servotronix-polynomial-velocity-controller.md) |
| 2026-09-30 | [Delta ASDA-A3 is the fallback if the Servotronix drive does not work](2026-09-30_delta-asda-a3-as-fallback-drive.md) |
| 2026-10-02 | [The ODrive is a test drive only. We will not use it in future developments](2026-10-02_odrive-is-for-testing-only.md) |
| 2026-10-06 | [Kollmorgen AKD and Copley Xenus Plus are the drive candidates. Servotronix is out](2026-10-06_kollmorgen-akd-and-copley-xenus-plus-as-candidates.md) |
| 2026-10-09 | [Lay the encoder tape with a 3D-printed dummy guide block](2026-10-09_lay-the-encoder-tape-with-a-printed-dummy-block.md) |
| 2026-10-19 | [The encoder protocol follows the drive. BiSS-C is not required](2026-10-19_encoder-protocol-follows-the-drive.md) |
| 2026-10-28 | [The seal strip is 0.15 mm thick](2026-10-28_seal-strip-0-15-mm.md) |
| 2026-10-28 | [The seal strip rollers turn on two flanged ball bearings](2026-10-28_seal-strip-rollers-on-flanged-ball-bearings.md) |
| 2026-11-06 | [The forcer cooling is sealed with standard O-rings and a printed block](2026-11-06_forcer-cooling-sealed-with-standard-o-rings.md) |
| 2026-11-09 | [The cooling block runs to the side face and holds two Festo fittings](2026-11-09_cooling-block-to-the-edge-with-festo-fittings.md) |
| 2026-11-09 | [The compact stage is partly completed machinery, without limit switches](2026-11-09_compact-stage-is-partly-completed-machinery.md) |
| 2026-11-09 | [We do not continue with DGSMARTWIN for now](2026-11-09_no-dgsmartwin-for-now.md) |
| 2026-11-20 | [The seal strip ends are held by a printed clamp on a ramp](2026-11-20_strip-held-by-an-end-clamp.md) |
| 2026-11-26 | [The agent entry files come from the shared kit](2026-11-26_shared-agent-files-come-from-the-kit.md) |
| 2026-11-27 | [The cascade controller offers exact and standard feedforward](2026-11-27_feedforward-of-the-cascade-controller.md) |
| 2026-11-30 | [We may build our own servo drive for R&D, not for sale](2026-11-30_self-built-drive-for-r-and-d.md) |
| 2026-12-01 | [The stage speed, force and drive voltage come from the machining cases](2026-12-01_stage-targets-from-machining-cases.md) |
| 2026-12-02 | [Read head and scale on the side away from the rail grease](2026-12-02_read-head-and-scale-away-from-rail-grease.md) |
| 2026-12-03 | [The drive must read at least 26 encoder bits. 32 bits is a preference](2026-12-03_drive-reads-at-least-26-encoder-bits.md) |
| 2026-12-08 | [The soft wiper behind the brass scraper will be a bought part](2026-12-08_bought-wiper-behind-the-brass-scraper.md) |
| 2026-12-08 | [A felt strip behind the brass scraper, for now](2026-12-08_felt-wiper-behind-the-brass-scraper.md) |
| 2026-12-10 | [One seal strip design tool, with a full model on the PC and a simplified model on the web](2026-12-10_one-seal-strip-design-tool-with-two-modes.md) |
| 2026-12-10 | [The drive wiring is a sub-module of the compact stage, written as WireViz files](2026-12-10_drive-wiring-as-code.md) |
| 2026-12-12 | [No lube fittings on the guide blocks of the compact stage, for now](2026-12-12_no-lube-fittings-on-the-guide-blocks.md) |
| 2026-12-14 | [EN AW-7075 aluminium for the base, carriage-bottom and carriage-top of the compact stage](2026-12-14_7075-for-base-and-carriage.md) |
| 2026-12-14 | [An eccentric bolt sets the seal strip pull, not a countersunk screw](2026-12-14_eccentric-bolt-for-strip-preload.md) |
| 2026-12-14 | [One DIN-rail cabinet for up to three drives, with a split cable entry, an IEC inlet and a safety relay](2026-12-14_drive-electronics-cabinet.md) |
| 2026-12-15 | [The seal strip model holds the strip edge on the magnet strips, up to the front of rollers 1](2026-12-15_strip-edge-held-on-the-magnet-strips.md) |
| 2026-12-15 | [The seal strip touches the magnet strips only in front of the carriage, and the magnet pull is a limit](2026-12-15_magnet-contact-only-outside-the-carriage.md) |
| 2026-12-17 | [A shallow groove in carriage-bottom gives the seal strip its room, not higher rollers 2 and 3](2026-12-17_groove-in-carriage-bottom-for-strip-room.md) |
