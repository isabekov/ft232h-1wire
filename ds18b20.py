#!/usr/bin/env python3

# 1-wire over FT232H
# DS18B20 Temp Sensor
#
# 1-wire specs
# https://www.maximintegrated.com/en/app-notes/index.mvp/id/126
# https://www.maximintegrated.com/en/app-notes/index.mvp/id/187
#
# Temp Spec
# http://datasheets.maximintegrated.com/en/ds/DS18B20.pdf
#
# command_buffer management is disabled, because per byte buffering in parent
# seems to be faster, than buffering long command strings.

from w1ftdi import W1ftdi
import time
import struct
import warnings

class Ds18b20(W1ftdi):


    # init
    def __init__(self, pin, debug=0, rom=None):
        self.rom = rom
        super(Ds18b20, self).__init__(pin, debug)
        self.open()
        self.sync()
        self.setup_clock()
        self.res = { 3: "12 bit", 2: "11 bit", 1: "10 bit", 0: "9 bit" }

    # Reset the bus, address our sensor, and send it a function command
    def _command(self, command):
        if self.reset() is False:
            raise Exception("No Device")
        self.address_rom(self.rom)
        self.write_byte(command)

    # Read all 9 bytes of the scratchpad, and verify the CRC:
    # temperature (2 bytes), alarm high, alarm low, config, reserved (3 bytes), CRC
    def read_scratchpad(self):
        self._command(0xbe)
        data = self.read_bytes(9)
        if self.crc(data) != 0x00:
            self._debug(1, "TEMP: CRC Check Failed")
            raise Exception("CRC Check Failed")
        return data

    # Write the alarm limits and config register, then read them back to verify.
    # These settings are lost at power off, the EEPROM is not touched.
    def _write_settings(self, high, low, config):
        settings = bytearray(struct.pack('<bbB', high, low, config))
        self._command(0x4e)
        self.write_bytes(settings)
        if self.read_scratchpad()[2:5] != settings:
            raise Exception("Failed to write settings")

    # Get the resolution in bits (9 to 12)
    def get_resolution(self):
        return 9 + (( self.read_scratchpad()[4] >> 5 ) & 0b11)

    # Set the resolution in bits (9 to 12), the alarm limits are preserved
    def set_resolution(self, bits):
        if bits not in (9, 10, 11, 12):
            raise ValueError("Resolution must be 9, 10, 11 or 12 bits")
        high, low = self.get_alarms()
        self._write_settings(high, low, (( bits - 9 ) << 5) | 0x1f)

    # Get the alarm limits in whole degrees C, as a tuple: (high, low)
    def get_alarms(self):
        return struct.unpack('<bb', self.read_scratchpad()[2:4])

    # Set the alarm limits in whole degrees C, the resolution is preserved. After each
    # measurement the sensor drops the fraction (rounding down), and sets its alarm flag
    # if the result is >= high or <= low. Use search_alarms() to find flagged sensors.
    def set_alarms(self, high, low):
        for limit in (high, low):
            if limit != int(limit) or not -55 <= limit <= 125:
                raise ValueError("Alarm limits must be whole degrees from -55 to 125")
        if low >= high:
            raise ValueError("The low alarm must be below the high alarm")
        self._write_settings(int(high), int(low), self.read_scratchpad()[4])

    # Returns True if the sensor has an external supply, False if it uses parasite power
    def has_external_power(self):
        self._command(0xb4)
        return self.read_bit() == 1

    # Take a measurement and wait for it to complete. An externally powered sensor tells
    # us when it's done, otherwise wait for the maximum time at the current resolution.
    def convert(self):
        if self.has_external_power():
            self._command(0x44)
            self._debug(1, "TEMP: Waiting for measurement")
            start = time.monotonic()
            while self.read_bit() == 0:
                if time.monotonic() - start > 1:
                    raise Exception("Timed out waiting for measurement")
        else:
            delay = 0.75 / ( 1 << ( 12 - self.get_resolution() ))
            self._command(0x44)
            self._debug(1, "TEMP: Waiting for measurement")
            time.sleep(delay)

    # Read Temperature
    def get_temp(self):

        # Ask Sensor to take a measurement, and then read the data
        self.convert()
        data = self.read_scratchpad()

        # Calculate the temp based on the current resolution
        resolution = ( data[4] >> 5) & 0b11
        temp_register = struct.unpack('<h', data[0:2])[0]
        if temp_register == 0x0550:
            warnings.warn("85.0 C is the power-on value, the sensor may have lost power while measuring")
        if resolution == 3:
            temperature = float(temp_register) / 16.0
        elif resolution == 2:
            temperature = float(temp_register >> 1) / 8.0
        elif resolution == 1:
            temperature = float(temp_register >> 2) / 4.0
        elif resolution == 0:
            temperature = float(temp_register >> 3) / 2.0
        else:
            raise Exception("Unknown Resolution")
        self._debug(1, "TEMP: Resolution: {}".format(self.res[resolution]))
        self._debug(1, "TEMP: Data: {}".format( self.bytes2string(data)))
        return temperature
