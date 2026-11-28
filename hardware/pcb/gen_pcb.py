#!/usr/bin/env python3
"""PalmChord carrier PCB generator.

  gen_pcb.py board --out build/palmchord.kicad_pcb     (needs KiCad 10's pcbnew)
  gen_pcb.py fab --pos POS.csv --gerber-dir DIR --out-dir DIR   (plain Python)

Board coordinates are millimetres, x to the right, y down, seen from the thumb
face (F.Cu) of a right-hand build: the finger edge is the top edge (y = 0),
index finger at the left, pinky at the right; the thumb comes in from the
bottom left. Every position and route lives in this file so the board can be
regenerated, reviewed as a diff, and re-checked by `kicad-cli pcb drc`.
"""
import argparse
import csv
import math
import os
import sys
import zipfile

W, H = 80.0, 40.0          # board size
OX, OY = 100.0, 100.0      # offset of the board origin on the KiCad sheet
LIBROOT = os.environ.get("KICAD_FOOTPRINT_DIR", "/usr/share/kicad/footprints")

# --- placement ---------------------------------------------------------------
FINGER_X = {"I": 12.0, "M": 31.0, "R": 50.0, "P": 69.0}   # switch centres on the top edge
# D2F-form microswitch pins, left to right seen from the thumb face (pads 1,
# 2, 3). Omron D2F is COM, NO, NC and D2FC-F-7N is COM, NO, dummy, both with the
# plunger at the COM end, so every finger switch is soldered with its plunger
# end towards the index side (pad 1, marked "C" on the silkscreen). Only COM
# and NO are wired; the third pad is a solder anchor with no net, because the
# D2FC datasheet forbids connecting its dummy terminal.
D2F_ROLES = ("COM", "NO", "NC")
PLUNGER_OFFSET_X = -2.0   # plunger centre is 4.4 mm from the COM end of the 12.8 mm body
THUMB = {"N": (13.0, 32.0), "C": (21.5, 23.5), "F": (30.0, 15.0)}  # B3FS centres, 12 mm pitch at 45 deg
NANO = (63.4, 29.0)        # nice!nano centre, USB-C facing the right edge
JST = (38.5, 31.0)         # battery jack, plug entry facing up (towards the battery bay)
SLIDE = (77.6, 12.5)       # power slide switch, lever over the right edge
RESET = (40.0, 23.2)
HOLES = [(3.5, 10.0), (3.5, 36.5), (40.5, 3.6), (77.7, 3.4)]
BATTERY_BAY = (43.0, 6.0, 73.0, 19.0)   # keep tall parts out: 30 x 12 x 3 mm cell lies here

# nice!nano v2 / Pro Micro pins. Left column top to bottom is 1..12, right
# column top to bottom is 24..13, seen from the component side with USB up.
NANO_PINS = {
    1: "P0.06", 2: "P0.08", 3: "GND", 4: "GND", 5: "P0.17", 6: "P0.20", 7: "P0.22", 8: "P0.24",
    9: "P1.00", 10: "P0.11", 11: "P1.04", 12: "P1.06",
    24: "RAW", 23: "GND", 22: "RST", 21: "VCC", 20: "P0.31", 19: "P0.29", 18: "P0.02", 17: "P1.15",
    16: "P1.13", 15: "P1.11", 14: "P0.10", 13: "P0.09",
}
KEY_GPIO = {"I": "P0.24", "M": "P0.22", "R": "P0.20", "P": "P0.17", "N": "P1.06", "C": "P1.04", "F": "P0.11"}
FINGER_CHANNEL_Y = {"I": 8.0, "M": 7.2, "R": 6.4, "P": 5.6}

