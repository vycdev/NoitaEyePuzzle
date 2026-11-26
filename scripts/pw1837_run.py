"""Run the frozen W4 opening-prefix ladder with at most two solver children."""

from collections import deque
from pathlib import Path
import sys
from time import sleep

import pw1837_inputs as setup
from ft1578_runtime import pin, read, verify, write
from s83_1739_calibrate import check_work
from s83_1739_work import proposal_inputs, proposal_signature
from se1731_panel import checked, confirm_pushed
from sp1710_run import make_first
from sw1777_integrity import good_worker
from wr1784_checks import grade

WORK, OUT, BUDGET = setup.WORK, setup.OUT, setup.BUDGET
panel = setup.panel
CONTROL = "C840-en0"
PARENT = "P840-en0"
NULL = "P840-shuffle"


def root_request(tag, packet, runtime):
    path = WORK / "inputs" / f"{tag}.root.json"
    job = runtime.worker(tag + "-root", "root", 100, (packet, path))
    timing = yield job
    root = read(path)
    assert timing["status"] == "FINISHED" and root["root_complete"], timing
    return path, timing


def close_case(tag, packet, selected, menus, total, root_timing, runner, runtime, root, oracle=()):
    if oracle:
        first = WORK / "solve" / f"{tag}.first.json"
        make_first(read(checked(selected["proposal"])), checked(selected["soft"]), first)
        data = read(first)
        for x, row in oracle:
            data["guess"]["T"][x] = row
            data["rankings"][x] = [row]
        write(first, data)
        source = WORK / "solve" / f"{tag}.reader-input.json"
        write(source, dict(menus=list(map(str, menus)), reader_cpu=BUDGET, pair_cpu=BUDGET - 350))
        job, output = runner.exact_job(tag, "reader", packet, root, first, source, BUDGET)
    else:
        job, output = runner.reader_job(tag, packet, root, selected, menus, BUDGET)
    timing = yield job
    decision = runner.result(job, output, timing, packet)
    # Persist the witness digest and decision before comparing to the opened plant.
    panel.checkpoint(f"DECISION_{tag}", **decision, packet=pin(packet), selection=selected,
                     proposal_cpu_seconds=round(total, 6), root_cpu_seconds=root_timing["cpu_seconds"],
                     fixed_starts=19, reader_budget_cpu_seconds=BUDGET,
                     oracle_rows=[x for x, _ in oracle])
    return decision


def search(tag, runner, runtime, inputs, proposals):
    packet = checked(inputs[tag])
    root, root_timing = yield from root_request(tag, packet, runtime)
    prefix, _ = proposal_inputs((packet, root), WORK / "inputs" / f"{tag}.prefix.json")
    signature = proposal_signature((prefix, root))
    source_tag = PARENT if tag == NULL else tag
    if tag == NULL:
        starts = proposals[source_tag]["starts"]
        assert signature == proposals[source_tag]["signature"], "Matched shuffle changed proposer inputs"
        total = 0
    else:
        starts = {}
        schedule = read(runtime.stock.frozen.SCHEDULE)["starts"]
        for index in runner.STARTS:
            output = WORK / "solve" / f"{tag}.start{index:02}.json"
            base = (checked(starts[17]["proposal"]), checked(starts[17]["soft"])) if index == 18 else ()
            job = runtime.worker(output.stem, "proposal", None, (prefix, root, output, index, *base))
            timing = yield job
            row = runner.proposal_row(prefix, output, index, timing)
            trace = output.with_suffix(".trace.json")
            if trace.exists():
                row["trace"] = pin(trace)
            check_work(row, schedule)
            starts[index] = row
            write(WORK / "solve" / f"{tag}.proposals.json", {"signature": signature, "starts": starts})
            print(tag, "start", index, "hits", row["hits"], "CPU", timing["cpu_seconds"], flush=True)
        proposals[tag] = {"signature": signature, "starts": starts}
        total = sum(row["timing"]["cpu_seconds"] for row in starts.values())
    selected = runner.choose(starts.values())
    menus = [checked(starts[index]["proposal"]) for index in runner.STARTS]
    return (yield from close_case(tag, packet, selected, menus, total, root_timing, runner, runtime, root))


