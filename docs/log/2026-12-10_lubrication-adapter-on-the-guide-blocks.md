# 2026-12-10 — An Indunorm adapter in the grease nipple hole of each guide block

**Role(s):** mechanical engineering, purchasing

## What changed

- **Our THK guide blocks have no M5 thread.** The SSR15XV1UU has the drive-in grease nipple
  PB1021B: a plain Ø4 mm pin in a plain hole (THK sheet A24-36; catalogue 515-3E, A1-114). An M5
  tube fitting cannot screw into it.
- **Indunorm's catalogue says what goes between.** On page 10 of the Indunorm "Zubehör" catalogue
  2014, the Adapter-PB1021-M5 carries a star. The footnote says it is for the tube fittings on
  pages 11 and 12 (Schmieranschluss-M5-G and -M5-W). So the stage uses the adapter.
- **The stage CAD has four adapters**, one in the nipple hole of each block, pointing to the
  carriage centre like the nipples. A tube fitting can be joined to the adapter's frame `IF_port`
  later. No fitting is modelled yet.
- **BOM row MEC-021** (4 × Indunorm Adapter-PB1021-M5), the SysML interface
  `LubePortInterface_v1` with four connections, and a row in the README parts table.
- The parts library (stoq) has the new brand Indunorm with our own model of the adapter, a new
  frame `IF_lube_port` on the THK block, and an updated lubrication guide.

![THK SSR15XV1UU block with the Indunorm Adapter-PB1021-M5 in its grease nipple hole, seen from the carriage centre.](images/2026-12-10-1.png)

## Why it matters

The CAD now shows what we can buy and fit: the adapter and then the fitting. It also shows the
space the adapter takes. It sticks out 11 mm from the end face of the block, where the THK nipple
stuck out 5.5 mm.

## What you need to do

Ask Indunorm, and THK where needed:

1. Does the 7 mm pin of the adapter go fully into the nipple hole of the SSR15XV? The THK nipple
   pin is only 4.5 mm long. Is the adapter pressed in like the nipple, or glued?
2. How do we take the THK nipple out, or can THK deliver the blocks without it?
3. What pressure do the adapter and the M5 fitting hold?

The full list is at the end of the stoq guide `modules/stoq/modules/thk/docs/lubrication.md`.

## How it was checked

| Check | Result |
| --- | --- |
| Adapter port on each block | on the end face, 4.5 mm under the block top (N in THK A1-114/115), on the centre line |
| Direction | all four point to the carriage centre, like the nipples |
| Adapter top | 0.5 mm under the block top |
| Gap to carriage-bottom | 0.5 mm above each adapter |
| Clashes with other parts | none. Each adapter overlaps only its own block: the pin in the hole, and the THK nipple that the THK model still holds |
| Fixed joint direction | the same as the Festo fitting on the cooling block (frame Z axes point the same way) |
| `doqs check` | all gates passed |

Not checked: the space for the tube fitting. The M5-W is 13.5 mm high. Above the adapter there
is only 0.5 mm to carriage-bottom, so the fitting must point sideways or down, or carriage-bottom
needs a pocket. This must be checked when the fitting is modelled.

<details>
<summary>Technical notes</summary>

- Assembly `cad/assemblies/compact-stage/compact-stage.FCStd`: links `lube_adapter_a_start`,
  `_a_end`, `_b_start`, `_b_end` to `stoq:indunorm/grease-nipple-adapter#Adapter-PB1021-M5`, each
  with a Fixed joint `Fixed_lube_adapter_<tag>` from the block frame `IF_lube_port` to the adapter
  frame `IF_block`. The tags follow the block names in the SysML model (`IF_block_<tag>_mount` on
  carriage-bottom).
- Saved in FreeCAD 26.3 with a window, on a virtual screen (Xvfb) in the cloud session, so the
  file keeps its view data. Joints are saved hidden.
- STEP exported again from the assembly with ImportGui, with hidden objects left out. The STEP in
  the repository was from 2026-12-08: it did not have the end scrapers, the wiper felts and the
  spacers yet. It has them now, and no hidden helper solid of the seal strip.
- Fingerprint written again. Besides the four adapters, it changed only by up to 0.02 mm in the
  bounding boxes of round parts (pins, screws, O-rings, hose stubs), with the same volumes. The
  base entry now matches the base's own fingerprint.
- `modules/stoq` moved to the stoq branch `claude/indunorm-pb1021-adapter`. That branch must be
  merged in stoq first.
- Sources: Indunorm Zubehör catalogue 2014, pages 10 to 13
  (`https://www.indunorm.eu/fileadmin/pdf/produkte/kataloge_indunorm_de/Zubehoer_2014_DE.pdf`,
  read on 2026-12-10); THK sheet A24-36; THK catalogue 515-3E, A1-114 and A1-115.

</details>
