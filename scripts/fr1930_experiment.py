"""Check and, if qualified, freeze the cached synthetic W4 frontier reader."""
from array import array
from collections import deque
from pathlib import Path
from struct import Struct
import subprocess
import sys
from time import sleep
from unittest.mock import patch

import ff1926_toys as toys
import fr1930_run as step
from cd1917_run import brute, canonical, wire
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, verify

SOURCE = ROOT / "scripts/fr1930_frontier.cpp"
SCRIPT = Path(__file__).resolve()
FF = step.frozen
INTAKE = step.intake
BUILD = ["clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror", SOURCE, "-o", step.V2]
BASE_PROFILE = step.HIST / "ff1926_STAGE1_PROFILE.json"
BASE_AFTER_ROW9 = step.HIST / "ff1926_AFTER_ROW9_DIAGNOSTIC.json"
READ_CASE = "EN1-600"


def build(end):
    INTAKE.run(BUILD, end)
    return pin(step.V2)


def direct(mode, packet, q, policy, cap, end, *extra):
    folder = step.folder(mode)
    request, result = folder / "wire.txt", folder / "result.json"
    wire(request, packet, q, policy)
    INTAKE.run([step.V2, mode, request, result, "-", str(cap), str(end), *map(str, extra)], end + 2)
    return read(result)


def late_anchor_toys(end):
    """Exercise an unanchored row, its first inferred use and sibling undo."""
    from itertools import permutations
    from random import Random

    rng = Random(193001)
    records = []
    legal = list(permutations(range(4)))
    identity = list(legal[0])
    for i in range(12):
        q = rng.sample(range(4), 4)
        sites = rng.sample(range(4), 3)
        moves = [identity, list(rng.choice(legal)), list(rng.choice(legal))]
        words = [[1, 2, 1, 0], [1, 0, 2, 0], [1, 2, 0, 1]]
        crib = [[None if x == 2 else x for x in word] for word in words]
        p = toys.synthetic(4, q, sites, moves, words, crib)
        domains = [[legal[0]], legal, legal]
        policy = FF.modes(p, {0: identity})
        label = f"late_anchor_{i:02d}"
        actual, witnesses = FF.native("all", p, q, policy, label, 8, end)
        expected = brute(p, q, domains)
        assert actual["status"] == "KEY"
        assert actual["keys"] == len(expected)
        assert {canonical(k["T"], k["plaintext"]) for k in witnesses} == expected
        for key in witnesses:
            INTAKE.audit(p, key)
        states = direct("probe", p, q, policy, 8, end, 1)["states"]
        assert states[0]["anchor_counts"][2] == 0
        assert any(state["anchor_counts"][2] for state in states[1:])
        assert all(x != 2 for row in crib for x in row)
        records.append(dict(case=i, keys=len(expected), tuples=len(legal)**2, first_anchor=True,
                            refilters=actual["refilters"], restored_siblings=True))
    return records


def checks(end):
    with step.reader_scope(step.V2), patch.object(INTAKE, "folder", step.folder):
        general = toys.checks(end)
        late = late_anchor_toys(end)
    step.checkpoint("TOYS", status="PASS", comparisons=general, late_anchors=late,
                    total=general["cases"] + len(late),
                    total_tuples=general["complete_tuples"] + sum(t["tuples"] for t in late))