def assess(tag, decision):
    if not decision["witness"]:
        return {"qualifies": False, "legal_key": False, "status": decision["status"]}
    key_path = checked(decision["witness"])
    packet = read(checked(read(OUT / f"DECISION_{tag}.json")["packet"]))
    key = read(key_path)
    if tag == NULL:
        # Report any legal shuffled witness separately from readability.
        return dict(qualifies=False, legal_key=True, status=decision["status"],
                    matched_parent_grade=grade_against_parent(packet, key))
    answer = read(setup.answer_path(tag.rsplit("-", 1)[-1]))
    return grade(packet, key, answer) | dict(legal_key=True, status=decision["status"])


def grade_against_parent(packet, key):
    from lw1780_layout import physical

    replay = physical(packet, key, frozen_law=False)
    text = read(setup.answer_path("en0"))["plaintext"]
    correct = sum(x == y for a, b in zip(text, key["plaintext"], strict=True)
                  for x, y in zip(a, b, strict=True))
    return dict(correct=correct, **replay)


def oracle_search(tag, runner, runtime, exposure, inputs):
    _, target, plant = tag.split("-")
    baseline = f"P{target}-{plant}"
    absent = exposure[target][plant]["P"]["absent"]
    answer = read(setup.answer_path(plant))
    rows = [(x, answer["T"][x]) for x in absent]
    packet = read(checked(inputs[baseline]))
    packet["moves"].extend(rows)
    oracle_path = WORK / "inputs" / f"{tag}.packet.json"
    write(oracle_path, packet)
    from lw1780_layout import physical
    assert physical(packet, answer, frozen_law=False) == setup.ROUND_TRIP
    root, root_timing = yield from root_request(tag, oracle_path, runtime)
    starts = read(WORK / "solve" / f"{baseline}.proposals.json")["starts"]
    selected = runner.choose(starts.values())
    menus = [checked(starts[str(index)]["proposal"]) for index in runner.STARTS]
    return (yield from close_case(tag, oracle_path, selected, menus, 0, root_timing, runner,
                                  runtime, root, rows))


def batch(label, tags, make_job, *, reserve=240, ready=lambda tag, results: True, control=None):
    """Drive each case through root, proposal and reader while preserving every completed grade."""
    pending = deque(tags)
    active, results, elapsed = {}, {}, {}
    stop = None

    def advance(tag, flow, timing=None):
        try:
            active[tag] = (flow, flow.send(timing))
        except StopIteration as done:
            row = {"decision": done.value, "grade": assess(tag, done.value)}
            results[tag] = row
            print(tag, "grade", row["grade"], flush=True)

    try:
        while pending or active:
            if control in results and not results[control]["grade"]["qualifies"]:
                stop = "POSITIVE_CONTROL_FAILED"
                break
            if panel.remaining() <= reserve:
                stop = "AWAKE_LIMIT"
                break
            for tag in tuple(pending):
                if len(active) == 2:
                    break
                if ready(tag, results):
                    pending.remove(tag)
                    advance(tag, make_job(tag))
            for tag, (flow, job) in list(active.items()):
                timing = job.poll()
                if timing is None:
                    continue
                del active[tag]
                elapsed[tag] = elapsed.get(tag, 0) + timing["cpu_seconds"]
                good_worker(timing)
                advance(tag, flow, timing)
            if active:
                sleep(0.5)
            elif pending and not any(ready(tag, results) for tag in pending):
                raise RuntimeError(f"No runnable case in {label}")
    finally:
        for tag, (flow, job) in active.items():
            timing = job.poll(True)
            assert timing["reaped"]
            elapsed[tag] = elapsed.get(tag, 0) + timing["cpu_seconds"]
            flow.close()
        panel.checkpoint(label, status=stop or ("COMPLETE" if len(results) == len(tags) else "ERROR"),
                         cases=results, planned=tags, unfinished=sorted(set(tags) - results.keys()),
                         worker_cpu_seconds=elapsed)
    return results, stop


