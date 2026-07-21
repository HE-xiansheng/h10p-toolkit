"""NMEA/RTCM 数据分析 — 从串口数据中提取和识别协议内容。"""

import re
import string


NMEA_RE = re.compile(rb"\$[A-Z0-9]{5},[^\r\n]*\*[0-9A-Fa-f]{2}")


def find_nmea(data):
    """在二进制数据中查找所有完整的 NMEA 语句，返回 ASCII 字符串列表。"""
    sentences = []
    for match in NMEA_RE.finditer(data):
        try:
            sentences.append(match.group(0).decode("ascii", "replace"))
        except UnicodeDecodeError:
            pass
    return sentences


def count_rtcm3_frames(data):
    """统计 RTCM3 帧数量（以 0xD3 为前导码，计算 6+N 长度）。"""
    count = 0
    i = 0
    while i + 6 <= len(data):
        if data[i] != 0xD3:
            i += 1
            continue
        length = ((data[i + 1] & 0x03) << 8) | data[i + 2]
        frame_len = length + 6
        if length <= 1023 and i + frame_len <= len(data):
            count += 1
            i += frame_len
        else:
            i += 1
    return count


def printable_ratio(data):
    """返回数据中可打印字符的比例。"""
    if not data:
        return 0.0
    allowed = set(bytes(string.printable, "ascii")) | {ord("\r"), ord("\n"), ord("\t")}
    printable = sum(1 for byte in data if byte in allowed)
    return printable / len(data)


def summarize_nmea(sentences):
    """从 NMEA 语句列表中提取摘要（GGA 定位信息、RMC 状态、PHDANT 厂商句）。"""
    summaries = []
    for sentence in sentences[:20]:
        body = sentence[1:].split("*", 1)[0]
        fields = body.split(",")
        kind = fields[0][2:] if fields and len(fields[0]) >= 5 else fields[0]

        if kind == "GGA" and len(fields) >= 8:
            summaries.append(
                f"GGA: fix_quality={fields[6] or 'empty'}, satellites={fields[7] or 'empty'}, "
                f"lat={fields[2] or 'empty'}, lon={fields[4] or 'empty'}"
            )
        elif kind == "RMC" and len(fields) >= 3:
            summaries.append(f"RMC: status={fields[2] or 'empty'}")
        elif sentence.startswith("$PHDANT"):
            summaries.append(f"PHDANT: {sentence}")

    return summaries


def analyze(data):
    """综合分析串口数据：判断属于 NMEA / RTCM3 / 二进制 / 无法识别。

    返回 (verdict, nmea_sentences, rtcm_count, printable_ratio)。
    """
    nmea = find_nmea(data)
    rtcm_count = count_rtcm3_frames(data)
    ratio = printable_ratio(data)

    if nmea:
        verdict = "NMEA detected"
    elif rtcm_count:
        verdict = "RTCM3/binary detected, not NMEA"
    elif ratio < 0.45 and data:
        verdict = "mostly binary or wrong baud"
    elif data:
        verdict = "text-like data, but no complete NMEA sentence"
    else:
        verdict = "no data"

    return verdict, nmea, rtcm_count, ratio