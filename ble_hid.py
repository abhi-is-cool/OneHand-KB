# Bluetooth LE keyboard + mouse + media keys, using only built-in MicroPython.
import binascii
import json
import os
import struct
import time

import bluetooth
import keymap

_IRQ_CONNECT = 1
_IRQ_DISCONNECT = 2
_IRQ_ENCRYPTION_UPDATE = 28
_IRQ_GET_SECRET = 29
_IRQ_SET_SECRET = 30

_READ = 0x0002
_WRITE_NO_RESPONSE = 0x0004
_NOTIFY = 0x0010
_READ_ENCRYPTED = 0x0200
_SECURE_READ = _READ | _READ_ENCRYPTED      # makes the phone start pairing

_SECRETS_FILE = "pairing.json"

REPORT_MAP = bytes((
    # Report 1, keyboard: modifiers, reserved, 6 keys
    0x05, 0x01, 0x09, 0x06, 0xA1, 0x01, 0x85, 0x01,
    0x05, 0x07, 0x19, 0xE0, 0x29, 0xE7, 0x15, 0x00, 0x25, 0x01,
    0x75, 0x01, 0x95, 0x08, 0x81, 0x02,
    0x75, 0x08, 0x95, 0x01, 0x81, 0x01,
    0x19, 0x00, 0x29, 0x65, 0x15, 0x00, 0x25, 0x65,
    0x75, 0x08, 0x95, 0x06, 0x81, 0x00, 0xC0,
    # Report 2, mouse: buttons, x, y, wheel
    0x05, 0x01, 0x09, 0x02, 0xA1, 0x01, 0x85, 0x02,
    0x09, 0x01, 0xA1, 0x00,
    0x05, 0x09, 0x19, 0x01, 0x29, 0x03, 0x15, 0x00, 0x25, 0x01,
    0x75, 0x01, 0x95, 0x03, 0x81, 0x02,
    0x75, 0x05, 0x95, 0x01, 0x81, 0x01,
    0x05, 0x01, 0x09, 0x30, 0x09, 0x31, 0x09, 0x38,
    0x15, 0x81, 0x25, 0x7F, 0x75, 0x08, 0x95, 0x03, 0x81, 0x06,
    0xC0, 0xC0,
    # Report 3, media keys: one 16-bit usage
    0x05, 0x0C, 0x09, 0x01, 0xA1, 0x01, 0x85, 0x03,
    0x15, 0x00, 0x26, 0xFF, 0x03, 0x19, 0x00, 0x2A, 0xFF, 0x03,
    0x75, 0x10, 0x95, 0x01, 0x81, 0x00, 0xC0,
))


def _uuid(n):
    return bluetooth.UUID(n)


def forget_pairing():
    try:
        os.remove(_SECRETS_FILE)
    except OSError:
        pass


