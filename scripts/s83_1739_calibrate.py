"""Compare both work-count implementations on the pinned prior puzzle cases."""
from collections import deque
import time

from fp1737_checks import OUT as OPENED
from fp1737_compare import stable_bytes
from fp1737_opened import STARTS
from fp1737_propose import archived
from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, write
from ji1728_run import choose, proposal_row
from s83_1739_checks import OUT, STAGE1_LIMIT, WORK, checkpoint
from s83_1739_work import build_launcher, configure, proposal_inputs, proposal_signature
from se1731_panel import checked
import sh1723_run as frozen

BASE = WORK / "calibration"
COMPARISONS = (("en900", 13), ("en900", 18), ("fi-shuffle", 13), ("fi-shuffle", 18),
               ("en900", 0))
OPENED_PLANTS = ("en840", "fi840")
OPENED_NULL = "en840-shuffle"


def started(tag, mode, index, pair, rows, directory, cap=None):
    output = directory / f"{tag}-v4-start{index:02}-{mode}.json"
    for path in (output, output.with_suffix(".npz"), output.with_suffix(".trace.json")):
        path.unlink(missing_ok=True)
    base = ()
    if index == 18:
        row = next(row for row in rows if row["index"] == 17)
        base = (checked(row["proposal"]), checked(row["soft"]))
    args = (*pair, output, index, *base) if cap is None else (*pair, output, index, cap, *base)
    return frozen.Worker(output.stem, mode, cap, args), output, pair[0], index


def collect(job, end):
    child, output, packet, index = job
    timing = child.poll(awake() >= end)
    if timing is None:
        return None
    if timing["status"] == "ERROR":
        raise RuntimeError((ROOT / timing["log"]["path"]).read_text())
    row = proposal_row(packet, output, index, timing)
    trace = output.with_suffix(".trace.json")
    if trace.exists():
        row["trace"] = pin(trace)
    return row


def matches(left, right):
    same_soft = left["soft"]["sha256"] == right["soft"]["sha256"]
    same_proposal = stable_bytes(checked(left["proposal"])) == stable_bytes(checked(right["proposal"]))
    same_trace = (stable_bytes(checked(left["trace"])) == stable_bytes(checked(right["trace"]))
                  if "trace" in left and "trace" in right else None)
    return dict(proposal=same_proposal, weights=same_soft, trace=same_trace,
                passes=same_soft and same_proposal and same_trace is not False)


def check_work(row, schedule):
    index = row["index"]
    assert row["timing"]["status"] == "FINISHED"
    assert row["timing"]["reaped"] and row["timing"]["footprint_confirmed"]
    assert row["timing"]["cap_cpu_seconds"] is None
    proposal = read(checked(row["proposal"]))
    if index < 16:
        assert proposal["stats"]["iterations"] == (480 if index == 0 else schedule[index]["iterations"])
    else:
        trace = read(checked(row["trace"]))
        if index < 18:
            expected = [12, 28, 48, 76] if index == 16 else [22, 76]
            assert [item["iterations"] for item in trace] == expected
        else:
            assert [item["iterations"] for item in trace["tree"]] == [24, 48, 72, 96]
            sweeps = trace["polish"]
            assert len(sweeps) == 6 or sweeps[-1]["changed_rows"] == 0


