"""The hardware: WeAct 3.7in e-paper (UC8253, 416x240) on SPI0, CardKB on I2C.

DECK_FLIP=1 turns the picture upside down. DECK_DRIVE is how long one push of
the ink is, in 20 ms steps (default 5; 0 = factory waveform, ~0.37 s). Each
change is pushed DECK_PUSHES times (default 3), the repeats along with the next
updates, so text shows up quickly and then darkens. 5 x 3 is the same total
push as the factory waveform.
"""
import logging
import os
import time

os.environ.setdefault("LG_WD", "/tmp")  # lgpio puts a pipe file in its work dir

RST, DC, BUSY, PWR = 17, 25, 24, 18  # BCM GPIO numbers, not header pins; CS is SPI0 CE0 (GPIO 8)
# Nothing is wired to PWR (GPIO 18, header pin 12) on this deck. Header pin 18 is BUSY (GPIO 24).
KB_ADDR = 0x5F


class Panel:
    """UC8253. Commands follow GxEPD2's GDEY037T03 driver."""

    def __init__(self):
        import lgpio
        import spidev
        self.io = lgpio
        self.chip = lgpio.gpiochip_open(0)
        for pin in (PWR, RST, DC):
            lgpio.gpio_claim_output(self.chip, pin, 1)
        lgpio.gpio_claim_input(self.chip, BUSY)
        self.spi = spidev.SpiDev()
        self.spi.open(0, 0)
        self.spi.max_speed_hz = 10_000_000
        self.angle = 270 if os.environ.get("DECK_FLIP") == "1" else 90
        self.shown = None  # what the glass shows now
        self.updates = 0   # fast updates since the last full one
        self.awake = False
        self.swapped = False  # the chip's two image memories have traded roles
        self.drive = min(63, max(0, int(os.environ.get("DECK_DRIVE", "5"))))
        self.pushes = max(1, int(os.environ.get("DECK_PUSHES", "3")))
        self.recent = []     # pixels changed by the last updates, still to be repeated
        self.custom = False  # our own waveform is loaded

    def cmd(self, command, *data):
        self.io.gpio_write(self.chip, DC, 0)
        self.spi.writebytes([command])
        self.io.gpio_write(self.chip, DC, 1)
        if data:
            self.spi.writebytes2(bytes(data))

    def ram(self, command, buf):
        self.cmd(command)
        self.spi.writebytes2(buf)

    def wait(self):
        time.sleep(0.001)
        end = time.monotonic() + 10
        while self.io.gpio_read(self.chip, BUSY) == 0:  # low = busy
            if time.monotonic() > end:
                raise TimeoutError("the e-paper stays busy: check its wiring")
            time.sleep(0.002)

    def wake(self):
        if not self.awake:
            self.io.gpio_write(self.chip, RST, 0)
            time.sleep(0.01)
            self.io.gpio_write(self.chip, RST, 1)
            time.sleep(0.01)
            self.wait()
            self.cmd(0x00, 0x1F, 0x0D)  # black/white, built-in waveforms
            self.cmd(0x04)              # power on
            self.wait()
            self.awake = True
            self.swapped = False

    def load_fast_waveform(self):
        """The factory's fast waveform, with a shorter push.

        Levels, voltage and frame rate are the ones in this panel's own OTP
        memory (temperature range 8, read with command 0xA2). Table layout:
        UC8253 datasheet, R20H-R24H.
        """
        n, rest = self.drive, [0] * 35
        self.cmd(0x00, 0x3F, 0x0D)  # waveforms from registers
        self.cmd(0x30, 0x09)        # 50 frames/s, so one frame = 20 ms
        self.cmd(0x82, 0x09)        # VCOM -1.0 V
        self.cmd(0x20, 1, n, 0, 0, 0, 1, 1, *rest)             # VCOM
        self.cmd(0x21, 1, n, 0, 0, 0, 1, 1, *rest)             # stays white
        self.cmd(0x22, 1, 0x80 | n, 0, 0, 0, 1, 1, *rest)      # to white: VSL
        self.cmd(0x23, 1, 0x40 | n, 0, 0, 0, 1, 1, *rest)      # to black: VSH
        self.cmd(0x24, 1, n - 1, 0x41, 0, 0, 1, 1, *rest)      # stays black: one frame
        self.custom = True

    def show(self, img, full=False):
        buf = img.rotate(self.angle, expand=True).tobytes()
        full = full or self.shown is None
        if buf == self.shown and not full:
            return
        if full:
            self.recent = []
            self.refresh(buf, buf, full=True)
            self.updates = 0
        else:
            self.update(buf)
            self.updates += 1

    def strengthen(self):
        """Repeat the push for the last changes, when no new key has come."""
        self.update(self.shown)

    def update(self, buf):
        if not self.drive:
            self.refresh(self.shown, buf)
            return
        new = int.from_bytes(buf, "big")
        changed = new ^ int.from_bytes(self.shown, "big")
        push = changed
        for mask in self.recent:
            push |= mask
        # The panel pushes pixels that differ between old and new, so give it
        # an "old" picture that differs exactly where a push is wanted.
        self.refresh((new ^ push).to_bytes(len(buf), "big"), buf)
        self.recent = ([changed] + self.recent)[:self.pushes - 1]
        if not any(self.recent):
            self.recent = []

    def refresh(self, old, new, full=False):
        if full and self.custom:
            self.sleep()  # the reset on waking brings the factory waveforms back
        self.wake()
        if self.drive and not full and not self.custom:
            self.load_fast_waveform()
        # The chip swaps its "old" and "new" memory after every refresh.
        self.ram(0x13 if self.swapped else 0x10, old)
        self.ram(0x10 if self.swapped else 0x13, new)
        if not self.custom:
            self.cmd(0xE0, 0x02)                    # choose the waveform by a
            self.cmd(0xE5, 0x5A if full else 0x6E)  # pretended temperature
        self.cmd(0x50, 0x97 if full else 0xD7)
        self.cmd(0x12)                              # refresh
        self.wait()
        self.swapped = not self.swapped
        self.shown = new
        if full and self.drive:  # get ready for typing, from a clean reset
            self.sleep()
            self.wake()
            self.load_fast_waveform()

    def sleep(self):
        if self.awake:
            self.cmd(0x02)
            self.wait()
            self.cmd(0x07, 0xA5)
            self.awake = self.custom = False

    def close(self):
        self.sleep()
        self.spi.close()
        self.io.gpiochip_close(self.chip)


def read_keys(keys, stop):
    """Poll the CardKB all the time, so keys aren't lost during an update."""
    from smbus2 import SMBus
    ok = True
    with SMBus(1) as bus:
        while not stop.is_set():
            try:
                key = bus.read_byte(KB_ADDR)
                if not ok:
                    logging.info("keyboard is back")
                ok = True
            except OSError as e:
                if ok:
                    logging.warning("keyboard not answering: %s", e)
                ok = False
                stop.wait(1)
                continue
            if key:
                keys.put(key)
            stop.wait(0.01)
