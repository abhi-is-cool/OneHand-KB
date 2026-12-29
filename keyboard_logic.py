# Turns keypad presses into typing. No hardware code here, so it runs on a PC.
import keymap

# Letters: press the group key, then the number of the character on the screen.
GROUPS = {
    "1": ".,?!'-@/", "2": "abc", "3": "def", "4": "ghi", "5": "jkl",
    "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz", "#": ":;()&$\"_",
}
MODES = ("ABC", "123", "NAV")
HINTS = {
    "ABC": "Cap Del Ent Mode",      # what A, B, C and D do
    "123": "#- A. Del Ent Md",
    "NAV": "V+ Back V- Mode",
}
REPEATABLE_NAV = ("2", "4", "6", "8")


class Keyboard:
    """`out` needs key(code, modifier), text(string) and media(usage)."""

    def __init__(self, out, phrases, platform):
        self.out = out
        self.phrases = phrases
        self.nav = keymap.nav_actions(platform)
        self.mode = "ABC"
        self.shift = 0          # 0 off, 1 next letter only, 2 caps lock
        self.group = None       # group waiting for its second press
        self.in_phrases = False
        self.preview = None     # phrase key waiting for confirmation

    def can_repeat(self, key):
        if self.in_phrases or self.group:
            return False
        if self.mode == "NAV":
            return key in REPEATABLE_NAV
        return key == "B"

    def press(self, key):
        """Handle one key. Returns False if the key does nothing right now."""
        if self.in_phrases:
            return self._press_phrase(key)
        if self.group:
            return self._press_choice(key)
        if key == "D":
            self.mode = MODES[(MODES.index(self.mode) + 1) % len(MODES)]
            self.shift = 0
            return True
        if key == "*":
            self.in_phrases = True
            return True
        if self.mode == "NAV":
            return self._press_nav(key)
        if key == "B":
            self.out.key(keymap.BACKSPACE, 0)
        elif key == "C":
            self.out.key(keymap.ENTER, 0)
        elif self.mode == "123":
            self.out.text({"A": ".", "#": "-"}.get(key, key))
        elif key == "A":
            self.shift = (self.shift + 1) % 3
        elif key == "0":
            self.out.text(" ")
        else:
            self.group = key
        return True

    def _press_choice(self, key):
        if key in ("*", "B"):           # cancel, nothing is typed
            self.group = None
            return True
        if key == "A":
            self.shift = (self.shift + 1) % 3
            return True
        if key == "D":
            self.group = None
            return self.press(key)
        chars = GROUPS[self.group]
        n = "12345678".find(key)
        if n < 0 or n >= len(chars):
            return False                # wrong key: keep waiting
        ch = chars[n]
        if self.shift and "a" <= ch <= "z":
            ch = ch.upper()
            if self.shift == 1:
                self.shift = 0
        self.group = None
        self.out.text(ch)
        return True

    def _press_phrase(self, key):
        if key in ("*", "B", "D"):      # back out one step
            if self.preview:
                self.preview = None
            else:
                self.in_phrases = False
            return True
        if key not in self.phrases:
            return False
        if key == self.preview:
            self.preview = None
            self.in_phrases = False
            self.out.text(self.phrases[key])
        else:
            self.preview = key
        return True

    def _press_nav(self, key):
        kind, code, extra = self.nav[key]
        if kind == "key":
            self.out.key(code, extra)
        else:
            for _ in range(extra):
                self.out.media(code)
        return True

    def lines(self):
        """The two 16-character lines for the screen."""
        if self.in_phrases:
            if self.preview:
                return "Again=type *=no", self.phrases[self.preview][:16]
            return "PHRASES", "0-9 pick  *=back"
        cap = ("", " Cap", " CAPS")[self.shift]
        if self.group:
            chars = GROUPS[self.group]
            if self.shift:
                chars = chars.upper()
            sep = " " if len(chars) <= 5 else ""
            choices = sep.join(["%d%s" % (i + 1, c) for i, c in enumerate(chars)])
            return "Pick  *=no" + cap, choices
        return self.mode + cap, HINTS[self.mode]
