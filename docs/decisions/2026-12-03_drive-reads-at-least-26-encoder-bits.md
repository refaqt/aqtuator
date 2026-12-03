# 2026-12-03 — The drive must read at least 26 encoder bits. 32 bits is a preference

## Status

Accepted

## Context

A serial encoder (BiSS-C, for example) sends the position as a word of a fixed number of bits. A
drive that reads fewer bits than the encoder sends cannot use that encoder.

- The RSF AK MC 15 B read head of today sends a 32-bit position, 2 status bits and a 6-bit CRC
  (a check sum). Source: RSF doc. 10794027, "BiSS C-mode (unidirectional) for Absolute Linear
  Encoders MC15B, MCS15B, MCS16B".
- The Lamotion ABS read head can be ordered with a 26-bit or a 32-bit position. Source: Lamotion
  ABS data sheet V1.44, page 7.
- Some drives read fewer than 32 bits. For example, Festo states BiSS-C positions up to 24 bits.

Until now the drive requirement DRV-08 only said "the full data frame of that encoder", which
meant 32 bits.

## Decision

- **Hard requirement (DRV-08):** the drive reads a position word of at least 26 bits, with the
  status bits and the CRC.
- **Preference (DRV-P11):** the drive reads 32 bits.

In the future we may use only 26-bit Lamotion read heads. A drive that reads 26 bits but not 32
bits then still works.

## Consequences

- A drive that reads 26 to 31 bits passes. It needs a 26-bit encoder, not the RSF head of today.
- A drive that reads fewer than 26 bits fails.
- The encoder of the stage now records its word length (`positionBits = 32` in `currentStage`).
- Price requests can ask for "BiSS-C, at least 26-bit position, 32-bit preferred".
- Changed in `modules/compact-stage/architecture/motor-drive.sysml`.
