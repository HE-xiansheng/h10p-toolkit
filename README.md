# H10P Toolkit

DataGNSS / Allystar F1 D9 GNSS 接收机配置工具集。

## 功能

- **串口探测** (`h10p-probe`)：扫描串口，检测 NMEA/RTCM/UBX 输出
- **NMEA 刷写** (`h10p-enable-nmea`)：配置接收机输出 NMEA 语句
- **版本查询** (`h10p-query-version`)：发送 F1 D9 版本查询命令
- **Web 上位机** (`h10p-station`)：浏览器 GUI 配置工具

## 安装

```bash
cd h10p-toolkit
pip install -e .
```

## 使用

```bash
# 探测串口
h10p-probe /dev/ttyACM0 --scan

# 刷写 NMEA 输出
h10p-enable-nmea /dev/ttyACM0 --baud 230400

# 刷写 NMEA 输出并关闭 GST
h10p-enable-nmea /dev/ttyACM0 --baud 230400 --disable-gst

# 版本查询
h10p-query-version /dev/ttyACM0

# 启动 Web 上位机
h10p-station --port 8765
```

或直接用 Python 模块运行：

```bash
python -m h10p_toolkit.cli.serial_probe /dev/ttyACM0 --scan
python -m h10p_toolkit.cli.enable_nmea /dev/ttyACM0
python -m h10p_toolkit.cli.query_version /dev/ttyACM0
python -m h10p_toolkit.cli.station --port 8765
```

Web 上位机默认勾选“关闭 NMEA GST 输出”。如果需要 GST 输出，可取消该选项后再刷写。

## 支持的接收机

- DataGNSS H10P 及兼容的 Allystar F1 D9 协议接收机
- 支持 u-blox UBX 协议的接收机（通过 `--ubx-nmea` 参数）
