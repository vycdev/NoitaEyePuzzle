"""Run the frozen W4 puzzle reader on 600-letter practice decks."""

import argparse
from datetime import datetime, timezone
from pathlib import Path
from random import Random
from shutil import copy2
import sys
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, free_disk, pin, read, utc, verify, write
import na1790_panel as opened720
from se1731_panel import checked, confirm_pushed, git
import sw1791_panel as sealed720

WORK = ROOT / "generated/w4low_1796"
OUT = ROOT / "results/w4low_1796_20261125"
PRIOR = ROOT / "results/sealw4na2_1791_20261125"
OPEN720 = ROOT / "results/sealw4na_1790_20261125/OPENED_PROTOCOL.json"
EXPECTED_REPLAY = "59e39c1185fda103b8af7bbaa6ee8ffcde1f7dcb"
HARD_SECONDS = 4 * 3600
STAGE0_LIMIT = 20 * 60
STAGE0_END = None


def remaining():
    now = awake()
    deadline = read(OUT / "START.json")["start_awake"] + HARD_SECONDS
    return min(deadline, STAGE0_END) - now if STAGE0_END else deadline - now


def start_clock():
    anchor = datetime(2026, 11, 25, 21, 57, 31, tzinfo=timezone.utc)
    elapsed = (datetime.now(timezone.utc) - anchor).total_seconds()
    write(OUT / "START.json", dict(utc=anchor.isoformat(), start_awake=awake() - elapsed,
                                  hard_awake_seconds=HARD_SECONDS, clock="CLOCK_UPTIME_RAW",
                                  stage0_seconds=STAGE0_LIMIT, workers=2, lane=1))


def configure():
    import wr1784_rule as rule
    import wr1784_run as runner
    import wr1784_runtime as runtime

    for name in ("assets", "inputs", "solve", "logs", "tmp", "sources", "evaluator"):
        (WORK / name).mkdir(parents=True, exist_ok=True)
    (WORK / "evaluator").chmod(0o700)
    for module in (runner, runtime, rule):
        module.WORK, module.OUT = WORK, OUT
    runtime.ASSETS = rule.ASSETS = WORK / "assets"
    runtime.SOUND_ROOT = rule.SOUND_ROOT = rule.ASSETS / "sound-root.dylib"
    runtime.remaining = runner.remaining = remaining
    runtime.checkpoint = runner.checkpoint = checkpoint
    runtime.setup()
    command = runtime.stock.frozen.command

    def local_command(phase, cap, *args):
        argv = command(phase, cap, *args)
        entry = argv.index(str(ROOT / "scripts/wr1784_worker.py"))
        argv[entry:entry + 1] = [str(Path(__file__).resolve()), "worker"]
        return argv

    runtime.stock.frozen.command = local_command
    return runner, runtime


def checkpoint(label, **fields):
    elapsed = awake() - read(OUT / "START.json")["start_awake"]
    row = dict(utc=utc(), awake_seconds=round(elapsed, 3),
               remaining_awake_seconds=round(HARD_SECONDS - elapsed, 3), **fields)
    write(OUT / f"{label}.json", row)
    print(label, fields.get("status"), row["awake_seconds"], flush=True)
    return row


def worker(*args):
    import wr1784_rule as rule
    import wr1784_worker

    rule.WORK = WORK
    rule.ASSETS = WORK / "assets"
    rule.SOUND_ROOT = rule.ASSETS / "sound-root.dylib"
    wr1784_worker.main(*args)


