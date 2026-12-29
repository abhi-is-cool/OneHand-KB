# OneHand Keyboard

A Bluetooth keyboard and pointer for a phone or tablet, used entirely with the
right hand. Built only from the Freenove Ultimate Starter Kit for ESP32-S3 and
written in MicroPython, uploaded with Thonny. The phone needs no app.

Step-by-step build instructions with wiring diagrams: [ASSEMBLY.md](ASSEMBLY.md),
also as a printable [ASSEMBLY.pdf](ASSEMBLY.pdf).

## Design

| Need | What the design does |
|---|---|
| Only one hand works | No action ever needs two keys at once |
| Reaching is tiring | 16 keys and a joystick, all within one hand's reach |
| Hands may shake or brush keys | A key must be held briefly, and only one counts at a time |
| Timing is hard | Letters take two presses with no time limit between them |
| Swiping is hard | The joystick moves a pointer; Scroll and Drag are on/off buttons |
| Typing is slow | Ten quick phrases, previewed before they are typed |

A stroke that weakens the left side can also reduce attention or sight on the
left, and sometimes affects reading or language. If that applies, place the
device and phone to the user's right, keep phrases short, and add picture
stickers to the keys. Try the layout with them early, check placement with
their therapist, and change it to suit them.

## Kit Contents

ESP32-S3 WROOM board and its GPIO extension board, 4x4 keypad, joystick,
LCD1602 (I2C), 3 push buttons, active buzzer, S8050 transistor, 1 kΩ resistor,
breadboard, jumper wires, USB-C cable. The LCD and buzzer are optional, but
learning the letters without the LCD is hard. You also need a non-slip mat or
hook-and-loop tape, so the device stays put without a second hand holding it.

## Wiring

Unplug USB while wiring. Pin numbers are the labels printed on the GPIO
extension board. Diagrams for every step are in [ASSEMBLY.md](ASSEMBLY.md).

