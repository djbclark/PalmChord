# PalmChord 04: Forum design-review posts (drafts)

**What this is.** Draft posts asking for design review of PalmChord. **Nothing has been posted anywhere.** Date: 2026-11-28. Every fact comes from docs 01, 02 and 03. Before posting: replace `<REPO_URL>` and attach the two board renders, `hardware/pcb/fab/palmchord-top.png` and `palmchord-bottom.png`.

---

## Variant A: long form

For r/ErgoMechKeyboards, KeebTalk and Hackaday.io. One shared body, then a note per venue.

### Title options

1. PalmChord: a pocket 7-key chorder for smart glasses. Design only. Please roast it.
2. I designed a Bluetooth chording card for typing inside a trouser pocket. The switch I can verify still clicks.
3. Can a pocket chorder be quiet? Design review for PalmChord (nothing built yet)

### TL;DR

PalmChord is a design for a pocketable, seven-key Bluetooth LE chorder for typing with smart glasses, and nothing has been built, printed or measured yet. The finger switch I can verify clicks, and the one quieter candidate I found is unmeasured, so my top priority, stealth, is not met today. I want critique of the switch choice, the case, the controller mount and the chord timing before I order boards.

### Body

AI tools helped draft the design documents. A human (me) will build and test it. The board passes KiCad's design-rule check in CI, and the pin map was checked against the vendor's pinout image. Nothing else has been checked.

**Priorities, in order: Stealth > Comfort > Speed.**

- **Stealth cost.** The case is a thin card, about 8 to 11 mm thick. I left out a vibration motor, because a coin-motor buzz is audible, and any outward-facing LED. The verified finger switch clicks. I found one likely quieter candidate of the same form, the Huano Silent (brown shell, white dot), but I have not measured its pin pitch and it has no sound figure. I am ordering two samples to measure. The only dB figure I saw is for a Kailh part of unknown shape, in a garbled search snippet, so I do not rely on it.
- **Comfort cost.** Each finger only curls toward the palm: no second row, no sideways moves. The 40 mm board plus a finger switch sets a minimum grip span of about 50 mm (my estimate), so small hands may need a narrower v2 board. Paddles are printed per hand from measurements. I plan to print a dummy grip-test case and carry it in a pocket for some days before ordering boards. The ergonomics are untested.
- **Speed cost.** Seven keys give 127 chords, and 95 are comfortable. ZMK combos use a 50 ms default window, so every keystroke waits. I have no typing-speed data and make no speed claim.

**Spec and parts**

| Item | Detail |
|---|---|
| Form | Edge-squeeze card: 4 finger paddles on one long edge, 3 thumb keys on the face |
| Keys | 7: I, M, R, P (fingers), N, C, F (thumb) |
| Finger switches | 4 x Omron D2FC-F-7N(20M), 0.59 +-0.15 N. Verified and orderable. Clicks. |
| Thumb switches | 3 x Omron B3FS-1000P, 0.98 +-0.29 N, 3.1 mm tall |
| Also on board | Omron B3U-1000P reset, C&K PCM12SMTR power switch, JST S2B-PH-SM4-TB(LF)(SN) battery jack |
| Controller | nice!nano v2 (nRF52840) |
| Battery | Typeractive 110 mAh LiPo (301230). Planning estimate: 3 to 8 weeks per charge, not measured. |
| Firmware | ZMK, direct GPIO, combos. Not written yet. |
| Board | 80 x 40 mm, 2 layers, 1.6 mm. Fab solders six small SMD parts; I solder the four finger switches and the controller. |
| Stack height | Low mount about 8 mm; pin headers about 9.8 mm; EZ-Solder sockets about 11 mm (unverified) |
| Cost, 5 boards | About $109-129 from JLCPCB with shipping, duty and case hardware (planning estimate, late November 2026). Finger switches are a separate LCSC order, about $7.38 for 20. |

**The architecture trade-off: chords on the device, or on the host?**

Option A resolves chords on the device. ZMK combos turn the seven keys into normal key codes, so the phone sees an ordinary BLE keyboard and needs no app. Option B sends raw key state to an Android app that decides.

I chose A, for these reasons:

1. Stealth comes first. With A, nothing on the phone can be killed, updated or noticed.
2. A works with any host that has a BLE keyboard driver. B works only on Android. Compatibility with each specific pair of smart glasses is unverified, so every model needs a pairing test.
3. Android apps cannot read a bonded keyboard's HID reports. A true B needs a custom GATT service in firmware plus an accessibility-service or input-method app. That is a lot of new code before the first letter.

To keep room for experiments, the same firmware has a RAW layer, switched by a chord. Each of the seven keys sends its own plain key code, so an app can try its own chord logic with no reflash. The cost: ZMK's press-based window may feel less forgiving than the classic chord-on-release rule, and any chord-map change needs a reflash.

**Roast my design. Specific answers welcome.**

