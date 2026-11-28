# PalmChord v1 carrier board: fabrication package

These files are build outputs. Do not edit them by hand: change
[`../gen_pcb.py`](../gen_pcb.py), let CI rebuild, and copy the new artifact here.

Built by the `pcb` workflow (KiCad 10, container `kicad/kicad:10.0`) from commit
`12290cd`, run 46153215075. KiCad's design-rule check on that run reported
0 violations, 0 unconnected pads and 0 footprint errors ([`drc.rpt`](drc.rpt)).
Nothing else has been tested: no board has been made yet.

| File | What it is | Who needs it |
|---|---|---|
| `palmchord-gerbers.zip` | Gerber and drill files: 2 copper layers, 80 x 40 mm | the board fab (upload as is) |
| `jlcpcb-bom.csv` | parts the fab solders, with LCSC part numbers | JLCPCB assembly |
| `jlcpcb-cpl.csv` | where those parts go (component placement list) | JLCPCB assembly |
| `palmchord-pos.csv` | KiCad position file for every placed part | PCBWay (centroid file) |
| `bom-full.csv` | every part, with a column saying who solders it | PCBWay, and you |
| `pinmap.md` | which key goes to which controller pin | firmware |
| `palmchord.kicad_pcb` | the board, to open in KiCad 10 | review |
| `palmchord.step` | 3D model of the bare board | case design |
| `palmchord-top.png`, `palmchord-bottom.png` | renders of both faces | review |

![top face](palmchord-top.png)

## Before you order

1. The fab solders 6 parts of 4 kinds, all on the top face: 3 thumb switches,
   the reset button, the power switch (C&K PCM12SMTR, chosen for its 0.3 A
   rating: do not let the fab swap in a 50 mA look-alike) and the battery jack. You solder the four
   finger microswitches and the controller yourself.
2. Board thickness is 1.6 mm; the case dimensions assume it.
3. Look at the fab's placement preview before paying. Check that each part sits
   on its pads and that the power switch lever points off the right edge.
4. The battery jack's `+` is marked on the board. Battery leads with this plug
   are not wired the same way by every seller: check yours with a multimeter
   before you plug it in.

The full audit, bill of materials, cost and ordering steps are in
[`docs/02-electrical-design-and-bom.md`](../../../docs/02-electrical-design-and-bom.md).
