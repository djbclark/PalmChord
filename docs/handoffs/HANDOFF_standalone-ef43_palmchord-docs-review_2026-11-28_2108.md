---
schema_version: 1
handoff_id: 2108
parent_handoff_ids: [c050]
lineage: deterministic
chain: [standalone-ef43]
repo: PalmChord
workspace: PalmChord-design-v1-wt
branch: design-v1
head_sha: 457494a7317c5cbb02994a88f8217104236139f6
created_at: 2026-11-28T09:14:00-05:00
writer: claude-code
---

# Handoff — PalmChord v1 design: board fixed twice, three documents drafted, review and document 04 to do

## The Goal

Unchanged from the parent handoff (`HANDOFF_standalone-ef43_palmchord-design-v1_2026-11-28_c050.md`,
section "The Goal"): the design of PalmChord, an open-source, pocketable Bluetooth LE chording
keyboard for discreet typing with smart glasses (priority: Stealth > Comfort > Speed), as four
Markdown documents in `docs/`, an orderable board package, and last of all AGENTS.md, a CLAUDE.md
symlink to it and README.md. Cost rule from djbclark: fan out; the frontier model only for real
decisions and for the circuit and board.

## Where We Are

- **Board and fab package: done, CI green.** `hardware/pcb/fab/` holds the CI build of commit
  `12290cd` (run 46153215075): 0 design-rule violations, 0 unconnected pads. Two changes were made
  by this session after reading the vendor pinout image and the electrical writer's finding:
  1. Battery nets no longer run on the top copper under the controller's USB-C shell (`022e002`).
  2. The power switch is the C&K PCM12SMTR, 0.3 A, LCSC C221841, not the 50 mA MSK12C02 (`7d52aae`).
- **Pin map: checked** against the vendor pinout image; the generator's map is right.
- **Document 03 (firmware ADR): reviewed and committed** (`48a3463`).
- **Documents 01 and 02: committed as drafts** (`12290cd`), not yet reviewed in full. Document 02
  still names the MSK12C02 and asks an open question that is now decided.
- **Not started:** document 04, the security verdict, AGENTS.md / CLAUDE.md / README.md, the final
  report to djbclark.
- The lead's memo holds every fact and ruling a writer needs:
  `/Users/djbclark/.local/state/agent-reports/06cf388c-1e0f-49b0-9795-485c02a1d35f/lead-decisions.md`,
  sections "SUCCESSOR ADDENDUM 2026-11-28" and "LEAD STATE 2" (newest truth, with the ordered
  remaining work and the lead's rulings on the writers' questions).

## What We Tried

1. Shared firecrawl **search** returned unrelated results twice (French Wikipedia, DuckDuckGo pages)
   for a part-number query. Scraping a known URL worked. Not fixed, not reported upstream yet.
2. Scraping an LCSC product page as Markdown returned a very large inline SVG and cost much context.
   Use a query format or another source for LCSC facts.
3. A flush controller mount was considered and rejected without a board change: the module's
   mid-mounted USB-C shell sticks out below its board (about 0.8 mm, inferred, unverified), so the
   module rests on its shell. A notch in the carrier would allow a flush mount; it was not added,
   because it forces both battery nets through the gaps between header pads for 0.8 mm of thickness.

## Key Decisions

The module is mounted three ways (sockets, plain headers, low mount on its USB shell); the low mount
is why only ground may be on the top copper under the shell. The power switch carries the 100 mA
charge current, so it must be rated above that; the footprint was already the PCM12's own, which
made the C&K part a drop-in. Writers' questions were ruled on in the memo ("LEAD RULINGS"): no haptic
footprints exist on v1, case pin sizes per switch type, finger travel under 1 mm, B3FS thumb switch
kept, a minimum grip span stated plainly, left-hand build keeps the controller on the front face.
Three firmware choices go to djbclark with defaults: start locked after deep sleep (yes), SWD on the
slim build (accept desoldering), raw-layer exit chord (two thumb keys).

## Decisions

- [decision] Battery + and the switched battery line run on the back copper; rejected: the earlier top-copper run under the USB shell; because the grounded shell rests on the carrier in the low mount with only solder mask between.
- [decision] No carrier notch for a flush controller mount in v1; rejected: a notch under the USB connector; because it saves 0.8 mm and forces battery nets between header pads.
- [decision] Power switch is C&K PCM12SMTR, LCSC C221841; rejected: Shou Han MSK12C02; because it is rated 50 mA and the 100 mA charge current passes through the switch.
- [decision] Documents 01 and 02 were committed as drafts before review; rejected: leaving them untracked across a session change; because untracked work is easy to lose.
- [ruling] "After everything else is done, my AGENTS.md / CLAUDE.md symlink to it / README.md for the repo." (djbclark, 2026-11-28)
- [ruling] "we only need the frontier model for actual decisions or high-value things like getting the circuit and PCB" (djbclark, 2026-11-28)

