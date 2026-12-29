# USB HID key codes (US keyboard layout).
SHIFT = 0x02
ALT = 0x04
GUI = 0x08      # Command on Apple devices

ENTER = 0x28
BACKSPACE = 0x2A
TAB = 0x2B
RIGHT, LEFT, DOWN, UP = 0x4F, 0x50, 0x51, 0x52

_PLAIN = {" ": 0x2C, "-": 0x2D, "=": 0x2E, "[": 0x2F, "]": 0x30, "\\": 0x31,
          ";": 0x33, "'": 0x34, "`": 0x35, ",": 0x36, ".": 0x37, "/": 0x38,
          "\n": ENTER, "\t": TAB}
_SHIFTED = {"_": 0x2D, "+": 0x2E, "{": 0x2F, "}": 0x30, "|": 0x31, ":": 0x33,
            '"': 0x34, "~": 0x35, "<": 0x36, ">": 0x37, "?": 0x38}


def lookup(ch):
    """Return (key code, modifier) for a character, or None if it has no key."""
    if "a" <= ch <= "z":
        return 0x04 + ord(ch) - ord("a"), 0
    if "A" <= ch <= "Z":
        return 0x04 + ord(ch) - ord("A"), SHIFT
    if "0" <= ch <= "9":
        return 0x1E + (ord(ch) - ord("1")) % 10, 0
    if ch in _PLAIN:
        return _PLAIN[ch], 0
    if ch in _SHIFTED:
        return _SHIFTED[ch], SHIFT
    i = "!@#$%^&*()".find(ch)
    if i >= 0:
        return 0x1E + i, SHIFT
    return None


# Navigation actions: ("key", code, modifier) or ("media", usage, times pressed).
_COMMON = {
    "2": ("key", UP, 0), "8": ("key", DOWN, 0),
    "4": ("key", LEFT, 0), "6": ("key", RIGHT, 0),
    "5": ("key", ENTER, 0), "0": ("key", 0x2C, 0),
    "7": ("key", TAB, SHIFT), "9": ("key", TAB, 0),
    "#": ("media", 0xCD, 1),    # play / pause
    "A": ("media", 0xE9, 1),    # volume up
    "C": ("media", 0xEA, 1),    # volume down
}
_ANDROID = {
    "1": ("media", 0x223, 1),   # home
    "3": ("key", TAB, ALT),     # switch app
    "B": ("media", 0x224, 1),   # back
}
_IOS = {
    "1": ("media", 0x40, 1),    # home button
    "3": ("media", 0x40, 2),    # home twice = app switcher
    "B": ("key", 0x2F, GUI),    # Command-[ = back, in apps that support it
}


def nav_actions(platform):
    if platform not in ("android", "ios"):
        raise ValueError('PLATFORM must be "android" or "ios"')
    actions = dict(_COMMON)
    actions.update(_IOS if platform == "ios" else _ANDROID)
    return actions
