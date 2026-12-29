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
SWAP_XY = False         
INVERT_X = False
INVERT_Y = False

CLICK_SOUND = True

# --- Pins (Freenove ESP32-WROVER) --------------------------------------------
# GPIO 6-11 (flash) and 16-17 (PSRAM) must not be used on this board.
ROW_PINS = (14, 27, 26, 25)     # same keypad wiring as Freenove chapter 22
COL_PINS = (13, 21, 22, 23)
BUZZER_PIN = 18                 # through the S8050 transistor, never directly
JOY_X_PIN = 36
JOY_Y_PIN = 39
JOY_SW_PIN = 19
LCD_SDA_PIN = 32
LCD_SCL_PIN = 33
TAP_PIN = 4
SCROLL_PIN = 5
DRAG_PIN = 15