def calibrate():
    end = read(OUT / "START.json")["start_awake"] + STAGE1_LIMIT
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    assert awake() < end
    configure(BASE, end)
    launcher = build_launcher()
    checkpoint("STAGE1_START", status="RUNNING", stage_deadline_awake=end,
               free_bytes=free_disk(), work_launcher=launcher, archived_starts=COMPARISONS)
    archive = {tag: archived(tag) for tag in {tag for tag, _ in COMPARISONS}}
    historic = read(OPENED / "STAGE1.json")
    assert 0 in historic["selections"]["en900"]["archived_cpu_capped_indices"]
    opened = read(OPENED / "STAGE2_INPUTS.json")["inputs"]
    pairs = {tag: tuple(checked(opened[tag][field]) for field in ("packet", "root"))
             for tag in (*OPENED_PLANTS, OPENED_NULL)}
    inputs = {tag: proposal_inputs(pair, BASE / f"{tag}.prefix.packet.json") for tag, pair in pairs.items()}
    signatures = {tag: proposal_signature(pair) for tag, pair in inputs.items()}
    reusable = signatures[OPENED_PLANTS[0]] == signatures[OPENED_NULL]
    assert reusable and pin(pairs[OPENED_PLANTS[0]][0])["sha256"] != pin(pairs[OPENED_NULL][0])["sha256"]
    schedule = read(frozen.SCHEDULE)["starts"]
    assert schedule[0]["method"] == "archive" and all(s["iterations"] == 160 for s in schedule[1:])
    progress = BASE / "progress.json"
    saved = read(progress) or {"schedules": {tag: [] for tag in OPENED_PLANTS}, "tests": {}}
    tests = deque((tag, index, mode) for tag, index in COMPARISONS for mode in ("stock-work", "native-work")
                  if f"{tag}/{index}/{mode}" not in saved["tests"])
    active = {}
    started_at = awake()
    try:
        while awake() < end:
            for label, job in list(active.items()):
                row = collect(job, end)
                if row is None:
                    continue
                del active[label]
                if row["timing"]["status"] == "SESSION_LIMIT":
                    continue
                tag, index, mode = label
                check_work(row, schedule)
                if tag in OPENED_PLANTS:
                    saved["schedules"][tag].append(row)
                else:
                    saved["tests"][f"{tag}/{index}/{mode}"] = row
                write(progress, saved)
                print(tag, index, mode, row["hits"], row["timing"]["cpu_seconds"], flush=True)
            for tag in OPENED_PLANTS:
                rows = saved["schedules"][tag]
                if len(active) == 2 or any(label[0] == tag for label in active) or len(rows) == len(STARTS):
                    continue
                index = STARTS[len(rows)]
                mode = "native-work"
                active[tag, index, mode] = started(tag, mode, index, inputs[tag], rows, BASE)
                if tests and len(saved["tests"]) < 4:
                    break
            while tests and len(active) < 2:
                tag, index, mode = tests.popleft()
                pair, suite = archive[tag]
                active[tag, index, mode] = started(tag, mode, index, pair, suite["starts"], BASE)
            if not active:
                break
            time.sleep(.5)
    finally:
        for job in active.values():
            if job[0].child.returncode is None:
                job[0].poll(True)
    comparisons, selections = {}, {}
    stock_cpu = native_cpu = 0
    for tag, index in COMPARISONS:
        left, right = (saved["tests"].get(f"{tag}/{index}/{mode}") for mode in ("stock-work", "native-work"))
        if left is None or right is None:
            continue
        same = matches(left, right)
        stock_cpu += left["timing"]["cpu_seconds"]
        native_cpu += right["timing"]["cpu_seconds"]
        comparisons[f"{tag}/{index}"] = same | dict(stock=left, native=right)
    for tag in (*OPENED_PLANTS, OPENED_NULL):
        source = OPENED_PLANTS[0] if tag == OPENED_NULL else tag
        rows = saved["schedules"][source]
        if len(rows) < len(STARTS):
            continue
        candidate = choose(rows)
        original = read(OPENED / f"PROPOSALS_{tag}.json")["selection"]
        same = matches(candidate, original)
        selections[tag] = same | dict(selected=candidate["index"], expected=original["index"],
                                      passes=same["passes"] and candidate["index"] == original["index"],
                                      work_cpu_s=sum(row["timing"]["cpu_seconds"] for row in rows),
                                      work_awake_s=sum(row["timing"]["awake_seconds"] for row in rows),
                                      proposal=candidate["proposal"], soft=candidate["soft"],
                                      via_exact_input_match=tag == OPENED_NULL)
    success = (len(comparisons) == len(COMPARISONS) and all(row["passes"] for row in comparisons.values())
               and len(selections) == 3 and all(row["passes"] for row in selections.values()) and reusable)
    checkpoint("STAGE1", status="PASS" if success else "DID_NOT_PASS", comparisons=comparisons,
               selections=selections, signatures=signatures, reuse_test=reusable,
               original_full_packets_differ=True, original_cap_bound=dict(case="en900", index=0),
               code_clock_fields_ignored=["cpu_s", "seconds"], launcher=launcher,
               stock_cpu_s=stock_cpu, native_cpu_s=native_cpu,
               speedup=stock_cpu / native_cpu if native_cpu else None,
               schedule_rows={k: len(v) for k, v in saved["schedules"].items()},
               benchmark_elapsed=round(awake() - started_at, 2), progress=pin(progress))


if __name__ == "__main__":
    environment(WORK / "tmp")
    interruptible()
    calibrate()
