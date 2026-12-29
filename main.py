# One-handed Bluetooth keyboard and pointer. Starts by itself at power-on.
import sys
import time

from machine import ADC, I2C, Pin, reset

import ble_hid
import config as cfg
from filters import Axis, Debounce, KeyFilter
from keyboard_logic import Keyboard
from lcd import Lcd

KEYS = ("123A", "456B", "789C", "*0#D")
MOUSE_MS = 20


class App:
    def __init__(self):
        # open-drain so two keys pressed together cannot short pins
        self.rows = [Pin(p, Pin.OPEN_DRAIN, value=1) for p in cfg.ROW_PINS]
        self.cols = [Pin(p, Pin.IN, Pin.PULL_UP) for p in cfg.COL_PINS]
        self.buzzer = Pin(cfg.BUZZER_PIN, Pin.OUT, value=0)
        self.tap_pins = [Pin(p, Pin.IN, Pin.PULL_UP)
                         for p in (cfg.TAP_PIN, cfg.JOY_SW_PIN)]
        self.scroll_pin = Pin(cfg.SCROLL_PIN, Pin.IN, Pin.PULL_UP)
        self.drag_pin = Pin(cfg.DRAG_PIN, Pin.IN, Pin.PULL_UP)
        self.adc_x = ADC(Pin(cfg.JOY_X_PIN), atten=ADC.ATTN_11DB)
        self.adc_y = ADC(Pin(cfg.JOY_Y_PIN), atten=ADC.ATTN_11DB)

        self.lcd = Lcd(I2C(0, sda=Pin(cfg.LCD_SDA_PIN), scl=Pin(cfg.LCD_SCL_PIN),
                           freq=100000))
        self.lcd.show("Starting...", "Let go of stick")

        self.axis_x = Axis(self._centre(self.adc_x), cfg.DEADZONE)
        self.axis_y = Axis(self._centre(self.adc_y), cfg.DEADZONE)

        time.sleep_ms(20)
        if self.drag_pin.value() == 0:      # DRAG held at start: new phone
            ble_hid.forget_pairing()
            self.lcd.show("Pairing erased", "")
            time.sleep_ms(1500)

        self.hid = ble_hid.BleHid(cfg.DEVICE_NAME)
        self.keyboard = Keyboard(self.hid, cfg.PHRASES, cfg.PLATFORM)
        self.filter = KeyFilter(cfg.ACCEPT_MS, cfg.RELEASE_MS,
                                cfg.REPEAT_DELAY_MS, cfg.REPEAT_EVERY_MS)
        self.tap = Debounce(25)
        self.scroll = Debounce(25)
        self.drag = Debounce(25)
        # SCROLL steps through these. With a dead X axis, HORZ lets the working axis move sideways.
        self.modes = ("move", "scroll") if getattr(cfg, "JOY_X_ENABLED", True) else ("move", "horz", "scroll")
        self.mode = "move"
        self.est_x = None               # estimated pointer x in counts, None until synced to the left edge
        self.dragging = False
        self.sent_buttons = 0
        self.last_mouse = time.ticks_ms()

    @staticmethod
    def _centre(adc):
        value = sum([adc.read_u16() >> 4 for _ in range(32)]) // 32
        # Far from the middle means unplugged or being pushed: use a safe guess.
        return value if 1200 <= value <= 2900 else 1900

    def beep(self, ms):
        if cfg.CLICK_SOUND:
            self.buzzer.value(1)
            time.sleep_ms(ms)
            self.buzzer.value(0)

    def scan(self):
        down = []
        for r, row in enumerate(self.rows):
            row.value(0)
            time.sleep_us(20)
            for c, col in enumerate(self.cols):
                if col.value() == 0:
                    down.append(KEYS[r][c])
            row.value(1)
        return down

    def step(self):
        now = time.ticks_ms()
        event = self.filter.update(self.scan(), now)
        ready = self.hid.ready()
        if event:
            key, is_repeat = event
            if not ready:
                if not is_repeat:
                    self.beep(120)
            elif not is_repeat:
                self.beep(8 if self.keyboard.press(key) else 120)
            elif self.keyboard.can_repeat(key):
                self.keyboard.press(key)

        self.pointer(now, ready)
        self.draw(ready)
        self.hid.save_secrets()

    def pointer(self, now, ready):
        tapped = self.tap.update(any([p.value() == 0 for p in self.tap_pins]), now)
        if self.scroll.update(self.scroll_pin.value() == 0, now):
            self.mode = self.modes[(self.modes.index(self.mode) + 1) % len(self.modes)]
            self.beep(8)
        if self.drag.update(self.drag_pin.value() == 0, now):
            self.dragging = not self.dragging
            self.beep(8)
        if tapped:
            self.dragging = False           # a tap always lets go of a drag
        if not ready:
            self.est_x = None               # pointer position unknown after a reconnect
            self.dragging = False
            self.sent_buttons = 0
            self.last_mouse = now
            return

        elapsed = time.ticks_diff(now, self.last_mouse)
        if elapsed < MOUSE_MS:
            return
        self.last_mouse = now
        elapsed = min(elapsed, 100)

        dx = dy = wheel = 0
        # Hold the pointer still during a tap so pressing does not nudge it.
        if not self.tap.state:
            x, y = self.adc_x.read_u16() >> 4, self.adc_y.read_u16() >> 4
            speed = cfg.SCROLL_SPEED if self.mode == "scroll" else cfg.POINTER_SPEED
            # JOY_X_ENABLED = False ignores a faulty X axis instead of letting it run the pointer away
            dx = self.axis_x.steps(x, speed, elapsed) if getattr(cfg, "JOY_X_ENABLED", True) else 0
            dy = self.axis_y.steps(y, speed, elapsed)
            if cfg.SWAP_XY:
                dx, dy = dy, dx
            if cfg.INVERT_X:
                dx = -dx
            if self.mode == "horz":
                dx, dy = dy, 0              # stick away from you = pointer right
                dx = self.wrap(dx)
            elif cfg.INVERT_Y:
                dy = -dy
            if self.mode == "scroll":
                dx, dy, wheel = 0, 0, -dy
        buttons = 1 if self.tap.state or self.dragging else 0
        if dx or dy or wheel or buttons != self.sent_buttons:
            if self.hid.mouse(buttons, dx, dy, wheel):
                self.sent_buttons = buttons

    def slam(self, direction):
        """Push the pointer hard against one screen edge, so its position is known again."""
        for _ in range(getattr(cfg, "WRAP_SLAM_REPORTS", 40)):
            self.hid.mouse(0, 127 * direction, 0, 0)
            time.sleep_ms(8)

    def wrap(self, dx):
        """Track the pointer sideways and jump to the other edge when it passes one."""
        width = getattr(cfg, "WRAP_COUNTS", 600)
        if self.est_x is None:              # first use: start from the left edge
            self.slam(-1)
            self.est_x = 0
        if not dx or self.dragging:         # never wrap in the middle of a drag
            if dx:
                self.est_x = max(0, min(width, self.est_x + dx))
            return dx
        self.est_x += dx
        if self.est_x > width:              # off the right edge: reappear on the left
            self.slam(-1)
            self.est_x = 0
            return 0
        if self.est_x < 0:                  # off the left edge: reappear on the right
            self.slam(1)
            self.est_x = width
            return 0
        return dx

    def draw(self, ready):
        if not ready:
            self.lcd.show("Bluetooth: pair", cfg.DEVICE_NAME)
            return
        top, bottom = self.keyboard.lines()
        flag = "DRAG" if self.dragging else {"scroll": "SCRL", "horz": "HORZ"}.get(self.mode, "")
        idle = not (self.keyboard.group or self.keyboard.in_phrases)
        if self.mode == "horz" and idle and self.est_x is not None:
            bottom = "x %d/%d" % (self.est_x, getattr(cfg, "WRAP_COUNTS", 600))
        if flag and len(top) <= 11:
            top = top + " " * (12 - len(top)) + flag
        self.lcd.show(top, bottom)


def main():
    app = App()
    while True:
        app.step()
        time.sleep_ms(5)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:      # Ctrl-C in Thonny still stops the program
        sys.print_exception(error)
        time.sleep(3)
        reset()
