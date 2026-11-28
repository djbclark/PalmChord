# ADR 03: Firmware architecture: where chords are resolved

| | |
|---|---|
| Status | Accepted for design v1 (2026-11-28). Not implemented. |
| Decision | Option A (chords resolved on the device with ZMK) plus a "raw" layer in the same firmware |
| Facts dated | November 2026. ZMK changes quickly; re-check these facts against current ZMK documentation before building. |
| Related | [01-ergonomics-and-case-design.md](01-ergonomics-and-case-design.md), [02-electrical-design-and-bom.md](02-electrical-design-and-bom.md) |

> **Read this first.** No PalmChord firmware has been written, built or run. Every code fragment here is an **untested sketch**. Property names, Kconfig symbols and defaults come from the ZMK documentation and source as read in November 2026; check each one against the ZMK version you build with. Anything the research could not confirm from a primary source is marked **UNVERIFIED**.

## 1. Status

Accepted. This record fixes the split of work between the keyboard and the host for design v1. It does not fix the chord layout (which letter goes on which chord); that is a later decision.

## 2. Context

PalmChord is a pocketable, one-handed chording keyboard for discreet text entry with smart glasses. It has seven keys: four finger keys I, M, R, P (index, middle, ring, pinky) on one long edge, and three thumb keys N, C, F (near, centre, far) on the face. A **chord** is a set of keys pressed together that stands for one character or command. The controller is a nice!nano v2 (Nordic nRF52840) on a 110 mAh lithium-polymer cell.

The owner's priority order is strict: **Stealth > Comfort/Ergonomics > Typing speed.**

Terms:

- **BLE**: Bluetooth Low Energy.
- **HID**: Human Interface Device, the standard profile for keyboards and mice. Every phone and computer OS has a built-in HID driver, so a HID keyboard needs no app.
- **GATT**: Generic Attribute Profile, the BLE scheme in which a device offers "services" made of small data values ("characteristics") that a host app can read or subscribe to. HID over BLE is itself a GATT service.
- **Bonding**: pairing once and storing the keys on both sides, so the devices reconnect later without user action.
- **ZMK**: open-source keyboard firmware built on the Zephyr real-time OS, with first-class nice!nano support.
- **Combo**: ZMK's feature that turns several keys pressed together into one action. Stock ZMK has no separate chord engine; combos are the chord engine.
- **Layer**: a complete set of key bindings; the keyboard switches between layers.
- **Deep sleep**: a ZMK low-power state: radio off, RAM cleared; a key press restarts the firmware.
- **UF2**: a firmware file format. The nice!nano bootloader appears as a USB drive, and copying a `.uf2` file onto it flashes the firmware.
- **SWD**: Serial Wire Debug, the chip's two-wire programming port. It works even when all firmware is broken, but needs an external debug probe.

The question: **should the keyboard turn chords into characters itself (Option A), or report only which keys are down and let an Android companion app decide (Option B)?**

## 3. Decision drivers

In priority order:

1. **Stealth.** Nothing visible on the phone or glasses beyond normal typing; no app that must stay running.
2. **Reliability in a pocket.** No accidental typing; survives app kills, reboots, sleep and reconnects; cannot brick during an update.
3. **Comfort.** Firmware cannot fix the hand posture (see [01](01-ergonomics-and-case-design.md)), but chord timing rules decide how forgiving the device is when fingers land a little apart.
4. **Compatibility** with whatever the glasses or phone is, including untested hosts.
5. **Battery life** on 110 mAh.
6. **Speed and room to experiment**: a heads-up-display (HUD) chord tutor, word prediction, chord-on-release timing.
7. **Low development cost** for a first build.

## 4. Options considered

**Option A: chords resolved on the device.** ZMK scans the seven keys directly and its combos turn chords into normal key codes. The device is an ordinary BLE HID keyboard; the host sees letters, not chords.

**Option B: thin client.** The device reports the raw state of the seven keys. An Android companion app resolves chords and types the result into the focused app.

## 5. Comparison by criterion

### 5.1 Latency