1. **The quiet finger switch.** Has anyone measured or used the Huano Silent (brown shell, white dot) in a D2F footprint? I need its pin pitch, pin order and any noise figure. If it does not work, is a damped paddle in a closed case worth trying before I fall back to a Panasonic EVQ-Q2B02W light-touch SMD under each paddle?
2. **The paddle and case.** The D2FC fires after 0.3 +-0.2 mm and allows at least 0.2 mm more travel. Can a 3D-printed stop land reliably inside that window, or do I need an adjustable stop? Will the thumb paddles fit in an 8 mm stack over a 3.1 mm switch?
3. **The pocket enclosure and the controller.** The nice!nano's USB-C shell sticks out about 0.8 mm below the module. That split is inferred, not measured. Is the low mount worth the shim, the tape and the unreachable SWD pads, compared with sockets?
4. **Chord timing.** Every chord key must land within 50 ms of the first. Does a longer `timeout-ms` get close to chord-on-release in practice? Which value would you start with? Or does this need custom firmware?
5. **Small hands.** My 50 mm minimum span is an estimate. If your hand is 165 mm long, would this grip work? How narrow should the v2 board be?

Repo: `<REPO_URL>`. Top and bottom board renders attached.

### Notes per venue

- **r/ErgoMechKeyboards.** Use title option 1 or 2. Pick the flair closest to "design in progress" or "help wanted". Put both renders in the post as a gallery, first. Keep the TL;DR as the first paragraph. Tone: casual, direct.
- **KeebTalk.** Use title option 3. Choose the forum section for DIY or ergonomic builds. Attach the renders inline after the TL;DR. Tone: a little longer and more technical; the full spec table suits it.
- **Hackaday.io.** Post as a project with the TL;DR as the summary, and the body as the first log entry. Use title option 2 as the project name or log title. Pick tags such as keyboard, chording, bluetooth, ZMK and KiCad. Make a render the project image. Tone: engineering and plain.

---

## Variant B: short form

For the ZMK Discord and the Inkeys Zulip. Each message stands alone and is under 1,200 characters.

### Message 1: switch choice

```text
Switch question for a pocket chorder (7 keys, ZMK, nice!nano v2). Stealth is my top priority, and my finger switch clicks.

Finger keys: Omron D2FC-F-7N(20M) mouse microswitch, 0.59 +-0.15 N, pushed by a printed paddle. It is the only part of that form I could verify and order. The one likely quieter candidate is the Huano Silent (brown shell, white dot), sold as quieter, with no datasheet, no dB figure and an unmeasured pin pitch. I am ordering two samples to measure it. Kailh CMI627301D07 is sold as silent, but it is a 6 x 6 square form, from one retailer, out of stock. Thumb keys: Omron B3FS-1000P, 0.98 +-0.29 N. I have no dB figure for any of them.

Plan: damp the paddle in a closed case. Fallback: Panasonic EVQ-Q2B02W (0.5 N) under each paddle on a v2 board.

Question: has anyone measured or used the Huano Silent in a D2F footprint?

Design only, nothing built. AI tools helped draft the design docs; a human (me) will build and test it. <REPO_URL>
```

### Message 2: nice!nano pocket-enclosure gotchas

```text
nice!nano v2 in a pocket-thin case. Design only, nothing built. What I planned, and what I may have wrong:

- The USB-C shell is mid-mounted, so the module cannot lie flat. It sticks out about 0.8 mm below the board (inferred, not measured).
- Module height above the carrier: bare pins 3.2 mm (case about 8 mm), headers 4.9 mm (about 9.8 mm), EZ-Solder sockets about 6.1 mm (about 11 mm, unverified).
- Low mount: 0.8 mm shim, Kapton tape, only ground copper under the shell. SWD pads then face the board.
- JST-PH battery polarity is not standard. I check with a multimeter first. BOOST stays open.
- The power switch (C&K PCM12SMTR, 0.3 A) is in the battery line. Off means no charging.
- Recovery: double-tap reset for UF2, a bootloader chord, no OTA.

Question: what did you trip on in a tight case? Is the low mount worth it over sockets?

AI tools helped draft the docs; a human (me) will build and test it. <REPO_URL>
```

### Message 3: local against host chording

```text
Chording on the device or on the host? I chose the device and want a sanity check.

Device: ZMK combos turn 7 keys into normal key codes. The phone sees an ordinary BLE keyboard and needs no app. Host: the keyboard sends raw key state and an Android app decides. But Android apps cannot read a bonded keyboard's HID reports, so that needs a custom GATT service plus an accessibility or input-method app. Stealth is first for me, so nothing should have to run on the phone.

I also add a RAW layer, switched by a chord. Each key sends its own key code, so an app can try chord logic with no reflash. Cost: combos are press-based with a 50 ms default window, and I have not tuned it.

Question: does a longer timeout-ms get close enough to chord-on-release, or do I need custom firmware?

Design only. AI tools helped draft the docs; a human (me) will build and test it. <REPO_URL>
```

### Notes per venue

- **ZMK Discord.** Pick the hardware or help channel for messages 1 and 2. Message 3 is about combos and timing, so pick the help channel, or a channel for combos or firmware if one exists. Post one message at a time, and wait for replies before the next.
- **Inkeys Zulip.** Pick the hardware or help stream, and give each message its own topic, such as the message title. Message 3 may suit a stream for chorders or one-handed input, if one exists. Otherwise use the general stream.
