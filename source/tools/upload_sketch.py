#!/usr/bin/env python3
"""
Compile and upload the local Arduino sketch without opening Arduino IDE.

This script intentionally only handles normal arduino-cli compile/upload flow:
it does not patch Arduino core USB descriptors or board definitions.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
DEFAULT_SKETCH = ROOT / "1Arduino"
DEFAULT_FQBN = "arduino:avr:leonardo"
CLI_URL = "https://downloads.arduino.cc/arduino-cli/arduino-cli_latest_Windows_64bit.zip"


def run(command: list[str], *, capture: bool = False) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command,
        cwd=ROOT,
        text=True,
        stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.STDOUT if capture else None,
        check=False,
    )


def find_arduino_cli() -> str | None:
    candidates = [
        shutil.which("arduino-cli"),
        str(TOOLS / "arduino-cli.exe"),
        str(ROOT / "arduino" / "arduino-cli.exe"),
    ]
    for candidate in candidates:
        if candidate and Path(candidate).exists():
            return candidate
    return None


def install_arduino_cli() -> str:
    TOOLS.mkdir(exist_ok=True)
    zip_path = TOOLS / "arduino-cli.zip"
    exe_path = TOOLS / "arduino-cli.exe"

    if exe_path.exists():
        return str(exe_path)

    print("[install] Downloading Arduino CLI from arduino.cc...")
    urllib.request.urlretrieve(CLI_URL, zip_path)

    print("[install] Extracting Arduino CLI...")
    with zipfile.ZipFile(zip_path, "r") as archive:
        archive.extractall(TOOLS)

    if not exe_path.exists():
        print("[error] arduino-cli.exe was not found after extraction.")
        sys.exit(1)

    return str(exe_path)


def require_arduino_cli(install: bool) -> str:
    exe = find_arduino_cli()
    if not exe and install:
        exe = install_arduino_cli()
    if not exe:
        print("[error] arduino-cli is not installed or not in PATH.")
        print("        Install it from https://arduino.github.io/arduino-cli/ or retry with --install-cli.")
        sys.exit(1)
    return exe


def list_ports(arduino_cli: str) -> dict[str, dict]:
    result = run([arduino_cli, "board", "list", "--format", "json"], capture=True)
    if result.returncode != 0:
        return {}

    try:
        payload = json.loads(result.stdout or "[]")
    except json.JSONDecodeError:
        return {}

    ports: dict[str, dict] = {}
    for item in payload:
        address = item.get("address")
        if address and address.upper().startswith("COM"):
            ports[address.upper()] = item
    return ports


def print_ports(arduino_cli: str) -> None:
    ports = list_ports(arduino_cli)
    if not ports:
        print("[ports] No COM ports reported by arduino-cli.")
        return

    print("[ports]")
    for port, info in sorted(ports.items()):
        label = info.get("label") or info.get("protocol_label") or ""
        matching = info.get("matching_boards") or []
        boards = ", ".join(board.get("fqbn", "") for board in matching if board.get("fqbn"))
        detail = " | ".join(part for part in [label, boards] if part)
        print(f"  {port}{' - ' + detail if detail else ''}")


def touch_reset_port(port: str) -> bool:
    try:
        import serial  # type: ignore
    except ImportError:
        print("[warn] pyserial is not installed, cannot perform 1200-baud reset.")
        print("       Install with: py -m pip install pyserial")
        return False

    try:
        print(f"[reset] Touching {port} at 1200 baud to request bootloader...")
        ser = serial.Serial(port=port, baudrate=1200, timeout=0.25)
        ser.dtr = False
        time.sleep(0.1)
        ser.close()
        time.sleep(1.5)
        return True
    except Exception as exc:
        print(f"[warn] 1200-baud reset failed on {port}: {exc}")
        return False


def wait_for_bootloader_port(arduino_cli: str, timeout: int) -> str | None:
    before = set(list_ports(arduino_cli))

    print("[wait] Press reset twice on the board now.")
    print(f"[wait] Waiting up to {timeout}s for a bootloader COM port...")

    deadline = time.monotonic() + timeout
    last_seen: set[str] = set()

    while time.monotonic() < deadline:
        current_ports = list_ports(arduino_cli)
        current = set(current_ports)
        new_ports = sorted(current - before)

        if new_ports:
            port = new_ports[0]
            print(f"[ok] New bootloader port detected: {port}")
            return port

        if current != last_seen:
            visible = ", ".join(sorted(current)) or "none"
            print(f"[scan] Visible ports: {visible}")
            last_seen = current

        time.sleep(0.5)

    return None


def compile_sketch(arduino_cli: str, fqbn: str, sketch: Path) -> None:
    print(f"[compile] {sketch} ({fqbn})")
    result = run([arduino_cli, "compile", "--fqbn", fqbn, str(sketch)])
    if result.returncode != 0:
        sys.exit(result.returncode)


def upload_sketch(arduino_cli: str, fqbn: str, sketch: Path, port: str) -> None:
    print(f"[upload] {sketch} -> {port}")
    result = run([arduino_cli, "upload", "-p", port, "--fqbn", fqbn, str(sketch)])
    if result.returncode != 0:
        sys.exit(result.returncode)


def print_core_report(arduino_cli: str) -> None:
    result = run([arduino_cli, "core", "list", "--format", "json"], capture=True)
    if result.returncode != 0:
        print("[warn] Could not query installed cores.")
        return

    try:
        cores = json.loads(result.stdout or "[]")
    except json.JSONDecodeError:
        print("[warn] Could not parse arduino-cli core list output.")
        return

    avr = next((core for core in cores if core.get("id") == "arduino:avr"), None)
    if not avr:
        print("[core] arduino:avr is not installed.")
        print("       Run: arduino-cli core install arduino:avr")
        return

    install_dir = avr.get("install_dir") or avr.get("InstallDir")
    print("[core] arduino:avr installed")
    if install_dir:
        base = Path(install_dir)
        print(f"       boards.txt : {base / 'boards.txt'}")
        print(f"       USBCore.cpp: {base / 'cores' / 'arduino' / 'USBCore.cpp'}")
    print("[core] Descriptor/core patching is not automated by this script.")


def get_avr_core_dir(arduino_cli: str) -> Path | None:
    result = run([arduino_cli, "core", "list", "--format", "json"], capture=True)
    if result.returncode != 0:
        return None

    try:
        cores = json.loads(result.stdout or "[]")
    except json.JSONDecodeError:
        return None

    avr = next((core for core in cores if core.get("id") == "arduino:avr"), None)
    if not avr:
        return None

    install_dir = avr.get("install_dir") or avr.get("InstallDir")
    return Path(install_dir) if install_dir else None


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def audit_core_files(arduino_cli: str) -> int:
    core_dir = get_avr_core_dir(arduino_cli)
    if not core_dir:
        print("[audit] arduino:avr core not found.")
        print("        Run: arduino-cli core install arduino:avr")
        return 1

    files = [
        core_dir / "boards.txt",
        core_dir / "cores" / "arduino" / "USBCore.cpp",
    ]

    print(f"[audit] arduino:avr core: {core_dir}")
    for path in files:
        print()
        print(f"[file] {path}")
        if not path.exists():
            print("       status : missing")
            continue

        stat = path.stat()
        modified = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(stat.st_mtime))
        print(f"       size   : {stat.st_size} bytes")
        print(f"       mtime  : {modified}")
        print(f"       sha256 : {file_sha256(path)}")
        print(f"       backup : {path.with_suffix(path.suffix + '.bak')}")

    print()
    print("[audit] No changes were made.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Compile/upload Arduino sketch via arduino-cli.")
    parser.add_argument("--sketch", default=str(DEFAULT_SKETCH), help="Sketch folder path.")
    parser.add_argument("--fqbn", default=DEFAULT_FQBN, help="Arduino fully-qualified board name.")
    parser.add_argument("--port", help="Use a known COM port instead of waiting for bootloader.")
    parser.add_argument("--touch-port", help="Normal sketch COM port to touch at 1200 baud before upload.")
    parser.add_argument("--timeout", type=int, default=20, help="Bootloader port wait timeout.")
    parser.add_argument("--skip-compile", action="store_true", help="Upload without compiling first.")
    parser.add_argument("--core-report", action="store_true", help="Show Arduino AVR core file locations.")
    parser.add_argument("--audit-core", action="store_true", help="Show hashes/timestamps for boards.txt and USBCore.cpp.")
    parser.add_argument("--list-ports", action="store_true", help="List arduino-cli detected ports and exit.")
    parser.add_argument("--install-cli", action="store_true", help="Download portable arduino-cli.exe into tools/.")
    args = parser.parse_args()

    arduino_cli = require_arduino_cli(args.install_cli)
    sketch = Path(args.sketch).resolve()

    if args.list_ports:
        print_ports(arduino_cli)
        return 0

    if args.audit_core:
        return audit_core_files(arduino_cli)

    if not sketch.exists():
        print(f"[error] Sketch folder not found: {sketch}")
        return 1

    if args.core_report:
        print_core_report(arduino_cli)

    if not args.skip_compile:
        compile_sketch(arduino_cli, args.fqbn, sketch)

    if args.touch_port:
        touch_reset_port(args.touch_port.upper())

    port = args.port.upper() if args.port else wait_for_bootloader_port(arduino_cli, args.timeout)
    if not port:
        print("[error] Bootloader COM port was not detected.")
        print("        Try again and double-press reset when prompted, or pass --port COMx.")
        return 1

    upload_sketch(arduino_cli, args.fqbn, sketch, port)
    print("[done] Upload finished.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