# --- bill of materials -------------------------------------------------------
# ref -> (value, footprint label, LCSC part, fab-assembled?, note)
PARTS = {
    "SW_N": ("B3FS-1000P", "Omron B3FS 6x6 SMD", "C271750", True, "thumb near key"),
    "SW_C": ("B3FS-1000P", "Omron B3FS 6x6 SMD", "C271750", True, "thumb centre key"),
    "SW_F": ("B3FS-1000P", "Omron B3FS 6x6 SMD", "C271750", True, "thumb far key"),
    "SW_RST": ("B3U-1000P", "Omron B3U SMD", "C231329", True, "reset, double tap = bootloader"),
    # C&K PCM12SMTR is rated 0.3 A at 6 V DC. The cheaper MSK12C02 look-alike is
    # rated 50 mA, less than the 100 mA charge current that passes through this switch.
    "SW_PWR": ("PCM12SMTR", "C&K PCM12 SPDT slide", "C221841", True, "battery power switch, 0.3 A at 6 V DC"),
    "J_BAT": ("S2B-PH-SM4-TB", "JST PH 2-pin SMD horizontal", "C295747", True, "battery jack"),
    "SW_I": ("D2F-form microswitch", "edge lap mount, 3 pads at 5.08 mm", "C5157566", False, "index, hand-soldered"),
    "SW_M": ("D2F-form microswitch", "edge lap mount, 3 pads at 5.08 mm", "C5157566", False, "middle, hand-soldered"),
    "SW_R": ("D2F-form microswitch", "edge lap mount, 3 pads at 5.08 mm", "C5157566", False, "ring, hand-soldered"),
    "SW_P": ("D2F-form microswitch", "edge lap mount, 3 pads at 5.08 mm", "C5157566", False, "pinky, hand-soldered"),
    "U1": ("nice!nano v2", "Pro Micro 2x12 through-hole", "", False, "hand-soldered or socketed"),
}


def write_custom_footprints(pretty):
    os.makedirs(pretty, exist_ok=True)
    font = '(effects (font (size 1 1) (thickness 0.15)))'
    pads = []
    for n in range(1, 13):
        y = -13.97 + 2.54 * (n - 1)
        pads.append(f'  (pad "{n}" thru_hole circle (at -7.62 {y:.2f}) (size 1.7 1.7) (drill 1.0) (layers "*.Cu" "*.Mask"))')
        pads.append(f'  (pad "{25 - n}" thru_hole circle (at 7.62 {y:.2f}) (size 1.7 1.7) (drill 1.0) (layers "*.Cu" "*.Mask"))')
    # Fab outline of the real module: 33.02 x 17.78 mm with 13 rows of holes.
    # The row nearest the USB-C connector is the B-/B+ battery pad pair, which
    # this board does not use; pads 1..24 are the other 12 rows. So the module
    # reaches 3.81 mm past pin 1 at the USB end (1.27 mm at the other end) and
    # the connector shell another 1.08 mm: it overhangs the board's right edge.
    box = [(-8.89, -17.78, 8.89, -17.78), (8.89, -17.78, 8.89, 15.24), (8.89, 15.24, -8.89, 15.24), (-8.89, 15.24, -8.89, -17.78),
           (-4.47, -17.78, -4.47, -18.86), (-4.47, -18.86, 4.47, -18.86), (4.47, -18.86, 4.47, -17.78)]
    lines = [f'  (fp_line (start {a} {b}) (end {c} {d}) (stroke (width 0.12) (type solid)) (layer "F.Fab"))' for a, b, c, d in box]
    with open(os.path.join(pretty, "NiceNano_v2.kicad_mod"), "w") as f:
        f.write('(footprint "NiceNano_v2" (version 20240108) (generator "palmchord") (layer "F.Cu")\n  (attr through_hole)\n'
                f'  (fp_text reference "REF**" (at 0 0) (layer "F.Fab") {font})\n'
                f'  (fp_text value "nice!nano v2" (at 0 2) (layer "F.Fab") {font})\n' + "\n".join(lines + pads) + "\n)\n")
    # D2F-form microswitch lap-mounted on the board edge. Origin: on the edge,
    # at the middle pin. The body (12.8 x 6.5 mm, 5.8 thick) hangs outside.
    pads = [f'  (pad "{i + 1}" smd rect (at {(i - 1) * 5.08:.2f} 2.5) (size 2.2 4.0) (layers "F.Cu" "F.Mask"))' for i in range(3)]
    box = [(-6.4, 0, 6.4, 0), (6.4, 0, 6.4, -6.5), (6.4, -6.5, -6.4, -6.5), (-6.4, -6.5, -6.4, 0)]
    lines = [f'  (fp_line (start {a} {b}) (end {c} {d}) (stroke (width 0.12) (type solid)) (layer "F.Fab"))' for a, b, c, d in box]
    with open(os.path.join(pretty, "D2F_EdgeLap.kicad_mod"), "w") as f:
        f.write('(footprint "D2F_EdgeLap" (version 20240108) (generator "palmchord") (layer "F.Cu")\n'
                '  (attr smd exclude_from_pos_files)\n'
                f'  (fp_text reference "REF**" (at 0 5.4) (layer "F.Fab") {font})\n'
                f'  (fp_text value "D2F" (at 0 -3) (layer "F.Fab") {font})\n' + "\n".join(lines + pads) + "\n)\n")


