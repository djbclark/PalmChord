# PalmChord electrical design and bill of materials (v1)

**Summary.** PalmChord v1 is a small two-layer carrier board (80 x 40 mm) that holds a nice!nano v2 Bluetooth controller, seven key switches wired straight to seven controller pins, a battery jack, a power slide switch and a reset button. The board fab solders the six small surface-mount parts (three thumb switches, the reset button, the power switch and the battery jack). The builder hand-solders only the four finger microswitches and the controller. The three parts the owner already has (nice!nano v2, 110 mAh battery, EZ-Solder sockets) are all used. The total landed cost for five assembled boards from JLCPCB is estimated at roughly $109-129 (late November 2026; section 7.2). The board has passed KiCad's design-rule check in CI (section 4.2). It has not been built, powered or tested in any other way.

## 0. What has and has not been checked

| Check | Status |
|---|---|
| Design-rule check (DRC) in CI | Done. See section 4.2 for the exact result. |
| Pin map against the vendor's pinout image | Done (section 2). |
| Electrical simulation | **Not done.** |
| Physical prototype (board ordered, built, powered) | **Not done.** |
| Firmware built or flashed | **Not done** (see [03-firmware-architecture-adr.md](03-firmware-architecture-adr.md)). |
| Hand ergonomics | **Not tested.** Print a dummy case with no electronics before ordering boards ([01-ergonomics-and-case-design.md](01-ergonomics-and-case-design.md)). |
| Quiet finger switch | **Not solved.** The verified, orderable finger switch (Omron D2FC-F-7N) clicks audibly. No silent switch of the same form has been verified; one likely quieter candidate (the Huano Silent) is **UNVERIFIED**: pin pitch not measured, no sound figure. The noise plan is in [01-ergonomics-and-case-design.md](01-ergonomics-and-case-design.md). |

Prices and stock levels in this document are snapshots from late November 2026. They will drift. Check them live before you pay.

### Terms used

| Term | Meaning |
|---|---|
| GPIO | General-purpose input/output pin of the nRF52840 chip on the nice!nano, written like P0.24 (port 0, pin 24). |
| RAW | The nice!nano header pin that is wired to its battery net (B+). The on-board charger and the 3.3 V regulator both hang off it. **Never feed 5 V into RAW.** |
| VCC | The nice!nano's switched 3.3 V output pin. Not used on this board. |
| UF2 | The drag-and-drop firmware file format of the nice!nano's bootloader. Double-tap reset and the controller shows up as a USB drive. |
| DRC | Design-rule check: KiCad's automatic check for spacing errors, unconnected pads and similar faults on the board layout. |
| BOM | Bill of materials: the parts list. |
| CPL | Component placement list (also called a centroid or pick-and-place file): where the fab's machine puts each part, and at what angle. |
| Gerbers | The manufacturing files that describe each copper, mask, silkscreen and outline layer of the board. |
| LCSC | The parts distributor that stocks JLCPCB's assembly parts. Part numbers look like C271750. |
| Basic / extended part | JLCPCB's two part classes. Basic parts are kept loaded on machines. Every unique *extended* part adds a fee ($3.07 each, late 2026). |
| DNP | "Do not populate": a footprint on the board that is left empty. |
| JST-PH | A small 2.0 mm pitch wire-to-board connector, common on small lithium cells. |
| C-rate | Charge or discharge current relative to capacity. 1C for a 110 mAh cell is 110 mA. |
| DDP | "Delivered duty paid": the shipper collects import duty at checkout, so nothing is due on delivery. |
| SWD | Serial Wire Debug, the chip's low-level programming port. Last-resort recovery only. |

## 1. Parts already owned: Keep / Replace / Optional audit

### 1.1 nice!nano v2 (about $25): **KEEP**

Reasons:

- It is already owned, and the whole board is laid out around its 2 x 12 pin header.
- ZMK, the chosen keyboard firmware, supports it as a first-class board.
- It has a lithium charger on board (100 mA default) and a UF2 bootloader, so updates are drag-and-drop over USB and hard to brick.
- Its quiescent current is low: about 20 uA by the vendor's figure, and about 40-45 uA measured in standby while connected to a host (section 5).
- Clone boards are not a substitute. Measured clones idled at 1.3-1.9 mA, which empties 110 mAh in two to four days (section 5). Use a genuine board.

Facts that bind the board design:

- Module size: about 33.0 x 17.8 mm, measured from the vendor pinout image against the 2.54 mm hole pitch (about +-0.2 mm; not a vendor drawing). The 34.1 x 18.3 mm (3.3 mm thick) is a reseller's overall figure; its length matches the board plus about 1.1 mm of USB-C shell.
- Each header column has 13 holes. The row nearest the USB-C connector is a battery pad pair (B-, B+), unused here. The board uses the other 2 x 12 holes (the Pro Micro pattern).
- On the carrier the module spans x = 48.2 to 81.2 mm, y = 20.1 to 37.9 mm. It overhangs the board's right edge by about 1.2 mm (USB-C shell front at about x = 82.3 mm), which puts the port at the case wall.
- Three extra pads between the columns (P1.01, P1.02, P1.07) are not used. The SWD pads and the BOOST jumper are on the back of the module; they are not used either.
- **Never bridge the BOOST jumper.** It raises the charge current from 100 mA to 500 mA. The vendor says that is only for cells over 500 mAh. Into a 110 mAh cell it would be about 4.5C.
- Mount the module **component side up**: the side shown in the vendor's pinout image faces away from the carrier, and its back (with the bare pads) faces the carrier. Some build guides for other keyboards (for example a Corne guide) mount it face down. Do not copy that here: face down would mirror every pin.

Z-height effect: see 1.4.

### 1.2 Typeractive 110 mAh LiPo with white JST-PH 2.0 plug (about $4): **KEEP for v1**

Reasons:

- It is already owned: 3.0 x 12 x 30 mm (size code 301230), 3.7 V nominal.
- It fits the battery bay beside the controller (x 43 to 73 mm, y 6 to 19 mm); with sockets it can go under the controller, but only with protection: the module's back has bare pads and the socket pins have tails, and pressure in a pocket could puncture a pouch cell. Trim the pin tails and put Kapton tape plus a stiff insulating sheet between the cell and the module, or keep the cell in the bay.
- Its white JST-PH plug mates with the jack the fab fits (J_BAT). The loose jack that came with it is not needed.
- Typeractive's docs recommend a 100 mAh (301230) cell and discourage smaller ones; 110 mAh is just above that line.

