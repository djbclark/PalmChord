"""Print facts about the KiCad installation used in CI (footprint names, pad
geometry of candidate parts, and which pcbnew API spellings exist)."""
import glob, os, sys
import pcbnew

print("pcbnew", pcbnew.Version())
roots = [p for p in ("/usr/share/kicad/footprints", os.environ.get("KICAD10_FOOTPRINT_DIR", "")) if p and os.path.isdir(p)]
print("footprint roots", roots)
ROOT = roots[0]
pats = ["B3FS", "B3U", "SKQG", "KMR", "KSC", "TL33", "PCM12", "EVQ", "D2F", "MSK", "SKRK", "SKHH", "SKRP",
        "JS102", "PTS", "Omron", "Alps", "Panasonic", "Kailh", "FSM", "KXT"]
for lib in ("Button_Switch_SMD", "Button_Switch_THT"):
    names = sorted(os.path.basename(f)[:-10] for f in glob.glob(f"{ROOT}/{lib}.pretty/*.kicad_mod"))
    print(f"== {lib}: {len(names)} footprints")
    print(" ".join(n for n in names if any(p.lower() in n.lower() for p in pats)))
for lib, pat in (("Connector_JST", "PH_*SM4*"), ("MountingHole", "*M2*"), ("Module", "*"), ("Connector_PinHeader_2.54mm", "*1x12*"),
                 ("Connector_PinSocket_2.54mm", "*1x12*"), ("TestPoint", "*Pad_D1.5*"), ("Package_TO_SOT_SMD", "SOT-23"),
                 ("Diode_SMD", "D_SOD-123"), ("Resistor_SMD", "R_0603_1608Metric")):
    names = sorted(os.path.basename(f)[:-10] for f in glob.glob(f"{ROOT}/{lib}.pretty/{pat}.kicad_mod"))
    print(f"== {lib} {pat}: {' '.join(names)}")

def dump(lib, name):
    try:
        fp = pcbnew.FootprintLoad(f"{ROOT}/{lib}.pretty", name)
    except Exception as e:
        print(f"-- {lib}:{name} LOAD FAILED {e}")
        return
    if fp is None:
        print(f"-- {lib}:{name} NOT FOUND")
        return
    bb = fp.GetBoundingBox(False)
    print(f"-- {lib}:{name} bbox x[{pcbnew.ToMM(bb.GetLeft()):.2f},{pcbnew.ToMM(bb.GetRight()):.2f}] y[{pcbnew.ToMM(bb.GetTop()):.2f},{pcbnew.ToMM(bb.GetBottom()):.2f}] attrs={fp.GetAttributes()}")
    for pad in fp.Pads():
        p = pad.GetPosition()
        try:
            s = pad.GetSize(pcbnew.F_Cu)
        except TypeError:
            s = pad.GetSize()
        d = pad.GetDrillSize()
        print(f"   pad '{pad.GetNumber()}' at ({pcbnew.ToMM(p.x):.3f},{pcbnew.ToMM(p.y):.3f}) size ({pcbnew.ToMM(s.x):.2f},{pcbnew.ToMM(s.y):.2f}) drill {pcbnew.ToMM(d.x):.2f} attr {pad.GetAttribute()} layers {'F' if pad.IsOnLayer(pcbnew.F_Cu) else ''}{'B' if pad.IsOnLayer(pcbnew.B_Cu) else ''}")

