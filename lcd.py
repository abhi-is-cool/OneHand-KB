# 16x2 character screen with a PCF8574 I2C backpack.
import time

_LIGHT, _ENABLE, _DATA = 0x08, 0x04, 0x01


class Lcd:
    """Does nothing if no screen is found, so the keyboard works without one."""

    def __init__(self, i2c):
        self.i2c = i2c
        self.shown = [None, None]
        found = [a for a in i2c.scan() if 0x20 <= a <= 0x27 or 0x38 <= a <= 0x3F]
        self.addr = found[0] if found else None
        if self.addr is None:
            print("LCD not found: check SDA, SCL and power")
            return
        time.sleep_ms(50)
        for nibble in (0x30, 0x30, 0x30, 0x20):     # switch to 4-bit mode
            self._write(bytes((nibble | _LIGHT | _ENABLE, nibble | _LIGHT)))
            time.sleep_ms(5)
        for command in (0x28, 0x0C, 0x06, 0x01):    # 2 lines, on, advance, clear
            self._write(self._pack(command, 0))
            time.sleep_ms(3)

    @staticmethod
    def _pack(value, mode):
        hi = (value & 0xF0) | _LIGHT | mode
        lo = ((value << 4) & 0xF0) | _LIGHT | mode
        return bytes((hi | _ENABLE, hi, lo | _ENABLE, lo))

    def _write(self, data):
        try:
            self.i2c.writeto(self.addr, data)
        except OSError:
            self.shown = [None, None]       # loose wire: redraw next time

    def show(self, *lines):
        if self.addr is None:
            return
        for row, line in enumerate(lines):
            line = (line + " " * 16)[:16]
            if line != self.shown[row]:
                self.shown[row] = line
                out = self._pack(0x80 + 0x40 * row, 0)
                for ch in line:
                    out += self._pack(ord(ch) if ord(ch) < 128 else 63, _DATA)
                self._write(out)
