## 1-Wire bus over GPIO on FT232H

Implementation of 1-wire using the Adafruit FT232H Breakout board.

GPIO seems to function significanlty better on the second MPSSE (ACBUS) on my board.
If you have problems using the D4-D7 pins, then try using C0-C7

See Also: [Adafruit GPIO fork with 1-Wire Support](https://github.com/TuxInvader/Adafruit_Python_GPIO)

Created using hints and examples from Adafruits GPIO library, and Neenars PyDigitemp:

 * [Adafruit GPIO](https://github.com/adafruit/Adafruit_Python_GPIO)
 * [PyDigiTemp](https://github.com/neenar/pydigitemp)

## Requirements

Python 3 and the libftdi 1.5 Python bindings. On Debian/Ubuntu:

```sh
sudo apt install python3-ftdi1
```

The package installs for the system Python, so a virtual environment won't normally see it. In that case run the scripts
with `/usr/bin/python3`, e.g. `/usr/bin/python3 examples/test1.py`.

The `af-test1.py` and `fever-check.py` examples also need the Adafruit GPIO fork linked above, which is still Python 2 only
and must be ported before they will run.

## Specification Docs

### FTDI - MPSSE

 * [MPSSE AN 135](http://www.ftdichip.com/Support/Documents/AppNotes/AN_135_MPSSE_Basics.pdf)
 * [MPSSE AN 108](http://www.ftdichip.com/Support/Documents/AppNotes/AN_108_Command_Processor_for_MPSSE_and_MCU_Host_Bus_Emulation_Modes.pdf)

### 1-Wire

 * [1-Wire in software](https://www.maximintegrated.com/en/app-notes/index.mvp/id/126)
 * [1-Wire Search](https://www.maximintegrated.com/en/app-notes/index.mvp/id/187)
 * [AN4255 (Power for extended features)](http://pdfserv.maximintegrated.com/en/an/AN4255.pdf)

### Thermometers

 * [Maxim DS18B20](http://datasheets.maximintegrated.com/en/ds/DS18B20.pdf)

### iButton

 * [Maxim iButton (DS1977)](https://datasheets.maximintegrated.com/en/ds/DS1977.pdf)

## 1-Wire

1-Wire is managed entirley by the master. All communications begin with a reset signal, followed by a command and a sequence of reads/writes. The master transmits a binary 1 by holding the line low for a brief period, and a binary 0 by holding the line low for a much longer period. A read is elicited by briefly pulling the line low, and then looking for a response. The slave lets the line return high to signal a 1, and pulls it low to signal a 0.

1-Wire includes a search function to locate slave devices and recovery their ROM codes. If there is only one device on the bus then the master may send a skip-rom or read-rom command, otherwise all commands except for skip,read,search need to address a device first. All devices except for the one being addressed will go to sleep until the next reset signal.

1-Wire can run at two speeds, standard mode, and overdrive. Timings are included for running in overdrive, and have been tested with a DS1977 iButton module.


## Wiring (Example using DS18B20)

You will need to provide a pull-up resistor on the GPIO line which you want to use for 1-Wire. This will provide power in parasite mode power mode. I use a 4k7 pull up to the 5v line on the FT232h. See Image below:

![FT232H Wiring](resources/wiring.jpg "FT232H wiring")
![FT232H Diagram](resources/ft232h-1wire.png "FT232H wiring Diagram")

The pin number is mapped to the table 3.10 in [FT232 datasheet](https://ftdichip.com/wp-content/uploads/2020/07/DS_FT232H.pdf). The label on the board is then taken from **FT232H Pin Descriptions** from the same document. For example pin *GPIOL3* has pin number *20* and it's name is *ADBUS7*. From this the *AD7* name is created.

## Examples

See test files in examples folder for usage.

The w1ftdi class contains lots of debugging information, so you can get a full breakdown of the 1-wire and MPSSE commands used. Set the debug to level 5 to get the most verbose output.

 * examples/test1.py
   - Performs a search of the 1-wire bus and reports the devices found.
   - Uses C0 pin to communicate
   - Runs at debug level 5, so the full output is about 640 lines. Shortened here:

   ```
   $ /usr/bin/python3 examples/test1.py
   TEST 1: Perform Rom Search...
   ...
   DEBUG 3 1797952692.013836145, MPSSE: Open
   DEBUG 3 1797952692.014311790, MPSSE: Sync
   DEBUG 5 1797952692.014328480, MPSSE: Write: ab
   DEBUG 5 1797952692.040172338, MPSSE: Read: faab
   DEBUG 3 1797952692.040206909, MPSSE: Setup Clock
   DEBUG 5 1797952692.040225029, MPSSE: Write: 8a978d
   DEBUG 2 1797952692.040316105, 1Wire: Reset
   DEBUG 5 1797952692.040350676, MPSSE: Write: 86000080ff0082fe008e01861f1c80ff0082fe018e0180ff0082fe008619048e0181838605188e018183
   DEBUG 5 1797952692.056160450, MPSSE: Read: fffeffff
   DEBUG 2 1797952692.056191683, 1Wire: Devices Present
   DEBUG 1 1797952692.056201458, Search Start
   ...
   DEBUG 1 1797952694.120259285, Search Found: ROM 28:b4:2f:23:06:00:00:7b
   DEBUG 3 1797952694.120294571, CRC Check returned: 00
   DEBUG 1 1797952694.120312214, Search Complete
   Found roms: ['28:b4:2f:23:06:00:00:7b']
   DEBUG 3 1797952694.120338202, MPSSE: Max buffer: 236
   DEBUG 3 1797952694.120478868, MPSSE: Closed. FTDI Released
   TEST 1: Complete
   ```

 * examples/test2.py
   - Performs a search of the 1-wire bus and then reads the temperature from any DS18B20 devices present.
   - Uses C0 pin to communicate

   ```
   $ /usr/bin/python3 examples/test2.py
   TEST 1: Perform Rom Search...
   DEBUG 1 1797947403.422748327, 1Wire: Init
   DEBUG 1 1797947403.465185165, Search Start
   DEBUG 1 1797947403.465216160, Searching....
   DEBUG 1 1797947405.529341221, Search Found: ROM 28:b4:2f:23:06:00:00:7b
   DEBUG 1 1797947405.529417753, Search Complete
   Found roms: ['28:b4:2f:23:06:00:00:7b']
   TEST 1: Complete
   TEST 2: Read Temperature
   ROM 28:b4:2f:23:06:00:00:7b is a DS18B20, reading Temperature
   DEBUG 1 1797947405.549461842, 1Wire: Init
   DEBUG 1 1797947405.584848642, TEMP: Waiting for measurement
   DEBUG 1 1797947406.771100998, TEMP: Resolution: 12 bit
   DEBUG 1 1797947406.771157026, TEMP: Data: 98:01:4b:46:7f:ff:08:10:22
   Temp 25.5 C
   TEST 2: Complete
   ```

 * examples/sensor-info.py
   - Shows the ROM, power mode, resolution, alarm limits and temperature of each DS18B20.
   - Uses C0 pin to communicate

   ```
   $ /usr/bin/python3 examples/sensor-info.py
   ROM:         28:b4:2f:23:06:00:00:7b
   Power:       external
   Resolution:  12 bit
   Alarms:      low 70 C, high 75 C
   Temperature: 23.625 C
   Scratchpad:  7a:01:4b:46:7f:ff:06:10:0b
   ```

 * examples/resolution.py
   - Compares the speed and precision of the 9, 10, 11 and 12 bit DS18B20 resolutions.
   - Uses C0 pin to communicate

   ```
   $ /usr/bin/python3 examples/resolution.py
   ROM 28:b4:2f:23:06:00:00:7b, currently 12 bit
      9 bit:  23.5000 C  (step 0.5000 C, total read time 352 ms)
     10 bit:  23.5000 C  (step 0.2500 C, total read time 416 ms)
     11 bit:  23.6250 C  (step 0.1250 C, total read time 576 ms)
     12 bit:  23.5625 C  (step 0.0625 C, total read time 864 ms)
     Restored to 12 bit
   ```

 * examples/alarm.py
   - Sets DS18B20 alarm limits, and uses an alarm search to find sensors outside them.
   - Uses C0 pin to communicate

   ```
   $ /usr/bin/python3 examples/alarm.py
   ROM 28:b4:2f:23:06:00:00:7b, current limits: low 70 C, high 75 C
     Limits either side of the current temperature:
     low 18 C, high 28 C, measured 23.625 C: ok
     High limit below the current temperature:
     low 18 C, high 21 C, measured 23.625 C: ALARM
     Low limit above the current temperature:
     low 25 C, high 28 C, measured 23.625 C: ALARM
     Restored limits: low 70 C, high 75 C
   ```

 `resolution.py` and `alarm.py` restore the original settings when they finish, and never write to the sensor's EEPROM.

 * examples/test-ibutton.py
   - Performs an overdrive search, then changes the passwords, writes a page and reads pages on any DS1977 iButtons present.
     **This overwrites the passwords and the first page of the iButton.**
   - Uses C0 pin to communicate
   - Output with only a DS18B20 connected, which doesn't support overdrive and is skipped:

   ```
   $ /usr/bin/python3 examples/test-ibutton.py
   TEST 1: Perform Rom Search in OverDrive...
   DEBUG 1 1797952719.407636881, 1Wire: Init
   DEBUG 2 1797952719.407669067, 1Wire: Overdrive is disabled
   DEBUG 2 1797952719.434391975, 1Wire: Reset
   DEBUG 2 1797952719.450441837, 1Wire: Devices Present
   DEBUG 2 1797952719.451705933, 1Wire: Overdrive is enabled
   DEBUG 1 1797952719.451765537, Search Start
   DEBUG 1 1797952719.451769829, Searching....
   DEBUG 2 1797952719.451775551, 1Wire: Reset
   DEBUG 2 1797952719.466287613, 1Wire: No Devices in Overdrive mode, trying standard reset
   DEBUG 2 1797952719.466321945, 1Wire: Overdrive is disabled
   DEBUG 2 1797952719.466441393, 1Wire: Reset
   DEBUG 2 1797952719.481842518, 1Wire: Devices Present
   DEBUG 1 1797952721.530056715, Search Found: ROM 28:b4:2f:23:06:00:00:7b
   DEBUG 1 1797952721.530157328, Search Complete
   Found roms: ['28:b4:2f:23:06:00:00:7b']
   TEST 1: Complete
   TEST 2: Read Version, change passwords
   ROM 28:b4:2f:23:06:00:00:7b is NOT a DS1977, Skipping.
   TEST 2: Complete
   TEST 3: Write a page
   ROM 28:b4:2f:23:06:00:00:7b is NOT a DS1977, Skipping.
   TEST 3: Complete
   TEST 4: Read a page
   TEST 4: Complete
   ```

 * examples/af-test1.py
   - Same as test1.py, but uses the modified Adafruit_GPIO library. No sample output, see [Requirements](#requirements).

 * examples/fever-check.py
   - Uses a modified Adafruit_GPIO library to talk to a DS18B20 over 1-wire, and control some LEDs with standard GPIO, and update an I2C Seven Segment display with the temperature reading. See the wiring diagram:

  ![Fever-Check Diagram](resources/fever-check-diagram.png)

   - No sample output, see [Requirements](#requirements).