def probe_counts(end):
    packet, q, fixed = step.english_inputs()
    policy = FF.modes(packet, fixed)
    probe = direct("probe", packet, q, policy, 180, end, 9)
    base = {r["row"]: r["count"] for r in read(BASE_PROFILE)["profile"]["rows"]}
    rows = [9, 16, 21, 23, 25]
    assert probe["status"] == "COMPLETE" and len(probe["states"]) == 1 + base[9]
    assert {x: probe["states"][0]["domains"][x] for x in rows} == {x: base[x] for x in rows}
    old_bounds = {tuple(map(tuple, p["row9_move"])): p["diagnostics"]["21"]["support_only_upper_bound"]
                  for p in read(BASE_AFTER_ROW9)["options"]}
    evidence = []
    for state in probe["states"][1:]:
        move = tuple(map(tuple, state["move"]))
        assert move in old_bounds
        counts = {str(x): state["domains"][x] for x in rows}
        assert 0 <= counts["21"] <= old_bounds[move]
        evidence.append(dict(move=move, counts=counts, anchors=state["anchor_counts"],
                             historical_row21_support_only_bound=old_bounds[move],
                             reduction_factor=round(base[21] / counts["21"], 6) if counts["21"] else None))
    cut = base[21] // 100
    step.checkpoint("ROW9_PROBE", status="COMPLETE", historical_root=base, branch_counts=evidence,
                    historical_root_source=pin(BASE_PROFILE), historical_support_source=pin(BASE_AFTER_ROW9),
                    cpu_seconds=probe["solver_cpu_seconds"], target_row21_at_most=cut,
                    branches_100_fold=sum(r["counts"]["21"] <= cut for r in evidence))


def audit_oracle(end):
    packet, truth, policy, _ = step.oracle_inputs()
    INTAKE.audit(packet, truth)
    reference = step.folder("audit") / "planted_moves.txt"
    reference.write_text("\n".join(" ".join(map(str, row)) for row in truth["T"]) + "\n")
    result = direct("audit", packet, truth["q"], policy, 180, end, reference)
    assert result["status"] == "PASS"
    step.checkpoint("ORACLE_PATH", status="PASS", result=result, planted_move_checks=result["membership_checks"],
                    supplied="True reset and supports on retained rows, then planted move at each branch for audit")


def controls_case(case, end):
    spec, menu = INTAKE.archived_inputs(case)
    step.run_case(case, {"packet": spec}, menu, step.V2, f"CONTROL_{case}", end)


def deepest_counts(trace):
    """Recover one complete parent chain from the native per-binding trace."""
    record = Struct("<qqqq8s")
    depths = array("B", [0])
    deepest_node = 0
    max_depth = -1
    with (ROOT / trace["path"]).open("rb") as stream:
        while raw := stream.read(record.size):
            parent, row, row21, row23, _ = record.unpack(raw)
            depth = depths[parent] + int(row >= 0)
            depths.append(depth)
            if row21 >= -1 and row23 >= -1 and depth > max_depth:
                max_depth, deepest_node = depth, len(depths) - 1
        path = []
        while deepest_node:
            stream.seek((deepest_node - 1) * record.size)
            parent, row, row21, row23, _ = record.unpack(stream.read(record.size))
            path.append(dict(bound_row=row, row21_count=row21, row23_count=row23))
            deepest_node = parent
    return list(reversed(path))


def english_diagnostic(end):
    packet, q, fixed = step.english_inputs()
    normal_native = FF.native

    def traced_native(mode, *args):
        return normal_native("diagnostic" if mode == "first" else mode, *args)

    with step.reader_scope(step.V2), patch.object(INTAKE, "folder", step.folder), patch.object(
            FF, "native", traced_native):
        result, key = FF.search(packet, q, FF.modes(packet, fixed), "english_diagnostic", 600, end)
    if key:
        result["replay_key"] = FF.sparse_key(key)
    trace = pin(step.folder("english_diagnostic") / "ff1926_diagnostic.json.counts.bin")
    assert trace["bytes"] == 40 * result["frontier_search"]["search_nodes"]
    result["binding_trace"] = trace | {
        "format": "Little-endian <qqqq8s by one-based node ID: parent (0 at root), row, "
                  "row 21 count, row 23 count, W4 move. Counts -1 bound, -2 conflict, -3 cap."
    }
    result["deepest_complete_count_path"] = deepest_counts(trace)
    step.checkpoint("EN_DIAGNOSTIC_SEALED", status=result["status"], result=result, cpu_cap=600,
                    supplied="1926 recovered reset and exact rows, with every remaining row unrestricted")
    grade = FF.grade(packet, key, INTAKE.load(INTAKE.answer_spec(READ_CASE))) if key else None
    step.checkpoint("EN_DIAGNOSTIC", status=result["status"], grade=grade, cpu_seconds=result["cpu_seconds"],
                    frozen_predecessor=pin(step.HIST / "ff1926_FROZEN_EN1-600.json"),
                    unscored_search=pin(step.receipt("EN_DIAGNOSTIC_SEALED")))


