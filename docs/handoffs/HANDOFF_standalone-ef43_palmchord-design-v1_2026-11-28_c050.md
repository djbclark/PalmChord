---
schema_version: 1
handoff_id: c050
parent_handoff_ids: []
lineage: none
chain: [standalone-ef43]
repo: PalmChord
workspace: PalmChord-design-v1-wt
branch: design-v1
head_sha: 005088ff95cec78ec1f715f10ee13f930ca92005
created_at: 2026-11-28T08:47:00-05:00
writer: claude-code
---

# Handoff — PalmChord v1 design: PCB done, four documents still to write

## The Goal

djbclark asked for the design of **PalmChord**: an open-source, pocketable, wireless (Bluetooth LE)
chording keyboard for covert "vibe coding" with smart glasses. Priority order, strict:
**Stealth > Comfort/Ergonomics > Typing speed**. He also wants a real circuit board package that can
be ordered from PCBWay or a similar fab, with the surface-mount parts assembled by the fab.

Deliverables (structured Markdown, in `docs/` of this branch):

1. `01-ergonomics-and-case-design.md`: prior-art table against the priorities; form factor and
   pocket ergonomics (acoustic stealth, accidental-press mitigation); comparison of at least 3 to 4
   switch families (force, travel, noise, height, durability) with a clear recommendation; the
   specification of a parametric hand-sizing script (architecture, input schema, which hand
   measurements and how to take them, starter parameter schema, `.stl`/`.3mf` output).
2. `02-electrical-design-and-bom.md`: Keep/Replace/Optional audit of the nice!nano v2 ($25), the
   Typeractive 110 mAh LiPo (white JST-PH 2.0, $4) and the EZ-Solder machine sockets ($9), including
   Z-height and JST polarity / power-switch checks; pinout table; ASCII or Mermaid schematic plus
   KiCad notes; power budget (active and deep sleep on 110 mAh); BOM table with the columns
   `RefDes | Component | MPN / Spec | Qty | Owned? | Unit Cost | Recommended Vendor`; sourcing
   strategy with US shipping and total landed cost.
3. `03-firmware-architecture-adr.md`: ADR, Option A (chords resolved on the device) against
   Option B (thin client plus an Android companion app); criteria: latency, battery, OS and glasses
   compatibility, stealth and reliability, updateability and brick-resistance (UF2, ZMK Studio,
   BLE OTA, double-tap reset, bootloader protection, fallback).
4. `04-forum-design-review-posts.md`: Variant A long-form (r/ErgoMechKeyboards, KeebTalk, Hackaday:
   punchy title, 3-sentence TL;DR, the priority order, compact spec/BOM, the architecture
   trade-off, 4 to 5 "roast my design" questions); Variant B short-form (ZMK Discord, Inkeys Zulip:
   switch choice, nice!nano pocket-enclosure gotchas, local against host chording).
5. Last, by his mid-run message (verbatim): "After everything else is done, my AGENTS.md / CLAUDE.md
   symlink to it / README.md for the repo."

His instruction on cost: use fan-out and routing; the frontier model only for real decisions and
high-value work such as the circuit and PCB.

## Where We Are

- **Research: finished.** Seven reports in
  `/Users/djbclark/.local/state/agent-reports/06cf388c-1e0f-49b0-9795-485c02a1d35f/`:
  `r1-priorart`, `r2-firmware`, `r3-switches`, `r4-ergonomics`, `r5-sourcing`, `r6-grok-project`,
  `r7-datasheets` (`-report.md` each). The lead's memo `lead-decisions.md` in the same folder holds
  every decision (D1 to D9) and, at its end, the section **"HANDOFF STATE 2026-11-28"**, which is
  the current truth and the ordered list of remaining work.
- **The Grok project could not be read**: access was blocked (logged-out shell, and the browser
  extension was not connected). djbclark asked that this be flagged clearly; it is not yet reported
  to him. The work proceeded on the four PDFs and web research, as he allowed.
- **PCB: generated and clean.** `hardware/pcb/gen_pcb.py` builds the board with KiCad 10's Python
  API inside CI (`.github/workflows/pcb.yml`, container `kicad/kicad:10.0`, script
  `hardware/pcb/build.sh`). The run on commit `f0de6f0` reported 0 design-rule violations and
  0 unconnected items; the top and bottom renders were checked by eye. Commit `005088f` only added
  two LCSC part numbers; its CI run (46151309749) was still in progress at handoff.
