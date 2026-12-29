# OneHand KB: assembly guide for the Freenove ESP32-S3 WROOM

This guide is for the board that is actually on the bench: a **Freenove ESP32-S3 WROOM**
(8 MB flash, 8 MB PSRAM, **two USB-C ports**, "ESP32-S3 WROOM" printed next to the module).
The wiring table in the README is for Freenove's older ESP32-WROVER board, which has a
micro-USB port and different pin numbers. Do not mix the two. Every pin number below
matches the `# --- Pins` block in [config.py](config.py).

## Already done on this board (29 Dec 2026)

- MicroPython v1.26.0, build `ESP32_GENERIC_S3-SPIRAM_OCT`, flashed and verified. The file is
  in [firmware/](firmware/).
- All seven program files uploaded with the ESP32-S3 pin map.
- Checked from a Mac: the board advertises as **OneHand KB** with the Bluetooth keyboard
  service. With nothing wired it prints `LCD not found` and waits for a phone to pair.

So you can go straight to wiring. Section 5 explains how to redo the firmware if it is ever needed.

## 1. Parts and tools

From the Freenove Ultimate Starter Kit for ESP32-S3:

- ESP32-S3 WROOM board, its GPIO extension board, the breadboard, the USB-C cable
- 4x4 membrane keypad
- Joystick module with pins marked GND, +5V, VRX, VRY, SW
- I2C LCD1602 (16x2 screen with the PCF8574 backpack on the back)
- 3 push buttons, 1 active buzzer, 1 S8050 NPN transistor, 1 resistor of 1 kΩ
- Male-to-male jumpers for the breadboard, female-to-male jumpers for the joystick and LCD

Not in the kit: a non-slip mat or hook-and-loop tape, and a USB power source for everyday use.

