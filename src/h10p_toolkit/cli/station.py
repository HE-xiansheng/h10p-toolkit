#!/usr/bin/env python3
"""CLI 入口：Web 上位机 — 启动浏览器可访问的 H10P 配置站。"""

import argparse

from h10p_toolkit.web_station import serve


def main():
    parser = argparse.ArgumentParser(description="Browser-based H10P NMEA configuration station.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    serve(args.host, args.port)


if __name__ == "__main__":
    main()