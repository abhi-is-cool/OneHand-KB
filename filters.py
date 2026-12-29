# Input filtering for unsteady hands. No hardware code here.
# Times are plain millisecond counts; `diff` handles the ESP32 clock wrapping.
try:
    from time import ticks_diff as diff
except ImportError:
    def diff(a, b):
        return a - b


class KeyFilter:
    """Accepts one key at a time.

    A key counts only after being held alone for accept_ms. Until it is let
    go, every other key is ignored, so brushing a neighbour types nothing.
    """

    def __init__(self, accept_ms, release_ms, repeat_delay_ms, repeat_every_ms):
        self.accept_ms = accept_ms
        self.release_ms = release_ms
        self.repeat_delay_ms = repeat_delay_ms
        self.repeat_every_ms = repeat_every_ms
        self.candidate = None
        self.held = None
        self.since = 0
        self.up_since = None
        self.last_fire = 0
        self.repeating = False

    def update(self, down, now):
        """`down` lists the keys touched now. Returns None or (key, is_repeat)."""
        if self.held is not None:
            if self.held not in down:
                if self.up_since is None:
                    self.up_since = now
                elif diff(now, self.up_since) >= self.release_ms:
                    self.held = None
                    self.candidate = None
                return None
            self.up_since = None
            wait = self.repeat_every_ms if self.repeating else self.repeat_delay_ms
            if self.repeat_delay_ms and diff(now, self.last_fire) >= wait:
                self.last_fire = now
                self.repeating = True
                return self.held, True
            return None

        if len(down) != 1:
            self.candidate = None
            return None
        if down[0] != self.candidate:
            self.candidate = down[0]
            self.since = now
        if diff(now, self.since) < self.accept_ms:
            return None
        self.held = self.candidate
        self.up_since = None
        self.last_fire = now
        self.repeating = False
        return self.held, False


class Debounce:
    """changes state only after settling"""

    def __init__(self, settle_ms):
        self.settle_ms = settle_ms
        self.state = False
        self.changed = None

    def update(self, pressed, now):
        """Returns True exactly when button goes down"""
        if pressed == self.state:
            self.changed = None
        elif self.changed is None:
            self.changed = now
        elif diff(now, self.changed) >= self.settle_ms:
            self.state = pressed
            self.changed = None
            return pressed
        return False


class Axis:
    """Turns stick position into whole movement steps, slower near centre."""

    def __init__(self, centre, deadzone):
        self.centre = centre
        self.deadzone = deadzone
        self.carry = 0.0

    def steps(self, raw, speed, ms):
        span = 4095 - self.centre if raw > self.centre else self.centre
        tilt = (raw - self.centre) / span
        size = min(abs(tilt), 1.0)
        if size <= self.deadzone:
            self.carry = 0.0
            return 0
        size = (size - self.deadzone) / (1 - self.deadzone)
        move = size * size * speed * ms / 1000
        self.carry += move if tilt > 0 else -move
        whole = int(self.carry)
        self.carry -= whole
        return max(-127, min(127, whole))