Software: Thonny (already installed in the Mac's `~/Applications` folder). No serial driver is
needed on macOS; the board's CH343 chip is supported natively. On Windows install the driver from
the `CH343` folder of Freenove's repo.

## 2. Rules for this board

**USB.** The ESP32-S3 has two USB-C ports and either one powers it. For the computer, keep
using the one used so far: it appears on the Mac as `/dev/cu.usbmodem…` (this board:
`/dev/cu.usbmodem5D2F0845351`). A USB-C to USB-C cable works. If Thonny ever shows no port,
try the other connector.

**Pins to leave empty.** They are marked in red on the diagrams.

| Pins | Why |
|---|---|
| 0, 3, 45, 46 | boot-mode straps |
| 19, 20 | second USB port |
| 43, 44 (TX, RX) | serial link to the computer |
| 35, 36, 37 | PSRAM |
| 48 | on-board RGB LED |
| 2 | on-board LED, would distort an analog reading |

**Analog inputs.** The joystick must be on ADC1 pins (GPIO 1 to 10). ADC2 (GPIO 11 to 20) is
shared with the radio and can fail while Bluetooth is on.

**Power.** The joystick runs on 3.3V. The LCD and buzzer run on 5V. Unplug USB while wiring.

**Camera.** If the camera ribbon is attached, unplug it. The keypad and joystick use camera pins.

## 3. Wiring

### Step 1: board and power rails

![Step 1](docs/images/wiring-01-board-rails.png)

1. Plug the ESP32-S3 into the GPIO extension board.
2. Push the extension board fully down across the breadboard's centre channel at one end.
3. The extension board has two small white tabs, marked EXT-3.3V and GND at one end and
   5V and GND at the other. The pins under those tabs drop straight into the power rail rows
   beside them, so no jumpers are needed. The pin tops you can see are not sockets; nothing
   plugs into them.
4. Check the colours: each power pin should sit in the rail row beside a red line and each
   GND pin in the row beside a blue line. From now on one edge's rail pair is 3.3V and GND
   and the other edge's pair is 5V and GND.

If your breadboard's rail rows do not line up with the tabs, run jumpers from the free holes
beside the board's 3.3V, 5V and GND pins to the rails instead.

How it looks on the board. A and B are zoomed in on the right:

![Step 1 rails](docs/images/step1-rails.png)

### Step 2: keypad

![Step 2](docs/images/wiring-02-keypad.png)

These are exactly the pins Freenove's ESP32-S3 chapter 22 uses, so their picture applies as is.
Hold the keypad face up with the ribbon toward you. Plug the ribbon connector into a free
breadboard row so each pin has its own strip, then run one jumper per pin.

| Ribbon pin, left to right | GPIO | Role |
|---|---|---|
| 1st (Freenove pin 8) | 14 | row 1: 1 2 3 A |
| 2nd (pin 7) | 13 | row 2: 4 5 6 B |
| 3rd (pin 6) | 12 | row 3: 7 8 9 C |
| 4th (pin 5) | 11 | row 4: * 0 # D |
| 5th (pin 4) | 10 | column 1: 1 4 7 * |
| 6th (pin 3) | 9 | column 2: 2 5 8 0 |
| 7th (pin 2) | 8 | column 3: 3 6 9 # |
| 8th (pin 1) | 18 | column 4: A B C D |

![Keypad photo](docs/images/freenove/keypad-photo.png)

### Step 3: joystick

![Step 3](docs/images/wiring-03-joystick.png)

Use female-to-male jumpers onto the module's pins. Freenove's chapter 13 picture shows the
physical setup, but this project uses different GPIOs (their 14, 13, 12 are taken by the keypad).

| Joystick pin | Goes to |
|---|---|
| GND | GND rail |
| +5V | **3.3V rail, never 5V** |
| VRX | GPIO 6 |
| VRY | GPIO 7 |
| SW | GPIO 15 |

![Joystick photo](docs/images/freenove/joystick-photo.png)

### Step 4: LCD

![Step 4](docs/images/wiring-04-lcd.png)

Female-to-male jumpers again. Power is 5V, as in Freenove's chapter 20. The data pins differ
from that chapter.

| LCD pin | Goes to |
|---|---|
| GND | GND rail |
| VCC | 5V rail |
| SDA | GPIO 47 |
| SCL | GPIO 21 |

![LCD photo](docs/images/freenove/lcd-photo.png)

### Step 5: TAP, SCROLL and DRAG buttons

![Step 5](docs/images/wiring-05-buttons.png)

Push each button across the centre channel. Wire two diagonally opposite legs, one to the GPIO
and one to the GND rail. No resistors are needed; the firmware turns on internal pull-ups.

| Button | GPIO |
|---|---|
| TAP | 42 |
| SCROLL | 41 |
| DRAG | 40 |

### Step 6: buzzer

![Step 6](docs/images/wiring-06-buzzer.png)

The GPIO cannot drive the buzzer directly, so it switches the S8050 as in Freenove's chapter 7
(their picture uses GPIO 14; this project uses GPIO 16). Hold the transistor with its flat face
toward you: the legs are emitter, base, collector from left to right. The buzzer's positive leg is
the longer one, or the one under the + mark.

| From | To |
|---|---|
| GPIO 16 | one end of the 1 kΩ resistor |
| other end of the resistor | S8050 base (middle leg) |
| S8050 emitter (left leg) | GND rail |
| S8050 collector (right leg) | buzzer negative leg |
| buzzer positive leg | 5V rail |

![Buzzer photo](docs/images/freenove/buzzer-photo.png)

### Complete wiring

![Overview](docs/images/wiring-overview.png)

Check every pin against this list before plugging in USB.

| GPIO | Connected to |
|---|---|
| 6, 7, 15 | joystick VRX, VRY, SW |
| 8, 9, 10, 18 | keypad columns 3, 2, 1, 4 |
| 11, 12, 13, 14 | keypad rows 4, 3, 2, 1 |
| 16 | buzzer, through the resistor and transistor |
| 21, 47 | LCD SCL, SDA |
| 40, 41, 42 | DRAG, SCROLL, TAP buttons |
| 3.3V rail | joystick |
| 5V rail | LCD, buzzer |

For reference, Freenove's pinout for this board: [docs/images/freenove/esp32-s3-pinout.png](docs/images/freenove/esp32-s3-pinout.png).

## 4. Settings

Open [config.py](config.py) in Thonny or any editor.

- `PLATFORM`: `"ios"` for iPhone and iPad, `"android"` otherwise.
- `PHRASES`: the ten quick phrases. Keep each short enough to read on a 16-character screen.
- Everything else can wait until the user has tried it (see Troubleshooting).

After editing, upload the file again (section 5) and press the board's RST button.

## 5. Firmware and upload

This was already done once. To redo it, or to upload an edited file:

**With Thonny**

1. Thonny, Settings (Preferences on older versions), Interpreter. Choose *MicroPython (ESP32)*
   and the `usbmodem` port.
2. Only if the firmware itself must be reinstalled: click *Install or update MicroPython
   (esptool)*, pick the same port, choose the local file
   `firmware/ESP32_GENERIC_S3-SPIRAM_OCT-20250809-v1.26.0.bin`, tick *Erase flash*, Install.
   If it will not start, hold the board's BOOT button while clicking Install.
3. In Thonny's files pane open this folder, select the seven `.py` files, right-click,
   *Upload to /*. Do not upload a folder.
4. If Thonny cannot get a prompt because the program is running, press Stop first. Press RST on
   the board to start the program again.

**From the terminal** (same result, no Thonny):

```
python3 -m venv ~/.venvs/esp && ~/.venvs/esp/bin/pip install esptool mpremote
PORT=/dev/cu.usbmodem5D2F0845351
~/.venvs/esp/bin/esptool --chip esp32s3 --port $PORT erase-flash
~/.venvs/esp/bin/esptool --chip esp32s3 --port $PORT --baud 460800 write-flash -z 0x0 firmware/ESP32_GENERIC_S3-SPIRAM_OCT-20250809-v1.26.0.bin
~/.venvs/esp/bin/mpremote connect $PORT cp config.py keymap.py keyboard_logic.py filters.py ble_hid.py lcd.py main.py :
~/.venvs/esp/bin/mpremote connect $PORT reset
```

Do not use the classic `ESP32_GENERIC-SPIRAM` firmware named in the README. It is for the
older board and will not boot on the S3.

## 6. Pair the phone

1. Power the board. The screen shows `Starting... Let go of stick` while it reads the stick's
   resting position, then `Bluetooth: pair`. Keep your hand off the stick during startup.
2. On the phone, open Bluetooth settings and choose **OneHand KB**. No passcode is asked.
3. Leave the board powered for a few seconds after pairing so the bond is saved to flash.
4. iPhone: turn on *Settings, Accessibility, Touch, AssistiveTouch*, or the pointer never
   appears. iPad and Android show the pointer by themselves.
5. On every phone, set the hardware keyboard layout to **US English**, or symbols will be wrong.

To pair a different phone later: hold DRAG while pressing RST until the screen says
`Pairing erased`, then remove OneHand KB from the old phone's Bluetooth list.

## 7. Test in stages

Wire one part, test it, then add the next. These checks come from what the code actually does.

| Stage | Wired | It passes when |
|---|---|---|
| 1 | Board only | Thonny's shell prints `LCD not found` and the phone pairs. Any key would give a long beep, which is normal. |
| 2 | Keypad | Press D once to enter 123 mode. Each digit key types its own digit, A types a full stop, # a dash, B deletes, C is Enter. Press *, 1, 1 and the phrase "Yes" appears. That exercises all 16 keys. |
| 3 | LCD | Shows `Bluetooth: pair` before pairing and `ABC` with a hint line after. |
| 4 | Joystick and buttons | Pointer moves the way you push. TAP clicks. SCROLL shows `SCRL` at the top right and the stick scrolls. DRAG shows `DRAG` and holds the finger down. |
| 5 | Buzzer | Short beep on each accepted key. Long beep before pairing, or on a key that does nothing. |
| 6 | Everything | Unplug and replug USB. The phone reconnects by itself. |
| 7 | With the user | They send a message alone. Then tune the settings below. |

Joystick quick check without the phone: press Stop in Thonny, then run this in the shell.
Expect roughly 1500 to 2500 with the stick at rest and 0 to 4095 at the extremes.

```python
from machine import ADC, Pin
x = ADC(Pin(6), atten=ADC.ATTN_11DB); y = ADC(Pin(7), atten=ADC.ATTN_11DB)
for _ in range(5): print(x.read_u16() >> 4, y.read_u16() >> 4)
```

## 8. Troubleshooting

| Symptom | Cause and fix |
|---|---|
| No `usbmodem` port on the Mac | Try the board's other USB-C connector, and a cable known to carry data. |
| Pressing 2 types 4 and 3 types 7 | Rows and columns are swapped. Exchange the four row jumpers with the four column jumpers. |
| Pressing 1 types D | The ribbon is reversed end for end. |
| Board restarts every few seconds | The program resets a few seconds after any error. Read the traceback in Thonny's shell. |
| `Pairing erased` on every boot | The DRAG wire or GPIO 40 is shorted to GND. |
| Screen blank or all blocks | Turn the contrast screw on the backpack. |
| `LCD not found` with the LCD wired | VCC must be on 5V. Check SDA on 47 and SCL on 21, not swapped. |
| Pointer drifts at rest | Hands off the stick at power-on. Raise `DEADZONE`. Confirm the joystick is on 3.3V. With no joystick wired, drift is expected. |
| Pointer goes the wrong way | `SWAP_XY`, `INVERT_X`, `INVERT_Y` in config.py. |
| Extra letters from tremor | Raise `ACCEPT_MS` to somewhere in 100 to 250. |
| Presses are missed | Lower `ACCEPT_MS`. |
| Delete runs away | Raise `REPEAT_DELAY_MS`, or set it to 0. |
| Pointer too fast or slow | `POINTER_SPEED`. |
| Pairs but nothing types | Erase the pairing on the board and forget the device on the phone, then pair again. |
| Thonny says the device is busy | Press Stop to interrupt the running program, then try again. |

## 9. Final placement and safety

Stick the keypad, joystick, LCD and breadboard to the mat so nothing moves without a second
hand. Place it all on the user's right, the side of the working hand, where a stroke that
weakened the left side is least likely to affect attention or sight. Picture stickers on the keys help if reading is affected.
Pairing has no passcode, so confirm the user's own phone is the one connected before any
password is typed. Do not rely on this as the only way to call for help.

## Image credits

The step diagrams in `docs/images/` were drawn for this project; the step 1 rail picture is built on Freenove's bench picture. The photos and the pinout in
`docs/images/freenove/` come from Freenove's
[Freenove_Ultimate_Starter_Kit_for_ESP32_S3](https://github.com/Freenove/Freenove_Ultimate_Starter_Kit_for_ESP32_S3)
repository, licensed CC BY-NC-SA 3.0. Their pin numbers differ from this project where noted.
