#!/usr/bin/env python3

# Set DS18B20 alarm limits, and use an alarm search to find sensors outside them.
# The original limits are restored afterwards, and the EEPROM is not written.

import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from ds18b20 import Ds18b20

debug = 0  # debug level 0 to 5
pin   = 8  # pin c0

# Set the limits, measure (which updates the alarm flag), and search for alarms
def check(ds, high, low):
    ds.set_alarms(high, low)
    celsius = ds.get_temp()
    state = "ALARM" if ds.rom in ds.search_alarms() else "ok"
    print("  low {} C, high {} C, measured {} C: {}".format(low, high, celsius, state))

ds = Ds18b20(pin, debug)
roms = [ rom for rom in ds.search_roms() if rom[0:2] == "28" ]
if not roms:
    sys.exit("No DS18B20 found")

for rom in roms:
    ds.rom = rom
    original = ds.get_alarms()
    print("ROM {}, current limits: low {} C, high {} C".format(rom, original[1], original[0]))
    try:
        now = math.floor(ds.get_temp())
        print("  Limits either side of the current temperature:")
        check(ds, now + 5, now - 5)
        print("  High limit below the current temperature:")
        check(ds, now - 2, now - 5)
        print("  Low limit above the current temperature:")
        check(ds, now + 5, now + 2)
    finally:
        ds.set_alarms(*original)
    print("  Restored limits: low {1} C, high {0} C".format(*ds.get_alarms()))
ds.close()
