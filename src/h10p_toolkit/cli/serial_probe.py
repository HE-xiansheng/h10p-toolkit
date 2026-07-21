#!/usr/bin/env python3
"""CLI 入口：串口探测工具 — 扫描/探测 GNSS 接收机串口数据。"""

import argparse
import os
import sys

from h10p_toolkit import commands, serial_io, data_analysis, formatting


def _list_hint():
    """跨平台串口搜索提示。"""
    if os.name == "nt":
        return "COM3"
    return "/dev/ttyACM0"


def main():
    parser = argparse.ArgumentParser(description="Probe a GNSS serial port for H10P NMEA/RTCM output.")
    parser.add_argument("device", nargs="?", help=f"serial device, for example {_list_hint()}")
    parser.add_argument("--baud", type=int, default=230400, help="baud rate for single probe")
    parser.add_argument("--seconds", type=float, default=3.0, help="capture time per baud")
    parser.add_argument("--scan", action="store_true", help="scan common GNSS baud rates")
    args = parser.parse_args()

    devices = serial_io.list_serial_devices()

    if not args.device:
        if not devices:
            print("No serial devices found. Check USB connections.")
            return 2

        if len(devices) > 1:
            print("Serial devices found:")
            for device in devices:
                print(f"  {device}")
            print("\nRun again with the device path, for example:")
            print(f"  python3 {sys.argv[0]} {devices[0]} --scan")
            return 2

        args.device = devices[0]
        print(f"Using detected device: {args.device}")

    bauds = commands.DEFAULT_BAUDS if args.scan else [args.baud]
    found = False

    for baud in bauds:
        print(f"\n=== {args.device} @ {baud} baud for {args.seconds:.1f}s ===")

        try:
            data = serial_io.read_sample(args.device, baud, args.seconds)
        except PermissionError:
            print("ERROR: permission denied. Try: sudo usermod -a -G dialout $USER, then log out/in.")
            continue
        except OSError as exc:
            print(f"ERROR: {exc}")
            continue
        except ValueError as exc:
            print(f"ERROR: {exc}")
            continue

        verdict, nmea, rtcm_count, ratio = data_analysis.analyze(data)
        print(f"bytes: {len(data)}")
        print(f"printable_ratio: {ratio:.2f}")
        print(f"verdict: {verdict}")

        if nmea:
            print("\nNMEA sentences:")
            for sentence in nmea[:10]:
                print(sentence)

            summaries = data_analysis.summarize_nmea(nmea)
            if summaries:
                print("\nNMEA summary:")
                for item in summaries[:10]:
                    print(item)

        if rtcm_count:
            print(f"\nRTCM3 frame-like packets: {rtcm_count}")

        if data:
            print("\nASCII preview:")
            print(formatting.ascii_preview(data))
            print("\nHex preview:")
            print(formatting.hexdump(data))

        found = found or bool(nmea)

    if args.scan and not found:
        print("\nNo NMEA detected at scanned baud rates.")
        print("Check TXD0/RXD0 wiring, common GND, 8N1 format, and whether the receiver is configured to output NMEA.")

    return 0 if found else 1


if __name__ == "__main__":
    raise SystemExit(main())