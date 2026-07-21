"""格式化输出 — ASCII 预览和十六进制 dump。"""

import string


def ascii_preview(data, limit=800):
    """将二进制数据转换为可打印 ASCII 预览。不可打印字节用 '.' 替换。"""
    out = []

    for byte in data[:limit]:
        if byte in (10, 13):
            out.append("\n")
        elif byte == 9:
            out.append("\t")
        elif 32 <= byte <= 126:
            out.append(chr(byte))
        else:
            out.append(".")

    return "".join(out)


def hexdump(data, limit=256):
    """以标准 hexdump 格式输出二进制数据。"""
    lines = []

    for offset in range(0, min(len(data), limit), 16):
        chunk = data[offset:offset + 16]
        hex_part = " ".join(f"{byte:02X}" for byte in chunk)
        ascii_part = "".join(chr(byte) if 32 <= byte <= 126 else "." for byte in chunk)
        lines.append(f"{offset:04X}  {hex_part:<47}  {ascii_part}")

    return "\n".join(lines)