for lib, name in [
    ("Button_Switch_SMD", "SW_SPST_Omron_B3FS-100xP"), ("Button_Switch_SMD", "SW_SPST_B3U-1000P"),
    ("Button_Switch_SMD", "SW_SPST_B3U-3000P"), ("Button_Switch_SMD", "SW_SPST_SKQG_WithStem"),
    ("Button_Switch_SMD", "SW_SPST_SKQG_WithoutStem"), ("Button_Switch_SMD", "SW_Push_1P1T_NO_CK_KMR2"),
    ("Button_Switch_SMD", "SW_SPST_TL3305A"), ("Button_Switch_SMD", "SW_SPDT_PCM12"),
    ("Button_Switch_SMD", "SW_SPST_EVQP7A"), ("Button_Switch_SMD", "SW_SPST_PTS810"),
    ("Connector_JST", "JST_PH_S2B-PH-SM4-TB_1x02-1MP_P2.00mm_Horizontal"),
    ("Connector_JST", "JST_PH_B2B-PH-SM4-TB_1x02-1MP_P2.00mm_Vertical"),
    ("MountingHole", "MountingHole_2.2mm_M2"), ("Package_TO_SOT_SMD", "SOT-23"),
    ("Diode_SMD", "D_SOD-123"), ("Resistor_SMD", "R_0603_1608Metric"),
]:
    dump(lib, name)

print("== API")
for cls, names in (("PCB_VIA", ["SetWidth", "SetDrill", "SetViaType", "SetLayerPair"]), ("PAD", ["SetSize", "SetShape"]),
                   ("FOOTPRINT", ["SetDNP", "SetField", "Flip", "SetExcludedFromPosFiles", "SetExcludedFromBOM", "SetOrientationDegrees"]),
                   ("ZONE", ["SetAssignedPriority", "SetPadConnection", "SetMinThickness", "SetLocalClearance", "SetIslandRemovalMode", "SetThermalReliefGap", "SetThermalReliefSpokeWidth"]),
                   ("PCB_SHAPE", ["SetArcGeometry", "SetPolyPoints", "SetWidth", "SetStroke"]), ("PCB_TEXT", ["SetMirrored", "SetTextSize", "SetTextThickness", "SetHorizJustify"]),
                   ("BOARD_DESIGN_SETTINGS", ["SetCopperLayerCount", "SetBoardThickness", "SetAuxOrigin"])):
    c = getattr(pcbnew, cls, None)
    print(cls, {n: (c is not None and hasattr(c, n)) for n in names})
for n in ("CreateEmptyBoard", "NewBoard", "SaveBoard", "ZONE_FILLER", "FLIP_DIRECTION_LEFT_RIGHT", "FLIP_DIRECTION_TOP_BOTTOM",
          "ExportSpecctraDSN", "VIATYPE_THROUGH", "SHAPE_T_ARC", "SHAPE_T_POLY", "SHAPE_T_SEGMENT", "SHAPE_T_CIRCLE",
          "ZONE_CONNECTION_THERMAL", "ZONE_CONNECTION_FULL", "ISLAND_REMOVAL_MODE_ALWAYS", "EDA_ANGLE", "DEGREES_T", "NETINFO_ITEM", "GR_TEXT_H_ALIGN_LEFT"):
    print(n, hasattr(pcbnew, n))
b = pcbnew.CreateEmptyBoard() if hasattr(pcbnew, "CreateEmptyBoard") else pcbnew.BOARD()
ds = b.GetDesignSettings()
print("design settings attrs", [a for a in dir(ds) if any(k in a for k in ("Clearance", "TrackMin", "ViasMin", "HoleTo", "CopperEdge", "NetSettings", "MinThrough", "SilkClearance", "HoleClearance", "MinClearance"))])
ns = getattr(ds, "m_NetSettings", None)
print("netsettings", [a for a in dir(ns) if "efault" in a] if ns is not None else None)
try:
    nc = ns.GetDefaultNetclass()
    print("netclass", [a for a in dir(nc) if a.startswith("Set")][:40])
except Exception as e:
    print("netclass err", e)
v = pcbnew.PCB_VIA(b)
for form in ("v.SetWidth(pcbnew.F_Cu, 600000)", "v.SetWidth(600000)"):
    try:
        eval(form); print("OK", form)
    except Exception as e:
        print("FAIL", form, type(e).__name__)
