"""Run the declared continuation revision and its unchanged reading pipeline."""

from pathlib import Path
import signal
import sys
import time

from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, read
from ji1728_continue import CPU
from ji1728_precheck import OUT, WORK, checked, checkpoint
from ji1728_run import (CLOSEOUT, admit_archived, answer, archived, audit_start, choose, end,
                        git, grade_read, old_case, proposal_row, timing_config)
import sh1723_run as frozen

INDEX = 18


def declared():
    path = OUT / "REVISION.json"
    relative = str(path.relative_to(ROOT))
    git("fetch", "origin", "main")
    revision = git("log", "-1", "--format=%H", "origin/main", "--", relative)
    assert revision and git("show", f"{revision}:{relative}") == path.read_text().strip()
    spec = read(path)
    for asset in (*spec["code"], spec["original_design"], spec["original_selection"], spec["design"]):
        checked(asset)
    return revision


def configure():
    timing_config()
    frozen.SOLVER = WORK / "read-revised"
    frozen.SOLVER.mkdir(exist_ok=True)
    command = frozen.command

    def continued(phase, cap, *args):
        argv = command(phase, cap, *args)
        if phase == "continue":
            argv[5] = str(ROOT / "scripts/ji1728_continue.py")
            del argv[7]
        return argv

    frozen.command = continued


def transport_unit():
    from itertools import chain
    import numpy as np

    from ds1484_packets import encrypt
    from ji1728_joint import prefix_tree
    from ji1728_transport import evaluate, pack, reset_scores, routes
    from ms1705_moves import prefix_assignment

    readers = [0, 2]
    q = [3, 0, 1, 4, 2]
    rows = [list(range(5)), [3, 1, 4, 0, 2]]
    alternative = [0, 1, 2, 3, 4]
    text = [[0, 1, 0, 0, 1, 1, 0, 1, 1, 0, 0, 1], [0, 1, 0, 1, 0, 1, 1, 0, 0, 1, 0, 1]]
    data = dict(n=5, crib=text, ciphertext=encrypt(text, q, rows, readers))
    paired, _ = routes(prefix_tree(data, readers, None), 10)
    assert any(any(step < 0 for step in route.steps) for route in paired)
    paths = pack(paired, len(readers))
    pulls = (np.asarray(rows) + 1) % 5
    actions = np.concatenate((np.arange(5)[None, :], np.argsort(pulls, axis=1), pulls))
    options = np.asarray([rows[1], alternative])
    path_scores = evaluate(paths, actions, options, 1, len(readers))
    assert np.isclose(path_scores[0], paths.weights.sum()) and path_scores[1] < path_scores[0]
    mask = np.ones((5, 5), dtype=bool)
    results = reset_scores(data, readers, pulls, 1, options, mask)
    for row, (hits, reset) in zip(options, results, strict=True):
        expected, expected_hits = prefix_assignment(data, readers, [rows[0], row], mask)
        assert hits == expected_hits and np.array_equal(reset, expected)
    assert results[0][0] == len(list(chain.from_iterable(text))) > results[1][0]
    return dict(paired_routes=len(paired), best_reset_replay=[r[0] for r in results])


def continue_one(tag, pair, base, deadline):
    output = WORK / f"{tag}-v4-start{INDEX}.json"
    previous, weights = checked(base["proposal"]), checked(base["soft"])
    worker = frozen.Worker(output.stem, "continue", CPU, (*pair, previous, weights, output))
    timing = frozen.wait(worker, deadline)
    row = proposal_row(pair[0], output, INDEX, timing)
    if timing["status"] == "ERROR":
        raise RuntimeError((ROOT / timing["log"]["path"]).read_text())
    trace = output.with_suffix(".trace.json")
    if trace.exists():
        row["trace"] = read(trace)
    return row


def extend_cases(pairs, starts, deadline):
    extensions = {}
    for tag, pair in pairs.items():
        candidates = [row for row in starts[tag] if row["index"] == 17 and "hits" in row]
        if candidates and awake() < deadline:
            extensions[tag] = [continue_one(tag, pair, candidates[0], deadline)]
    return extensions


