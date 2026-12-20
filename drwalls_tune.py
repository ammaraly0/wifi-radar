#!/usr/bin/env python3
"""
DrWalls — ESP32 Wi-Fi CSI Calibration & Live Monitor CLI
Uses HMSCMD protocol over serial (default: COM9 @ 921600 baud).
"""

import argparse
import csv
import datetime
import json
import re
import sys
import time

try:
    import serial
except ImportError:
    print("[ERROR] pyserial is not installed. Run: pip install -r requirements.txt")
    sys.exit(1)


def send_cmd(ser: serial.Serial, cmd: str, wait_sec: float = 0.6) -> None:
    print(f"[TX] {cmd}")
    ser.write((cmd.strip() + "\n").encode("utf-8"))
    ser.flush()
    deadline = time.time() + wait_sec
    while time.time() < deadline:
        if ser.in_waiting:
            line = ser.readline().decode("utf-8", errors="ignore").strip()
            if line:
                print(f"[RX] {line}")
        else:
            time.sleep(0.02)


def parse_sample(line: str):
    if line.startswith("{") and line.endswith("}"):
        try:
            obj = json.loads(line)
            if "jitter_value" in obj or "jitter" in obj:
                return (
                    float(obj.get("jitter_value", obj.get("jitter", 0.0))),
                    obj.get("motion_status", None),
                )
        except json.JSONDecodeError:
            pass

    j_match = re.search(r"(?:jitter(?:_value)?|jit)\s*[:=]\s*([0-9]*\.?[0-9]+)", line, re.I)
    m_match = re.search(
        r"(?:motion(?:_status)?|mot)\s*[:=]\s*(0|1|true|false|yes|no|motion|static)",
        line,
        re.I,
    )
    if j_match:
        jitter = float(j_match.group(1))
        motion = None
        if m_match:
            val = m_match.group(1).lower()
            motion = 1 if val in ("1", "true", "yes", "motion") else 0
        return jitter, motion
    return None, None


def main() -> None:
    parser = argparse.ArgumentParser(description="DrWalls ESP32 CSI Tuner & Monitor")
    parser.add_argument("--port", default="COM9", help="Serial port (default: COM9)")
    parser.add_argument("--baud", type=int, default=921600, help="Baud rate (default: 921600)")
    parser.add_argument("--sensitivity", type=float, default=None, help="Set motion threshold (e.g. 0.45)")
    parser.add_argument("--get-cfg", action="store_true", help="Send HMSCMD GET_CFG AP")
    parser.add_argument("--reset-baseline", action="store_true", help="Send HMSCMD RESET_BASELINE")
    parser.add_argument("--monitor", action="store_true", help="Stream live CSI output")
    parser.add_argument("--log-csv", default=None, help="Optional path to save CSV samples while monitoring")
    args = parser.parse_args()

    print(f"[SYS] Opening {args.port} @ {args.baud} baud...")
    try:
        ser = serial.Serial(args.port, args.baud, timeout=0.5)
    except serial.SerialException as exc:
        print(f"[ERROR] Could not open {args.port}: {exc}")
        sys.exit(1)

    time.sleep(0.3)

    try:
        if args.get_cfg or (args.sensitivity is None and not args.reset_baseline and not args.monitor):
            send_cmd(ser, "HMSCMD GET_CFG AP")

        if args.sensitivity is not None:
            send_cmd(ser, f"HMSCMD SET_CFG AP THRESH {args.sensitivity:.2f}")

        if args.reset_baseline:
            send_cmd(ser, "HMSCMD RESET_BASELINE")

        if args.monitor or args.log_csv:
            csv_file = None
            writer = None
            if args.log_csv:
                csv_file = open(args.log_csv, "w", newline="", encoding="utf-8")
                writer = csv.writer(csv_file)
                writer.writerow(["timestamp", "jitter_value", "motion_status", "raw_line"])
                print(f"[SYS] Logging samples to {args.log_csv}")

            print("[SYS] Monitoring live stream (Ctrl+C to stop)...")
            while True:
                line = ser.readline().decode("utf-8", errors="ignore").strip()
                if not line:
                    continue
                print(line)
                if writer:
                    jitter, motion = parse_sample(line)
                    if jitter is not None:
                        writer.writerow([datetime.datetime.now().isoformat(), f"{jitter:.5f}", motion, line])
                        csv_file.flush()
    except KeyboardInterrupt:
        print("\n[SYS] Stopped by user.")
    finally:
        ser.close()


if __name__ == "__main__":
    main()
