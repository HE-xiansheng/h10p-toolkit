"""命令定义 — F1 D9 和 UBX 私有协议命令数据与构建函数。"""


# --- 常用波特率列表 ---

DEFAULT_BAUDS = [9600, 38400, 57600, 115200, 230400, 460800, 921600]


# --- Allystar F1 D9 协议命令 ---

COMMANDS = [
    ("set NMEA output rate 5Hz", "F1 D9 06 42 14 00 00 05 38 00 C8 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 61 05"),
    ("enable NMEA GGA", "F1 D9 06 01 03 00 F0 00 01 FB 10"),
    ("enable NMEA GLL", "F1 D9 06 01 03 00 F0 01 01 FC 12"),
    ("enable NMEA GSA", "F1 D9 06 01 03 00 F0 02 01 FD 14"),
    ("enable NMEA GSV", "F1 D9 06 01 03 00 F0 03 01 FE 16"),
    ("enable NMEA RMC", "F1 D9 06 01 03 00 F0 04 01 FF 18"),
    ("enable NMEA VTG", "F1 D9 06 01 03 00 F0 05 01 00 1A"),
    ("enable NMEA GST", "F1 D9 06 01 03 00 F0 07 01 02 1E"),
    ("enable NMEA ZDA", "F1 D9 06 01 03 00 F0 08 01 03 20"),
    ("disable UBX NAV-PVT", "F1 D9 06 01 03 00 01 07 00 12 50"),
    ("disable RTCM 1077", "F1 D9 06 01 04 00 F8 4D 00 FF 4F 15"),
    ("disable RTCM 1087", "F1 D9 06 01 04 00 F8 57 00 FF 59 33"),
    ("disable RTCM 1097", "F1 D9 06 01 04 00 F8 61 00 FF 63 51"),
    ("disable RTCM 1117", "F1 D9 06 01 04 00 F8 75 00 FF 77 8D"),
    ("disable RTCM 1127", "F1 D9 06 01 04 00 F8 7F 00 FF 81 AB"),
    ("disable RTCM 1005", "F1 D9 06 01 04 00 F8 05 00 FF 07 3D"),
]

DISABLE_NMEA_GST = (
    "disable NMEA GST",
    "F1 D9 06 01 03 00 F0 07 00 01 1D",
)

SAVE_CONFIG = ("save config", "F1 D9 06 09 08 00 00 00 00 00 2F 00 00 00 46 B7")

# F1 D9 版本查询命令
VERSION_QUERY = bytes.fromhex("F1 D9 0A 04 00 00 0E 34")

# --- UBX 协议命令 ---

DISABLE_UBX_NAV_PVT_CURRENT_PORT = (
    "disable UBX NAV-PVT current port",
    "B5 62 06 01 03 00 01 07 00 12 50",
)
DISABLE_UBX_NAV_PVT_ALL_PORTS = (
    "disable UBX NAV-PVT all ports",
    "B5 62 06 01 08 00 01 07 00 00 00 00 00 00 17 DC",
)

UBX_NMEA_MESSAGES = [
    ("NMEA GGA", 0xF0, 0x00),
    ("NMEA GLL", 0xF0, 0x01),
    ("NMEA GSA", 0xF0, 0x02),
    ("NMEA GSV", 0xF0, 0x03),
    ("NMEA RMC", 0xF0, 0x04),
    ("NMEA VTG", 0xF0, 0x05),
    ("NMEA ZDA", 0xF0, 0x08),
    ("NMEA GST", 0xF0, 0x07),
]

UBX_BINARY_MESSAGES = [
    ("UBX NAV-PVT", 0x01, 0x07),
    ("UBX NAV-POSECEF", 0x01, 0x01),
    ("UBX NAV-POSLLH", 0x01, 0x02),
    ("UBX NAV-STATUS", 0x01, 0x03),
    ("UBX NAV-DOP", 0x01, 0x04),
    ("UBX NAV-VELNED", 0x01, 0x12),
]


def from_hex(text):
    """将空格分隔的十六进制字符串转为 bytes。"""
    return bytes.fromhex(text.replace(" ", ""))


def ubx_packet(msg_class, msg_id, payload):
    """构建 UBX 协议数据包（含校验和）。"""
    header = bytes([0xB5, 0x62, msg_class, msg_id, len(payload) & 0xFF, len(payload) >> 8])
    ck_a = 0
    ck_b = 0

    for byte in header[2:] + payload:
        ck_a = (ck_a + byte) & 0xFF
        ck_b = (ck_b + ck_a) & 0xFF

    return header + payload + bytes([ck_a, ck_b])


def cfg_msg_all_ports(msg_class, msg_id, rate):
    """UBX-CFG-MSG：在所有端口上设置消息输出速率。"""
    payload = bytes([msg_class, msg_id, rate, rate, rate, rate, rate, 0])
    return ubx_packet(0x06, 0x01, payload)


def cfg_rate_5hz():
    """UBX-CFG-RATE：设置 5Hz 输出速率。"""
    payload = bytes([0xC8, 0x00, 0x01, 0x00, 0x00, 0x00])
    return ubx_packet(0x06, 0x08, payload)


def cfg_save_ubx():
    """UBX-CFG-CFG：保存当前配置到 BBR/Flash。"""
    payload = bytes([
        0x00, 0x00, 0x00, 0x00,
        0x1F, 0x1F, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00,
        0x17,
    ])
    return ubx_packet(0x06, 0x09, payload)
