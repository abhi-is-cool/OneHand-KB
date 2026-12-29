DEVICE_NAME = "OneHand KB"      # name shown in the phone's Bluetooth list
PLATFORM = "ios"            # "android" or "ios" (iPhone and iPad)

# Quick phrases: press *, then a digit to preview, then the same digit to type.
PHRASES = {
    "1": "Yes",
    "2": "No",
    "3": "Thank you",
    "4": "Please call me.",
    "5": "I need help, please.",
    "6": "I am typing with one hand, please give me a moment.",
    "7": "I am on my way.",
    "8": "Can we talk later?",
    "9": "I am okay.",
    "0": "I love you.",
}

# --- Touch filtering (milliseconds) -----------------------------------------
ACCEPT_MS = 40          # hold a key this long before it counts. Tremor: try 100-250
RELEASE_MS = 60         # a key must be up this long before it can be pressed again
REPEAT_DELAY_MS = 900   # hold Delete/arrows this long to repeat. 0 = never repeat
REPEAT_EVERY_MS = 180

# --- Joystick pointer --------------------------------------------------------
POINTER_SPEED = 500     # counts per second at full tilt
DEADZONE = 0.15         # ignore this much tilt around the centre (0 to 1)
SCROLL_SPEED = 8        # wheel steps per second at full tilt
JOY_X_ENABLED = False   # TEMPORARY: this joystick's VRX output is dead (stuck at 0 V). Set True after replacing it.
SWAP_XY = False         
INVERT_X = False
INVERT_Y = True         # set from the bench test: pushing the stick away raised the reading

# Sideways wraparound (only used while JOY_X_ENABLED = False). SCROLL then cycles
# up/down -> HORZ (stick away = right, toward = left) -> scroll. Passing an edge jumps
# the pointer to the other edge. The phone cannot wrap by itself, so the board estimates
# the position: WRAP_COUNTS is the screen width in movement counts. In HORZ mode the
# LCD shows the estimate; if the wrap comes too early raise it, too late lower it.
WRAP_COUNTS = 600
WRAP_SLAM_REPORTS = 40  # how hard the pointer is pushed against an edge to resync

CLICK_SOUND = True

# --- Pins (Freenove ESP32-S3 WROOM: the board with two USB-C ports) --------
# Wired as in Freenove's ESP32-S3 tutorial where possible. Pins to leave empty on
# this board: 0, 3, 45, 46 (boot straps), 19, 20 (second USB port), 43, 44
# (serial), 35, 36, 37 (PSRAM), 48 (on-board RGB LED), 2 (on-board LED).
ROW_PINS = (14, 13, 12, 11)     # same keypad wiring as Freenove ESP32-S3 chapter 22
COL_PINS = (10, 9, 8, 18)
BUZZER_PIN = 16                 # through the S8050 transistor, never directly
JOY_X_PIN = 6                   # joystick must be on ADC1 pins (GPIO 1-10);
JOY_Y_PIN = 7                   # ADC2 (GPIO 11-20) is shared with the radio
JOY_SW_PIN = 15
LCD_SDA_PIN = 47
LCD_SCL_PIN = 21
TAP_PIN = 42
SCROLL_PIN = 41
DRAG_PIN = 40

# For the older Freenove ESP32-WROVER (micro-USB) board use instead:
# ROW_PINS = (14, 27, 26, 25); COL_PINS = (13, 21, 22, 23); BUZZER_PIN = 18
# JOY_X_PIN = 36; JOY_Y_PIN = 39; JOY_SW_PIN = 19; LCD_SDA_PIN = 32
# LCD_SCL_PIN = 33; TAP_PIN = 4; SCROLL_PIN = 5; DRAG_PIN = 15
