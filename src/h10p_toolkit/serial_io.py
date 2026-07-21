"""串口 I/O 基元 — 跨平台串口打开、配置、读写（基于 pySerial）。"""

import time

import serial
import serial.tools.list_ports


class SerialPort:
    """pySerial 包装器，提供与旧版 fd 兼容的串口操作接口。"""

    def __init__(self, device, baud):
        self._port = serial.Serial(device, baud, timeout=0.2)

    def write(self, data):
        self._port.write(data)

    def flush(self):
        self._port.flush()

    def close(self):
        if self._port and self._port.is_open:
            self._port.close()

    def read_for(self, seconds):
        """从已打开的串口读取指定秒数，返回拼接后的 bytes。"""
        deadline = time.monotonic() + seconds
        chunks = []
        while time.monotonic() < deadline:
            data = self._port.read(4096)
            if data:
                chunks.append(data)
        return b"".join(chunks)


def open_serial(device, baud):
    """打开串口并配置波特率，返回 SerialPort 对象。"""
    return SerialPort(device, baud)


def read_sample(device, baud, seconds):
    """打开设备 → 读取指定秒数 → 关闭，返回 bytes。"""
    port = SerialPort(device, baud)
    try:
        return port.read_for(seconds)
    finally:
        port.close()


def read_for(port, seconds):
    """从已打开的 SerialPort 读取指定秒数，返回 bytes。"""
    return port.read_for(seconds)


def list_serial_devices():
    """返回系统中所有串口设备路径列表（字符串列表）。"""
    return [p.device for p in sorted(serial.tools.list_ports.comports(), key=lambda x: x.device)]


def list_ports():
    """返回串口详细信息列表，每项含 path/model/serial/vendor。"""
    result = []
    for p in sorted(serial.tools.list_ports.comports(), key=lambda x: x.device):
        result.append({
            "path": p.device,
            "model": p.description or "",
            "serial": p.serial_number or "",
            "vendor": p.manufacturer or "",
        })
    return result


def device_exists(device):
    """检查串口设备是否存在（跨平台）。"""
    if not device:
        return False
    import os
    if os.path.exists(device):
        return True
    return any(p.device == device for p in serial.tools.list_ports.comports())