def build_board(out):
    import pcbnew
    mm = pcbnew.FromMM

    def pt(x, y):
        return pcbnew.VECTOR2I(mm(OX + x), mm(OY + y))

    board = pcbnew.CreateEmptyBoard()
    ds = board.GetDesignSettings()
    ds.SetCopperLayerCount(2)
    ds.m_TrackMinWidth = mm(0.15)
    ds.m_MinClearance = mm(0.15)
    ds.m_CopperEdgeClearance = mm(0.25)
    nc = ds.m_NetSettings.GetDefaultNetclass()
    nc.SetClearance(mm(0.2)); nc.SetTrackWidth(mm(0.25)); nc.SetViaDiameter(mm(0.6)); nc.SetViaDrill(mm(0.3))

    nets = {}

    def net(name):
        if name not in nets:
            nets[name] = pcbnew.NETINFO_ITEM(board, name)
            board.Add(nets[name])
        return nets[name]

    def track(points, netname, layer=None, width=0.25):
        layer = pcbnew.F_Cu if layer is None else layer
        for (x1, y1), (x2, y2) in zip(points, points[1:]):
            if (x1, y1) == (x2, y2):
                continue
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(pt(x1, y1)); t.SetEnd(pt(x2, y2)); t.SetWidth(mm(width)); t.SetLayer(layer); t.SetNet(net(netname))
            board.Add(t)

    def via(x, y, netname):
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(pt(x, y)); v.SetDrill(mm(0.3))
        try:
            v.SetWidth(pcbnew.F_Cu, mm(0.6))
        except TypeError:
            v.SetWidth(mm(0.6))
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(net(netname))
        board.Add(v)

    def place(lib, name, ref, value, x, y, rot=0.0, bottom=False, dnp=False, nosilk=False):
        path = lib if os.path.isdir(lib) else os.path.join(LIBROOT, lib + ".pretty")
        fp = pcbnew.FootprintLoad(path, name)
        if fp is None:
            sys.exit(f"footprint not found: {lib}:{name}")
        fp.SetReference(ref); fp.SetValue(value)
        fp.Reference().SetVisible(False)   # our own silk labels are clearer than reference designators
        if nosilk:
            for g in fp.GraphicalItems():
                if g.GetLayer() == pcbnew.F_SilkS:
                    g.SetLayer(pcbnew.F_Fab)
        board.Add(fp)
        fp.SetPosition(pt(x, y))
        if bottom:
            fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        fp.SetOrientationDegrees(rot)
        if dnp:
            fp.SetDNP(True); fp.SetExcludedFromPosFiles(True); fp.SetExcludedFromBOM(True)
        return fp

    def pads(fp, number):
        res = []
        for p in fp.Pads():
            if p.GetNumber() == str(number):
                q = p.GetPosition()
                res.append((p, round(pcbnew.ToMM(q.x) - OX, 3), round(pcbnew.ToMM(q.y) - OY, 3)))
        return res

    def setnet(fp, number, netname):
        ps = pads(fp, number)
        if not ps:
            sys.exit(f"{fp.GetReference()}: no pad {number}")
        for p, _, _ in ps:
            p.SetNet(net(netname))
        return [(x, y) for _, x, y in ps]

    custom = os.path.join(os.path.dirname(os.path.abspath(out)), "palmchord.pretty")
    write_custom_footprints(custom)
    net("GND")
    F, B = pcbnew.F_Cu, pcbnew.B_Cu

    # nice!nano: -90 puts the USB end (footprint -y) at the right edge.
    u1 = place(custom, "NiceNano_v2", "U1", "nice!nano v2", NANO[0], NANO[1], rot=-90)
    pin = {}
    gpio_net = {gpio: f"KEY_{key}" for key, gpio in KEY_GPIO.items()}
    for num, name in NANO_PINS.items():
        netname = gpio_net.get(name) or (name if name in ("GND", "RAW", "RST") else f"NC_{name}")
        (xy,) = setnet(u1, num, netname)
        pin.setdefault(name, []).append(xy)
    raw, rst = pin["RAW"][0], pin["RST"][0]
    assert raw[0] > 75 and raw[1] > 30, f"nice!nano orientation is wrong: RAW at {raw}"
    assert abs(pin["P0.24"][0][1] - (NANO[1] - 7.62)) < 0.01, "left column must be the top row"

    # Finger keys: edge lap-mounted microswitches.
    for key, x0 in FINGER_X.items():
        fp = place(custom, "D2F_EdgeLap", f"SW_{key}", "D2F-form microswitch", x0, 0.0)
        sig = None
        for i, role in enumerate(D2F_ROLES):
            if role == "NO":
                (sig,) = setnet(fp, i + 1, f"KEY_{key}")
            elif role == "COM":
                ((gx, gy),) = setnet(fp, i + 1, "GND")
                track([(gx, gy), (gx, 5.2)], "GND", F, 0.4); via(gx, 5.2, "GND")
        px, py = pin[KEY_GPIO[key]][0]
        ch = FINGER_CHANNEL_Y[key]
        track([sig, (sig[0], ch), (px, ch), (px, py)], f"KEY_{key}", F)

    # Thumb keys: top pads on F.Cu (fab-assembled) plus a DNP copy on the bottom
    # face at the same place, for a left-hand build of the same board.
    routes = {
        "F": lambda v: [v, (pin["P0.11"][0][0], v[1])],
        "C": lambda v: [v, (v[0], 19.2), (pin["P1.04"][0][0], 19.2)],
        "N": lambda v: [v, (v[0], 28.0), (31.0, 28.0), (31.0, 20.2), (pin["P1.06"][0][0], 20.2)],
    }
    for key, (x0, y0) in THUMB.items():
        top = place("Button_Switch_SMD", "SW_SPST_Omron_B3FS-100xP", f"SW_{key}", "B3FS-1000P", x0, y0)
        bot = place("Button_Switch_SMD", "SW_SPST_Omron_B3FS-100xP", f"SW_{key}L", "B3FS-1000P (left-hand build)", x0, y0, rot=180, bottom=True, dnp=True)
        name = f"KEY_{key}"
        sx, sy = max(setnet(top, 1, name))
        gx, gy = min(setnet(top, 2, "GND"))
        setnet(bot, 1, name); setnet(bot, 2, "GND")
        v = (sx + 1.6, sy)
        # Both pad-1 lands of each switch are joined on the board, on both faces.
        track([(sx - 8.0, sy), (sx, sy), v], name, F); track([(sx - 8.0, sy), (sx, sy), v], name, B); via(v[0], v[1], name)
        track([(gx, gy), (gx - 1.6, gy)], "GND", F, 0.4); via(gx - 1.6, gy, "GND")
        track(routes[key](v) + [pin[KEY_GPIO[key]][0]], name, F)

    # Battery jack, power switch, reset.
    j = place("Connector_JST", "JST_PH_S2B-PH-SM4-TB_1x02-1MP_P2.00mm_Horizontal", "J_BAT", "S2B-PH-SM4-TB", JST[0], JST[1], rot=180)
    (bp,) = setnet(j, 2, "BAT_P")
    (bn,) = setnet(j, 1, "GND")
    for p, _, _ in pads(j, "MP"):
        p.SetNet(net("GND"))
    sw = place("Button_Switch_SMD", "SW_SPDT_PCM12", "SW_PWR", "PCM12SMTR", SLIDE[0], SLIDE[1], rot=90, nosilk=True)
    (s_on,) = setnet(sw, 1, "RAW")
    (s_com,) = setnet(sw, 2, "BAT_P")
    assert s_on[0] < 77 and s_on[1] > s_com[1], f"slide switch orientation is wrong: {s_on} {s_com}"
    track([bp, (bp[0], 36.9)], "BAT_P", F, 0.4); via(bp[0], 36.9, "BAT_P")
    track([bn, (bn[0], 36.9)], "GND", F, 0.4); via(bn[0], 36.9, "GND")
    bv = (73.6, s_com[1])
    ry = SLIDE[1] + 5.0
    # Battery + runs on the back face: up beside the jack, then across under the
    # battery bay to the switch. The switched line (RAW) drops to the back face
    # before it passes the controller. The controller's USB-C shell is grounded
    # and, in the low mount, rests on this board, so the top copper under it
    # carries ground only, never a battery net.
    track([(bp[0], 36.9), (bp[0], 10.0), (bv[0], 10.0), bv], "BAT_P", B, 0.4)
    via(bv[0], bv[1], "BAT_P"); track([bv, s_com], "BAT_P", F, 0.4)
    track([s_on, (74.6, s_on[1]), (74.6, ry), (79.0, ry)], "RAW", F, 0.4); via(79.0, ry, "RAW")
    track([(79.0, ry), (79.0, raw[1]), raw], "RAW", B, 0.4)

    r = place("Button_Switch_SMD", "SW_SPST_B3U-1000P", "SW_RST", "B3U-1000P", RESET[0], RESET[1])
    (r_gnd,) = setnet(r, 1, "GND")
    (r_sig,) = setnet(r, 2, "RST")
    track([r_gnd, (r_gnd[0] - 1.7, r_gnd[1])], "GND", F, 0.4); via(r_gnd[0] - 1.7, r_gnd[1], "GND")
    rv = (r_sig[0] + 1.7, r_sig[1])
    track([r_sig, rv], "RST", F); via(rv[0], rv[1], "RST")
    track([rv, (45.0, rv[1]), (45.0, 34.5), (rst[0], 34.5), rst], "RST", B)

    for i, (x, y) in enumerate(HOLES, 1):
        place("MountingHole", "MountingHole_2.2mm_M2", f"H{i}", "M2", x, y)

    # Outline: square top corners (the microswitch bodies butt against the top
    # edge), rounded bottom corners.
    rad, seg = 2.5, 8
    outline = [(0.0, 0.0), (W, 0.0)]
    outline += [(W - rad + rad * math.cos(a), H - rad + rad * math.sin(a)) for a in (math.pi / 2 * k / seg for k in range(seg + 1))]
    outline += [(rad - rad * math.sin(a), H - rad + rad * math.cos(a)) for a in (math.pi / 2 * k / seg for k in range(seg + 1))]
    outline.append((0.0, 0.0))
    for a, b in zip(outline, outline[1:]):
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(pt(*a)); s.SetEnd(pt(*b)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1))
        board.Add(s)

    for layer in (F, B):
        z = pcbnew.ZONE(board)
        z.SetLayer(layer); z.SetNet(net("GND"))
        o = z.Outline(); o.NewOutline()
        for x, y in ((0, 0), (W, 0), (W, H), (0, H)):
            o.Append(mm(OX + x), mm(OY + y))
        z.SetMinThickness(mm(0.25)); z.SetLocalClearance(mm(0.3)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        board.Add(z)

    def text(s, x, y, size=1.0, layer=None, rot=0.0):
        t = pcbnew.PCB_TEXT(board)
        t.SetText(s); t.SetPosition(pt(x, y)); t.SetLayer(pcbnew.F_SilkS if layer is None else layer)
        t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size))); t.SetTextThickness(mm(size * 0.15))
        if rot:
            t.SetTextAngleDegrees(rot)
        if layer == pcbnew.B_SilkS:
            t.SetMirrored(True)
        board.Add(t)

    for key, x0 in FINGER_X.items():
        text(key, x0, 10.2 if key in ("I", "M") else 9.4, 1.2)
        text("C", x0 - 7.3, 2.5, 1.0)
    for key, (x0, y0) in THUMB.items():
        text(key, x0 - 6.6, y0 - 1.5, 1.2)
    side = -1.0 if bp[0] < bn[0] else 1.0
    text("+", JST[0] + side * 5.6, bp[1], 1.4); text("-", JST[0] - side * 5.6, bn[1], 1.4)
    text("PWR", 71.6, SLIDE[1], 0.8); text("RST", RESET[0], 21.0, 0.8)
    text("PalmChord v1  right hand: this face = thumb", 26.0, 38.6, 0.8)
    text("PalmChord v1  left hand: this face = thumb", 40.0, 38.0, 0.8, layer=pcbnew.B_SilkS)
    bx0, by0, bx1, by1 = BATTERY_BAY
    for a, b in (((bx0, by0), (bx1, by0)), ((bx1, by0), (bx1, by1)), ((bx1, by1), (bx0, by1)), ((bx0, by1), (bx0, by0))):
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(pt(*a)); s.SetEnd(pt(*b)); s.SetLayer(pcbnew.F_Fab); s.SetWidth(mm(0.1))
        board.Add(s)

    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    pcbnew.SaveBoard(out, board)
    with open(os.path.join(os.path.dirname(os.path.abspath(out)), "pinmap.md"), "w") as f:
        f.write("| Function | Net | nice!nano pin | nRF52840 GPIO |\n|---|---|---|---|\n")
        num = {v: k for k, v in NANO_PINS.items() if v not in ("GND",)}
        for key, gpio in KEY_GPIO.items():
            kind = "finger" if key in FINGER_X else "thumb"
            f.write(f"| {kind} key {key} | KEY_{key} | {num[gpio]} | {gpio} |\n")
        f.write(f"| battery + after power switch | RAW | {num['RAW']} | (RAW / B+) |\n| reset button | RST | {num['RST']} | RST |\n| ground | GND | 3, 4, 23 | GND |\n")
    print(f"wrote {out}: {len(board.GetFootprints())} footprints, {len(board.GetTracks())} track segments and vias")


