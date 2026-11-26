"""Owned paths and frozen W4 pipeline replay for step 1864."""
from datetime import datetime, timezone
from pathlib import Path
import shutil
import sys

from ft1578_runtime import ROOT, awake, free_disk, pin, read, utc, verify, write
from se1731_panel import checked, git
import sw1791_panel as pinned

WORK = ROOT / "generated/erasew4_1864"
OUT = ROOT / "results/erasew4_1864_20261126"
ARCHIVE = ROOT / "results/sealw4na2_1791_20261125"
FREEZE = ROOT / "results/w4repair_1784_20261125/FREEZE.json"
READER_REVISION = "5abe84da8"
PIPELINE_REVISION = "6aa9805834c2096b68a9dcea3ab88d7df8949a23"
RESERVE = 180


def remaining():
    return read(OUT / "START.json")["deadline_awake"] - awake()


def checkpoint(name, **fields):
    left = remaining()
    row = dict(utc=utc(), awake_seconds=round(14400 - left, 3),
               remaining_awake_seconds=round(left, 3), **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status"), row["awake_seconds"], flush=True)
    return row


def begin(name, **fields):
    if remaining() <= RESERVE:
        raise TimeoutError("Awake time reserved for closeout")
    return checkpoint(f"{name}_START", status="RUNNING", free_disk_bytes=free_disk(), **fields)


def configure():
    pinned.WORK, pinned.OUT = WORK, OUT
    pinned.remaining, pinned.checkpoint = remaining, checkpoint
    runner, runtime = pinned.configure()
    runtime.RESERVE = runner.RESERVE = RESERVE
    runtime.stock.RESERVE = RESERVE
    command = runtime.stock.frozen.command

    def launch(phase, cap, *args):
        argv = command(phase, cap, *args)
        i = argv.index(str(Path(pinned.__file__).resolve()))
        argv[i:i+2] = [str(Path(__file__).resolve()), "worker"]
        if cap is not None and cap > 2400:
            argv[0] = str(WORK / "assets/ew1864_footprint")
        return argv

    runtime.stock.frozen.command = launch
    return runner, runtime


def hints(path, tag, budget=None):
    from s83_1739_work import proposal_inputs
    from wr1784_runtime import worker, wait

    import wr1784_run as runner
    from ji1728_run import proposal_row
    from s83_1739_calibrate import check_work

    root = WORK / "inputs" / f"{tag}.root.json"
    timing = wait(worker(f"{tag}-root", "root", 100, (path, root)))
    if timing["status"] != "FINISHED" or not read(root)["root_complete"]:
        raise RuntimeError(f"Proposal root export failed: {timing}")
    prefix, _ = proposal_inputs((path, root), WORK / "inputs" / f"{tag}.prefix.json")
    state = WORK / "solve" / f"{tag}.starts.json"
    rows = read(state) or {}
    used = timing["cpu_seconds"] + sum(row["timing"]["cpu_seconds"] for row in rows.values())
    schedule = read(runner.stock.frozen.SCHEDULE)["starts"]
    for index in runner.STARTS:
        if str(index) in rows:
            continue
        output = WORK / "solve" / f"{tag}.start{index:02}.json"
        base = () if index != 18 else (checked(rows["17"]["proposal"]), checked(rows["17"]["soft"]))
        left = budget - used if budget is not None else None
        if left is not None and left <= 3:
            break
        child_timing = wait(worker(output.stem, "proposal", None, (prefix, root, output, index, *base),
                                   cpu_ceiling=left))
        used += child_timing["cpu_seconds"]
        if child_timing["status"] == "CPU_CAP":
            break
        row = proposal_row(prefix, output, index, child_timing)
        trace = output.with_suffix(".trace.json")
        if trace.exists():
            row["trace"] = pin(trace)
        check_work(row, schedule)
        rows[str(index)] = row
        write(state, rows)
        print(tag, index, row["hits"], child_timing["cpu_seconds"], flush=True)
    return root, rows, timing, used


def ledger():
    import re

    names = ("ERRTOL_20261126", "EDITNEIGH2_20261126", "SEALW4NA_20261125",
             "SEALW4NA2_20261125", "SEALW4NA720_20261126", "IDEAS")
    paths = [ROOT / "notes" / f"{name}.md" for name in names]
    paths.extend([ROOT / "research-map.html", *sorted((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md"))])
    paths.extend(p for p in (ROOT / "notes").glob("*.md") if p.name not in {x.name for x in paths})
    matched = []
    terms = re.compile(r"(?i)\b(misreads?|misreading|glyph erasures?|glyph errors?)\b")
    for path in paths:
        if path.name == "research-map.html":
            import json
            match = re.search(r'<script id="research-data" type="application/json">(.*?)</script>',
                              path.read_text(), flags=re.S)
            lines = json.dumps(json.loads(match[1]), indent=2).splitlines()
        else:
            lines = path.read_text().splitlines()
        hits = [i + 1 for i, line in enumerate(lines) if terms.search(line)]
        if hits:
            matched.append(dict(path=str(path.relative_to(ROOT)), lines=hits))
    return dict(head=git("rev-parse", "HEAD").stdout.decode().strip(), relevant=matched,
                reviewed=["1836 sites withheld", "1842 copy flags only", "1790 clean W4",
                          "1791 clean W4", "1801 clean W4", "research map and ledger"],
                previous_w4_sites_supplied_misread_run=False)


def stage0():
    from lw1780_layout import physical
    from na1790_panel import same_as_commit

    begin("STAGE0")
    runner, runtime = configure()
    intake = ledger()
    frozen = read(FREEZE)
    code = {row["path"]: row for row in frozen["code"] + frozen["inherited_code"]}
    assert len(code) == 119
    for spec in code.values():
        verify(spec)
    for name in ("sw1791_panel.py", "sw1791_floor.py", "na1790_panel.py"):
        path = ROOT / "scripts" / name
        code[str(path.relative_to(ROOT))] = same_as_commit(path, PIPELINE_REVISION)
    same_as_commit(FREEZE, READER_REVISION)
    packets = read(ARCHIVE / "PINS.json")["packets"]
    assert len(packets) == 6
    for spec in packets.values():
        verify(spec)
    assets = read(ARCHIVE / "BUILD.json")["files"]
    for spec in assets:
        source = checked(spec)
        target = WORK / "assets" / source.name
        shutil.copy2(source, target)
        verify(spec, target)
    checkpoint("PINS", status="PASS", ledger=intake, code=list(code.values()), packets=packets,
               assets=assets, freeze=pin(FREEZE), reader_revision=READER_REVISION,
               pipeline_revision=PIPELINE_REVISION)
    reference = read(ARCHIVE / "DECISION_sealed-en1.json")
    packet = checked(reference["packet"])
    witness = checked(reference["witness"])
    answer = checked(read(ARCHIVE / "PANEL840_REVEAL.json")["answers"]["sealed-en1"])
    planted_replay = physical(read(packet), read(answer), frozen_law=False)
    checkpoint("STAGE0_REPLAY", status="PASS", key=pin(answer), replay=planted_replay)
    tag = "ew1864_baseline"
    root, rows, root_timing, charged = hints(packet, tag)
    selected = runner.choose(rows.values())
    menus = [checked(rows[str(i)]["proposal"]) for i in runner.STARTS]
    job, output = runner.reader_job(tag, packet, root, selected, menus, 2400)
    result = runner.result(job, output, runtime.wait(job), packet)
    exact = result["witness"] and read(checked(result["witness"])) == read(witness)
    checkpoint("STAGE0", status="PASS" if exact else "STOP",
               baseline_status=result["status"], full_key_matches=bool(exact), replay=result["replay"],
               proposal_cpu_seconds=charged - root_timing["cpu_seconds"],
               root_cpu_seconds=root_timing["cpu_seconds"], reader_cpu_seconds=result["reader_cpu_seconds"],
               proposal_starts=len(rows), selected_start=selected["index"], reference_start=reference["selection"]["index"],
               reference=pin(witness), reproduced=result["witness"])


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    if action == "worker":
        pinned.WORK = WORK
        if args[1] in {"noisy-proposal", "soft-root", "tolerant"}:
            from ew1864_workers import main
            main(pinned, *args)
        else:
            pinned.worker(*args)
    elif action == "stage0":
        OUT.mkdir(exist_ok=True)
        if not (OUT / "START.json").exists():
            initial = datetime(2026, 11, 26, 17, 58, 18, tzinfo=timezone.utc)
            began = awake() - (datetime.now(timezone.utc) - initial).total_seconds()
            write(OUT / "START.json", dict(start_utc=initial.isoformat(), start_awake=began,
                                          hard_awake_seconds=14400, deadline_awake=began + 14400,
                                          clock="CLOCK_UPTIME_RAW anchored at initial UTC disk check"))
        try:
            stage0()
        except (AssertionError, KeyError, OSError, RuntimeError, ValueError) as error:
            checkpoint("STAGE0", status="STOP", reason=repr(error))
            raise
