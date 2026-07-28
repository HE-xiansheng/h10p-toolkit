# Findings

- The F1 D9 command list is in `src/h10p_toolkit/commands.py`.
- The CLI sends every entry in `commands.COMMANDS` in `src/h10p_toolkit/cli/enable_nmea.py`.
- The Web station exposes checkbox options and calls a JSON API in `src/h10p_toolkit/web_station.py`.
- The previously attempted GST-disable command ending in `17` has an incorrect checksum. The corrected command is `F1 D9 06 01 03 00 F0 07 00 01 1D`.
- Existing defaults already disable common RTCM output and UBX NAV-PVT; GST should be independently selectable.