Concerns:

- **Polarity.** The polarity of JST-PH battery leads is not standardised. The board's silkscreen marks "+" next to J_BAT pad 2 and "-" next to pad 1. Check the battery with a multimeter before you plug it in (procedure below). Reversed polarity can destroy the charger.
- **Charge rate.** The nice!nano charges at about 100 mA (about 85 mA actual, per the vendor docs). Into 110 mAh that is about 0.9C (100 / 110 = 0.91). That is acceptable **only if the cell is rated for 1C charging.** The cell's own charge rating is **UNVERIFIED**. A search on 2026-11-28 found no source that gives it, and no datasheet for the 301230 cell. Typeractive's [product page](https://typeractive.xyz/products/lithium-battery-110mah) and [battery docs](https://docs.typeractive.xyz/build-guides/corne-wireless/batteries) give no charge current or C-rating. Ampul, Typeractive's named EU source, lists a 1C discharge rating and no charge current ([listing](https://ampul.eu/en/battery/5763-li-pol-battery-110mah-37v-301230-ph2-2pin)). The [nice!nano docs](https://nicekeyboards.com/docs/nice-nano/) call the 301230 the recommended battery and name 0.25C to 0.5C as the ideal charge rate and 0.5C to 1C as fast charging. That describes the board's charger and the cell size, not a rating of this cell. At the 85 mA actual current the rate is about 0.77C (85 / 110). Until the 1C rating is confirmed, do not charge this cell from the board: ask the vendor, or use a cell that has a datasheet.
- **Protection circuit.** Whether the cell has a built-in protection circuit is **UNVERIFIED**.
- **Power switch and charging.** The slide switch sits in the battery line. When the switch is **off, the battery does not charge**, even with USB plugged in (Typeractive states this for inline switches). Switch it on to charge.
- **Why a 0.3 A power switch.** The controller charges at about 100 mA, and that current passes through the switch. So SW_PWR is the C&K PCM12SMTR, rated 0.3 A at 6 V DC (10,000 cycles, 70 mOhm max, [datasheet](https://www.ckswitches.com/media/1424/pcm.pdf)). Cheaper look-alikes rated 50 mA are too small for this line.

**Battery polarity check (do this before the first connection, and again for any new cell):**

1. Set the multimeter to DC volts, 20 V range.
2. Hold the battery's plug next to the board's jack J_BAT the way it will go in (the latch side of the plug matches the jack's shape). Note which of the plug's two contacts will meet the pad marked "+" (pad 2).
3. Touch the red probe to that contact and the black probe to the other. Touch the metal contacts from the wire side or the front opening. Never let the probes, or any metal, bridge both contacts: a lithium cell can deliver a large short-circuit current.
4. Read the display:
   - About +3.7 to +4.2 V: polarity matches the board. You may plug it in.
   - A negative reading (for example -3.8 V): polarity is reversed. **Do not plug it in.** The safer fix is a cell or lead with the matching polarity. If you swap the two crimped contacts in the plug housing instead, the cell is live while you do it: move one contact at a time, use insulated tools, and tape each loose contact until it is back in the housing, so the two can never touch.
   - Near 0 V: the cell is flat or damaged. Do not use it until you know why.

**Board-side check (no battery connected), continuity mode:**

- J_BAT pad 1 to a ground pad (for example nice!nano pad 23): beeps.
- J_BAT pad 2 to ground: must **not** beep.
- J_BAT pad 2 to nice!nano pad 24 (RAW): beeps in one slide position and not the other. The beeping position is ON. Mark it on the case. By the datasheet, ON is position 1 (it joins terminals 1 and 2); which lever direction that is was not confirmed on a physical part, so use this test rather than an assumption.

### 1.3 EZ-Solder machine sockets (about $9): **OPTIONAL, recommended for the first prototype**

Reasons:

- With sockets the controller can be pulled out and reused, for example in a second board or after a mistake. Desoldering a 24-pin module is hard for a beginner.
- Typeractive says they are "a hair taller than stacked Mill-Max", tall enough for a 301230 cell underneath the controller (see the protection note in 1.2 before putting a cell there).
- The cost is about 3 mm of extra thickness (section 1.4). For the slim build, solder the controller directly.

### 1.4 Z-height: three ways to mount the controller

The nice!nano is 3.2 mm thick with a 1.6 mm board because its USB-C socket is mid-mounted: the metal shell sticks out about 0.8 mm below the module's board as well as above it. That split is inferred (3.2 - 1.6, split evenly) and **UNVERIFIED by measurement**. So the module cannot lie flat on the carrier.

| Mount | How | Top of module above carrier | Total case stack | Use for |
|---|---|---|---|---|
| (a) Low mount | Bare header pins, no plastic spacer; module rests on its USB shell with about 0.8 mm gap | 3.2 mm | about 8 mm | Slim build |
| (b) Pin headers | Ordinary pin headers with their 2.5 mm plastic spacer | about 4.9 mm | about 9.8 mm | Middle option |
| (c) EZ-Solder sockets | Owned sockets and headers | about 6.1 mm (derived from the 11 mm stack) | about 11 mm (**UNVERIFIED**) | First prototype |

The 8 mm stack is: case wall 1.0 + finger switch body below the board 1.3 + carrier 1.6 + controller 3.2 + case wall 1.0 = 8.1 mm. Mount (b) swaps 3.2 for 4.9 (9.8 mm). Mount (c) is the 11 mm figure from the firmware research, not measured.

Low-mount notes for the builder:

- Put a 0.8 mm shim under the far end of the module (away from the USB end) while soldering, so it sits level.
- Put insulating tape (for example Kapton) on the carrier under the module. The module's back has bare pads.
- The USB shell is grounded and rests on the carrier in this mount. The board is routed so that only ground copper is on the top layer under the shell (section 4.6).
- In this mount the back pads, including the SWD pads, face the carrier and cannot be reached.

## 2. Pin map

The map comes from `NANO_PINS` and `KEY_GPIO` in [`hardware/pcb/gen_pcb.py`](../hardware/pcb/gen_pcb.py), which also writes it to [`hardware/pcb/fab/pinmap.md`](../hardware/pcb/fab/pinmap.md). The function, net, pad and GPIO columns below match that file row for row. The map was checked against the vendor pinout image ([nicekeyboards.com/docs/nice-nano/pinout-schematic](https://nicekeyboards.com/docs/nice-nano/pinout-schematic), `pinout-v2.png`).

Pad numbering: with the module component side up and USB at the top, the left column is pads 1 to 12 from the USB end and the right column is pads 24 to 13 from the USB end. On the carrier the module is turned so USB faces the right edge; the left column becomes the top row.

| Function | Net | nice!nano pad | Pro Micro label | nRF52840 GPIO |
|---|---|---|---|---|
| Finger key I (index) | KEY_I | 8 | D5 | P0.24 |
| Finger key M (middle) | KEY_M | 7 | D4 | P0.22 |
| Finger key R (ring) | KEY_R | 6 | D3 | P0.20 |
| Finger key P (pinky) | KEY_P | 5 | D2 | P0.17 |
| Thumb key N (near) | KEY_N | 12 | D9 | P1.06 |
| Thumb key C (centre) | KEY_C | 11 | D8 | P1.04 |
| Thumb key F (far) | KEY_F | 10 | D7 | P0.11 |
| Battery + after the power switch | RAW | 24 | RAW | (battery net B+) |
| Reset button | RST | 22 | RST | P0.18 (reset) |
| Ground | GND | 3, 4, 23 | GND | - |
| 3.3 V output | (not connected) | 21 | VCC / 3.3V | - |

Pins deliberately left free (net names `NC_...` in the board file):

| Pad | GPIO (label) | Why it is free |
|---|---|---|
| 1, 2 | P0.06 (D1), P0.08 (D0) | UART pins: kept free so a serial debug connection stays possible. |
| 13, 14 | P0.09 (D10), P0.10 (D16) | NFC pins: usable as GPIO only when NFC mode is off. Avoided so no firmware setting can break a key. |
| 9, 15 | P1.00 (D6), P1.11 (D14) | Spare. A later board could use them for a vibration driver; haptics are not a v1 feature (4.8). |
| 16, 17 | P1.13 (D15), P1.15 (D18) | Spare. |
| 18, 19, 20 | P0.02 (D19), P0.29 (D20), P0.31 (D21) | Spare; these are the analog-capable pins (AIN0, AIN5, AIN7). |

Pro Micro labels and analog channels are as read from the vendor image in our firmware research. The finger keys take pads 8 down to 5 in finger order, so their tracks never cross. The thumb keys take the three pads at the left end of the top row, nearest the thumb switches. P0.13, P0.15 (LED) and P0.18 (reset) are internal and are not used as keys. The v2 pinout image says: "When P0.13 is set low, it will shut off power to the 3.3V VCC pin." This board does not use VCC.

## 3. Schematic

There is no separate schematic file (see 4.1). This is the circuit the script builds.

```
 BATTERY 110 mAh LiPo (white JST-PH plug)
   (+) ---- J_BAT pad 2 ("+" on silk) ---- net BAT_P ----+
   (-) ---- J_BAT pad 1 ("-" on silk) ---- GND           |
            J_BAT mounting pads (MP) ----- GND           |
                                                         |
                    SW_PWR (PCM12SMTR slide switch, SPDT)|
                    pad 2 = common  <--------------------+
                    pad 1 = ON  ---- net RAW ----+
                    pad 3 = OFF (no connection)  |
                                                 |
   +---------------------------------------------v-------------------+
   | U1  nice!nano v2 (nRF52840)                pad 24  RAW          |
   |                                            (battery net: feeds  |
   |    USB-C --> charger --> RAW                charger + 3.3 V reg) |
   |                                                                 |
   |  each key pin: internal pull-up to 3.3 V, set by firmware       |
   |  (GPIO_ACTIVE_LOW | GPIO_PULL_UP); pressed = pin pulled to GND  |
   |                                                                 |
   |  pad 8  P0.24 --KEY_I--  SW_I  NO o--/ --o COM -- GND           |
   |  pad 7  P0.22 --KEY_M--  SW_M  NO o--/ --o COM -- GND           |
   |  pad 6  P0.20 --KEY_R--  SW_R  NO o--/ --o COM -- GND           |
   |  pad 5  P0.17 --KEY_P--  SW_P  NO o--/ --o COM -- GND           |
   |  pad 12 P1.06 --KEY_N--  SW_N   o--/ --o -- GND  (B3FS)         |
   |  pad 11 P1.04 --KEY_C--  SW_C   o--/ --o -- GND  (B3FS)         |
   |  pad 10 P0.11 --KEY_F--  SW_F   o--/ --o -- GND  (B3FS)         |
   |                                                                 |
   |  pad 22 RST   --RST--    SW_RST o--/ --o -- GND  (B3U, pinhole) |
   |                          double tap = UF2 bootloader            |
   |                                                                 |
   |  pads 3, 4, 23 GND ---- ground pour on both copper layers       |
   |  pad 21 VCC, free GPIO pads: not connected                      |
   +-----------------------------------------------------------------+

 Finger switch third pad (NC or "dummy"): no net, solder anchor only.
 Left-hand build: SW_NL, SW_CL, SW_FL on the bottom face, same nets, DNP.
```

## 4. Board notes (KiCad)

### 4.1 Generated by script, no hand-drawn schematic

The board is not drawn by hand. [`hardware/pcb/gen_pcb.py`](../hardware/pcb/gen_pcb.py) builds it with KiCad 10's Python interface (`pcbnew`): it assigns every pad to a net, places parts, draws every track and via, adds ground pours on both layers and saves `palmchord.kicad_pcb`. Every position and route is in that one file, so changes review as a diff.

With no schematic, KiCad's electrical rule check (ERC) cannot run. DRC confirms that copper joins pads of the same net with proper spacing; it cannot tell whether a net went to the wrong pad. That is why the pin map was checked by hand against the vendor image.

[`hardware/pcb/build.sh`](../hardware/pcb/build.sh) runs the generator, then `kicad-cli pcb drc` (any error or warning fails the build), then exports Gerbers, drill and position files, renders and a 3D model, and writes the BOM, CPL and Gerber zip. CI ([`.github/workflows/pcb.yml`](../.github/workflows/pcb.yml)) runs it in the `kicad/kicad:10.0` container on every change under `hardware/pcb/`.

### 4.2 Design-rule check result

- Build of commit `12290cd` (CI run 46153215075): **0 DRC violations, 0 unconnected pads, 0 footprint errors** ([`hardware/pcb/fab/drc.rpt`](../hardware/pcb/fab/drc.rpt)). That build has the battery lines on the back copper (4.6) and the PCM12SMTR power switch. Every file in [`hardware/pcb/fab/`](../hardware/pcb/fab/) comes from it.
- If `gen_pcb.py` changes after that commit, order only from the files of a passing run of the new commit.
- The DRC report lists checks it skipped, including "Footprint has no courtyard defined". The two custom footprints have no courtyard, so DRC does not check part bodies against each other or against the board edge.

### 4.3 Custom footprints

KiCad's standard library has neither a nice!nano nor a D2F microswitch, so the script writes two footprints at build time (into a `palmchord.pretty/` folder next to the generated board; a build output, not committed):

- **NiceNano_v2**: 2 x 12 through-holes, 2.54 mm pitch, columns 15.24 mm apart, 1.7 mm pads with 1.0 mm drill. The fabrication layer shows the real 13-row module outline and the USB shell overhang.
- **D2F_EdgeLap**: three surface pads, 2.2 x 4.0 mm, at 5.08 mm pitch, starting 0.5 mm from the top edge. The switch body (12.8 x 6.5 mm, 5.8 mm thick) lies outside the board. Its pins-side face butts against the board edge and its three pins lie flat on the pads. Finger force goes from the body into the board edge in compression, so the solder joints carry almost no load. The two locating holes in the switch body take pins in the case. This footprint is excluded from the placement file because the builder solders these switches.

The other footprints come from KiCad's library: `SW_SPST_Omron_B3FS-100xP` (thumb), `SW_SPST_B3U-1000P` (reset), `SW_SPDT_PCM12` (power switch; this footprint was drawn for the C&K PCM12 series, so nothing on the board moved when the power switch part changed), `JST_PH_S2B-PH-SM4-TB_1x02-1MP_P2.00mm_Horizontal` (battery jack) and four `MountingHole_2.2mm_M2`.

### 4.4 Why direct wiring, no matrix, no diodes

Seven keys need seven pins, and the nice!nano has 21 on its header. So each switch goes from its own pin to ground, with the chip's internal pull-up. That means:

- Any key can wake the controller from deep sleep (ZMK's direct-GPIO scanner with `wakeup-source`).
- No ghosting, so every one of the 127 possible chords reads correctly.
- No diodes and no resistors: fewer parts, fewer fab fees, nothing to get backwards.

### 4.5 Finger switch orientation (fixed)

The finger switches have one correct orientation. Seen from the thumb face, the pads from left to right are:

| Pad | Switch pin | Net |
|---|---|---|
| 1 (silk "C") | COM | GND |
| 2 | NO (normally open) | KEY_x |
| 3 | NC on an Omron D2F; "dummy" on a D2FC-F-7N | none |

The third pad has no net because the D2FC datasheet says "Do not connect the dummy terminal to the circuit". It is soldered only for strength. On both the D2F and the D2FC the plunger is at the COM end, so solder each switch with its COM end at the pad marked "C" (towards the index side). The plunger centre then sits 2.0 mm left of the switch centre, at x = 10, 29, 48 and 67 mm. The board takes any D2F-form switch with three pins at 5.08 mm in that order. Check the pin order of any other switch against its datasheet before soldering.

### 4.6 Routing rule under the USB shell

The battery current flows in this order:

- Battery + → J_BAT pad 2 → net BAT_P → SW_PWR common (pad 2) → SW_PWR pad 1 → net RAW → controller pad 24.
- Battery − → J_BAT pad 1 → GND.

Both battery nets run on the back copper. Only short stubs at the J_BAT and SW_PWR pads are on the top copper, and neither passes under the controller. The top copper under the controller's USB-C shell carries **ground only**. The reason: in the low mount (1.4) the grounded shell rests on the carrier with only solder mask between them. BAT_P runs on the back copper from the jack up x = 37.5 mm and across y = 10 mm to the power switch. RAW drops to the back copper and runs at x = 79 mm past the USB end to pad 24. Battery lines are 0.4 mm wide; signal tracks are 0.25 mm; clearance is 0.2 mm (0.25 mm to the board edge).

### 4.7 Left-hand build footprints

The board is laid out for the right hand (thumb face up, finger edge at the top, index at the left). For a left hand, the same board is flipped about its short axis. The controller stays on the top face; only the three thumb switches move, to the bottom face. Each thumb footprint is duplicated on the bottom face at the same place (SW_NL, SW_CL, SW_FL), wired to the same nets, marked DNP and left out of the BOM and placement file. The bottom silkscreen reads "left hand: this face = thumb". The generated fab files are for the right-hand build. Decided 2026-11-28 (owner): both hands, right hand first. The fab package is ordered as it is (right hand). The minimum order is five boards, so a spare board becomes a left-hand build later, with the three thumb switches hand-soldered on the back face. No left-hand BOM or placement variant is generated for v1. The fab places the thumb switches on the front face of every board. On the spare board they share nets with the back-face footprints, so a press on either face would register. Desolder the three front-face switches and reuse them on the back face. This keeps the stack thin and stops the case from pressing them. This step is derived from the layout and has not been tried.

### 4.8 Other parts and positions

| Part | Position (mm, from top-left) | Notes |
|---|---|---|
| Finger switches I, M, R, P | x = 12, 31, 50, 69 on the top edge | 19 mm pitch |
| Thumb switches N, C, F | (13, 32), (21.5, 23.5), (30, 15) | 12 mm pitch on a 45 degree line |
| nice!nano | centre (63.4, 29) | USB-C at the right edge |
| J_BAT battery jack | (38.5, 31) | plug opening faces up, towards the battery bay |
| SW_PWR power switch | (77.6, 12.5) | lever over the right edge; recess it in the case |
| SW_RST reset | (40, 23.2) | behind a pinhole; 1.5 N, deliberately stiff |
| M2 holes | (3.5, 10), (3.5, 36.5), (40.5, 3.6), (77.7, 3.4) | |

There is no outward-facing LED (stealth). The nice!nano's own blue LED can show through a thin case wall near the USB port. There are no haptic (vibration motor) footprints on this board. A coin-motor buzz is audible, so haptics are not a v1 feature. Pins P1.00 and P1.11 stay free for a later board.

## 5. Power budget

All figures come from our firmware research. Labels: **[vendor]** = manufacturer's figure, **[measured]** = someone's published bench measurement, **[model]** = ZMK's power-profiler data, **[estimate]** = arithmetic below.

| Input | Value | Source |
|---|---|---|
| Board quiescent current | about 20 uA | [vendor] [nicekeyboards.com/nice-nano](https://nicekeyboards.com/nice-nano) |
| Idle, per bonded host | 23 uA | [model] [ZMK power.js](https://raw.githubusercontent.com/zmkfirmware/zmk/main/docs/src/data/power.js) |
| Standalone typing average | 315 uA (typing 2% of the time) | [model] same |
| Profiler regulator + other | 15 + 3 uA | [model] same |
| Self-discharge | 5% per month | [model] assumption |
| Discharge efficiency | 0.85 | [model] assumption |
| Standby, connected, genuine v2 | 40 uA (DC-DC off), 45 uA (DC-DC on) | [measured] PPK2 at 4 V, [ZMK issue 2990](https://github.com/zmkfirmware/zmk/issues/2990) |
| Key held | 0.94 to 1.17 mA | [measured] same |
| Idle, another custom board | about 100 uA | [measured] same issue |
| Clone boards, standby | 1.3 to 1.9 mA | [measured] same issue |
| Deep-sleep current | **UNVERIFIED** (no measurement found) | - |
| Charge current | about 100 mA (about 85 mA actual) | [vendor] |

Arithmetic, all **[estimate]**:

- Usable capacity: 110 mAh x 0.85 = **93.5 mAh**.
- Self-discharge: 5% of 110 mAh = 5.5 mAh per month (about 730 h), so about **7.5 uA**.
- **Connected, idle, best measured case:** 40 + 7.5 = 47.5 uA. 93.5 / 0.0475 = 1,968 h = **about 82 days**.
- **Connected, idle, worst measured case:** 100 + 7.5 = 107.5 uA. 93.5 / 0.1075 = 870 h = **about 36 days**.
- **Active, nonstop:** at the profiler's typing average, 93.5 / 0.315 = 297 h (about 12 days); with a key held all the time, 93.5 / 1.17 = about 80 h.
- **A realistic day, one hour of typing:** about 1 mA for 1 h = 1 mAh/day = 1 / 24 = about 42 uA average. Best case 47.5 + 42 = 89.5 uA: 1,045 h = **about 6 weeks**. Worst case 107.5 + 42 = 149.5 uA: 625 h = **about 3.7 weeks**.
- **Planning range: 3 to 8 weeks of real use per charge.** Measure on the real build.
- **Deep sleep:** the real current is **UNVERIFIED**. If it reached the vendor's 20 uA figure: 20 + 7.5 = 27.5 uA, 93.5 / 0.0275 = 3,400 h = about 4.7 months. A ceiling, not a promise.
- **Power switch off:** the module is cut off; only self-discharge (and any protection-circuit draw, **UNVERIFIED**) remains. No charging in this position.
- **Clone board:** 93.5 / 1.3 = 72 h; 93.5 / 1.9 = 49 h. Two to three days.

What this means for firmware: with a 110 mAh cell, standby dominates, so deep sleep matters more than efficient typing. Enable ZMK's sleep mode and make every key a wake source ([03-firmware-architecture-adr.md](03-firmware-architecture-adr.md)).

## 6. Bill of materials

Per board unless noted. "Owned?" refers to parts the owner already has. Unit costs are late-November-2026 snapshots from the sourcing and datasheet research; anything without a traced price is **UNVERIFIED**.

| RefDes | Component | MPN / Spec | Qty | Owned? | Unit Cost | Recommended Vendor |
|---|---|---|---|---|---|---|
| SW_N, SW_C, SW_F | Thumb keys, top-actuated SMD tact (fab-assembled) | Omron B3FS-1000P, 6 x 6 mm, H 3.1 mm, 0.98 N, 1M operations; LCSC C271750 (JLCPCB extended) | 3 | No | **UNVERIFIED** | JLCPCB assembly |
| SW_RST | Reset button (fab-assembled) | Omron B3U-1000P, 3.0 x 2.5 mm, 1.5 N, 200k operations; LCSC C231329 (extended) | 1 | No | **UNVERIFIED** | JLCPCB assembly |
| SW_PWR | Power slide switch, SPDT (fab-assembled) | C&K PCM12SMTR, rated 0.3 A at 6 V DC, 10,000 cycles, 70 mOhm max; position 1 joins terminals 1-2, position 2 joins 2-3; LCSC C221841 (extended) | 1 | No | $1.19 (at 1+), $0.99 (at 10+) | JLCPCB assembly |
| J_BAT | Battery jack (fab-assembled) | JST S2B-PH-SM4-TB(LF)(SN), 2-pin PH 2.0 mm, SMD, right-angle; LCSC C295747 (extended) | 1 | No | about $0.15-0.20 (at 5+) | JLCPCB assembly |
| SW_I, SW_M, SW_R, SW_P | Finger keys, D2F-form microswitch (hand-soldered) | Omron D2FC-F-7N(20M): 0.59 +-0.15 N, pretravel 0.3 mm, 20M operations, body 12.8 x 5.8 x 6.5 mm; LCSC C5157566. **Clicks audibly.** Any D2F-form 3-pin 5.08 mm switch fits. | 4 | No | $0.3689 (at qty 10) | LCSC (separate order) |
| U1 | Controller (hand-soldered or socketed) | nice!nano v2 (nRF52840) | 1 | Yes | $25.00 | Typeractive |
| - | Battery (plugs into J_BAT) | Typeractive 110 mAh LiPo, 301230, 3.7 V, white JST-PH 2.0 plug | 1 | Yes | $4.00 | Typeractive |
| - | Controller sockets (optional) | EZ-Solder Machine Sockets and Headers | 1 set | Yes | $9.00 | Typeractive |
| - | Carrier PCB | 80 x 40 mm, 2 layers, 1.6 mm (from `palmchord-gerbers.zip`) | 1 | No | about $2-5 for 5 boards (**UNVERIFIED**) | JLCPCB |
| H1-H4 | Case fixing | M2 screws and heat-set inserts | 4 | No | about $8 total (**UNVERIFIED**, rough allowance) | Amazon or DigiKey |
| SW_NL, SW_CL, SW_FL | Left-hand thumb footprints | B3FS-1000P footprint on the bottom face | 0 (DNP) | - | - | later left-hand build on a spare board, hand-soldered; no v1 BOM variant (4.7) |

Stock snapshots (late November 2026, will drift): B3FS-1000P about 67,000; B3U-1000P about 40,000; PCM12SMTR 1,811 on LCSC on 2026-11-28 ([C221841](https://www.lcsc.com/product-detail/C221841.html); low, so check it when you order); JST C295747 about 48,000-96,000; D2FC-F-7N(20M) about 5,200-5,400.

Alternatives, not on this BOM: a D2F-form silent mouse switch, if a 3-pin 5.08 mm one can be bought (one likely candidate, the Huano Silent, pin pitch **UNVERIFIED**; section 8, item 2); the 60M-cycle D2FC-F-7N (C19843888, $1.8963 at qty 10, low stock); Panasonic EVQ-Q2B02W (0.5 N, 2M operations, C5638644) as a lighter thumb switch (a different footprint, so not drop-in), and the v2 fallback for the finger keys. There is no approved substitute for the power switch. If the PCM12SMTR is out of stock, wait for stock, or leave it off the assembly order and hand-fit a slide switch rated 0.3 A or more whose datasheet matches the `SW_SPDT_PCM12` pads. Do not use a 50 mA look-alike such as the Shou Han MSK12C02 (C431540, 12 V DC 50 mA): the about 100 mA charge current passes through this switch. The five boards of a minimum order let you try several finger switches. Decided 2026-11-28 (owner): the first switch order is two Huano Silent samples plus 20 Omron D2FC-F-7N(20M); no further switch is bought until the Huano is measured (section 8, item 2).

## 7. Sourcing strategy

### 7.1 JLCPCB against PCBWay, 5 boards with assembly

| | JLCPCB Economic PCBA | PCBWay |
|---|---|---|
| Price list | Public fee table, updated Oct 22, 2026 ([link](https://jlcpcb.com/help/article/pcb-assembly-price)) | None public; quoted after file review ([FAQ](https://www.pcbway.com/assembly-faq.html)) |
| Setup / stencil | $8.18 / $1.53 | **UNVERIFIED** (one third-party guide: setup $88-150) |
| Per-part fee | $3.07 per unique extended part; basic parts free | **UNVERIFIED** |
| Small boards | Economic panels up to 250 x 250 mm; panelization needed above 30 pieces | Boards under 50 x 100 mm must be panelized: 80 x 40 mm is under that, so expect a panel or rail charge |
| Copper near the edge | Limit not found | Under 3.5 mm copper-free edge needs break-away rails on the long edges. This board has copper 0.25 mm from its edge, so expect rails |
| Parts | All four assembled parts are in the LCSC library | Turnkey or consigned |
| US duty | DDP required for individuals ([tariff FAQ](https://jlcpcb.com/help/article/us-tariff-policy-faq), Oct 29, 2026) | Tariff page not retrieved (**UNVERIFIED**) |
| Estimate, 5 boards | about $45-55 before shipping (7.2) | about $45-70 by a third-party guide with no stated method (**UNVERIFIED**); a promo page advertises $29 for 1-20 pieces (terms unknown, **UNVERIFIED**) |

**Choice: JLCPCB Economic PCBA.** It has a public price, the parts are all in its library, and it ships one parcel with one duty event. Decided 2026-11-28 (owner): JLCPCB is the fab for the order. Before ordering, the owner gets one PCBWay quote for comparison (7.4, step 12); expect no saving.

**The extended-part fees.** None of the six fab-assembled parts is a JLCPCB basic part. There are four unique types (B3FS-1000P, B3U-1000P, PCM12SMTR, JST S2B-PH-SM4-TB), so the fee is 4 x $3.07 = $12.28 per order. This is the main reason the design uses so few unique parts.

**Shipping and duty to the US (late 2026).** Section 301 duty on China-origin goods is 25%. A Section 122 tariff applies from Jul 24, 2026 (12.5% official; JLCPCB charges 10%); it is limited to 150 days and its successor was not confirmed (**UNVERIFIED**). Regular duty is 0-7.5% by product code. JLCPCB states a total of about 35%-92.5% by product code and settles any difference 2-8 weeks later. Individuals must use DDP, so express couriers (DHL, FedEx, UPS). A real April 2026 order of 50 assembled boards paid about 35% duty ([EEVblog thread](https://www.eevblog.com/forum/manufacture/jlc-tarriffs-etc-to-us/)). The quote page's "Shipping Estimate" gives the real shipping figure.

### 7.2 Landed cost, 5 boards (as of 2026-11-28)

JLCPCB Economic, top side only, right-hand build:

| Line | Arithmetic | USD |
|---|---|---|
| Bare PCB, 5 pieces | from the quote | about 2-5 (**UNVERIFIED**) |
| Setup | fee table | 8.18 |
| Stencil | fee table | 1.53 |
| Confirm parts placement | fee table | 0.45 |
| Extended-part fees | 4 x 3.07 | 12.28 |
| Solder joints | 25 pads per board (12 + 2 + 7 + 4) x 5 = 125; 125 x (0.016 + 0.0016) | about 2.20 (**estimate**; JLCPCB counts its own joints) |
| Hand-soldering labour | not used: the fab solders no through-hole parts | 0 |
| Components | 5 x PCM12SMTR at 1.19 (the 1+ price break: 5 pieces is below the 10+ break) = 5.95; 5 x JST at 0.15-0.20 = 0.75-1.00; 15 x B3FS and 5 x B3U **UNVERIFIED** | the research allowed about 10-15 for a larger parts list, with the old 50 mA switch at 5 x 0.042 = 0.21. With the PCM12SMTR: 10-15 - 0.21 + 5.95 = **about 15.74-20.74** |
| **Fab order subtotal** | 24.64 + 2-5 + 15.74-20.74 | **about 42-50** (42.38-50.38) |
| Shipping and duty, DDP | rule of thumb: duty about 35% of goods value plus express shipping about $30-50 | about 45-65 |
| **Landed fab order** | 42.38-50.38 + 45-65 | **about 87-115** |
| Case hardware | M2 screws and inserts | about 8 (**UNVERIFIED**) |
| **Total, recomputed** | 87.38-115.38 + 8 | **about 95-123** |

The sourcing research's own estimate, for a slightly larger parts list (five extended parts plus the hand-soldering labour line), was about $50 + $45-65 + $8, which it rounded to $105-125 (the exact sum is $103-123). That estimate priced the 50 mA switch. The PCM12SMTR adds 5 x (1.19 - 0.042) = $5.74, so the research figure becomes $103-123 + 5.74 = **about $109-129**. Use $109-129 for planning; the recomputed figure suggests the quote may come in a little lower.

Not included: the owned parts (about $38 already spent) and the finger switches. LCSC parts bought for JLCPCB assembly stay in JLCPCB's library and cannot be shipped out, so the D2FC-F-7N switches need a separate LCSC order: 20 x $0.3689 = $7.38 for five boards' worth, plus LCSC shipping and duty (**UNVERIFIED**).

If the quote with shipping goes above about $120, the fallback is bare boards with the small parts hand-soldered. That is harder for a beginner.

### 7.3 Confirm with the fab before paying

1. **Edge-mounted parts.** Neither fab documents parts that hang past the board edge (**UNVERIFIED**). On this board the fab-assembled power switch SW_PWR has its lever over the right edge. The finger-switch pads run to within 0.5 mm of the top edge but carry no fab-placed part. The controller (not fab-placed) overhangs the right edge by about 1.2 mm. Ask by chat: "SW_PWR's lever overhangs the right board edge; is that acceptable, and will any panel rail or break-away tab be added along that edge?"
2. **Part stock.** Check that the quote shows all four parts in stock in the quantities needed (15 B3FS-1000P, 5 B3U-1000P, 5 PCM12SMTR, 5 JST) at order time. The PCM12SMTR stock is low (1,811 on 2026-11-28), so check it first. If it has run out, wait for stock or hand-fit a switch rated 0.3 A or more (section 6). Do not accept a 50 mA substitute.
3. **Placement and rotation.** JLCPCB's rotation convention differs from KiCad's for some packages. Check the placement preview; fix any wrong rotation in the CPL and upload it again. The $0.45 "confirm parts placement" option has an engineer check it as well.
4. **Panel and rails.** Ask whether the 80 x 40 mm board needs a panel or rails for assembly, and what that adds.
5. **Board options.** Economic PCBA limits on thickness, colour and sides were not found (**UNVERIFIED**). This board needs 1.6 mm, 2 layers, assembly on the top side only.

### 7.4 Ordering checklist (JLCPCB)

The fab package is in [`hardware/pcb/fab/`](../hardware/pcb/fab/): `palmchord-gerbers.zip`, `jlcpcb-bom.csv`, `jlcpcb-cpl.csv`, `palmchord-pos.csv`, `bom-full.csv`, `pinmap.md`, `palmchord.kicad_pcb`, `palmchord.step`, `drc.rpt`, `palmchord-top.png` and `palmchord-bottom.png` (its `README.md` says what each is for).

1. Print and try the dummy case first ([01-ergonomics-and-case-design.md](01-ergonomics-and-case-design.md)). Do not order boards before the grip feels right.
2. Confirm that the files in `hardware/pcb/fab/` came from a CI run that passed DRC with 0 violations, for the commit you order. The committed package comes from the build of `12290cd` (4.2).
3. Look at `palmchord-top.png` and `palmchord-bottom.png`. Check `pinmap.md` against section 2.
4. On JLCPCB, start a PCB order and upload `palmchord-gerbers.zip`. Check that it reads 80 x 40 mm and 2 layers. Choose 1.6 mm thickness and quantity 5.
5. Turn on PCB Assembly. Choose Economic, top side, quantity 5.
6. Upload `jlcpcb-bom.csv` (the BOM) and `jlcpcb-cpl.csv` (the placement list).
7. Check the part matching: four lines, C271750 (SW_N, SW_C, SW_F), C231329 (SW_RST), C221841 (SW_PWR), C295747 (J_BAT), all in stock. The controller and finger switches are left out on purpose.
8. Check the placement preview: each part on its pads, J_BAT's plug opening facing up towards the battery bay, SW_PWR's lever over the right edge. Fix rotations in the CPL if needed and re-upload. Add "confirm parts placement" ($0.45).
9. Ask the questions in 7.3 by chat and wait for the answers.
10. Choose DDP shipping, check the Shipping Estimate and the total against 7.2, then pay.
11. Separately order the finger switches and the M2 hardware. Decided 2026-11-28 (owner): the first switch order is 20 Omron D2FC-F-7N(20M) from LCSC (C5157566, about $7.38 for 20, 4 per board) plus two Huano Silent samples (brown shell, white dot; section 8, item 2). Measure the Huano's pin pitch with calipers and find its pin order with a meter before buying more of them. Buy the 3-pin version of the Huano.
12. Before step 4 (decided 2026-11-28), get one PCBWay quote for comparison: upload the same Gerber zip, `bom-full.csv` as the BOM and `palmchord-pos.csv` (KiCad's position file) as the centroid file. No other PCBWay-specific format is generated.

### 7.5 After the boards arrive (beginner order of work)

1. Inspect each board, then do the continuity checks in 1.2 and mark the power switch's ON position.
2. Solder the four finger switches: COM end at the "C" pad, body butted against the edge, pins flat on the pads. Iron at 270-300 C (Typeractive's guidance).
3. Fit the controller component side up, mount (a), (b) or (c) from 1.4.
4. Check battery polarity (1.2). Before the first charge, confirm that the cell is rated for 1C charging (1.2, "Charge rate"); if you cannot confirm it, do not charge this cell from the board. USB powers the board alone, and the cell charges whenever USB is connected with the cell plugged in and the power switch on. So until the rating is confirmed, flash with the battery unplugged or the power switch off. Once it is confirmed, plug the battery in, switch on, and flash the firmware over USB ([03-firmware-architecture-adr.md](03-firmware-architecture-adr.md)).

## 8. Open questions

Items marked "Decided" are closed; they stay in the list so the numbers do not change.

1. **Charge rating of the 110 mAh cell.** Is it rated for 1C charging? If not, it needs a larger cell (the BOOST jumper stays open either way). Search done 2026-11-28: no source gives this cell's own rating, so it stays **UNVERIFIED** (details in 1.2, "Charge rate"). Do not charge the cell from the board until the 1C rating is confirmed: ask the vendor, or use a cell that has a datasheet.
2. **Silent finger switch.** Can a 3-pin 5.08 mm D2F-form silent switch be bought? Until a quieter one is verified, the finger keys click (see [01-ergonomics-and-case-design.md](01-ergonomics-and-case-design.md)). Decided 2026-11-28 (owner): the first switch order is two Huano Silent samples (brown shell, white dot) plus 20 Omron D2FC-F-7N(20M) (C5157566, about $7.38 for 20). Measure the Huano's pin pitch with calipers and find its pin order with a meter before buying more. Search result (2026-11-28; three searches, the second and third with a different web search service): no further drop-in candidate. The Huano Silent stays the only likely one, and its pin pitch is still unmeasured. Sellers describe a 3-pin rectangular switch of 12.8 x 5.8 x 6.5 mm, the D2FC body size, and call it quieter, not silent (an Alibaba listing says 5.7 mm). No sound figure, datasheet or dimensioned drawing was found. Its pin pitch, pin order and force are **UNVERIFIED** (sellers give about 50 to 80 gf and disagree). A search snippet says an eBay.de listing sold the Huano Silent in 2-pin and 3-pin versions (listing not read): buy the 3-pin one. Sellers seen: [gamerswitches.de](https://gamerswitches.de/en/product/huano-silent-white-dot/), [ausmodshop.com](https://ausmodshop.com/products/huano-brown-white-silent-micro-switch), [Newegg marketplace](https://www.newegg.com/p/2S7-08SH-00DV4), [Alibaba](https://alibaba.com/product-introduction/HUANO-Silent-Micro-Switch-10-20_1601203669164.html) (minimum order 1000). Near-misses, none a drop-in as far as shown: the Kailh CMI624301D09 "Micro Noise Switch" has a [datasheet](https://uelectronics.com/wp-content/uploads/2024/12/Datasheet-Microinterruptor-Silencioso-para-Mouse-CMI624301D09.pdf) whose test table, in a garbled search snippet, reads a 28 dB peak against a 19.8 dB background (150 gf listed); the PDF could not be fetched, so its shape and pin pitch are **UNVERIFIED**, and no shop listing was found. Kailh's other silent mouse switches are a square 6.2 mm, 2-pin form and do not fit. Omron has no silent D2F or D2FC variant in any listing seen. The D2FC-F-7N(20M) stays the verified baseline.
3. **Left-hand order.** Decided 2026-11-28 (owner): both hands, right hand first. Order the fab package as it is (right hand). A spare board of the five becomes a left-hand build later, with the three thumb switches hand-soldered on the back face. No left-hand BOM or placement variant is generated for v1 (4.7).
4. **Measurements still missing.** Deep-sleep current, the USB shell's 0.8 mm drop below the module, and the EZ-Solder stack height are **UNVERIFIED**. Measure them on the first prototype.
5. **Test points.** The board has no battery-line test points for current measurement and does not bring the SWD pads out. Add the battery-line test points in v2 if the prototype shows a need. SWD: decided 2026-11-28 (owner): v1 is unchanged, so on the slim (low-mount) build, recovery of a damaged bootloader means desoldering the controller. New v2 requirement: bring the two SWD signals out to test pads on the carrier. This needs two wires soldered from the pads on the controller's back.
6. **Fab choice.** Decided 2026-11-28 (owner): JLCPCB is the fab for the order. Before ordering, the owner gets one PCBWay quote for comparison, using the files named in 7.4, step 12 (the Gerber zip, `bom-full.csv`, `palmchord-pos.csv`).

## Sources

- nice!nano: [docs](https://nicekeyboards.com/docs/nice-nano/), [pinout and schematic](https://nicekeyboards.com/docs/nice-nano/pinout-schematic), [product page](https://nicekeyboards.com/nice-nano), [reseller dimensions](https://mechboards.co.uk/products/nice-nano-v2)
- Typeractive: [110 mAh battery](https://typeractive.xyz/products/lithium-battery-110mah), [EZ-Solder sockets](https://typeractive.xyz/products/ez-machine-sockets-and-headers), [battery and switch guide](https://docs.typeractive.xyz/build-guides/corne-wireless/batteries), [shipping policy](https://typeractive.xyz/policies/shipping-policy)
- ZMK: [direct-GPIO scanner](https://zmk.dev/docs/config/kscan), [power profiler data](https://raw.githubusercontent.com/zmkfirmware/zmk/main/docs/src/data/power.js), [issue 2990 (power measurements)](https://github.com/zmkfirmware/zmk/issues/2990)
- Datasheets: [Omron D2F](https://omronfs.omron.com/en_US/ecb/products/pdf/en-d2f.pdf), [Omron D2FC (copy)](https://static.chipdip.ru/lib/152/DOC042152517.pdf), [Omron B3FS](https://omronfs.omron.com/en_US/ecb/products/pdf/en-b3fs.pdf), [Omron B3U](https://omronfs.omron.com/en_US/ecb/products/pdf/en-b3u.pdf), [Panasonic light-touch switches](https://www.mouser.com/datasheet/2/315/sw_lt_eng_6s_th-1289042.pdf)
- C&K: [PCM12 series datasheet](https://www.ckswitches.com/media/1424/pcm.pdf)
- LCSC: [D2FC-F-7N search](https://www.lcsc.com/search?q=D2FC-F-7N), [PCM12SMTR C221841](https://www.lcsc.com/product-detail/C221841.html), [JST C295747](https://www.lcsc.com/product-detail/Wire-To-Board-Wire-To-Wire-Connector_JST-S2B-PH-SM4-TB-LF-SN_C295747.html)
- JLCPCB: [assembly price](https://jlcpcb.com/help/article/pcb-assembly-price), [US tariff FAQ](https://jlcpcb.com/help/article/us-tariff-policy-faq), [assembly FAQ](https://jlcpcb.com/help/article/98-PCB-Assembly-FAQs), [BOM and CPL advice](https://jlcpcb.com/help/article/advice-for-bom-and-cpl-files-preparation), [shipping cost](https://jlcpcb.com/help/article/how-much-does-shipping-cost), [SMT capabilities](https://jlcpcb.com/capabilities/smt-assembly)
- PCBWay: [assembly FAQ](https://www.pcbway.com/assembly-faq.html); third-party estimate: [pamfinds guide](https://pamfinds.pages.dev/guides/best-pcb-assembly-services/)
- Real order data: [EEVblog thread on JLCPCB tariffs](https://www.eevblog.com/forum/manufacture/jlc-tarriffs-etc-to-us/)
- KiCad: [kicad-cli reference](https://docs.kicad.org/10.0/en/cli/cli.html), [Docker image tags](https://hub.docker.com/r/kicad/kicad/tags)
