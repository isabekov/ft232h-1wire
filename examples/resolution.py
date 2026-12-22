#!/usr/bin/env python3

# Compare the speed and precision of the four DS18B20 resolutions. The original
# resolution is restored afterwards, and the EEPROM is not written.

import os
import sys
import time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from ds18b20 import Ds18b20

debug = 0  # debug level 0 to 5
pin   = 8  # pin c0

ds = Ds18b20(pin, debug)
roms = [ rom for rom in ds.search_roms() if rom[0:2] == "28" ]
if not roms:
    sys.exit("No DS18B20 found")

for rom in roms:
    ds.rom = rom
    original = ds.get_resolution()
    print("ROM {}, currently {} bit".format(rom, original))
    try:
        for bits in (9, 10, 11, 12):
            ds.set_resolution(bits)
            start = time.monotonic()
            celsius = ds.get_temp()
            elapsed = time.monotonic() - start
            step = 0.5 / (1 << (bits - 9))
            print("  {:2d} bit: {:8.4f} C  (step {:.4f} C, total read time {:.0f} ms)".format(
                bits, celsius, step, elapsed * 1000))
    finally:
        ds.set_resolution(original)
    print("  Restored to {} bit".format(ds.get_resolution()))
ds.close()
