"""配置刷写逻辑 — 发送命令序列、验证 NMEA 输出。"""

import io
import time

from . import commands
from . import serial_io


def send_command(port, name, hex_text, delay):
    """发送 F1 D9 格式的十六进制命令。"""
    payload = commands.from_hex(hex_text)
    port.write(payload)
    port.flush()
    print(f"sent: {name} ({len(payload)} bytes)")
    time.sleep(delay)


def send_bytes(port, name, payload, delay):
    """发送已经构建好的二进制命令包。"""
    port.write(payload)
    port.flush()
    print(f"sent: {name} ({len(payload)} bytes)")
    time.sleep(delay)


def send_flash_sequence(device, opts):
    """发送完整的刷写命令序列，返回 (data, captured_stdout)。

    opts 字典支持：
        baud: 波特率
        seconds: 回读验证秒数
        save: 是否保存配置
        disable_rtcm: 是否关闭 RTCM 输出
        disable_ubx: 是否关闭 UBX NAV-PVT 输出
        disable_gst: 是否关闭 NMEA GST 输出
    """
    import contextlib

    buf = io.StringIO()

    def run():
        with contextlib.redirect_stdout(buf):
            port = serial_io.open_serial(device, opts["baud"])
            try:
                for name, hex_text in commands.COMMANDS:
                    if not opts["disable_rtcm"] and name.startswith("disable RTCM"):
                        continue
                    if not opts["disable_ubx"] and name.startswith("disable UBX"):
                        continue
                    if opts.get("disable_gst", False) and name == "enable NMEA GST":
                        continue
                    send_command(port, name, hex_text, 0.12)

                if opts.get("disable_gst", False):
                    send_command(port, *commands.DISABLE_NMEA_GST, delay=0.12)

                if opts["save"]:
                    send_command(port, *commands.SAVE_CONFIG, delay=0.12)

                print(f"\nreading back for {opts['seconds']:.1f}s...")
                return port.read_for(opts["seconds"])
            finally:
                port.close()

    return run(), buf.getvalue()


def verify_nmea(device, opts):
    """验证设备是否输出 NMEA 数据，返回原始数据 bytes。"""
    return serial_io.read_sample(device, opts["baud"], opts["seconds"])