- **Draft PR**: [PR 1](https://github.com/djbclark/PalmChord/pull/1), branch `design-v1`.
- **Not started**: the four documents, the committed fab package, the security review, the
  AGENTS.md / CLAUDE.md / README.md, the final report to djbclark.

## What We Tried

1. Waiting on CI with a hand-rolled `sleep; gh run list` loop. djbclark pointed out GitHub Event
   Streams are available. Now: a draft PR plus `gh-pr-wait djbclark/PalmChord#1 --for checks --json`
   as a background command. Event streams are PR-scoped, which is why the draft PR exists.
2. First board run: 45 violations. Causes: the controller's pads carried GPIO names while the tracks
   carried `KEY_*` names; the bottom-face (left-hand) thumb footprints came out mirrored top to
   bottom, fixed with a 180 degree turn; copper 0.3 mm from the edge against KiCad's 0.5 mm default
   (board design rules set through the Python API are not saved in the `.kicad_pcb`, so the pads
   were moved to 0.5 mm instead); silkscreen overlaps.
3. Grounding both outer pads of each finger switch so it could be soldered either way round.
   Rejected after the D2FC-F-7N datasheet: its third pin is a dummy that must not be connected.
4. The first switch research (r3) came back thin because datasheet sites blocked fetches; r7 used
   `curl -A Mozilla/5.0` on Omron's file server and mirror copies and got the datasheets.

## Key Decisions

Full reasoning is in `lead-decisions.md`. In short: an "edge-squeeze card" held like a phone, about
80 x 40 mm; 7 keys, four finger keys (I, M, R, P) on one long edge and three thumb keys (N, C, F)
on the face; finger keys are D2F-form mouse microswitches lap-soldered on the board edge by hand;
thumb keys are Omron B3FS-1000P tact switches assembled by the fab, with unpopulated copies on the
other face for a left-hand build; nice!nano v2 with direct GPIO per key, no matrix and no diodes;
battery through a slide switch to the RAW (battery) pin; reset button for the double-tap bootloader;
firmware recommendation is Option A (ZMK, chords on the device) plus a raw layer for Option B
experiments.

The largest open risk: **no silent switch in the D2F form could be verified as purchasable.** The
verified, orderable baseline (Omron D2FC-F-7N) clicks. Stealth is the first priority, so the
documents must say this plainly and give the plan (try silent mouse switches if a 3-pin 5.08 mm one
can be bought; damped printed paddles and a closed case; a light-touch tact switch as the v2
fallback). No report contains any measured noise figure.

## Decisions

- [decision] Edge-squeeze card held in a phone grip; rejected: Twiddler-style strap grip and fob or bar shapes; because it looks like holding a phone and hides in a pocket.
- [decision] Seven keys, 4 finger plus 3 thumb, one GPIO each; rejected: a diode matrix; because 7 keys fit the pins and direct GPIO allows interrupt wake from deep sleep.
- [decision] Finger switches are D2F-form microswitches lap-mounted on the board edge with fixed orientation (COM at pad 1, NO at pad 2, third pad no net); rejected: grounding both outer pads for either-way mounting; because the D2FC-F-7N datasheet forbids connecting its dummy terminal.
- [decision] Thumb switch stays Omron B3FS-1000P (LCSC C271750); rejected: Panasonic EVQ-Q2B02W (0.5 N); because stock is 67k against 1.6k and the stiffer key resists pocket presses; the Panasonic part is the documented lighter alternative.
- [decision] Board generated by a Python script in CI; rejected: a hand-drawn KiCad project; because every position is reviewable as a diff and the design-rule check runs on each push.
- [decision] Firmware Option A (ZMK, chords on the device) with a raw layer; rejected: Option B as the default; because Android apps cannot read the HID reports of a bonded keyboard, so B needs custom firmware plus an accessibility or input-method app.
- [ruling] "we only need the frontier model for actual decisions or high-value things like getting the circuit and PCB" (djbclark, 2026-11-28)
- [ruling] "Note we have access to gh events now; determine if you should use those instead, and make sure you noticed them -- if not, let da998a19-1776-433d-8ac2-eaefdfa5d6da know why and tell it to fix that." (djbclark, 2026-11-28)
- [ruling] "After everything else is done, my AGENTS.md / CLAUDE.md symlink to it / README.md for the repo." (djbclark, 2026-11-28)

## Relations

- decided_in [[HANDOFF_standalone-ef43_palmchord-design-v1_2026-11-28_c050]]

## Evidence & Data

- Board: 80 x 40 mm, 2 layers. Finger switch centres on the top edge at x = 12, 31, 50, 69 mm;
  thumb keys at (13, 32), (21.5, 23.5), (30, 15); controller centre (63.4, 29), USB-C at the right
  edge. Pin map as generated: I P0.24, M P0.22, R P0.20, P P0.17, N P1.06, C P1.04, F P0.11;
  battery to pin 24 (RAW); reset pin 22.
- Fab-assembled parts (all JLCPCB "extended"): B3FS-1000P C271750 x3, B3U-1000P C231329,
  MSK12C02 C431540, JST S2B-PH-SM4-TB C295747. Hand-soldered: 4 microswitches (baseline
  D2FC-F-7N(20M), C5157566) and the nice!nano.
- The CI artifact of run 46151081745 (commit `f0de6f0`) is unpacked in
  `/private/tmp/claude-502/-Users-djbclark-src-PalmChord/0628d98e-b056-41a9-8a29-b027b01c8c94/scratchpad/art2/`
  (a temporary folder: download again if it is gone). The same folder's parent holds `drc.py`,
  which prints a condensed design-rule summary of the newest PR run.
- Tests run: KiCad design-rule check in CI only (0 violations, 0 unconnected on `f0de6f0`). No
  electrical simulation, no physical prototype, no firmware built.
- Open check: the r2 report listed 13 labels per column on the nice!nano pinout page. The lead
  reads the first row as the battery pad pair and the header as the 2 x 12 Pro Micro pattern, which
  the generator assumes. Confirm with one fetch of
  <https://nicekeyboards.com/docs/nice-nano/pinout-schematic> before a document calls the pin map
  verified.

## Operator Feedback

- Use GitHub Event Streams (`gh-pr-wait`) for CI waits, never a polling loop.
- The message to agent `da998a19-1776-433d-8ac2-eaefdfa5d6da` (why events were not used, and a
  request to fix the instructions in `~/src/djbclark-ade`) was sent with `paseo send --no-wait`.
  It is proven delivered only by that agent's reply `ack 06cf388c-1e0f-49b0-9795-485c02a1d35f
  gh-events-1`, which had not arrived at handoff.

## Where We're Going

1. **Next action**: read the section "HANDOFF STATE 2026-11-28" of
   `/Users/djbclark/.local/state/agent-reports/06cf388c-1e0f-49b0-9795-485c02a1d35f/lead-decisions.md`,
   confirm the open pinout check, then dispatch the document writers (Agent tool): documents 01, 02
   and 03 in parallel on Opus, document 04 on Sonnet once the first three exist. They read the memo
   and the reports and write into `docs/` of the worktree; the lead reviews and commits.
2. Wait for the CI run of the branch head with `gh-pr-wait`, download its artifact
   (`gh run download RUN --repo djbclark/PalmChord -n palmchord-pcb`), commit the fab package under
   `hardware/pcb/fab/`, and delete `hardware/pcb/probe.py` and `.github/workflows/probe.yml`.
3. Get a security verdict from the `adversary` agent and quote it in the PR body before the PR is
   marked ready. Do not merge without djbclark.
4. Write `AGENTS.md`, the `CLAUDE.md` symlink to it, and `README.md`.
5. Final report to djbclark: results; caveats (ergonomics untested, so print a dummy first; silent
   switch availability unverified; Grok access blocked; items marked UNVERIFIED); open questions
   through `/steps` (which glasses, handedness, JLCPCB or PCBWay, switch buy list); the status of
   the `da998a19` message; `hermes-ping "PalmChord: <one line>"`; the Tier 1 session log.

## Detached jobs

none. (The background waiters of the old session do not survive it; the CI run itself does.)

## Quick Start

```bash
cd /Users/djbclark/src/PalmChord-design-v1-wt
~/src/djbclark-ade/bin/ade_claims.py list            # the worktree claim is rebound by `finish`
gh run list --repo djbclark/PalmChord --branch design-v1 --workflow pcb --limit 2
gh-pr-wait djbclark/PalmChord#1 --for checks --json  # run in the background
```
