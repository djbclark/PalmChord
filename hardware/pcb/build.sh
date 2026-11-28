#!/bin/sh
# Build the PalmChord carrier PCB and its fabrication package.
# Needs KiCad 10 (python3 with the pcbnew module, and kicad-cli). CI runs it in
# the kicad/kicad:10.0 container; locally:
#   docker run --rm -v "$PWD":/w -w /w kicad/kicad:10.0 sh ./build.sh
set -eu
cd "$(dirname "$0")"
OUT=build
B="$OUT/palmchord.kicad_pcb"
rm -rf "$OUT"
mkdir -p "$OUT/gerber"

kicad-cli version
python3 gen_pcb.py board --out "$B"

# Design-rule check. Zones are refilled and the board saved, so the exports
# below use the filled copper. Errors fail the build; warnings are reported.
set +e
kicad-cli pcb drc --refill-zones --save-board --units mm --format report \
  --severity-error --severity-warning --exit-code-violations \
  -o "$OUT/drc.rpt" "$B"
DRC_RC=$?
set -e
echo "=== DRC report (exit $DRC_RC) ==="
head -n 220 "$OUT/drc.rpt" || true

kicad-cli pcb export gerbers -o "$OUT/gerber/" \
  --layers F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts "$B"
kicad-cli pcb export drill -o "$OUT/gerber/" --format excellon \
  --excellon-units mm --excellon-separate-th --generate-map --map-format gerberx2 "$B"
kicad-cli pcb export pos -o "$OUT/palmchord-pos.csv" --format csv --units mm --side both "$B"

# Renders for review (not needed by the fab; never fail the build).
kicad-cli pcb export svg -o "$OUT/palmchord-top.svg" --exclude-drawing-sheet --page-size-mode 2 \
  --layers F.Cu,F.SilkS,F.Fab,Edge.Cuts "$B" || true
kicad-cli pcb export svg -o "$OUT/palmchord-bottom.svg" --exclude-drawing-sheet --page-size-mode 2 --mirror \
  --layers B.Cu,B.SilkS,B.Fab,Edge.Cuts "$B" || true
kicad-cli pcb export svg -o "$OUT/palmchord-copper.svg" --exclude-drawing-sheet --page-size-mode 2 \
  --layers F.Cu,B.Cu,Edge.Cuts "$B" || true
kicad-cli pcb render -o "$OUT/palmchord-top.png" --side top --quality basic "$B" || true
kicad-cli pcb render -o "$OUT/palmchord-bottom.png" --side bottom --quality basic "$B" || true
kicad-cli pcb export step -o "$OUT/palmchord.step" --no-dnp --subst-models "$B" || true

# BOM, pick-and-place (JLCPCB and PCBWay formats) and the Gerber zip.
python3 gen_pcb.py fab --pos "$OUT/palmchord-pos.csv" --gerber-dir "$OUT/gerber" --out-dir "$OUT"

if [ "$DRC_RC" -ne 0 ]; then
  echo "DRC reported violations (exit $DRC_RC)" >&2
  exit 1
fi
echo "OK: fabrication package is in $OUT/"