def proposals():
    design = declared()
    previous = read(OUT / "STAGE2_SELECTION.json")
    assert previous["cases"]["en0"]["selected"]["hits"] < 900
    checkpoint("REVISION_START", status="RUNNING", free_bytes=free_disk(), design=design,
               unit=transport_unit())
    configure()
    result = {}
    tags = ("fi0", "en0", "en-shuffle", "en1")
    for tag in tags:
        passed = read(OUT / "STAGE2_CONTROL.json")
        assert passed["status"] == "PASS"
        inherited = previous["cases"][tag]
        base = next(row for row in inherited["joint"] if row["index"] == 17)
        new = continue_one(tag, old_case(tag), base, end() - CLOSEOUT - 3000)
        starts = [*inherited["joint"], new]
        baseline, _ = archived(tag)
        legacy, charge, cuts = admit_archived(baseline, starts)
        choice = choose(legacy + starts)
        checked(choice["proposal"])
        checked(choice["soft"])
        if tag == "fi0":
            assert all(row.get("hits", 0) <= 960 for row in starts)
        result[tag] = dict(new=new, selected=choice, original_selection=inherited["selected"],
                           proposal_budget_charged_cpu_s=charge,
                           legacy_starts_cut=cuts,
                           oracle_audit=audit_start(tag, [new]) if tag != "en-shuffle" else None)
        checkpoint("REVISION_PROGRESS", status="RUNNING", cases=result)
    checkpoint("REVISION_SELECTION", status="COMPLETE", design=design, cases=result,
               worker_cpu_s=sum(c["new"]["timing"]["cpu_seconds"] for c in result.values()))


def decisions():
    design = declared()
    previous = read(OUT / "STAGE2.json")
    cases = read(OUT / "REVISION_SELECTION.json")["cases"]
    assert previous and cases
    checkpoint("REVISION_READ_START", status="RUNNING", design=design, free_bytes=free_disk())
    configure()
    outcomes = {}
    for tag in ("en0", "en-shuffle", "fi0", "en1"):
        before, after = (cases[tag][key] for key in ("original_selection", "selected"))
        old_decision = previous["fi0" if tag == "fi0" else "outcomes"]
        old_decision = old_decision if tag == "fi0" else old_decision[tag]
        if (before["proposal"], before["soft"]) == (after["proposal"], after["soft"]):
            outcomes[tag] = (old_decision or dict(status="ARCHIVED_SELECTION_UNCHANGED",
                                                 cpu_seconds=0.0)) | {"reused_decision": True}
        else:
            outcomes[tag] = grade_read(tag, old_case(tag), after,
                                       None if tag == "en-shuffle" else answer(tag))
        checkpoint("REVISION_READ_PROGRESS", status="RUNNING", outcomes=outcomes)
    null = outcomes["en-shuffle"]
    plant = outcomes["en0"]
    controls = all(outcomes[tag]["status"] in {"CERTIFIED", "ARCHIVED_SELECTION_UNCHANGED"}
                   for tag in ("fi0", "en1"))
    passes = (cases["en0"]["selected"]["hits"] >= 900 and plant["status"] == "CERTIFIED"
              and null["status"] == "TIME_CAP" and null.get("witness") is None
              and null["cpu_seconds"] >= 1499.5 and controls)
    checkpoint("STAGE2_REVISION", status="PASS" if passes else "FAIL", outcomes=outcomes,
               reading_cpu_s=sum(c["cpu_seconds"] for c in outcomes.values()
                                 if not c.get("reused_decision")))


def main():
    environment(WORK / "tmp")
    interruptible()
    command = sys.argv[1]
    if command == "propose":
        proposals()
    elif command == "read":
        decisions()
    elif command == "fresh":
        from ji1728_fresh import fresh

        fresh(decision_name="STAGE2_REVISION", design_check=declared, configure=configure,
              extra_proposals=extend_cases)
    else:
        raise ValueError(command)


if __name__ == "__main__":
    main()