def build_fab(pos, gerber_dir, out_dir):
    rows = list(csv.DictReader(open(pos, newline="")))
    placed = {r["Ref"]: r for r in rows}
    with open(os.path.join(out_dir, "jlcpcb-cpl.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        for ref, (_, _, _, assembled, _) in PARTS.items():
            if assembled and ref in placed:
                r = placed[ref]
                w.writerow([ref, f'{float(r["PosX"]):.3f}mm', f'{float(r["PosY"]):.3f}mm', "Top" if r["Side"].lower().startswith("top") else "Bottom", r["Rot"]])
    groups = {}
    for ref, (value, fpname, lcsc, assembled, note) in PARTS.items():
        groups.setdefault((value, fpname, lcsc, assembled), []).append(ref)
    with open(os.path.join(out_dir, "jlcpcb-bom.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
        for (value, fpname, lcsc, assembled), refs in groups.items():
            if assembled:
                w.writerow([value, ",".join(refs), fpname, lcsc])
    with open(os.path.join(out_dir, "bom-full.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["Designator", "Qty", "Value / MPN", "Package", "LCSC Part #", "Assembled by fab", "Note"])
        for ref, (value, fpname, lcsc, assembled, note) in PARTS.items():
            w.writerow([ref, 1, value, fpname, lcsc, "yes" if assembled else "no (hand-solder)", note])
    with zipfile.ZipFile(os.path.join(out_dir, "palmchord-gerbers.zip"), "w", zipfile.ZIP_DEFLATED) as z:
        for name in sorted(os.listdir(gerber_dir)):
            z.write(os.path.join(gerber_dir, name), name)
    print(f"wrote BOM, CPL and Gerber zip to {out_dir}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("board"); b.add_argument("--out", required=True)
    f = sub.add_parser("fab"); f.add_argument("--pos", required=True); f.add_argument("--gerber-dir", required=True); f.add_argument("--out-dir", required=True)
    a = ap.parse_args()
    if a.cmd == "board":
        build_board(a.out)
    else:
        build_fab(a.pos, a.gerber_dir, a.out_dir)