**A.** ZMK combos are press-based with a fixed window (`timeout-ms`, default 50 ms from the first key down). A chord fires when the only remaining candidate is fully pressed, when the window ends, or when any key is released. With all 127 chords defined, almost every chord still has a larger candidate, so in practice a chord fires at the first key-up or 50 ms after the first key-down, whichever is first. Then one HID report crosses the BLE link. ZMK asks for a connection interval of 7.5 to 15 ms; the host picks the final value. Android's actual intervals were not retrieved: **UNVERIFIED** (commonly quoted as about 30-50 ms "balanced", 11-15 ms "high priority"). End-to-end latency has not been measured: **UNVERIFIED**.

**B.** Every key change crosses the BLE link before any decision. The phone sees changes only at connection-interval boundaries, so the timing that separates a chord from two quick taps is blurred, unless the device sends on-device timestamps over a custom GATT service (5.3). The app must then inject text through an accessibility service or input method, which adds its own, unmeasured delay.

**Verdict:** A is lower and more predictable: the timing decision is made next to the switches.

### 5.2 Battery life

**Device, both options.** ZMK's power profiler gives 23 uA idle per bonded host and 315 uA average for a standalone keyboard typing 2% of the time. Measured nice!nano v2 standby is 40-45 uA, about 1 mA with a key held (ZMK issue [#2990](https://github.com/zmkfirmware/zmk/issues/2990)). The vendor quiescent figure is about 20 uA. The research estimate for real use on 110 mAh is **3-8 weeks**: built from these figures, not measured on PalmChord. Clone boards idled at 1.3-1.9 mA in the same issue, which drains 110 mAh in under four days: buy a genuine board. Deep-sleep and advertising current: **UNVERIFIED** (no measurement found).

A sends two reports (press, release) per character. B sends one per key transition, so a three-key chord costs six. The difference is probably small next to standby current: **UNVERIFIED**. B also needs a phone service running all the time; its phone-battery cost: **UNVERIFIED**.

**Verdict:** about equal on the device; A wins overall because nothing runs on the phone. Standby dominates on 110 mAh, so deep sleep matters more than either option's typing cost.

### 5.3 Operating-system and smart-glasses compatibility

**A** works on any host with a BLE HID keyboard driver (Android, iOS, Windows, macOS, Linux), with no app. If a pair of glasses accepts a BLE keyboard directly, A works there too.

**Compatibility with every specific smart-glasses model is UNVERIFIED.** The prior-art survey found no vendor statement that any current glasses (Even Realities G1/G2, Meta Ray-Ban Display, Rokid, RayNeo, INMO, Xreal, Viture, Vuzix Z100, Brilliant Labs, Mentra, Android XR, Halliday) accept an external BLE keyboard. The working assumption is that the glasses are a display tied to a phone, and PalmChord pairs with the phone. Every model needs a hands-on pairing test.

Decided 2026-11-28 (owner): the first host target is an Android phone that drives Brilliant Labs Halo glasses. PalmChord pairs with the phone. The owner's understanding is that Halo works only as an input/output device for the phone: **UNVERIFIED** (nobody checked it). The design stays correct for any Bluetooth keyboard host.

Android documentation states that when a hardware keyboard is attached, the on-screen keyboard does not appear. Dictation buttons and on-screen helpers vanish while PalmChord is connected, in both options.