| Part | Pin on part | ESP32-S3 |
|---|---|---|
| Keypad | rows 1-4 | GPIO 14, 13, 12, 11 |
| | columns 1-4 | GPIO 10, 9, 8, 18 |
| Joystick | VCC | **3.3V, not 5V** (5V can damage the ESP32) |
| | GND | GND |
| | X, Y | GPIO 6, 7 |
| | switch (SW / Z) | GPIO 15 |
| LCD | VCC, GND | 5V, GND, as in Freenove chapter 20 |
| | SDA, SCL | GPIO 47, 21 (not the chapter's pins) |
| TAP button | one side / other side | GPIO 42 / GND |
| SCROLL button | one side / other side | GPIO 41 / GND |
| DRAG button | one side / other side | GPIO 40 / GND |
| Buzzer | through the S8050, as in chapter 7 | base resistor to GPIO 16 |

The keypad wiring is the same as Freenove chapter 22. The buttons need no
resistors. Leave these pins empty: 0, 3, 45 and 46 (boot straps), 19 and 20
(second USB port), 43 and 44 (serial), 35 to 37 (PSRAM), 48 and 2 (on-board
LEDs). Keep the joystick on GPIO 1 to 10 (ADC1); the other analog pins are
shared with the radio.

**Older Freenove ESP32-WROVER board** (micro-USB): its pin set is in a comment
at the end of `config.py`. Swap it in, and flash the `ESP32_GENERIC-SPIRAM`
firmware from Freenove's ESP32 repository instead of the S3 file below.

## Thonny

1. Connect the board to the computer with its USB-C cable. On macOS no driver
   is needed; on Windows install the CH343 driver from the `CH343` folder of
   [Freenove's repository](https://github.com/Freenove/Freenove_Ultimate_Starter_Kit_for_ESP32_S3).
2. In Thonny, choose *Tools > Options > Interpreter > MicroPython (ESP32)*
   (on macOS: *Thonny > Settings*) and install the firmware, with "Erase flash"
   ticked. Use `ESP32_GENERIC_S3-SPIRAM_OCT-20250809-v1.26.0.bin`, included in
   this repository's `firmware/` folder and in Freenove's `Python/Python_Firmware`
   folder.
3. Edit `config.py`: set `PLATFORM` to `"android"` or `"ios"`, and write the
   user's own phrases.
4. Upload every `.py` file in this repository to the top level of the board
   (select them, right-click > *Upload to /*).
5. Press the board's RST button. The LCD shows `Bluetooth: pair`.
6. On the phone, open Bluetooth settings, choose **OneHand KB** and accept.
7. On the phone:
   - **iPhone:** turn on *Settings > Accessibility > Touch > AssistiveTouch*.
     The pointer does not appear without it.
   - **iPad and Android:** the pointer appears by itself.
   - Set the hardware keyboard layout to **US English**, or symbols will be wrong.

**To pair a different phone** (a helper should do this): hold DRAG while pressing
RST until the LCD says `Pairing erased`. Then remove "OneHand KB" from the old
phone's Bluetooth list.

## Usage

**Letters.** Press the group, then the number shown on the screen. For "h",
press `4`, see `1g 2h 3i`, press `2`.

| 1 `. , ? ! ' - @ /` | 2 `abc` | 3 `def` | **A** Capital: once = next letter, twice = lock |
|---|---|---|---|
| **4** `ghi` | **5** `jkl` | **6** `mno` | **B** Delete (hold to repeat) |
| **7** `pqrs` | **8** `tuv` | **9** `wxyz` | **C** Enter |
| **\*** Phrases / cancel | **0** Space | **#** more symbols | **D** Change mode |

`D` steps through three modes:

- **ABC**: letters, as above.
- **123**: each number key types its number. `A` is a full stop, `#` is a dash.
- **NAV**: `2 4 6 8` arrows, `5` Enter, `7`/`9` previous/next item, `0` space,
  `1` home, `3` switch app, `B` back, `A`/`C` volume, `#` play/pause.

**Phrases.** Press `*`, then a digit to preview it, then the same digit to type it.

**Pointer.** The joystick moves it. TAP, or pressing the stick, is a finger tap;
hold it for a long press. SCROLL switches the stick between moving and scrolling.
DRAG holds the finger down until you press DRAG or TAP again, for swiping.

A short beep means accepted. A long beep means that key does nothing right now,
or the phone is not connected.

## Build Cycle

| Stage | Wire up | It works when |
|---|---|---|
| 1 | ESP32 only | Thonny's shell says "LCD not found", and the phone can pair |
| 2 | Keypad | Letters appear in a notes app |
| 3 | LCD | The screen shows the choices |
| 4 | Joystick, buttons | Pointer moves the right way, taps, scrolls and drags |
| 5 | Buzzer | Short and long beeps |
| 6 | Everything | Phone reconnects by itself after the ESP32 is unplugged |
| 7 | With the user | They can send a message alone; adjust `config.py` |

With no joystick wired, the pointer may drift. That is expected until stage 4.

## Config

| Problem | Change |
|---|---|
| Extra letters from tremor | Raise `ACCEPT_MS` to 100-250 |
| Presses are missed | Lower `ACCEPT_MS` |
| Delete runs away | Raise `REPEAT_DELAY_MS`, or set it to 0 |
| Pointer too fast or slow | `POINTER_SPEED` |
| Pointer drifts at rest | Raise `DEADZONE`; do not touch the stick at power-on |
| Pointer goes the wrong way | `SWAP_XY`, `INVERT_X`, `INVERT_Y` |
| LCD is blank or shows blocks | Turn the small contrast screw on its back |
| Phone pairs but nothing types | Erase the pairing and remove the device on the phone |

## Problems

- Home, Back and app-switch codes vary between phones, so test them. On an
  iPhone the AssistiveTouch menu is a dependable alternative.
- While a hardware keyboard is connected, the phone may hide its on-screen one.
- Pairing uses no passcode. While the screen says `Bluetooth: pair`, someone
  nearby could connect. Check that the user's own phone is the one connected
  before typing a password.
- Do not use this as the only way to call for emergency help.

## Files

| File | Job |
|---|---|
| `config.py` | Settings, phrases and pins |
| `main.py` | Reads the hardware and runs everything |
| `keyboard_logic.py` | Letter groups, modes, phrases |
| `keymap.py` | Key codes for each character and action |
| `filters.py` | Tremor filtering and joystick response |
| `ble_hid.py` | Bluetooth keyboard and mouse |
| `lcd.py` | Screen |
| `ASSEMBLY.md`, `ASSEMBLY.pdf` | Illustrated build guide |
| `docs/images/` | Wiring diagrams, plus Freenove's reference pictures (CC BY-NC-SA 3.0) |
| `firmware/` | MicroPython build for the ESP32-S3 |
