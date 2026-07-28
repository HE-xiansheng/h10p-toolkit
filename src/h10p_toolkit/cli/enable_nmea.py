#!/usr/bin/env python3
"""CLI 入口：NMEA 配置刷写工具 — 配置 H10P 接收机输出 NMEA。"""

import argparse
import sys

from h10p_toolkit import commands, configurator, data_analysis, formatting, serial_io


def main():
    parser = argparse.ArgumentParser(description="Configure a DataGNSS H10P-like receiver for Rover NMEA output.")
    parser.add_argument("device", help="serial device, for example /dev/ttyACM0 or /dev/ttyUSB0")
    parser.add_argument("--baud", type=int, default=230400, help="receiver baud rate")
    parser.add_argument("--delay", type=float, default=0.12, help="delay between commands")
    parser.add_argument("--no-save", action="store_true", help="do not save config to receiver flash")
    parser.add_argument("--disable-ubx", action="store_true", help="also send UBX commands to disable NAV-PVT binary output")
    parser.add_argument("--disable-gst", action="store_true", help="disable NMEA GST output")
    parser.add_argument("--ubx-nmea", action="store_true", help="use UBX CFG-MSG commands to enable NMEA and disable UBX binary")
    parser.add_argument("--verify-seconds", type=float, default=3.0, help="read-back time after configuration")
    args = parser.parse_args()

    try:
        port = serial_io.open_serial(args.device, args.baud)
    except PermissionError:
        print("ERROR: permission denied. Close QGC/CuteCom and check dialout permissions.", file=sys.stderr)
        return 2
    except Exception as exc:
        print(f"ERROR: cannot open {args.device}: {exc}", file=sys.stderr)
        return 2

    try:
        if args.ubx_nmea:
            configurator.send_bytes(port, "UBX set output rate 5Hz", commands.cfg_rate_5hz(), args.delay)

            for name, msg_class, msg_id in commands.UBX_NMEA_MESSAGES:
                rate = 0 if args.disable_gst and (msg_class, msg_id) == (0xF0, 0x07) else 1
                action = "disable" if rate == 0 else "enable"
                configurator.send_bytes(port, f"UBX {action} {name} all ports",
                                        commands.cfg_msg_all_ports(msg_class, msg_id, rate), args.delay)

            for name, msg_class, msg_id in commands.UBX_BINARY_MESSAGES:
                configurator.send_bytes(port, f"UBX disable {name} all ports",
                                        commands.cfg_msg_all_ports(msg_class, msg_id, 0), args.delay)

        else:
            for name, hex_text in commands.COMMANDS:
                if args.disable_gst and name == "enable NMEA GST":
                    continue
                configurator.send_command(port, name, hex_text, args.delay)

            if args.disable_gst:
                configurator.send_command(port, *commands.DISABLE_NMEA_GST, delay=args.delay)

        if args.disable_ubx:
            configurator.send_command(port, *commands.DISABLE_UBX_NAV_PVT_CURRENT_PORT, delay=args.delay)
            configurator.send_command(port, *commands.DISABLE_UBX_NAV_PVT_ALL_PORTS, delay=args.delay)

        if not args.no_save:
            if args.ubx_nmea:
                configurator.send_bytes(port, "UBX save config", commands.cfg_save_ubx(), args.delay)
            else:
                configurator.send_command(port, *commands.SAVE_CONFIG, delay=args.delay)

        print(f"\nreading back for {args.verify_seconds:.1f}s...")
        data = port.read_for(args.verify_seconds)
    finally:
        port.close()

    sentences = data_analysis.find_nmea(data)
    print(f"bytes read: {len(data)}")

    if sentences:
        print("NMEA detected:")
        for sentence in sentences[:10]:
            print(sentence.decode("ascii", "replace") if isinstance(sentence, bytes) else sentence)
        return 0

    print("No complete NMEA sentence detected.")

    if data.startswith(b"\xb5\x62") or b"\xb5\x62" in data[:128]:
        print("UBX binary is still present. Re-run with --disable-ubx if you need pure NMEA output.")

    if data:
        print("\nASCII preview:")
        print(formatting.ascii_preview(data))

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
