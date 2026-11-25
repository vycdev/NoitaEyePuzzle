"""Run the one-worker L1249 portfolio practice study."""
from contextlib import contextmanager
from datetime import datetime
from hashlib import sha256
import resource
import shutil
import sys
from time import process_time
from unittest.mock import patch

from ft1578_runtime import GIB, ROOT, awake, environment, free_disk, interruptible, pin, read, utc, write
import sd1786_run as sound
import sy1785_run as archive

WORK = ROOT / "generated/portsym_1792"
OUT = ROOT / "results/portsym_1792_20261125"
OLD = ROOT / "results/soundsym_1786_20261125"
ASSETS, PACKETS, WORKERS = (WORK / name for name in ("assets", "packets", "workers"))
WORKER = ROOT / "scripts/ps1792_worker.py"
FOOTPRINT = 5 * GIB
LIMIT = 12600
START_UTC = "2026-11-25T18:27:03+00:00"
TIMING = {"cpu_seconds", "awake_seconds", "remaining_awake_seconds", "utc",
          "build_seconds", "elapsed", "query_seconds", "finished_awake"}
FIELDS = ("packet", "root", "proposal", "soft")


def init():
    environment(WORK / "tmp")
    interruptible()
    for path in (OUT, ASSETS, PACKETS, WORKERS):
        path.mkdir(parents=True, exist_ok=True)
    (WORK / ".gitignore").write_text("*\n")
    start = OUT / "START.json"
    if not start.exists():
        age = (datetime.fromisoformat(utc()) - datetime.fromisoformat(START_UTC)).total_seconds()
        write(start, dict(start_utc=START_UTC, start_awake=awake() - age, hard_awake_seconds=LIMIT,
                          clock="CLOCK_UPTIME_RAW", workers=1, footprint_bytes=FOOTPRINT,
                          synthetic_only=True, initial_disk_bytes=138800000 * 1024))


def end():
    return read(OUT / "START.json")["start_awake"] + LIMIT


def meter():
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    return process_time() + children.ru_utime + children.ru_stime


def checkpoint(name, **data):
    remaining = end() - awake()
    row = dict(utc=utc(), awake_seconds=round(LIMIT - remaining, 3),
               remaining_awake_seconds=round(remaining, 3), **data)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status"), row["awake_seconds"], flush=True)
    return row


def begin(name):
    if end() - awake() < 180:
        raise TimeoutError(f"Awake limit before {name}")
    checkpoint(f"{name}_START", status="RUNNING", free_bytes=free_disk())
    return meter()


@contextmanager
def configured():
    with patch.multiple(sound, OUT=OUT, WORK=WORK, ASSETS=ASSETS, PACKETS=PACKETS,
                        WORKERS=WORKERS, CLOCK_SCRIPT=WORKER):
        with sound.configured():
            yield


def launch(tag, phase, args, cap, hard=None):
    with configured():
        return archive.launch(tag, phase, args, cap, hard)


def archived():
    protocol = read(OLD / "PROTOCOL.json")
    menus = read(OLD / "STAGE2_MENUS.json")["cases"]
    for tag in protocol["case_order"]:
        for spec in protocol["cases"][tag].values():
            archive.at(spec)
    return {tag: ({field: archive.at(menus[tag]["inputs"][field]) for field in FIELDS},
                  archive.at(menus[tag]["pick"])) for tag in protocol["case_order"]}


def replay_sound(tag, entry, pick, symbols, cap, prefix="replay", profile="walk-menu"):
    out = WORKERS / f"{prefix}-S{symbols}-{tag}.json"
    timing = launch(out.stem, "read", [entry[k] for k in FIELDS[:3]] +
                    [pick, out, symbols, "sound", cap, end() - 180, profile], cap)
    data = read(out) or {}
    status = (data["status"] if timing["status"] == "FINISHED" else timing["status"])
    if status in {"ARM_CPU_CAP", "CPU_CAP"}:
        status = "TIME_CAP"
    return dict(status=status, cpu_seconds=timing["cpu_seconds"], timing=timing,
                output=pin(out) if out.exists() else None, attempts=data.get("attempts", []),
                selected=read(pick)["order"][:symbols])


def stage0():
    started = begin("STAGE0")
    protocol = read(OLD / "PROTOCOL.json")
    for spec in (*protocol["files"], *protocol["native"].values(), protocol["oracle"],
                 protocol["alternate"], protocol["stage0"], protocol["v4w"]):
        archive.at(spec)
    for spec in read(archive.V4W)["code"]:
        archive.at(spec)
    with configured():
        assets = archive.install_assets()
    for name, spec in protocol["native"].items():
        shutil.copy2(archive.at(spec), ASSETS / name)
        assert pin(ASSETS / name)["sha256"] == spec["sha256"]
        assets[name] = pin(ASSETS / name)
    cases, checked = archived(), {}
    for tag, symbols in (("1773-en0", 1), ("1753-en1", 2)):
        entry, pick = cases[tag]
        historical = read(OLD / f"DEV_sound-S{symbols}_{tag}.json")
        expected = archive.at(historical["output"])
        trial = replay_sound(tag, entry, pick, symbols, 600)
        assert trial["status"] == historical["status"] == "LEGAL_KEY"
        assert trial["selected"] == historical["selected"]
        expected_bytes = archive.as_bytes(archive.stable(read(expected), TIMING))
        actual_bytes = archive.as_bytes(archive.stable(read(archive.at(trial["output"])), TIMING))
        assert expected_bytes == actual_bytes, f"Normalized sound-S{symbols} decision differs for {tag}"
        checked[tag] = trial | dict(byte_identical=True, normalized_sha256=sha256(actual_bytes).hexdigest())
        checkpoint(f"REPLAY_S{symbols}", **checked[tag])

    from sd1786_checks import trial as make_control
    from sd1786_rule import certify

    packet, key = make_control(17920000, False)
    roundtrip = certify(packet, key, "sound")
    assert roundtrip["letters"] == 1027 and roundtrip["messages"] == 9
    with configured():
        legacy = archive.baseline()
        original = archive.archive(1739, "en0")
        entry, setup = sound.sound_entry("1739-en0", original)
        pick, selection = sound.select("1739-en0-sound", entry)
    trial = replay_sound("1739-en0", entry, pick, 1, 600, prefix="replay-original", profile="base")
    historical = read(OLD / "STAGE0.json")["supplied_840"]
    assert trial["status"] == historical["status"] == "LEGAL_KEY"
    observed_key = read(archive.at(trial["output"]))["key"]
    expected_key = read(archive.at(historical["output"]))["key"]
    assert archive.as_bytes(observed_key) == archive.as_bytes(expected_key)
    grade = sound.grade(entry, trial, "sound", truth=read(archive.at(original["decision"]["witness"])))
    assert grade["correct"] == 1027
    checkpoint("STAGE0", status="PASS", cpu_seconds=meter() - started, assets=assets,
               archived_decisions=checked, roundtrip=roundtrip, roundtrip_seed=17920000,
               legacy_840=legacy, sound_840=trial | dict(grade=grade, setup=setup, selection=selection),
               protocol=pin(OLD / "PROTOCOL.json"), normalization=sorted(TIMING))


if __name__ == "__main__":
    init()
    action, *args = sys.argv[1:]
    if action == "stage0":
        started = meter()
        try:
            stage0()
        except Exception as error:
            checkpoint("STAGE0", status="FAIL", reason=str(error) or type(error).__name__, cpu_seconds=meter() - started)
            raise
    else:
        from ps1792_study import main

        main(action, *args)
