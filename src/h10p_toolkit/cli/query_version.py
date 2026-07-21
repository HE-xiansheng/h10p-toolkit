#!/usr/bin/env python3
"""CLI 入口：版本查询工具 — 发送版本查询命令并分析响应。"""

import argparse
import sys

from h10p_toolkit import commands, formatting, serial_io


def main():
    parser = argparse.ArgumentParser(
        description="Send a DataGNSS/Allystar version query and check whether RX0 accepts commands."
    )
    parser.add_argument("device", help="serial device, for example /dev/ttyACM0")
    parser.add_argument("--baud", type=int, default=230400)
    parser.add_argument("--seconds", type=float, default=3.0)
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
        port.write(commands.VERSION_QUERY)
        port.flush()
        print(f"sent version query: {commands.VERSION_QUERY.hex(' ').upper()}")
        data = port.read_for(args.seconds)
    finally:
        port.close()

    print(f"bytes read: {len(data)}")
    f1d9_count = data.count(b"\xF1\xD9")
    b562_count = data.count(b"\xB5\x62")
    print(f"F1 D9 frames/markers: {f1d9_count}")
    print(f"B5 62 frames/markers: {b562_count}")

    if b"\xF1\xD9" in data:
        print("verdict: command path is probably working; receiver returned Allystar/DataGNSS binary.")
    elif b"\xB5\x62" in data:
        print("verdict: receiver is still only streaming UBX-like binary; TX->RX0 may be wrong, or this firmware ignores F1 D9 commands on this port.")
    elif data:
        print("verdict: data received, but no recognizable DataGNSS/UBX marker.")
    else:
        print("verdict: no data received.")

    if data:
        print("\nASCII preview:")
        print(formatting.ascii_preview(data))
        print("\nHex preview:")
        print(formatting.hexdump(data))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())