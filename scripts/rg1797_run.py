"""Clock, verified W4 replay, and frozen-reader adapter for step 1797."""

from pathlib import Path
from random import Random
from shutil import copy2
import sys
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
import na1790_panel as archive720
from se1731_panel import checked, confirm_pushed, git
import wl1796_run as previous

WORK = ROOT / "generated/rowgen_1797"
OUT = ROOT / "results/rowgen_1797_20261126"
OLD = ROOT / "results/w4low_1796_20261125"
FLOOR720 = ROOT / "results/sealw4na2_1791_20261125"
FREEZE = ROOT / "results/w4repair_1784_20261125/FREEZE.json"
LIMIT = 14400
STAGE0_DEADLINE = None


def remaining():
    end = read(OUT / "START.json")["start_awake"] + LIMIT
    return min(end, STAGE0_DEADLINE or end) - awake()


def checkpoint(label, **fields):
    elapsed = awake() - read(OUT / "START.json")["start_awake"]
    row = dict(utc=utc(), awake_seconds=round(elapsed, 3),
               remaining_awake_seconds=round(LIMIT - elapsed, 3), **fields)
    write(OUT / f"{label}.json", row)
    print(label, fields.get("status"), row["awake_seconds"], flush=True)
    return row


def configure():
    with patch.multiple(previous, WORK=WORK, OUT=OUT,
                        remaining=remaining, checkpoint=checkpoint):
        runner, runtime = previous.configure()
    command = runtime.stock.frozen.command

    def local_worker(phase, cap, *args):
        argv = command(phase, cap, *args)
        entry = argv.index(str(Path(previous.__file__).resolve()))
        argv[entry] = str(Path(__file__).resolve())
        return argv

    runtime.stock.frozen.command = local_worker
    return runner, runtime


def worker(*args):
    with patch.object(previous, "WORK", WORK):
        previous.worker(*args)


def launch(runner, tag, packet, domains, selection, paths, generated):
    from sp1710_run import make_first

    source = WORK / "solve" / f"{tag}.reader-input.json"
    write(source, dict(menus=[*map(str, paths), str(generated)],
                       reader_cpu=runner.READER_CPU, concluded=[]))
    first = WORK / "solve" / f"{tag}.first.json"
    make_first(read(checked(selection["proposal"])), checked(selection["soft"]), first)
    return runner.exact_job(tag, "reader", packet, domains, first, source, runner.READER_CPU)


def stage0(runner, runtime):
    from lw1780_data import grade
    from nj1775_model import bank

    global STAGE0_DEADLINE
    STAGE0_DEADLINE = read(OUT / "START.json")["start_awake"] + 1200
    checkpoint("STAGE0_START", status="RUNNING", free_disk_bytes=free_disk())
    git("fetch", "origin", "main")
    assert confirm_pushed(FREEZE) == archive720.FREEZE
    freeze = read(FREEZE)
    code = {spec["path"]: spec for spec in freeze["code"] + freeze["inherited_code"]}
    assert len(code) == 119
    for spec in code.values():
        archive720.same_as_commit(checked(spec), archive720.FREEZE)

    candidates = [(1796, read(OLD / "BUILD.json")["assets"]),
                  (1791, read(FLOOR720 / "BUILD.json")["files"]),
                  (1790, [row["rebuilt"] for row in read(
                      archive720.OUT / "BUILD.json")["files"].values()])]
    assets, reused = None, None
    for source, specs in candidates:
        try:
            paths = [checked(spec) for spec in specs]
        except (OSError, ValueError):
            continue
        assets = []
        for spec, path in zip(specs, paths, strict=True):
            local = WORK / "assets" / path.name
            copy2(path, local)
            assets.append(verify(spec, local))
        reused = source
        break
    if assets is None:
        runtime.build()
        runtime.extend_launcher()
        assets = [pin(path) for path in sorted((WORK / "assets").iterdir())]
    checkpoint("BUILD", status=f"REUSED_{reused}" if reused else "REBUILT", assets=assets)

    tag = "opened-fi0"
    decision_path = OLD / f"DECISION_{tag}.json"
    revision = confirm_pushed(decision_path)
    reference = read(decision_path)
    assert reference["status"] == "CERTIFIED"
    packet_path = OLD / "OPENED_PACKETS.json"
    assert confirm_pushed(packet_path) == reference["packet_commit"]
    spec = read(packet_path)
    assert reference["packet"] == spec["packets"][tag]
    packet = read(checked(reference["packet"]))
    witness = read(checked(reference["witness"]))
    answer = read(checked(spec["answers"][tag]))
    replay = grade(packet, witness, answer)
    assert replay["messages"] == 9 and replay["correct"] == 1027 and replay["qualifies"]
    checkpoint("REPLAY1796_FI", status="PASS", decision_commit=revision, packet=reference["packet"],
               witness=reference["witness"], grade=replay)

    with patch.multiple(archive720, WORK=WORK, Random=lambda seed: Random(seed + 1797)), \
         patch("nj1775_model.bank", lambda _, seed: bank("floor", seed + 1797)):
        control = archive720.control(runtime)
    control["seeds"] = {name: value + 1797 for name, value in control["seeds"].items()}
    assert control["replay"] == dict(decoded=True, forward=True, reverse=True, letters=1027, messages=9)
    assert remaining() > 0
    checkpoint("STAGE0", status="PASS", code_count=len(code), freeze_commit=archive720.FREEZE,
               free_disk_bytes=free_disk(), replay=pin(OUT / "REPLAY1796_FI.json"), known_key=control)
    STAGE0_DEADLINE = None


def start():
    OUT.mkdir(parents=True, exist_ok=True)
    environment(WORK / "tmp")
    path = OUT / "START.json"
    if not path.exists():
        write(path, dict(utc=utc(), start_awake=awake(),
                         hard_awake_seconds=LIMIT, clock="CLOCK_UPTIME_RAW", lane=1,
                         worker_limit=2))


if __name__ == "__main__":
    if sys.argv[1] == "worker":
        worker(*sys.argv[2:])
    elif sys.argv[1] == "stage0":
        start()
        try:
            stage0(*configure())
        except Exception as error:
            checkpoint("STAGE0", status="FAIL", error=repr(error))
            raise
    else:
        raise SystemExit("expected stage0 or worker")