## Relations

- continues [[HANDOFF_standalone-ef43_palmchord-design-v1_2026-11-28_c050]]
- decided_in [[HANDOFF_standalone-ef43_palmchord-docs-review_2026-11-28_2108]]

## Evidence & Data

- Git: branch `design-v1`, head `457494a`, clean tree, pushed to `origin`
  ([PR 1](https://github.com/djbclark/PalmChord/pull/1), draft). Commits of this session:
  `022e002`, `15f63ca`, `48a3463`, `7d52aae`, `12290cd`, `457494a`.
- Files changed this session: `hardware/pcb/gen_pcb.py`, `hardware/pcb/fab/*` (new),
  `.github/workflows/pcb.yml`, `.gitignore`, `docs/01-…`, `docs/02-…`, `docs/03-…` (new);
  `hardware/pcb/probe.py` and `.github/workflows/probe.yml` deleted.
- Tests run: KiCad design-rule check in CI on every push (all green; last run 46153215075). Renders
  of both faces checked by eye after the reroute. No electrical simulation, no prototype, no firmware.
- PCM12SMTR: 0.3 A at 6 V DC, 10,000 cycles, 70 mΩ max
  ([datasheet](https://www.ckswitches.com/media/1424/pcm.pdf)); LCSC stock 1,811 and $1.19 each on
  2026-11-28 (low stock: check when ordering).
- Controller module outline, measured from the vendor image against the 2.54 mm pitch (±0.2 mm):
  about 33.0 x 17.8 mm, 13 hole rows; it overhangs the carrier's right edge by about 1.2 mm.
- Writers' status notes:
  `/Users/djbclark/.local/state/agent-reports/f84043c8-972a-4011-9ddf-642f39dc5516/d1-ergonomics-report.md`,
  `d2-electrical-report.md`, `d3-firmware-report.md`.

## Operator Feedback

- Use GitHub Event Streams for CI waits (`gh-pr-wait … --for checks --json`, in the background).
- Two messages to agent `da998a19-1776-433d-8ac2-eaefdfa5d6da` have no ack yet: `gh-events-1` (from
  the first lead, 06cf388c) and `takeover-1` (from this session, f84043c8). Report this to djbclark.
- Not yet reported to djbclark: the Grok project could not be read (access blocked).

## Where We're Going

1. **Next action:** dispatch one Opus sub-agent (Agent tool) to correct and cross-check documents 01
   and 02 against the memo's "SUCCESSOR ADDENDUM", "LEAD STATE 2" and its rulings (item 1 of the
   memo's "REMAINING, IN ORDER" gives the exact list: PCM12SMTR everywhere in document 02, its open
   question 1 removed, the design-rule result worded for commit `12290cd`, file names in
   `hardware/pcb/fab/`, agreement between the three documents). Skim the diff, then commit.
2. Document 04 (`docs/04-forum-design-review-posts.md`) by a Sonnet sub-agent once 01 to 03 are
   final. Drafts only: nothing is posted anywhere.
3. Security verdict from the `adversary` agent on the branch diff; quote it in the PR body; mark the
   PR ready only after that. Do not merge without djbclark.
4. Last: AGENTS.md, CLAUDE.md symlink to it, README.md.
5. Final report to djbclark as listed in the memo (results, caveats, the two board changes and why,
   the open questions through `/steps`, the unacknowledged messages, the blocked Grok access),
   `hermes-ping "PalmChord: <one line>"`, Tier 1 log, script-issued Ref line.
6. Loose end: file the firecrawl search fault where the shared instance's issues live (ask djbclark
   which repo if unclear), with the two queries from "What We Tried".

## Detached jobs

none. All three writer sub-agents finished and their documents are committed; no background waiter
is running.

## Quick Start

```bash
cd /Users/djbclark/src/PalmChord-design-v1-wt
~/src/djbclark-ade/bin/ade_claims.py list            # the worktree claim is rebound by `finish`
git log --oneline -8 && git status -s
rg -n "LEAD STATE 2" ~/.local/state/agent-reports/06cf388c-1e0f-49b0-9795-485c02a1d35f/lead-decisions.md
gh-pr-wait djbclark/PalmChord#1 --for checks --json  # after a push, in the background
```