class BleHid:
    def __init__(self, name):
        self.conn = None
        self.encrypted = False
        self._secrets = {}
        self._secrets_changed = False
        self._load_secrets()

        ble = self._ble = bluetooth.BLE()
        ble.irq(self._irq)
        # Bonding without a passcode: the phone just asks "Pair?".
        ble.config(bond=True)
        ble.config(le_secure=True)
        ble.config(mitm=False)
        ble.config(io=3)
        ble.active(True)
        ble.config(gap_name=name)

        report = (_uuid(0x2A4D), _SECURE_READ | _NOTIFY, ((_uuid(0x2908), _READ),))
        services = (
            (_uuid(0x180A), ((_uuid(0x2A29), _READ), (_uuid(0x2A50), _READ))),
            (_uuid(0x180F), ((_uuid(0x2A19), _READ | _NOTIFY),)),
            (_uuid(0x1812), (
                (_uuid(0x2A4A), _SECURE_READ),              # HID information
                (_uuid(0x2A4B), _SECURE_READ),              # report map
                (_uuid(0x2A4C), _WRITE_NO_RESPONSE),        # control point
                (_uuid(0x2A4E), _READ | _WRITE_NO_RESPONSE),    # protocol mode
                report, report, report,
            )),
        )
        (maker, pnp), (battery,), hid = ble.gatts_register_services(services)
        info, report_map, _, protocol, r1, d1, r2, d2, r3, d3 = hid
        self._keys, self._mouse, self._media = r1, r2, r3

        ble.gatts_write(maker, b"DIY")
        ble.gatts_write(pnp, struct.pack("<BHHH", 1, 0x02E5, 1, 1))
        ble.gatts_write(battery, b"\x64")       # USB powered: always 100 %
        ble.gatts_write(info, b"\x11\x01\x00\x03")
        ble.gatts_write(report_map, REPORT_MAP)
        ble.gatts_write(protocol, b"\x01")
        ble.gatts_write(r1, bytes(8))
        ble.gatts_write(r2, bytes(4))
        ble.gatts_write(r3, bytes(2))
        for number, handle in ((1, d1), (2, d2), (3, d3)):
            ble.gatts_write(handle, bytes((number, 1)))     # 1 = input report

        # Flags, HID service, "keyboard" appearance; the name goes separately.
        self._adv = b"\x02\x01\x06\x03\x03\x12\x18\x03\x19\xc1\x03"
        raw = name.encode()[:29]
        self._resp = bytes((len(raw) + 1, 0x09)) + raw
        self._advertise()

    # --- connection ---------------------------------------------------------
    def ready(self):
        return self.conn is not None and self.encrypted

    def _advertise(self):
        self._ble.gap_advertise(50000, adv_data=self._adv, resp_data=self._resp)

    def _irq(self, event, data):
        if event == _IRQ_CONNECT:
            self.conn = data[0]
            self.encrypted = False
        elif event == _IRQ_DISCONNECT:
            self.conn = None
            self.encrypted = False
            self._advertise()
        elif event == _IRQ_ENCRYPTION_UPDATE:
            self.encrypted = bool(data[1])
        elif event == _IRQ_SET_SECRET:
            sec_type, key, value = data
            key = (sec_type, bytes(key))
            self._secrets_changed = True
            if value is None:
                return self._secrets.pop(key, None) is not None
            self._secrets[key] = bytes(value)
            return True
        elif event == _IRQ_GET_SECRET:
            sec_type, index, key = data
            if key is not None:
                return self._secrets.get((sec_type, bytes(key)))
            for (kind, _), value in self._secrets.items():
                if kind == sec_type:
                    if index == 0:
                        return value
                    index -= 1
            return None

    # --- remembering the phone ----------------------------------------------
    def _load_secrets(self):
        try:
            with open(_SECRETS_FILE) as f:
                for kind, key, value in json.load(f):
                    self._secrets[(kind, binascii.a2b_base64(key.encode()))] = \
                        binascii.a2b_base64(value.encode())
        except (OSError, ValueError):
            self._secrets = {}

    def save_secrets(self):
        """Call from the main loop; writing flash in the callback is unsafe."""
        if not self._secrets_changed:
            return
        self._secrets_changed = False
        rows = [(kind, binascii.b2a_base64(key).decode(),
                 binascii.b2a_base64(value).decode())
                for (kind, key), value in list(self._secrets.items())]
        with open(_SECRETS_FILE, "w") as f:
            json.dump(rows, f)

    # --- sending --------------------------------------------------------------
    def _send(self, handle, report):
        for _ in range(50):
            if not self.ready():
                return False
            try:
                self._ble.gatts_notify(self.conn, handle, report)
                return True
            except OSError:             # send queue full: wait for the radio
                time.sleep_ms(10)
        # A lost "key up" would leave a key stuck, so should drop the link instead.
        conn = self.conn
        if conn is not None:
            try:
                self._ble.gap_disconnect(conn)
            except OSError:
                pass
        return False

    def key(self, code, modifier):
        self._send(self._keys, bytes((modifier, 0, code, 0, 0, 0, 0, 0)))
        time.sleep_ms(12)
        self._send(self._keys, bytes(8))
        time.sleep_ms(12)

    def text(self, string):
        for ch in string:
            found = keymap.lookup(ch)
            if found:
                self.key(*found)

    def media(self, usage):
        self._send(self._media, struct.pack("<H", usage))
        time.sleep_ms(40)
        self._send(self._media, bytes(2))
        time.sleep_ms(80)

    def mouse(self, buttons, dx, dy, wheel):
        return self._send(self._mouse, struct.pack("<Bbbb", buttons, dx, dy, wheel))