**B** works only where the companion app runs: Android. And an app alone is not enough. **Android apps cannot read the HID reports of a bonded keyboard**: the Android Bluetooth stack (AOSP `GattService`) marks HID characteristics as restricted, readable only with the system permission `BLUETOOTH_PRIVILEGED`. The ZMK raw-HID module ([zzeneg/zmk-raw-hid](https://github.com/zzeneg/zmk-raw-hid), usage page 0xFF60) lives inside the HID service, so it is closed to Android apps too. A true Option B needs:

1. a **custom GATT service** in the firmware, separate from HID, carrying key state and timestamps (no ready ZMK module was found, so this is new Zephyr code); and
2. an Android **accessibility service** (which can filter key events through `AccessibilityService.onKeyEvent`) or an **input-method app** (IME, a custom keyboard app) to inject the decoded text.

Whether Android holds the custom GATT connection and the system HID connection to one device at the same time: **UNVERIFIED**.

**Verdict:** A clearly. B limits the device to Android with one specific app.

### 5.4 Stealth and reliability

| Concern | Option A | Option B |
|---|---|---|
| Something to keep running on the phone | Nothing; the OS HID driver does the work. | A service or IME must be installed, enabled and running. |
| App killed, phone rebooted, app updated | No effect. | No text until the app is back; raw output means nothing to other apps. |
| Pairing | Ordinary keyboard pairing; ZMK keeps bonds to several hosts (ARDUX sets `BT_MAX_CONN` 6). | Same, plus the app must find the custom service. |
| Typing lock | A firmware lock layer; works with every host. | Possible in the app, but the device still transmits every accidental press. |
| Deep sleep and wake | ZMK deep sleep; any of the seven direct-wired keys wakes it; reconnect takes a few seconds. | Same, and the app must notice the reconnect. |
| What an observer sees | A Bluetooth keyboard in the device list. | The same, plus an accessibility or IME app with broad permissions. |

For both options: the FeatherChorder author (a 7-key BLE chorder on Adafruit Bluefruit, not ZMK) reports sometimes having to "forget" and re-pair on Android after reconnects. Bond persistence, reconnect delay after sleep and key repeat on PalmChord are untested: **UNVERIFIED**.

**Verdict:** A clearly. It has no moving parts on the phone.

### 5.5 Updateability and brick-resistance

These facts hold for the hardware whatever the firmware does.

- **UF2 drag-and-drop over USB.** The nice!nano ships with the Adafruit nRF52 UF2 bootloader (v0.6.0, SoftDevice S140 6.1.1). Two presses of reset within 500 ms enter it; it appears as a USB drive; copy the `.uf2` onto it. The bootloader lives outside the application area, so a broken application can never stop the double-tap from working.
- **Double-tap reset.** The carrier has a recessed reset button (RST to GND) behind a pinhole. ZMK's `&bootloader` behaviour also restarts into the bootloader from a key binding, so updates work when the pinhole is hard to reach.
- **Bootloader protection.** Application UF2 files use family ID 0xADA52840; a bootloader self-update uses 0xd663823c. Do not update the bootloader without a reason: a bad bootloader flash is the one USB-side mistake that needs SWD to fix. Dual-bank and signed updates are off by default.
- **ZMK Studio** (a live keymap editor over USB, or over BLE with the Linux web app and native apps) edits **layers and behaviours only. Combos are "planned", not implemented.** Every PalmChord chord is a combo, so Studio cannot change the chord map; chord maps change only by reflashing. Studio also needs `CONFIG_ZMK_STUDIO=y`, the `studio-rpc-usb-uart` snippet, a physical layout, no `zmk,matrix-transform`, a `&studio_unlock` binding and more RAM; after it has been used, `.keymap` edits are ignored until "Restore Stock Settings"; deep sleep clears unsaved Studio changes. Recommendation for v1: leave Studio off.
- **Bluetooth over-the-air (OTA) update** is not native in ZMK. Issue [#3226](https://github.com/zmkfirmware/zmk/issues/3226) (open; dated 2026-03-09 in the research) describes entering the bootloader's OTA mode (GPREGRET 0xA8) through a custom `zmk,behavior-reset` with `type = <0xa8>`. It needs an Adafruit-format zip, and the Nordic DFU app's packet-receipt setting (PRN) must be 8 or less, or the bootloader runs out of memory and can brick. **Avoid OTA**: it is the only common brick path on this hardware.
- **Last resort: SWD.** SWD and SWC pads, with GND and 3.3 V, are on the **back of the nice!nano module**. Recovery needs an SWD probe (J-Link or equivalent) to rewrite the bootloader. Read-out protection (APPROTECT) stays off unless the chip's UICR is written, so SWD stays open. A socketed module can be pulled to reach the pads; on the slim, directly soldered build they face the carrier (follow-up 10.9). Decided 2026-11-28 (owner): v1 stays unchanged, so on the slim build, recovery of a damaged bootloader means desoldering the controller. New v2 requirement: bring the SWD and SWC signals out to test pads on the carrier. This needs two wires soldered from the pads on the controller's back.

B shares all of this and adds a second thing to update and break: the Android app.

**Verdict:** equal on brick-resistance (same bootloader); A has one moving part fewer.

## 6. Comparison table

| Criterion | Option A: chords on device (ZMK) | Option B: thin client + Android app |
|---|---|---|
| Latency | Resolves on the device at first key-up or the 50 ms window, then one BLE interval. Not measured. | Every key change crosses BLE first; chord timing blurred unless a custom GATT stream carries timestamps; plus text-injection delay. Not measured. |
| Battery life | Profiler 315 uA typing, 23 uA idle per host; measured 40-45 uA standby; estimate 3-8 weeks. Nothing on the phone. | Similar on the device; a phone service runs all the time (cost **UNVERIFIED**). |
| OS and glasses compatibility | Any BLE HID host. Glasses: **UNVERIFIED** for every model. | Android only. HID reports are closed to apps: needs a custom GATT service plus an accessibility-service or IME app. |
| Stealth and reliability | Nothing to keep running; firmware lock layer; deep sleep, wake on any key. | Depends on a background app; dead app = dead keyboard; extra permissions visible. |
| Updateability and brick-resistance | UF2 over USB, double-tap reset, `&bootloader` chord, SWD last resort; Studio cannot edit combos; avoid OTA. | Same device path, plus a separately updated app. |
| Room for experiments | Limited within stock combos (press-based). | Full freedom in the app. |
| Development cost | Low: configuration plus a generator script; reference configs exist. | High: new GATT service, Android app, special permissions. |

## 7. Decision

**Option A, plus a raw layer in the same firmware.**

PalmChord runs ZMK and resolves chords on the device. To the phone, glasses or laptop it is an ordinary BLE HID keyboard. Nothing runs on the phone.

The same firmware carries a second layer, **RAW**, switched on and off by a chord. On RAW each of the seven keys sends its own plain key code on press and release, with no chord logic. A phone app receives these as ordinary key events through the system HID driver and can resolve chords any way it likes. So the Option B experiments (HUD tutor, prediction, chord-on-release) get a working input stream with **no reflash and no fork**.

Why:

1. **Stealth first.** A has nothing on the phone to keep alive, to be killed, or to be noticed.
2. **Compatibility.** A works with every HID host, including glasses that may accept a keyboard. B is Android-only.
3. **The Android limit.** Apps cannot read a bonded keyboard's HID reports, so a true B needs a custom GATT service in firmware plus an accessibility-service or IME app: a lot of new code before the first letter.
4. **The raw layer gives most of B's value cheaply.** An IME or accessibility service already receives key events from a bonded keyboard, so an experiment needs only an app. What RAW cannot give is on-device timestamps; its events are still quantized by the connection interval. If an experiment shows that precise timing matters, a GATT service can be added later as a firmware module, under a new ADR.

Rejected for v1: a custom on-device chord engine (for example a port of the FeatherChorder release-triggered state machine). It would give the chord-on-release feel the prior-art survey prefers, but it is custom firmware with no upstream support. Stock combos come first; RAW lets chord-on-release be tried in an app before anyone writes firmware for it.

## 8. Sketch of the Option A firmware

Everything below is an **untested sketch**. Check every name against the ZMK documentation for your version; board names in particular have changed between ZMK releases.

### 8.1 Pin map

From `KEY_GPIO` in [`hardware/pcb/gen_pcb.py`](../hardware/pcb/gen_pcb.py), checked against the vendor nice!nano pinout image. Each key switches its GPIO to ground.

| Key | Finger | nRF52840 pin | ZMK key position |
|---|---|---|---|
| I | index | P0.24 | 0 |
| M | middle | P0.22 | 1 |
| R | ring | P0.20 | 2 |
| P | pinky | P0.17 | 3 |
| N | thumb near | P1.06 | 4 |
| C | thumb centre | P1.04 | 5 |
| F | thumb far | P0.11 | 6 |

NFC pins P0.09/P0.10 and UART pins P0.06/P0.08 stay free; P0.13 (VCC switch), P0.15 (LED) and P0.18 (reset) are not keys.

### 8.2 Key scan: direct GPIO

Seven keys, seven GPIOs, no matrix, no diodes. `zmk,kscan-gpio-direct` is interrupt-driven by default (`CONFIG_ZMK_KSCAN_DIRECT_POLLING` = n). Active low with the internal pull-up needs no resistors. `wakeup-source` lets any key wake the board from deep sleep.

```dts
/* palmchord.overlay -- UNTESTED SKETCH; check zmk.dev/docs/config/kscan */
/ {
    chosen {
        zmk,kscan = &kscan0;
    };

    kscan0: kscan {
        compatible = "zmk,kscan-gpio-direct";
        wakeup-source;
        /* defaults 5 ms / 5 ms; tune for mouse microswitches
           (FeatherChorder used 10 ms) */
        debounce-press-ms = <5>;
        debounce-release-ms = <5>;
        input-gpios
            = <&gpio0 24 (GPIO_ACTIVE_LOW | GPIO_PULL_UP)>   /* 0 I index        */
            , <&gpio0 22 (GPIO_ACTIVE_LOW | GPIO_PULL_UP)>   /* 1 M middle       */
            , <&gpio0 20 (GPIO_ACTIVE_LOW | GPIO_PULL_UP)>   /* 2 R ring         */
            , <&gpio0 17 (GPIO_ACTIVE_LOW | GPIO_PULL_UP)>   /* 3 P pinky        */
            , <&gpio1 6  (GPIO_ACTIVE_LOW | GPIO_PULL_UP)>   /* 4 N thumb near   */
            , <&gpio1 4  (GPIO_ACTIVE_LOW | GPIO_PULL_UP)>   /* 5 C thumb centre */
            , <&gpio0 11 (GPIO_ACTIVE_LOW | GPIO_PULL_UP)>   /* 6 F thumb far    */
            ;
    };
};
```

Raw `&gpio0`/`&gpio1` numbers avoid a translation step through Pro Micro "D" numbers.

### 8.3 Seven keys, 127 chords

Seven keys have 2^7 = 128 states; minus "nothing pressed", **127 chords**. In ZMK that is 120 combos (every set of two or more keys) plus 7 single keys, which are ordinary layer bindings.

Not all 127 are comfortable. The flat thumb is meant to bridge N+C or C+F ([01](01-ergonomics-and-case-design.md)), giving six thumb states (none, N, C, F, N+C, C+F); 6 x 16 finger states - 1 = **95 comfortable chords**. The other 32 need N+F without C, or all three thumb keys; whether those are possible is untested. They suit rare, deliberate system chords (lock, raw toggle, bootloader), because they are hard to press by accident.

### 8.4 Generating the chord map

120 hand-written combo blocks invite mistakes; the published c7k table, for example, puts two letters on the same chord. So the chord map is **data, and a script generates the combos**. Proposed (not yet written):

- `firmware/chords.yaml`: one line per chord, keyed by the keys pressed (for example `IMR: e`).
- `firmware/gen_combos.py`: rejects duplicate or unknown chords, warns on chords outside the comfortable 95, writes `palmchord-combos.dtsi` and a printable cheat sheet.
- Starting layout: the FeatherChorder 128-entry table (`ChordMappings.h` in [clc/chorder](https://github.com/clc/chorder), Apache-2.0), which uses the same I M R P + N C F keys; its mode chords need rework for the thumb-bridging limit. The Infogrip BAT layout is proprietary and is not copied.

```dts
/* palmchord-combos.dtsi -- GENERATED; UNTESTED SKETCH */
/* key positions: 0 I, 1 M, 2 R, 3 P, 4 N, 5 C, 6 F */
/ {
    combos {
        compatible = "zmk,combos";
        combo_IMR {
            timeout-ms = <50>;
            key-positions = <0 1 2>;
            bindings = <&kp E>;
            layers = <BASE>;   /* letter chords live on BASE only */
        };
        /* ... 119 more ... */
    };
};
```

Kconfig: `CONFIG_ZMK_COMBO_MAX_PRESSED_COMBOS` defaults to 4, enough here. `MAX_COMBOS_PER_KEY` and `MAX_KEYS_PER_COMBO` are deprecated (calculated automatically; setting them warns), though older configs (Taipo 128/10/10, ARTSEY 16/8/8) still set them. A combo may have up to 20 keys.

### 8.5 The press-based 50 ms window

ZMK combos are **press-based**, not chord-on-release (from `app/src/combo.c`):

- The first press is held back if any combo contains it (on PalmChord, every key).
- The window (`timeout-ms`, default 50 ms) runs from that first key and does not slide.
- If the only remaining candidate is fully pressed, it fires at once; otherwise ZMK waits.
- At the end of the window the last fully pressed candidate fires; if none, the keys go out as normal presses.
- **Any key release forces an immediate decision.**
- A single key that is part of any combo is delayed up to the window, or until its release.

What this means for PalmChord:

1. **All keys of a chord must land within 50 ms of the first.** A cold hand or an uneven four-finger chord may produce a smaller chord than meant. Classic chorders (SpiffChorder, FeatherChorder, BAT) register on the first *release*, which forgives uneven landing. Upstream ZMK has no such engine.
2. **Every keystroke waits**, single-key letters included, because all seven keys are in combos.
3. **A longer window moves ZMK towards release-triggered behaviour.** Since any key-up forces a decision, a long `timeout-ms` makes most chords resolve at the first release, close to the FeatherChorder rule; a chord held without release fires only at the end of the window. This is an inference from the combo rules, untested; the right value is **UNVERIFIED** and must be found on the hardware.
4. `slow-release` changes only release timing (for modifier chords). `require-prior-idle-ms` (default -1, off) should probably stay off for a pure chorder.
5. If tuning fails, the exits are chord-on-release in an app via RAW (no firmware change), or a custom ZMK behaviour later.

### 8.6 Layers: BASE, RAW, LOCK

| # | Layer | Single keys | Combos | Leave by |
|---|---|---|---|---|
| 0 | LOCK | `&none` on all keys | unlock chord only | unlock chord |
| 1 | BASE | single-key letters | generated chord map, `layers = <BASE>` | system chords |
| 2 | RAW | seven distinct key codes, press and release | exit chord only | exit chord |

```dts
/* palmchord.keymap (excerpt) -- UNTESTED SKETCH; chord choices are placeholders */
#define LOCK 0   /* layer 0: the keyboard starts locked (decided 2026-11-28) */
#define BASE 1
#define RAW  2

/ {
    keymap {
        compatible = "zmk,keymap";
        /* the layer order below sets the numbers above: LOCK first */
        lock_layer { bindings = <&none &none &none &none &none &none &none>; };
        base_layer { bindings = < /* I M R P N C F single-key letters */ >; };
        raw_layer  { bindings = < /* seven distinct key codes */ >; };
    };

    combos {
        compatible = "zmk,combos";
        to_raw   { key-positions = <0 3 4 6>; bindings = <&to RAW>;  layers = <BASE>; };
        to_lock  { key-positions = <1 2 4 6>; bindings = <&to LOCK>; layers = <BASE>; };
        raw_exit { key-positions = <4 6>;     bindings = <&to BASE>; layers = <RAW>;  };
        unlock   { key-positions = <0 3 4 6>; bindings = <&to BASE>; layers = <LOCK>; };
    };
};
```

- **RAW has no chord logic except its exit chord.** Keys in that combo are still held back by the window on RAW. Use as few keys as possible (two thumb keys in the sketch) so the other five pass straight through, and make the app tolerate the delay on those two. **The exit chord is open on purpose** (owner, 2026-11-28): it is decided with the first firmware build, when the timing can be felt. The earlier default, two thumb keys together, stays as the candidate.
- **The seven RAW key codes are open.** They must be distinct, must not type text into an ordinary app, and must reach Android as separate key events. Candidates such as F13-F19 are untested on Android: **UNVERIFIED**.
- **LOCK** makes the device inert in a pocket and is meant to engage automatically after idle. **No ZMK mechanism for "change layer after idle" was identified in the research: UNVERIFIED.**
- **Layer state lives in RAM.** Deep sleep clears RAM, so after a wake the device restarts on layer 0 (an inference, untested). Decided 2026-11-28 (owner): the keyboard starts locked, because stealth comes first. LOCK is layer 0, so every start and every wake is locked: more stealth, a little less speed, because each wake needs the unlock chord (follow-up 10.6).

### 8.7 Sleep and power settings

```ini
# palmchord.conf -- UNTESTED SKETCH; defaults as read in ZMK app/Kconfig, Nov 2026
CONFIG_ZMK_SLEEP=y                     # default n: deep sleep must be switched on
CONFIG_ZMK_IDLE_TIMEOUT=30000          # default 30 s
CONFIG_ZMK_IDLE_SLEEP_TIMEOUT=900000   # default 15 min; ARDUX 900000, Taipo 1800000
# CONFIG_ZMK_PM_SOFT_OFF is a separate feature (default n), not needed for v1
# CONFIG_ZMK_STUDIO stays off in v1 (see 5.5)
```

- Deep sleep drops BLE and clears RAM; reconnect takes a few seconds after the waking press. Whether the waking press is also typed: **UNVERIFIED**.
- Standby dominates on 110 mAh, so a timeout shorter than 15 minutes is probably right; trade it against reconnect delay in use.
- Battery level: `zmk,battery-nrf-vddh` (the board has no divider).
- DC-DC (`CONFIG_BOARD_ENABLE_DCDC_HV`) gave small measured differences in issue #2990, and the nice_nano 2.0.0 defconfig as read does not set it. Measure before changing.
- `ZMK_EXT_POWER` (default y) switches the VCC rail through P0.13. Check whether the carrier uses VCC at all ([02](02-electrical-design-and-bom.md)) before changing it.
- Taipo raises radio power (`CONFIG_BT_CTLR_TX_PWR_PLUS_8=y`); a pocket and a body weaken the signal, so it may help. Battery cost: **UNVERIFIED**.

### 8.8 System chords

- `&bootloader` on one of the awkward chords, so an update never needs the pinhole. An accidental trigger only stops typing until reset.
- Bluetooth profile-select and clear-bond chords, to move between phone, laptop and a test host. The exact behaviour names were outside the research: check the ZMK Bluetooth behaviour docs (**UNVERIFIED** here).
- Each bonded host costs about 23 uA idle in the profiler: bond only hosts in use.

### 8.9 Reference projects

None is a 7-key, one-handed, SpiffChorder-layout ZMK build; PalmChord would be the first.

- [arduxio/zmk-ardux](https://github.com/arduxio/zmk-ardux): maintained ARTSEY/ARDUX chording config on stock combos, with a one-handed "bluehand" shield. `MAX_COMBOS_PER_KEY` 16, `MAX_KEYS_PER_COMBO` 8, `MAX_PRESSED_COMBOS` 8, `BT_MAX_CONN` 6, sleep on at 900000 ms. ([artseyio/zmk-artsey](https://github.com/artseyio/zmk-artsey) is archived.)
- [dlip/zmk-taipo](https://github.com/dlip/zmk-taipo): Taipo chorder on stock combos; macros in `taipo.dtsi`, a `COMBO_TIMEOUT` setting, nice!nano-class `cradio.conf`. Background: [Hybrid keyboard chording with ZMK](https://dlip.github.io/posts/hybrid-keyboard-chording-with-zmk/). The prior-art survey also lists [hunner/zmk-taipo](https://github.com/hunner/zmk-taipo).
- [matoi/zmk-chord-input-system](https://github.com/matoi/zmk-chord-input-system): its own hold-tap and combo engine with opt-in raw HID sync ([matoi/chordis-bridge](https://github.com/matoi/chordis-bridge)): the nearest example of custom chord logic in ZMK.
- [ljongkind/cripchorder](https://github.com/ljongkind/cripchorder): 8-key one-handed BLE chorder, ZMK, nice!nano v2: BOM, power and pairing lessons.
- [ursg/zmk-behaviour-penti](https://github.com/ursg/zmk-behaviour-penti): a ZMK chord behaviour for a 5-key chorder (MIT).
- [clc/chorder](https://github.com/clc/chorder): FeatherChorder (not ZMK): the release-triggered state machine and the 128-entry 7-key table.

## 9. Consequences

**Positive.** PalmChord works as a plain Bluetooth keyboard with any phone, laptop or glasses that accepts one. Lock and sleep live in the firmware. The firmware is ZMK configuration plus a generator script, updated by a UF2 copy. Option B experiments can start any time with only an app.

**Negative.** Chord timing is ZMK's press-based window, not the classic release rule, and may feel less forgiving until tuned; true on-device chord-on-release means custom firmware. Every chord-map change is a reflash. RAW events are quantized by the BLE interval, so timing-critical experiments still need a GATT service later. Firmware cannot fix the biggest stealth risk, switch noise ([01](01-ergonomics-and-case-design.md), [02](02-electrical-design-and-bom.md)).

**Risks.** Glasses compatibility (**UNVERIFIED**); reconnect after sleep and bond persistence on Android (untested); battery life is an estimate; some ZMK details (board names, Studio scope, OTA status) may be out of date by build time.

## 10. Follow-up work

1. Build a first ZMK config: nice!nano v2 shield, the kscan overlay (8.2), three layers, sleep settings. Use the standard ZMK build process for the current release (not covered by the research; see zmk.dev). Flash by UF2 and confirm all seven keys. The first pairing test: pair with an Android phone that drives Brilliant Labs Halo (decided 2026-11-28; 5.3). Choose the RAW exit chord with this build, when the timing can be felt (open on purpose; 8.6).
2. Write `firmware/chords.yaml` and `firmware/gen_combos.py` (8.4), starting from the FeatherChorder table adapted to the 95 comfortable chords.
3. Tune `timeout-ms` and debounce on the real switches and case; record the values and why.
4. Choose the seven RAW key codes and test them on Android, macOS, Windows, Linux and any glasses that host a keyboard.
5. Find or build an idle-to-lock mechanism, or decide that deep sleep plus a lock chord is enough.
6. Wake into LOCK or BASE. Decided 2026-11-28 (owner): the keyboard starts locked; LOCK is layer 0 (8.6).
7. Measure power on a genuine board in the real build: standby, deep sleep, typing; DC-DC on and off; shorter sleep timeouts.
8. Reconnect test: sleep, wake, out of range, 100 cycles per target phone and glasses; note whether the waking press is typed.
9. SWD on the slim build. Decided 2026-11-28 (owner): v1 is unchanged, so "desolder to unbrick" applies. New v2 requirement: bring the two SWD signals out to test pads on the carrier, with two wires soldered from the pads on the controller's back (5.5). The current carrier uses only the 2 x 12 header pins, and the SWD pads are on the module's back.
10. Only if experiments need it: a custom GATT service for timestamped key state (new ADR), and an Android IME or accessibility-service tutor reading RAW.
11. Just before building, re-check Studio's combo support, OTA status in #3226, board names and Kconfig defaults.

## 11. Sources

Read during the research, November 2026.

- nice!nano: <https://nicekeyboards.com/docs/nice-nano/>, <https://nicekeyboards.com/docs/nice-nano/pinout-schematic>; bootloader: <https://github.com/adafruit/Adafruit_nRF52_Bootloader>
- ZMK docs: <https://zmk.dev/docs/config/kscan>, <https://zmk.dev/docs/keymaps/combos>, <https://zmk.dev/docs/config/combos>, <https://zmk.dev/docs/features/studio>, <https://zmk.dev/docs/keymaps/behaviors/reset>
- ZMK source (main branch, <https://github.com/zmkfirmware/zmk>): `app/Kconfig`, `app/src/combo.c`, `docs/src/data/power.js`; issues [#2990](https://github.com/zmkfirmware/zmk/issues/2990) (closed 2025-07-21) and [#3226](https://github.com/zmkfirmware/zmk/issues/3226)
- Android: AOSP `GattService.java` (mirror <https://github.com/Evervolv/android_packages_modules_Bluetooth>), <https://developer.android.com/reference/android/accessibilityservice/AccessibilityService>, <https://developer.android.com/develop/ui/views/touch-and-input/keyboard-input/visibility>
- Raw HID: <https://github.com/zzeneg/zmk-raw-hid>, <https://github.com/hrmt-lab/zmk-rawhid-app>
- Prior art and glasses: <https://github.com/clc/chorder>, <https://github.com/mikeysklar/c7k>, <https://www.tapwithus.com/>, <https://github.com/even-realities/EvenDemoApp>, and the projects in 8.9
