#!/usr/bin/env python3
"""Host-side consistency check for the pja110 board skeleton.

Runs on Windows / Linux without any device or Android tooling. Parses the TOML
files, checks key fields against the PJA110 hardware facts, and verifies the
referenced config/dts files exist. Prints GREEN/YELLOW/RED lines and exits
non-zero if any RED check fails.
"""
from __future__ import annotations

import sys
import tomllib
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent

results: list[tuple[str, str, str]] = []  # status, check, detail


def record(status: str, check: str, detail: str = "") -> None:
    results.append((status, check, detail))


def load_toml(rel: str) -> dict:
    p = BASE / rel
    with p.open("rb") as f:
        return tomllib.load(f)


def check_toml_parse(rel: str) -> dict | None:
    try:
        data = load_toml(rel)
        record("GREEN", f"toml parse {rel}")
        return data
    except Exception as exc:  # noqa: BLE001
        record("RED", f"toml parse {rel}", f"{type(exc).__name__}: {exc}")
        return None


def main() -> int:
    board = check_toml_parse("board.toml")
    feeds = check_toml_parse("feeds.toml")
    porting = check_toml_parse("porting.toml")
    pkg = check_toml_parse("package/unixnu.toml")
    profile = check_toml_parse("oneios/host-pja110.toml")

    if board:
        b = board.get("board", {})
        record("GREEN" if b.get("name") == "pja110" else "RED",
               "board.name=pja110", str(b.get("name")))
        record("GREEN" if b.get("soc") == "SM8550" else "RED",
               "board.soc=SM8550", str(b.get("soc")))
        record("GREEN" if b.get("kit") == "sheng" else "YELLOW",
               "board.kit=sheng (shared kalama kit)", str(b.get("kit")))

        payload = board.get("payload", {})
        dram = payload.get("dram_size", "")
        ok_dram = dram.lower() == "0x600000000"  # 24 GiB
        record("GREEN" if ok_dram else "RED", "payload.dram_size=24 GiB", dram)

        defcfg = board.get("kernel", {}).get("defconfig", "")
        defcfg_path = BASE / "configs" / defcfg
        record("GREEN" if defcfg_path.is_file() else "RED",
               f"defconfig exists: configs/{defcfg}")

        dt = board.get("device_tree", {}).get("source", "")
        dt_path = BASE / dt.replace("device:", "")
        record("GREEN" if dt_path.is_file() else "RED",
               f"device_tree source exists: {dt}")

        adt = board.get("payload", {}).get("adt", {})
        record("YELLOW" if "0x180000000" in str(adt.get("owned_memory_size")) else "RED",
               "adt.owned_memory_size placeholder (6 GiB, pending live map)",
               str(adt.get("owned_memory_size")))

    # defconfig: 16K pages
    defcfg_file = BASE / "configs" / "pja110_ios27_defconfig"
    if defcfg_file.is_file():
        text = defcfg_file.read_text(encoding="utf-8")
        record("GREEN" if "CONFIG_XNU_ARM64_16K_PAGES=y" in text else "RED",
               "defconfig 16K CPU pages")

    # dts placeholders
    dts_file = BASE / "dts" / "pja110.dts"
    if dts_file.is_file():
        dts = dts_file.read_text(encoding="utf-8")
        record("GREEN" if "qcom,wcn7850" in dts else "RED", "dts exports WCN7850 node")
        record("YELLOW" if "24 GiB" in dts else "RED",
               "dts memory node marked 24 GiB live-FDT placeholder")

    if profile:
        mem = profile.get("memory", {})
        record("GREEN" if mem.get("mem_total_gb") == 24 else "RED",
               "profile memory mem_total_gb=24", str(mem.get("mem_total_gb")))
        panel = profile.get("panel", {})
        record("GREEN" if panel.get("native_resolution") == "1240x2772" else "RED",
               "profile panel native 1240x2772", str(panel.get("native_resolution")))
        record("GREEN" if panel.get("refresh_hz") == 120 else "RED",
               "profile panel 120 Hz", str(panel.get("refresh_hz")))
        gpu = profile.get("gpu", {})
        record("GREEN" if "740" in str(gpu.get("chip_name", "")) else "RED",
               "profile gpu Adreno 740", str(gpu.get("chip_name")))
        host = profile.get("host", {})
        record("GREEN" if "PJA110" in str(host.get("models", [])) else "RED",
               "profile host models PJA110", str(host.get("models")))

    # cross-consistency: soc in board and profile
    if board and profile:
        bsoc = board.get("board", {}).get("soc", "")
        psoc = profile.get("host", {}).get("socs", [])
        record("GREEN" if bsoc in psoc else "RED",
               "board soc matches profile soc", f"{bsoc} vs {psoc}")

    reds = [r for r in results if r[0] == "RED"]
    for status, check, detail in results:
        line = f"[{status}] {check}"
        if detail:
            line += f" — {detail}"
        print(line)

    print(f"\n{len(results) - len(reds)}/{len(results)} checks passed; "
          f"{len(reds)} red.")
    return 1 if reds else 0


if __name__ == "__main__":
    sys.exit(main())
