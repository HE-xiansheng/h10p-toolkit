"""版本查询逻辑 — 发送 F1 D9 版本查询命令并读取响应。"""

import io

from . import commands
from . import serial_io


def query_version(device, opts):
    """发送版本查询命令，返回 (data, captured_stdout)。

    opts 字典支持：
        baud: 波特率
        seconds: 读取等待秒数
    """
    import contextlib

    buf = io.StringIO()

    def run():
        with contextlib.redirect_stdout(buf):
            port = serial_io.open_serial(device, opts["baud"])
            try:
                port.write(commands.VERSION_QUERY)
                port.flush()
                print(f"sent version query: {commands.VERSION_QUERY.hex(' ').upper()}")
                return port.read_for(opts["seconds"])
            finally:
                port.close()

    return run(), buf.getvalue()