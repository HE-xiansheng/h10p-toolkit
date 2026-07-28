"""Web 上位机 — 浏览器界面配置 H10P 接收机。"""

import io
import json
import os
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import commands
from . import configurator
from . import data_analysis
from . import formatting
from . import serial_io
from . import version_query

BAUDS = [9600, 38400, 57600, 115200, 230400, 460800, 921600]

INDEX_HTML = r"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>H10P NMEA 上位机</title>
  <style>
    :root {
      color-scheme: light;
      --bg: #f4f6f8;
      --panel: #ffffff;
      --line: #d8dee6;
      --text: #17202a;
      --muted: #657080;
      --primary: #1769aa;
      --primary-dark: #0f4f82;
      --ok: #18794e;
      --warn: #a05a00;
      --bad: #b42318;
      --code: #101820;
      --code-text: #d6e4f0;
    }

    * { box-sizing: border-box; }

    body {
      margin: 0;
      min-height: 100vh;
      font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      background: var(--bg);
      color: var(--text);
    }

    .app {
      min-height: 100vh;
      display: grid;
      grid-template-rows: auto 1fr;
    }

    header {
      border-bottom: 1px solid var(--line);
      background: #ffffff;
      padding: 12px 18px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
    }

    h1 {
      margin: 0;
      font-size: 18px;
      font-weight: 650;
      letter-spacing: 0;
    }

    .header-meta {
      color: var(--muted);
      font-size: 13px;
      white-space: nowrap;
    }

    main {
      display: grid;
      grid-template-columns: 380px minmax(0, 1fr);
      gap: 14px;
      padding: 14px;
    }

    section {
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      min-width: 0;
    }

    .controls {
      padding: 14px;
      display: flex;
      flex-direction: column;
      gap: 14px;
    }

    .group {
      display: grid;
      gap: 8px;
    }

    .group-title {
      margin: 0;
      color: var(--muted);
      font-size: 12px;
      font-weight: 650;
      text-transform: uppercase;
    }

    label {
      display: grid;
      gap: 5px;
      font-size: 13px;
      color: var(--muted);
    }

    select, input {
      width: 100%;
      height: 36px;
      border: 1px solid var(--line);
      border-radius: 6px;
      padding: 0 10px;
      font-size: 14px;
      background: #fff;
      color: var(--text);
    }

    .row {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 10px;
    }

    .button-row {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 10px;
    }

    button {
      height: 38px;
      border: 1px solid var(--line);
      border-radius: 6px;
      background: #fff;
      color: var(--text);
      font-size: 14px;
      font-weight: 600;
      cursor: pointer;
    }

    button:hover { border-color: #aab4c0; }
    button:disabled { opacity: 0.55; cursor: wait; }

    .primary {
      background: var(--primary);
      border-color: var(--primary);
      color: #fff;
    }

    .primary:hover {
      background: var(--primary-dark);
      border-color: var(--primary-dark);
    }

    .wide { grid-column: 1 / -1; }

    .checks {
      display: grid;
      gap: 8px;
      font-size: 14px;
    }

    .checks label {
      display: flex;
      align-items: center;
      gap: 8px;
      color: var(--text);
    }

    input[type="checkbox"] {
      width: 16px;
      height: 16px;
    }

    .status {
      border-top: 1px solid var(--line);
      padding-top: 12px;
      display: grid;
      gap: 7px;
      font-size: 13px;
      color: var(--muted);
    }

    .status strong { color: var(--text); }
    .ok { color: var(--ok); }
    .warn { color: var(--warn); }
    .bad { color: var(--bad); }

    .output {
      display: grid;
      grid-template-rows: auto minmax(0, 1fr);
      min-height: calc(100vh - 92px);
    }

    .output-head {
      padding: 12px 14px;
      border-bottom: 1px solid var(--line);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
    }

    .output-head h2 {
      margin: 0;
      font-size: 15px;
    }

    .badge {
      border: 1px solid var(--line);
      border-radius: 999px;
      padding: 4px 9px;
      font-size: 12px;
      color: var(--muted);
      background: #f8fafc;
    }

    pre {
      margin: 0;
      padding: 14px;
      overflow: auto;
      background: var(--code);
      color: var(--code-text);
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, "Liberation Mono", monospace;
      font-size: 12px;
      line-height: 1.45;
      white-space: pre-wrap;
      word-break: break-word;
    }

    @media (max-width: 900px) {
      main { grid-template-columns: 1fr; }
      .output { min-height: 540px; }
      header { align-items: flex-start; flex-direction: column; }
      .header-meta { white-space: normal; }
    }
  </style>
</head>
<body>
  <div class="app">
    <header>
      <h1>H10P NMEA 上位机</h1>
      <div class="header-meta">DataGNSS / Allystar F1 D9 配置工具</div>
    </header>

    <main>
      <section class="controls">
        <div class="group">
          <p class="group-title">串口</p>
          <label>
            设备
            <select id="device"></select>
          </label>
          <div class="row">
            <label>
              波特率
              <select id="baud"></select>
            </label>
            <label>
              验证秒数
              <input id="seconds" type="number" min="1" max="30" step="1" value="10">
            </label>
          </div>
          <div class="button-row">
            <button id="refresh">刷新串口</button>
            <button id="query">版本查询</button>
          </div>
        </div>

        <div class="group">
          <p class="group-title">刷写</p>
          <div class="checks">
            <label><input id="save" type="checkbox" checked> 保存到接收机配置</label>
            <label><input id="disable-rtcm" type="checkbox" checked> 关闭常见 RTCM 输出</label>
            <label><input id="disable-ubx" type="checkbox" checked> 关闭 UBX NAV-PVT 输出</label>
            <label><input id="disable-gst" type="checkbox" checked> 关闭 NMEA GST 输出</label>
          </div>
          <button id="flash" class="primary">刷写 NMEA 输出</button>
          <div class="button-row">
            <button id="verify">验证 NMEA</button>
            <button id="scan">扫描波特率</button>
          </div>
        </div>

        <div class="status">
          <div>当前状态：<strong id="state">空闲</strong></div>
          <div>判断：<strong id="verdict">未验证</strong></div>
          <div>设备说明：<span id="device-info">未选择</span></div>
        </div>
      </section>

      <section class="output">
        <div class="output-head">
          <h2>日志</h2>
          <span class="badge" id="bytes">0 bytes</span>
        </div>
        <pre id="log">准备就绪。先选择 USB 转串口设备，然后点击"刷写 NMEA 输出"。</pre>
      </section>
    </main>
  </div>

  <script>
    const bauds = __BAUDS__;
    const $ = (id) => document.getElementById(id);

    function setBusy(busy, label) {
      $("state").textContent = busy ? label : "空闲";
      for (const el of document.querySelectorAll("button, select, input")) {
        el.disabled = busy;
      }
    }

    function appendLog(text) {
      $("log").textContent = text || "";
      $("log").scrollTop = $("log").scrollHeight;
    }

    function payload() {
      return {
        device: $("device").value,
        baud: Number($("baud").value),
        seconds: Number($("seconds").value),
        save: $("save").checked,
        disable_rtcm: $("disable-rtcm").checked,
        disable_ubx: $("disable-ubx").checked,
        disable_gst: $("disable-gst").checked
      };
    }

    async function api(path, body, busyLabel) {
      if (!payload().device && path !== "/api/ports") {
        appendLog("没有选择串口设备。");
        return;
      }

      setBusy(true, busyLabel);

      try {
        const res = await fetch(path, {
          method: "POST",
          headers: {"Content-Type": "application/json"},
          body: JSON.stringify(body || payload())
        });
        const data = await res.json();
        $("verdict").textContent = data.verdict || "完成";
        $("verdict").className = data.ok ? "ok" : (data.warn ? "warn" : "bad");
        $("bytes").textContent = `${data.bytes || 0} bytes`;
        appendLog(data.log || JSON.stringify(data, null, 2));
      } catch (err) {
        $("verdict").textContent = "请求失败";
        $("verdict").className = "bad";
        appendLog(String(err));
      } finally {
        setBusy(false, "");
      }
    }

    async function refreshPorts() {
      setBusy(true, "刷新串口");
      try {
        const res = await fetch("/api/ports");
        const data = await res.json();
        const select = $("device");
        const old = select.value;
        select.innerHTML = "";

        if (!data.ports.length) {
          const option = document.createElement("option");
          option.value = "";
          option.textContent = "未发现 /dev/ttyUSB* 或 /dev/ttyACM*";
          select.appendChild(option);
          $("device-info").textContent = "未发现设备";
        } else {
          for (const port of data.ports) {
            const option = document.createElement("option");
            option.value = port.path;
            option.textContent = `${port.path}${port.model ? " - " + port.model : ""}`;
            select.appendChild(option);
          }
          if ([...select.options].some((o) => o.value === old)) {
            select.value = old;
          }
          window.portsCache = data.ports;
          updateDeviceInfo(data.ports);
        }
        appendLog(data.log || "串口列表已刷新。");
      } finally {
        setBusy(false, "");
      }
    }

    function updateDeviceInfo(portsCache) {
      const chosen = $("device").value;
      const port = (portsCache || window.portsCache || []).find((item) => item.path === chosen);
      $("device-info").textContent = port ? `${port.model || "未知设备"} ${port.serial || ""}`.trim() : chosen || "未选择";
    }

    function initBauds() {
      const select = $("baud");
      select.innerHTML = "";
      for (const baud of bauds) {
        const option = document.createElement("option");
        option.value = baud;
        option.textContent = String(baud);
        select.appendChild(option);
      }
      select.value = "230400";
    }

    async function loadPorts() {
      const res = await fetch("/api/ports");
      const data = await res.json();
      window.portsCache = data.ports;
      const select = $("device");
      select.innerHTML = "";
      if (!data.ports.length) {
        const option = document.createElement("option");
        option.value = "";
        option.textContent = "未发现串口设备";
        select.appendChild(option);
      } else {
        for (const port of data.ports) {
          const option = document.createElement("option");
          option.value = port.path;
          option.textContent = `${port.path}${port.model ? " - " + port.model : ""}`;
          select.appendChild(option);
        }
      }
      updateDeviceInfo(data.ports);
    }

    $("refresh").addEventListener("click", refreshPorts);
    $("device").addEventListener("change", () => updateDeviceInfo());
    $("flash").addEventListener("click", () => api("/api/flash", payload(), "刷写 NMEA"));
    $("verify").addEventListener("click", () => api("/api/verify", payload(), "验证 NMEA"));
    $("query").addEventListener("click", () => api("/api/query", payload(), "版本查询"));
    $("scan").addEventListener("click", () => api("/api/scan", payload(), "扫描波特率"));

    initBauds();
    loadPorts();
  </script>
</body>
</html>
"""


def json_response(handler, status, payload):
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


def text_response(handler, status, text, content_type="text/html; charset=utf-8"):
    body = text.encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", content_type)
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


def read_json(handler):
    length = int(handler.headers.get("Content-Length", "0") or "0")
    if length <= 0:
        return {}
    return json.loads(handler.rfile.read(length).decode("utf-8"))


def device_properties(path):
    props = {"path": path, "model": "", "serial": "", "vendor": ""}
    if os.name == "nt":
        return props

    try:
        result = subprocess.run(
            ["udevadm", "info", "-q", "property", "-n", path],
            check=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=1.5,
        )
    except (OSError, subprocess.SubprocessError):
        return props

    for line in result.stdout.splitlines():
        key, _, value = line.partition("=")
        if key == "ID_MODEL":
            props["model"] = value.replace("_", " ")
        elif key == "ID_SERIAL_SHORT":
            props["serial"] = value
        elif key == "ID_VENDOR":
            props["vendor"] = value.replace("_", " ")

    return props


def list_ports():
    """返回系统串口设备详情列表（跨平台）。"""
    return serial_io.list_ports()


def require_device(data):
    device = str(data.get("device", "")).strip()
    if not device:
        raise ValueError("没有选择串口设备")
    if not serial_io.device_exists(device):
        raise ValueError(f"串口设备不存在: {device}")
    return device


def request_options(data):
    return {
        "baud": int(data.get("baud", 230400)),
        "seconds": max(1, min(30, int(float(data.get("seconds", 10))))),
        "save": bool(data.get("save", True)),
        "disable_rtcm": bool(data.get("disable_rtcm", True)),
        "disable_ubx": bool(data.get("disable_ubx", True)),
        "disable_gst": bool(data.get("disable_gst", True)),
    }


def open_configured_port(device, baud):
    """打开串口并配置波特率（兼容旧接口）。"""
    return serial_io.open_serial(device, baud)


def scan_bauds(device, seconds):
    """扫描所有波特率，返回 (found, log_text, total_bytes)。"""
    log = []
    found = False
    total_bytes = 0

    for baud in BAUDS:
        sample_seconds = min(seconds, 3)
        log.append(f"\n=== {device} @ {baud} baud for {sample_seconds:.1f}s ===")
        try:
            data = serial_io.read_sample(device, baud, sample_seconds)
        except Exception as exc:
            log.append(f"ERROR: {exc}")
            continue

        verdict, sentences, rtcm_count, ratio = data_analysis.analyze(data)
        total_bytes += len(data)
        found = found or bool(sentences)
        log.append(f"bytes: {len(data)}")
        log.append(f"printable_ratio: {ratio:.2f}")
        log.append(f"verdict: {verdict}")
        if sentences:
            log.append("NMEA sentences:")
            log.extend(sentences[:5])
        if rtcm_count:
            log.append(f"RTCM3 frame-like packets: {rtcm_count}")

    return found, "\n".join(log), total_bytes


def build_analysis_response(data, prefix=""):
    """构建 NMEA 分析结果的 JSON 响应。"""
    verdict, sentences, rtcm_count, ratio = data_analysis.analyze(data)
    summaries = data_analysis.summarize_nmea(sentences)
    log = io.StringIO()

    if prefix:
        log.write(prefix.rstrip() + "\n\n")

    log.write(f"bytes: {len(data)}\n")
    log.write(f"printable_ratio: {ratio:.2f}\n")
    log.write(f"verdict: {verdict}\n")

    if sentences:
        log.write("\nNMEA sentences:\n")
        for sentence in sentences[:12]:
            log.write(sentence + "\n")

    if summaries:
        log.write("\nNMEA summary:\n")
        for item in summaries[:12]:
            log.write(item + "\n")

    if rtcm_count:
        log.write(f"\nRTCM3 frame-like packets: {rtcm_count}\n")

    if data:
        log.write("\nASCII preview:\n")
        log.write(formatting.ascii_preview(data, 900) + "\n")
        log.write("\nHex preview:\n")
        log.write(formatting.hexdump(data, 256) + "\n")

    return {
        "ok": bool(sentences),
        "warn": bool(data) and not sentences,
        "verdict": verdict,
        "bytes": len(data),
        "log": log.getvalue(),
    }


def build_query_response(data, prefix=""):
    """构建版本查询结果的 JSON 响应。"""
    f1d9 = data.count(b"\xF1\xD9")
    b562 = data.count(b"\xB5\x62")
    ok = f1d9 > 0
    verdict = "F1 D9 command response detected" if ok else "No F1 D9 response"
    log = io.StringIO()

    if prefix:
        log.write(prefix.rstrip() + "\n\n")

    log.write(f"bytes read: {len(data)}\n")
    log.write(f"F1 D9 frames/markers: {f1d9}\n")
    log.write(f"B5 62 frames/markers: {b562}\n")
    log.write(f"verdict: {verdict}\n")

    if data:
        log.write("\nASCII preview:\n")
        log.write(formatting.ascii_preview(data, 900) + "\n")
        log.write("\nHex preview:\n")
        log.write(formatting.hexdump(data, 256) + "\n")

    return {
        "ok": ok,
        "warn": bool(data) and not ok,
        "verdict": verdict,
        "bytes": len(data),
        "log": log.getvalue(),
    }


class Handler(BaseHTTPRequestHandler):
    server_version = "H10PNMEAStation/1.0"

    def log_message(self, fmt, *args):
        sys.stdout.write("[%s] %s\n" % (self.log_date_time_string(), fmt % args))

    def do_GET(self):
        if self.path == "/" or self.path.startswith("/?"):
            html = INDEX_HTML.replace("__BAUDS__", json.dumps(BAUDS))
            text_response(self, 200, html)
            return

        if self.path == "/api/ports":
            ports = list_ports()
            log = "串口列表:\n" + "\n".join(
                f"  {p['path']} {p.get('model') or ''} {p.get('serial') or ''}".rstrip()
                for p in ports
            )
            json_response(self, 200, {"ports": ports, "log": log})
            return

        text_response(self, 404, "Not found", "text/plain; charset=utf-8")

    def do_POST(self):
        try:
            data = read_json(self)
            device = require_device(data)
            opts = request_options(data)

            if self.path == "/api/flash":
                sample, prefix = configurator.send_flash_sequence(device, opts)
                json_response(self, 200, build_analysis_response(sample, prefix))
                return

            if self.path == "/api/verify":
                sample = configurator.verify_nmea(device, opts)
                json_response(self, 200, build_analysis_response(sample))
                return

            if self.path == "/api/query":
                sample, prefix = version_query.query_version(device, opts)
                json_response(self, 200, build_query_response(sample, prefix))
                return

            if self.path == "/api/scan":
                found, log, total_bytes = scan_bauds(device, opts["seconds"])
                json_response(self, 200, {
                    "ok": found,
                    "warn": not found,
                    "verdict": "NMEA detected" if found else "No NMEA detected",
                    "bytes": total_bytes,
                    "log": log,
                })
                return

            json_response(self, 404, {"ok": False, "verdict": "Not found", "log": "unknown endpoint"})
        except Exception as exc:
            json_response(self, 400, {
                "ok": False,
                "verdict": "操作失败",
                "log": f"{type(exc).__name__}: {exc}",
            })


def serve(host, port):
    httpd = ThreadingHTTPServer((host, port), Handler)
    actual_host, actual_port = httpd.server_address[:2]
    print(f"H10P NMEA station running at http://127.0.0.1:{actual_port}/")
    print("Press Ctrl+C to stop.")
    httpd.serve_forever()
