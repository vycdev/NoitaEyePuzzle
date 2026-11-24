"""Verify the inherited puzzle runner, witnesses and launch limits."""
from datetime import datetime
import subprocess
import sys

from fp1737_checks import OUT as OPENED
from ft1578_runtime import GIB, ROOT, awake, environment, free_disk, pin, read, utc, write
from se1731_panel import PROTOCOL, checked, confirm_pushed, git

OUT = ROOT / "results/sealed83_840_1739_20261124"
WORK = ROOT / "generated/sealed83_840_1739"
START_UTC = "2026-11-24T19:37:19+00:00"
FREEZE = "67a36f7b2828729851579c680e7654cb0411e4d8"
LIMIT = 14400
STAGE1_LIMIT = 4200
RESERVE = 420


def deadline():
    return read(OUT / "START.json")["start_awake"] + LIMIT


def checkpoint(name, **fields):
    now = awake()
    clock = read(OUT / "SESSION2_START.json") if fields.get("session") == 2 else read(OUT / "START.json")
    elapsed = now - clock["start_awake"]
    row = dict(utc=utc(), awake_seconds=round(elapsed, 3),
               remaining_awake_seconds=round(clock["hard_awake_seconds"] - elapsed, 3), **fields)
    write(OUT / f"{name}.json", row)
    print(name, fields.get("status"), row["remaining_awake_seconds"], flush=True)
    return row


def stage0():
    from fp1737_opened import SOURCES, make_case
    from nj1606_common import replay
    from sc1409_replay_io import text_hash
    from sh1727_panel import probe

    OUT.mkdir(parents=True, exist_ok=True)
    if not (OUT / "START.json").exists():
        age = (datetime.fromisoformat(utc()) - datetime.fromisoformat(START_UTC)).total_seconds()
        write(OUT / "START.json", dict(start_utc=START_UTC, start_awake=awake() - age,
                                      clock="CLOCK_UPTIME_RAW", hard_awake_seconds=LIMIT))
    checkpoint("STAGE0_START", status="RUNNING", free_bytes=free_disk())
    git("fetch", "origin", "main")
    assert confirm_pushed(PROTOCOL, FREEZE) == FREEZE == confirm_pushed(PROTOCOL)
    protocol = read(PROTOCOL)
    for spec in protocol["code"]:
        confirm_pushed(checked(spec), FREEZE)
    for field in ("continuation", "inherited", "memory_correction", "read_compatibility",
                  "opened_feasibility", "original"):
        checked(protocol[field])
    inherited = read(checked(protocol["inherited"]))
    correction = read(checked(protocol["memory_correction"]))
    assets = (*inherited["code"].values(), *inherited["assets"].values(), *inherited["launcher"],
              inherited["schedule"], *correction["code"], *correction["assets"])
    for spec in assets:
        checked(spec)
    native = read(OPENED / "REPRODUCTION.json")["native_build"]
    checked(native)
    for name in ("fp1737_native.py", "fp1737_kernels.cpp", "fp1737_rank.cpp"):
        confirm_pushed(ROOT / "scripts" / name, "9c9236f13")
    rebuilt = WORK / "kernels.tmp.dylib"
    install_name = "generated/fastprop83_1737/kernels.tmp.dylib"
    subprocess.run(["clang++", "-std=c++20", "-O3", "-ffp-contract=off", "-Wall", "-Wextra", "-Werror",
                    "-dynamiclib", "scripts/fp1737_kernels.cpp", "scripts/fp1737_rank.cpp",
                    "-framework", "Accelerate", f"-Wl,-install_name,{install_name}",
                    "-o", str(rebuilt)], check=True, timeout=45)
    rebuild_pin = pin(rebuilt)
    assert rebuild_pin["sha256"] == native["sha256"], (rebuild_pin, native)
    packet, key = make_case("known", SOURCES["en"], (173984019, 173983209))
    known = replay(packet, key, "L1249")
    opened = read(OPENED / "DECISION_en840.json")
    opened_packet = read(checked(read(OPENED / "STAGE2_INPUTS.json")["inputs"]["en840"]["packet"]))
    witness = read(checked(opened["witness"]))
    replayed = replay(opened_packet, witness, "L1249") | {"text_sha256": text_hash(witness["plaintext"])}
    assert replayed == opened["replay"]
    assert known["letters"] == replayed["letters"] == 1027
    assert known["messages"] == replayed["messages"] == 9
    controls = {str(mib): probe(mib, "footprint-probe", min(deadline(), awake() + 30))
                for mib in (5120, 64)}
    checkpoint("STAGE0", status="PASS", free_bytes=free_disk(), v4_commit=FREEZE,
               v4_pins=len(assets) + len(protocol["code"]), native_build=native, rebuilt=rebuild_pin,
               known_key=known, witness_pin=opened["witness"], witness_replay=replayed,
               footprint_controls=controls)


if __name__ == "__main__":
    environment(WORK / "tmp")
    stage0()