def stage0(runner, runtime):
    from nj1775_model import bank

    global STAGE0_END
    STAGE0_END = read(OUT / "START.json")["start_awake"] + STAGE0_LIMIT
    checkpoint("STAGE0_START", status="RUNNING", free_disk_bytes=free_disk(),
               stage_deadline_awake=STAGE0_END)
    git("fetch", "origin", "main")
    freeze_path = sealed720.OLD_FREEZE
    assert confirm_pushed(freeze_path) == opened720.FREEZE
    freeze = read(freeze_path)
    code = {row["path"]: row for row in freeze["code"] + freeze["inherited_code"]}
    assert len(code) == 119
    for spec in code.values():
        opened720.same_as_commit(checked(spec), opened720.FREEZE)

    build_path = PRIOR / "BUILD.json"
    candidates = [read(build_path)["files"],
                  [row["rebuilt"] for row in read(OPEN720.with_name("BUILD.json"))["files"].values()]]
    assets, source = None, None
    for specs, label in zip(candidates, (1791, 1790), strict=True):
        try:
            sources = [checked(spec) for spec in specs]
        except (OSError, ValueError):
            continue
        assets = []
        for spec, path in zip(specs, sources, strict=True):
            destination = WORK / "assets" / path.name
            copy2(path, destination)
            assets.append(verify(spec, destination))
        source = label
        break
    if assets is None:
        runtime.build()
        runtime.extend_launcher()
        assets = [pin(path) for path in sorted((WORK / "assets").iterdir())]
    checkpoint("BUILD", status=f"REUSED_{source}" if source else "REBUILT", assets=assets)

    tag = "floor-en1"
    reference_path = PRIOR / f"DECISION_{tag}.json"
    assert confirm_pushed(reference_path) == EXPECTED_REPLAY
    reference = read(reference_path)
    seal_path = PRIOR / "FLOOR_SEALED.json"
    assert confirm_pushed(seal_path) == reference["seal_commit"]
    packet_spec = read(seal_path)["packet_commitments"][tag]
    assert packet_spec == reference["packet"]
    packet = checked(packet_spec)
    input_path = PRIOR / "PANEL720_INPUTS.json"
    assert confirm_pushed(input_path) == EXPECTED_REPLAY
    domain_spec = read(input_path)["inputs"][tag]["domains"]
    domains, root_timing = runtime.export_root("replay720", packet)
    verify(domain_spec, domains)
    rows = read(sealed720.WORK / "solve/proposals-720.json")[tag]
    assert set(rows) == {str(index) for index in runner.STARTS}
    selection = runner.choose(rows.values())
    assert selection == reference["selection"]
    menus = [checked(rows[str(index)]["proposal"]) for index in runner.STARTS]
    job, output = runner.reader_job("replay720", packet, domains, selection, menus, reference["budget"])
    result = runner.result(job, output, runtime.wait(job), packet)
    assert result["status"] == "CERTIFIED" and result["replay"] == reference["replay"]
    verify(reference["witness"], checked(result["witness"]))
    checkpoint("REPLAY720", status="PASS", origin_decision=EXPECTED_REPLAY, packet=packet_spec,
               root=pin(domains), root_timing=root_timing, same_key_bytes=True,
               proposal_menus=len(menus), decision=result)

    with patch.object(opened720, "WORK", WORK), \
         patch.object(opened720, "Random", lambda seed: Random(seed + 1796)), \
         patch("nj1775_model.bank", lambda _, seed: bank("floor", seed + 1796)):
        control = opened720.control(runtime)
    control["seeds"] = {name: value + 1796 for name, value in control["seeds"].items()}
    control["layout"] = "floor"
    assert control["replay"] == dict(decoded=True, forward=True, reverse=True, letters=1027, messages=9)
    assert remaining() > 0
    checkpoint("STAGE0", status="PASS", replay=pin(OUT / "REPLAY720.json"), known_key=control,
               code_count=len(code), freeze_commit=opened720.FREEZE, free_disk_bytes=free_disk())


if __name__ == "__main__":
    if sys.argv[1] == "worker":
        worker(*sys.argv[2:])
    else:
        parser = argparse.ArgumentParser(description=__doc__)
        parser.add_argument("action", choices=["stage0"])
        args = parser.parse_args()
        if not (OUT / "START.json").exists():
            start_clock()
        try:
            stage0(*configure())
        except Exception as error:
            checkpoint("STAGE0", status="FAIL", error=repr(error))
            raise