def verify_freeze():
    assert confirm_pushed(OUT / "FREEZE.json")
    frozen = read(OUT / "FREEZE.json")
    assert frozen["reader_budget_cpu_seconds"] == BUDGET
    for spec in [*frozen["code"], frozen["stage0"], frozen["inputs"]]:
        verify(spec)
    for spec in read(OUT / "STAGE0.json")["assets"]:
        verify(spec)
    return frozen


def run_search(runner, runtime):
    frozen = verify_freeze()
    spec = read(OUT / "STAGE1.json")
    inputs, exposure = spec["inputs"], spec["exposure"]
    proposals = {}
    setup.start(2, freeze_commit=confirm_pushed(OUT / "FREEZE.json"))

    def launch(tag):
        return search(tag, runner, runtime, inputs, proposals)

    def pilot_ready(tag, results):
        if tag in (CONTROL, PARENT):
            return True
        if not (CONTROL in results and results[CONTROL]["grade"]["qualifies"]):
            return False
        return tag != NULL or PARENT in proposals

    pilot, stop = batch("STAGE2", frozen["stage2_order"], launch, ready=pilot_ready, control=CONTROL)
    if stop == "POSITIVE_CONTROL_FAILED" or not pilot.get(CONTROL, {}).get("grade", {}).get("qualifies"):
        for stage in (3, 4):
            panel.checkpoint(f"STAGE{stage}", status=stop or "POSITIVE_CONTROL_UNFINISHED")
        return
    baseline = lambda count: [f"P{count}-{plant}" for plant in setup.PLANTS]
    reads = {"840": sum(pilot.get(tag, {}).get("grade", {}).get("qualifies", False)
                        for tag in baseline(840))}
    hits = {"840": pilot}
    if panel.remaining() <= frozen["final_awake_reserve_seconds"]:
        for stage in (3, 4):
            panel.checkpoint(f"STAGE{stage}", status="AWAKE_LIMIT_AT_PILOT", p840_reads=reads["840"])
        return
    setup.start(3, p840_reads=reads["840"])
    if stop:
        curve = stop
    elif reads["840"] < 2:
        curve = "P840_BELOW_TWO"
    else:
        curve = "COMPLETE"
        zeros = 0
        for target in frozen["order"][1:]:
            if panel.remaining() <= frozen["curve_oracle_reserve_seconds"]:
                curve = "AWAKE_LIMIT"
                break
            tags = baseline(target)
            rows, stop = batch(f"RUNG_{target}", tags, launch, reserve=frozen["curve_oracle_reserve_seconds"])
            hits[str(target)] = rows
            reads[str(target)] = sum(row["grade"]["qualifies"] for row in rows.values())
            if stop:
                curve = stop
                break
            zeros = zeros + 1 if reads[str(target)] == 0 else 0
            if zeros == 2:
                curve = "TWO_CONSECUTIVE_ZERO_RUNGS"
                break
    panel.checkpoint("STAGE3", status=curve, reads=reads,
                     completed_targets=[target for target, rows in hits.items()
                                        if all(tag in rows for tag in baseline(target))])
    setup.start(4, curve=curve)
    failed = [target for target in hits if reads[target] < 3 and
              all(tag in hits[target] for tag in baseline(target))]
    targets = set(failed[:1]) | {"840"}
    misses = [f"O-{target}-{plant}" for target in hits if target in targets
              for plant, tag in zip(setup.PLANTS, baseline(target), strict=True)
              if tag in hits[target] and not hits[target][tag]["grade"]["qualifies"]]
    batch("STAGE4", misses, lambda tag: oracle_search(tag, runner, runtime, exposure, inputs))


def main(mode):
    if mode == "worker":
        panel.WORK = WORK
        return panel.worker(*sys.argv[2:])
    runner, runtime = setup.configure(Path(__file__).resolve())
    if mode == "freeze":
        stage0 = setup.stage0(runtime)
        setup.stage1(stage0, runner)
    elif mode == "search":
        run_search(runner, runtime)
    else:
        raise ValueError(mode)


if __name__ == "__main__":
    main(sys.argv[1])