def parallel(action, cases, end):
    """Run at most two independently budgeted cases with one solver each."""
    import os
    import signal

    pending = deque(cases)
    live = {}
    finished = []
    failures = {}
    try:
        while (pending or live) and awake() < end:
            while pending and len(live) < 2:
                tag = pending.popleft()
                free_disk()
                log = step.WORK / f"{action}_{tag}.log"
                with log.open("a") as stream:
                    live[tag] = subprocess.Popen([sys.executable, "-B", SCRIPT, action, tag, str(end)],
                                                 stdout=stream, stderr=subprocess.STDOUT,
                                                 start_new_session=True)
            for tag, process in list(live.items()):
                status = process.poll()
                if status is None:
                    continue
                del live[tag]
                if status:
                    failures[tag] = (step.WORK / f"{action}_{tag}.log").read_text()[-3000:]
                else:
                    finished.append(tag)
            if live:
                sleep(2)
    finally:
        for tag, process in live.items():
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGTERM)
            process.wait()
            failures[tag] = "Awake deadline expired while the case was running"
    return finished, failures, list(pending)


def stage2():
    assert step.receipt("STAGE1").is_file()
    prepared = read(step.receipt("IMPLEMENTATION_PREPARED"))
    initial = read(step.receipt("IMPLEMENTATION_START"))["awake_seconds"]
    origin = read(step.receipt("START"))["awake_origin"]
    end = step.begin(2, min(4500 - prepared["source_preparation_awake_seconds"],
                            origin + initial + 4500 - awake()))
    binary = build(end)
    checks(end)
    probe_counts(end)
    audit_oracle(end)
    finish, failures, pending = parallel("development", ("FA-480", "FB-480", READ_CASE), end)
    controls = [read(step.receipt(f"CONTROL_{t}_GRADE")) for t in ("FA-480", "FB-480")]
    diagnostic = read(step.receipt("EN_DIAGNOSTIC"))
    read_en = bool(diagnostic and (diagnostic["grade"] or {}).get("read") and diagnostic["cpu_seconds"] <= 600)
    narrowed = read(step.receipt("ROW9_PROBE"))["branches_100_fold"]
    valid = all(r and r["grade"]["read"] for r in controls)
    complete = diagnostic and all(step.receipt(f"CONTROL_{t}").exists() for t in ("FA-480", "FB-480"))
    status = "PASS" if valid and (read_en or narrowed) else "GATE_CLOSED" if complete else "INCOMPLETE"
    step.checkpoint("STAGE2", status=status, binary=binary, checks=pin(step.receipt("TOYS")),
                    row9_probe=pin(step.receipt("ROW9_PROBE")), truth_path=pin(step.receipt("ORACLE_PATH")),
                    completed=finish, failures=failures, unstarted=pending, prior_Finnish_reads_preserved=valid,
                    english_reads_600=read_en, row21_100_fold_branches=narrowed,
                    development_source_preparation=prepared["source_preparation_awake_seconds"])


