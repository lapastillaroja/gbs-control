# Experimental 24 kHz output for regular GBS-Control

This branch targets the regular GBS8200/8220 with an ESP8266 controller.
Select **24 kHz** for automatic fitting of supported VGA inputs. The display
and manual overrides are in Developer Mode. See [input timings and validation](24khz-app-profiles.md).

The standard 480→384 path uses fractional rate 1024, decimation 0, Y/UV
scaling enabled and VDS vertical interpolation bypassed. The input detector
selects the capture window, memory stride and vertical reduction for the
source. The display sets output timing.

## Build

```sh
python3 -m venv .venv
.venv/bin/pip install platformio==6.2.0
.venv/bin/pio run -e d1_mini_384p
# Optional diagnostic firmware:
.venv/bin/pio run -e d1_mini_bench
```

Normal builds omit volatile bench-register HTTP access. Bench builds enable
the [register transaction API](live-bench-config.md). Both include the same
user-facing profiles. Building does not flash the device.

## Generated files and tests

```sh
python3 tools/generate_384p.py
python3 tools/generate_24khz_profiles.py
python3 tools/generate_webui.py
python3 -m unittest discover -s tests -v
node tests/test_24khz_ui.js
```

The geometry compile check requires a C++17 compiler (`CXX` may select one).
The owner reports successful 4:3 gameplay with several NAOMI games on an MS9-29. Nominal/internal frequency readbacks
are not connector-level measurements. The Toei's short-raster repetition is
unresolved at the standard near60Hz timing; its separate profile uses a lower
refresh rate and fits the complete picture.

Private findings, successful/failed trials, camera tooling, recovery notes and
notebook setup are maintained in
[gbs-bench](https://github.com/lapastillaroja/gbs-bench).
