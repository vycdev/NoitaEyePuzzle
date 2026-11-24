"""Check the frozen 83-card practice tools before any bracket draws."""
import signal
import subprocess
import sys

from fp1737_checks import OUT as NATIVE_OUT
from ft1578_runtime import GIB, ROOT, awake, environment, free_disk, pin, read, utc, write
from s83_1739_checks import OUT as PRIOR
from s83_1739_work import LAUNCHER
from se1731_panel import checked, confirm_pushed, git
import sh1723_run as frozen

OUT = ROOT / "results/bracket83_1749_20261125"
WORK = ROOT / "generated/bracket83_1749"
FREEZE_PATH = PRIOR / "V4W_FREEZE.json"
FREEZE_COMMIT = "0bcc8255ca0eb40d3992ebe9c7e35d0269350870"


def clock(session=1):
    return read(OUT / ("START.json" if session == 1 else "SESSION2_START.json"))


def deadline(session=1):
    start = clock(session)
    return start["start_awake"] + start["hard_awake_seconds"]


def checkpoint(name, session=1, **fields):
    now = awake()
    row = dict(utc=utc(), session=session, awake_seconds=round(now - clock(session)["start_awake"], 3),
               remaining_awake_seconds=round(deadline(session) - now, 3), **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status"), row["remaining_awake_seconds"], flush=True)
    return row


def audit_freeze():
    assert confirm_pushed(FREEZE_PATH, FREEZE_COMMIT) == confirm_pushed(FREEZE_PATH) == FREEZE_COMMIT
    rule = read(FREEZE_PATH)
    proto = read(checked(rule["inherited_protocol"]))
    inherited = read(checked(proto["inherited"]))
    memory = read(checked(proto["memory_correction"]))
    work = read(PRIOR / "WORK_VERIFY.json")
    native = read(NATIVE_OUT / "REPRODUCTION.json")["native_build"]
    assert work["status"] == rule["v4w_checks"] == "PASS" and rule["mode"] == "native-work"
    assert tuple(map(tuple, rule["reader"]["phases"])) == frozen.PHASE_CAPS
    assert rule["reader"]["cpu_seconds"] == frozen.READ_CPU == 1500
    assert rule["reader"]["memory_limit_bytes"] == 5 * GIB
    assert checked(work["launcher"]) == LAUNCHER
    specs = (*rule["code"], rule["generator"], rule["geometry"], rule["pre_read_cutoff"], native,
             *proto["code"], *(proto[key] for key in ("continuation", "inherited", "memory_correction",
               "read_compatibility", "opened_feasibility", "original")), *inherited["code"].values(),
             *inherited["assets"].values(), *inherited["launcher"], inherited["schedule"],
             *memory["code"], *memory["assets"])
    for spec in specs:
        checked(spec)
    return rule, native, len(specs)


def footprint_controls():
    from sh1727_panel import probe

    cases = {}
    for mib, expected in ((5120, 0), (64, -signal.SIGKILL)):
        limit = mib << 20
        result = subprocess.run([str(LAUNCHER), str(limit), sys.executable, "-B",
                                 str(ROOT / "scripts/s83_1739_work.py"), str(limit), "probe"],
                                capture_output=True, text=True, timeout=25)
        lines = (result.stderr + result.stdout).splitlines()
        assert result.returncode == expected and f"FOOTPRINT_ACTIVE {limit}" in lines
        assert mib == 64 or "128 MiB committed" in lines
        cases[str(mib)] = dict(proposer=dict(returncode=result.returncode, log=lines),
                               reader=probe(mib, "footprint-probe", awake() + 30))
    return cases


def stage0():
    from fp1737_opened import make_case
    from nj1606_common import replay
    from sc1409_replay_io import text_hash

    assert awake() < deadline()
    checkpoint("STAGE0_START", status="RUNNING", free_bytes=free_disk())
    git("fetch", "origin", "main")
    rule, native, count = audit_freeze()
    rebuilt = WORK / "kernels.tmp.dylib"
    subprocess.run(["clang++", "-std=c++20", "-O3", "-ffp-contract=off", "-Wall", "-Wextra", "-Werror",
                    "-dynamiclib", "scripts/fp1737_kernels.cpp", "scripts/fp1737_rank.cpp", "-framework",
                    "Accelerate", "-Wl,-install_name,generated/fastprop83_1737/kernels.tmp.dylib",
                    "-o", str(rebuilt)], check=True, timeout=45)
    assert pin(rebuilt)["sha256"] == native["sha256"]
    source = checked(rule["books"]["en0"]["source"])
    packet, key = make_case("1749-known-key", source, (1749001, 1749002))
    known = replay(packet, key, "L1249")
    archive = PRIOR / "DECISION_en0.json"
    receipt = read(archive)
    witness = read(checked(receipt["witness"]))
    old = replay(read(checked(receipt["packet"])), witness, "L1249")
    old["text_sha256"] = text_hash(witness["plaintext"])
    assert old == receipt["replay"]
    assert old["messages"] == known["messages"] == 9 and old["letters"] == known["letters"] == 1027
    checkpoint("STAGE0", status="PASS", free_bytes=free_disk(), freeze_commit=FREEZE_COMMIT,
               freeze=pin(FREEZE_PATH), checked_pins=count, native_build=native, rebuilt=pin(rebuilt),
               known_key=dict(replay=known, seeds=[1749001, 1749002], source=pin(source)),
               archived_decision=pin(archive), zero_tolerance_replay=old, footprint=footprint_controls())


if __name__ == "__main__":
    environment(WORK / "tmp")
    stage0()