def planned_cases():
    old = read(step.HIST / "ff1926_FREEZE.json")["cases"]
    cases = {tag: old[tag] for tag in (READ_CASE, "EN-shuffle-600")}
    packets = step.archived_packets()
    for tag in step.FINNISH:
        plant = tag.removesuffix("-shuffle")
        grade = read(step.receipt(f"TRANSFER_{plant}_GRADE"))
        if grade and grade["grade"]["read"]:
            continue
        menu = read(step.receipt(f"MENU_{tag}")) or read(step.receipt(f"MENU_{plant}"))
        cases[tag] = dict(packet=packets[tag]["packet"],
                          menu=verify(step.menu_spec(tag), ROOT / menu["menu"]["path"]) if menu else None)
    return cases


def freeze():
    assert read(step.receipt("STAGE2"))["status"] == "PASS"
    base = read(step.HIST / "ff1926_FREEZE.json")
    cases = planned_cases()
    files = [SOURCE, SCRIPT, step.SCRIPT, ROOT / "scripts/fr1930_grade.py"]
    step.checkpoint("FREEZE", status="FROZEN", version="ff1930-v2", native=pin(step.V2),
                    code=[pin(p) for p in files] + base["code"], inherited_binary=base["binaries"][1],
                    cases=cases, case_order=list(cases), cutoff_ladder=[2, 4, 6], solver_cpu_case=1500,
                    lookahead_ticks=128, withheld_read_lookahead=96, minimum_correct_letters=1007,
                    menu_cpu_limit=300, backbone_cpu_limit=300, profile_cpu_limit=180,
                    source_preparation=pin(step.receipt("IMPLEMENTATION_PREPARED")),
                    gate=pin(step.receipt("STAGE2")), workers=2, owner_gate_credit=False,
                    population="Opened synthetic cases, with supplied reader sites and crib/copy letters",
                    rule="Cache each free row's exact surviving moves. When a move binds, replay each "
                         "message to its next exact frontier and narrow unbound domains using the inherited "
                         "lookahead. Choose the smallest live domain and break ties by row index. Shared "
                         "parent catalogues and masks restore the domain on backtracking.",
                    tracking_rule="At least three of the four reopened Finnish 480-letter decks read with "
                                  "the frozen v1 or v2 reader, and every matched control is keyless.")


def panel_case(tag, end):
    spec = read(step.receipt("FREEZE"))["cases"][tag]
    if not spec["menu"]:
        raise FileNotFoundError(f"Unreconstructed exact 1902 menu {tag}")
    step.run_case(tag, spec, spec["menu"], step.V2, f"FROZEN_{tag}", end)


def stage3():
    frozen = read(step.receipt("FREEZE"))
    pushed = read(step.receipt("FREEZE_PUSHED"))
    assert pushed["freeze"] == pin(step.receipt("FREEZE"))
    assert subprocess.run(["git", "merge-base", "--is-ancestor", pushed["commit"], "origin/main"],
                          cwd=ROOT, check=False).returncode == 0
    end = step.begin(3, 14400)
    for item in (*frozen["code"], frozen["native"], frozen["inherited_binary"]):
        verify(item)
    completed, failed, pending = parallel("panel-case", frozen["case_order"], end)
    step.checkpoint("STAGE3", status="COMPLETE" if not failed and not pending else "INCOMPLETE",
                    cases={tag: pin(step.receipt(f"FROZEN_{tag}"))
                           for tag in frozen["case_order"] if step.receipt(f"FROZEN_{tag}").exists()},
                    completed=completed, failed=failed, unstarted=pending, freeze_commit=pushed["commit"])


if __name__ == "__main__":
    environment(step.folder("tmp"))
    action = sys.argv[1]
    try:
        if action == "development":
            case, end = sys.argv[2], float(sys.argv[3])
            if case == READ_CASE:
                english_diagnostic(end)
            else:
                controls_case(case, end)
        elif action == "panel-case":
            panel_case(sys.argv[2], float(sys.argv[3]))
        else:
            {"stage2": stage2, "freeze": freeze, "stage3": stage3}[action]()
    except Exception as error:
        if action in {"stage2", "stage3", "freeze"}:
            step.checkpoint(f"{action.upper()}_ERROR", status="FAILED", error=repr(error))
        raise
