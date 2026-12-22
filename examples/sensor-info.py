#!/usr/bin/env python3

# Show the settings and power mode of every DS18B20 on the bus. Changes nothing.

import os
import sys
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
    high, low = ds.get_alarms()
    print("ROM:         {}".format(rom))
    print("Power:       {}".format("external" if ds.has_external_power() else "parasite"))
    print("Resolution:  {} bit".format(ds.get_resolution()))
    print("Alarms:      low {} C, high {} C".format(low, high))
    print("Temperature: {} C".format(ds.get_temp()))
    print("Scratchpad:  {}".format(ds.bytes2string(ds.read_scratchpad())))
    print()
ds.close()
