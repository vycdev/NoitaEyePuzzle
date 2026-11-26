"""Check pins and run the one-worker L1249 reader on opened practice decks."""
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from shutil import copy2
from subprocess import check_output
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, free_disk, pin, read, utc, verify, write

WORK = ROOT / "generated/freesite8_1822"
OUT = ROOT / "results/freesite8_1822_20261126"
PREV = ROOT / "results/freesite7_1817_20261126"
PROTECTED = Path("generated/freesite7_1817")
FREEZE_REV = "c97c7f58c"
OPENED_REV = "fa2ef2207"
CUTS = (67, 70, 82, 69, 98, 87, 83, 84, 80)
STAGE_SECONDS = (1200, 1800, 4500, 4800)
START_UTC = "2026-11-26T07:41:11+00:00"
HARD_LIMIT = 12600
CLOSEOUT = 180


def start():
    path = OUT / "START.json"
    if not path.exists():
        elapsed = (datetime.now(timezone.utc) - datetime.fromisoformat(START_UTC)).total_seconds()
        write(path, dict(start_utc=START_UTC, start_awake=awake() - elapsed,
                         hard_awake_seconds=HARD_LIMIT, worker_limit=1, clock="CLOCK_UPTIME_RAW"))
    return read(path)


def checkpoint(name, **fields):
    elapsed = awake() - start()["start_awake"]
    row = dict(utc=utc(), awake_seconds=round(elapsed, 3),
               remaining_awake_seconds=round(HARD_LIMIT - elapsed, 3), **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status"), row["awake_seconds"], flush=True)
    return row


def stage_begin(stage):
    began = start()["start_awake"]
    name = f"STAGE{stage}_START"
    row = read(OUT / f"{name}.json")
    now = awake()
    end = row["deadline_awake"] if row else min(
        (now if stage else began) + STAGE_SECONDS[stage], began + HARD_LIMIT - CLOSEOUT)
    if now >= end:
        raise TimeoutError(f"Stage {stage} reached its awake deadline")
    if not row:
        checkpoint(name, status="RUNNING", deadline_awake=end, free_bytes=free_disk())
    return end


def git_bytes(*args):
    return check_output(["git", *args], cwd=ROOT, timeout=45)


def tracked(path, revision):
    assert git_bytes("show", f"{revision}:{path.relative_to(ROOT)}") == path.read_bytes(), path
    return read(path)


def checked(spec):
    return read(ROOT / verify(spec)["path"])


def copy_opened(spec):
    path = Path(spec["path"])
    tail = path.relative_to(PROTECTED)
    assert tail.parts[0] in {"assets", "inputs", "workers"} or str(tail) in {
        "proposal-footprint", "kernels.dylib"}
    assert all("sealed" not in part and "evaluator" not in part for part in tail.parts), path
    retained = {row["path"]: row for row in read(PREV / "RETENTION.json")["files"]}
    original = retained[spec["path"]]
    assert not original.get("locked") and verify(spec) == verify(original), path
    dest = WORK / ("archive" / tail if tail.parts[0] in {"inputs", "workers"} else tail)
    dest.parent.mkdir(parents=True, exist_ok=True)
    copy2(ROOT / path, dest)
    return verify(spec, dest)


def configure(end):
    import fs1808_run as base
    from ft1578_runtime import environment

    with patch.multiple(base, WORK=WORK, OUT=OUT, PRIOR_WORK=WORK):
        h, fit, old = base.configure(end)
    environment(WORK / "tmp")
    h.adapter.WORKER = ROOT / "scripts/fs1822_worker.py"
    return h, fit, old


def run_reader(h, tag, data, *, oracle=False):
    from fs1795_reader import certify
    from fs1815_run import checked_timing

    assert "sites" not in data["packet"]
    source = WORK / "inputs" / f"{tag}.json"
    output = WORK / "workers" / f"{tag}.json"
    assert not output.exists(), output
    rule = data["rule"]
    packet, menus = data["packet"], data["menus"]
    (anchor,) = [i for i, menu in enumerate(menus) if menu == [0]]
    assert all(menu == list(range(packet["n"])) for i, menu in enumerate(menus) if i != anchor)
    write(source, data)
    timing = checked_timing(h.simple_worker(
        tag, "oracle-release" if oracle else "letter-conflicts", rule["launch_cpu_seconds"],
        source, output, h.ACTIVE, rule["internal_cpu_seconds"]))
    assert timing["cpu_seconds"] <= rule["reader_cpu_ceiling"], timing
    result = read(output) or {}
    status = result.get("status") if timing["status"] == "FINISHED" else timing["status"]
    witness = None
    if status == "LEGAL_KEY":
        key = result["key"]
        assert all(site in menu for site, menu in zip(key["sites"], menus, strict=True))
        certify(packet, key)
        path = output.with_suffix(".witness.json")
        write(path, key)
        witness = pin(path)
    return dict(status=status, input=pin(source), output=pin(output) if result else None,
                timing=timing, witness=witness)


def stage0(end):
    import re
    from fs1815_run import checked_timing

    frozen = tracked(PREV / "PANEL_FREEZE.json", FREEZE_REV)
    tracked(PREV / "RETENTION.json", OPENED_REV)
    pins = []
    for spec in [*frozen["code"], *frozen["dependencies"], frozen["rule"]]:
        content = git_bytes("show", f"{FREEZE_REV}:{spec['path']}")
        assert (len(content), sha256(content).hexdigest()) == (spec["bytes"], spec["sha256"])
        pins.append(verify(spec))
        if spec["path"] in {frozen["rule"]["path"], "scripts/fs1817_reader.py",
                            "scripts/fs1817_worker.py", "scripts/fs1817_panels.py"}:
            dest = WORK / "frozen" / Path(spec["path"]).name
            dest.parent.mkdir(parents=True, exist_ok=True)
            copy2(ROOT / spec["path"], dest)
            verify(spec, dest)
    assets = [copy_opened(spec) for spec in frozen["native_assets"]]
    checkpoint("STAGE0_PINS", status="VERIFIED", freeze=pin(PREV / "PANEL_FREEZE.json"),
               tracked=pins, native_assets=assets)
    ledger = []
    for path in (ROOT / "notes/IDEAS.md", ROOT / "data/research-map.json"):
        lines = path.read_text().splitlines()
        queries = (r"freesite", r"\b720\b", r"sites withheld", r"letter.unit")
        patterns = [re.compile(q, re.I) for q in queries]
        hits = [{i for i, line in enumerate(lines, 1) if p.search(line)} for p in patterns]
        ledger.append(dict(file=pin(path), counts=dict(zip(queries, map(len, hits))),
                           overlap_lines=sorted(hits[1] & (hits[0] | hits[2] | hits[3]))))
    board = ROOT / "results/sealw4na2_1791_20261125/FLOOR_PROTOCOL.json"
    assert tuple(read(board)["cuts"]) == CUTS and sum(CUTS) == 720
    h, _, _ = configure(end)
    archived = tracked(PREV / "STAGE0.json", OPENED_REV)
    case = archived["cases"]["fresh-known-key"]
    source = copy_opened(case["input"])
    output = WORK / "workers/fs1822-known-key.json"
    timing = checked_timing(h.simple_worker("fs1822-known-key", "frozen-roundtrip", 150,
                                             ROOT / source["path"], output))
    result = read(output)
    replay = dict(messages=9, letters=1027, forward=True, reverse=True)
    assert timing["status"] == "FINISHED" and result["eligible"] and result["replay"] == replay
    earlier = tracked(PREV / "STAGE3_DECISION_opened-shuffle.json", OPENED_REV)["decision"]
    control = run_reader(h, "fs1822-stage0-shuffle", checked(copy_opened(earlier["input"])))
    assert control["status"] == "PROVED_KEYLESS" and not control["witness"]
    checkpoint("STAGE0", status="PASS", ledger=ledger, cuts_source=pin(board),
               duplicate="No prior 720-letter run of the step 1817 sites-withheld reader found",
               known=dict(input=source, output=pin(output), timing=timing, replay=replay),
               matched_shuffle=control)


def stage1(end):
    from fs1817_reader import rank_units, short_scores
    from fs1811_repair import prefix

    tag = "opened-en1"
    prior = tracked(PREV / "STAGE3.json", OPENED_REV)["cases"][tag]
    data = checked(copy_opened(prior["decision"]["input"]))
    trace = checked(copy_opened(prior["decision"]["output"]))
    wrong = prior["wrong_pins"]
    pins = [row["id"] for row in trace["groups"]]
    scores = short_scores(prefix(data["packet"]), data["proposal"], pins, data["rule"]["max_equal_moves"])
    ranks = rank_units(scores)
    assert [(list(unit), scores[unit]) for unit in ranks] == [
        (row["pins"], row["score"]) for row in trace["unit_scores"]]
    units = [[row["id"]] for row in wrong]
    assert units and all(ranks[row["unit_rank"] - 1] == (row["id"],) for row in wrong)
    h, _, old = configure(end)
    decision = run_reader(h, "fs1822-oracle-en1", data | {"oracle_units": units}, oracle=True)
    search = checked(decision["output"]) if decision["output"] else {}
    checkpoint("STAGE1", status=decision["status"], evaluator_guided=True, oracle_units=units,
               wrong_pins=wrong, decision=decision, attempts=search.get("candidates", []),
               historical_caps=[c for c in trace["candidates"] if c["released"] == units[0]],
               scope_source=pin(PREV / "STAGE3.json"))
    if decision["witness"]:
        from fs1822_eval import opened_grade

        row = opened_grade(old, tag, decision, decision["input"])
        checkpoint("STAGE1_GRADE", status="READ" if row["qualified"] else "UNQUALIFIED", case_grade=row)



def main(stage):
    end = stage_begin(stage)
    try:
        if stage == 0:
            stage0(end)
        else:
            assert read(OUT / "STAGE0.json")["status"] == "PASS"
            if stage == 1:
                stage1(end)
            else:
                from fs1822_panel import run
                run(stage, end)
    except Exception as error:
        checkpoint(f"STAGE{stage}_ERROR", status="ERROR", error=repr(error))
        raise


if __name__ == "__main__":
    import sys
    main(int(sys.argv[1]))
