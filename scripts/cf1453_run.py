"""Apply the frozen plain clause search and TAILENC to opened puzzle plants."""
from dataclasses import replace
from pathlib import Path
import sys

from cf1453_data import (
    NULL, SHUFFLED, OUT, WORK, answer, check, opened_case, publish_check, verified,
)
from cf1453_watch import PYTHON, GIB, RESERVE, Job, awake, checkpoint, remaining, setup, solo, supervise
from cn1420_stages import load_numpy, validate_witness
from lr1434_score import Model
from sc1409_replay_io import native_input, parse, pin, read, write
from to1442_search import SPAN_SECONDS, TIME_SLACK, WIDTHS, anchor, collect_span, ranks

ROOT_SECONDS = 90
SEARCH_SECONDS = 1800
REPAIR_SECONDS = 1200
GRADING_SECONDS = 240
SEARCH_SCRIPT = "scripts/cg1426_pool.py"
TAIL_SCRIPT = "scripts/te1444_search.py"
EVALUATE_SCRIPT = "scripts/cf1453_evaluate.py"


def trace(raw):
    summary = {key: raw.get(key) for key in (
        "status", "elapsed", "root_fixed", "fixed", "build_and_root_seconds",
        "complete_sat_models", "rejected_partial_models", "deepest_model_replay_by_message", "sat",
    )}
    summary.update(certificates=len(raw.get("certificates", [])),
                   fixed_move_cells_lower_bound=29 * len((raw.get("fixed") or {}).get("unsupplied_moves", [])))
    return summary


def pipeline(tag, case, search_cap, repair_cap, *, diagnostic=False):
    if diagnostic:
        name = "en0_oracle"
    else:
        name = tag
    paths = WORK / "inputs"
    outputs = WORK / "outputs"
    start = read(OUT / "STAGE0.json")
    root_binary = verified(start["implementation"][-1])
    root_library = verified(start["tail_library"])
    packet, root = paths / f"{name}.txt", paths / f"{name}.root.json"
    root_packet = paths / f"{name}.root-input.txt"
    native_input(case, packet, SEARCH_SECONDS, stop_first=False)
    check(parse(packet) == case, f"{name}: clause packet framing changed")
    known = [[x for x in crib if x is not None] for crib in case.crib]
    trimmed = replace(case, crib=known, ciphertext=[
        line[:len(crib)] for line, crib in zip(case.ciphertext, known, strict=True)
    ])
    native_input(trimmed, root_packet, ROOT_SECONDS)
    timing = yield Job(f"{name}_root", ROOT_SECONDS, lambda _: [root_binary, root_packet, root, "root"])
    check(root.exists() and read(root)["status"] in ("ROOT_COMPLETE", "UNSAT"),
          f"{name}: root export did not complete")
    root_receipt = dict(child=timing, output=pin(root), status=read(root)["status"])

    dest = outputs / f"{name}_search.json"

    def observe(elapsed, done, peak):
        snapshot = read(dest) if dest.exists() else {"status": "BEFORE_SNAPSHOT"}
        checkpoint(f"{name.upper()}_600", status="OBSERVATION", child_elapsed=elapsed,
                   milestone_seconds=600, already_reaped=done, peak_rss_bytes=peak,
                   supplied_move_cells=case.n * len(case.moves), latest=trace(snapshot))

    limit = 1 if diagnostic else 400
    timing = yield Job(
        f"{name}_search", search_cap,
        lambda started: [PYTHON, "-B", SEARCH_SCRIPT, "solve", "B", packet,
                         root, dest, started + search_cap - .8, limit, started, "adaptive"],
        observe,
    )
    raw = read(dest) if dest.exists() else {"status": "BEFORE_SNAPSHOT", "certificates": []}
    records = [row for row in raw["certificates"]
               if row["seconds"] <= search_cap and row["peak_rss_bytes"] < 4 * GIB]
    for row in records:
        validate_witness(case, row)
    search = dict(trace=trace(raw), certificates=len(records), child=timing,
                  first_certificate_seconds=records[0]["seconds"] if records else None,
                  output=pin(dest) if dest.exists() else None)
    if repair_cap:
        tails, notes = yield from repair(name, case, packet, records, repair_cap, root_library)
    else:
        tails, notes = [], dict(status="ORACLE_NO_REPAIR", spans=[], awake_seconds=0)
    out = outputs / f"{name}.certificates.json"
    write(out, dict(clause=records, TAILENC=tails))
    receipt = dict(root=root_receipt, search=search, repair=notes, packet=pin(packet),
                   certificates=pin(out), supplied_move_rows=sorted(case.moves))
    write(outputs / f"{name}.solver.json", receipt)
    return receipt


def repair(name, case, packet, records, budget, library):
    if not records:
        return [], dict(status="NO_CLAUSE_LEADER", spans=[], awake_seconds=0, budget_seconds=budget)
    start = awake()
    model = Model(case)
    leader = max(records, key=lambda row: model.score(row["witness"]["plaintext"]))["witness"]
    value = model.score(leader["plaintext"])
    previous = None
    all_tails, spans = [], []

    def finish(status):
        return all_tails, dict(status=status, spans=spans, awake_seconds=awake()-start,
                               budget_seconds=budget)

    while awake() < start + budget:
        if value == previous:
            return finish("NO_IMPROVEMENT")
        previous = value
        for message in ranks(model, leader):
            widths = {}
            for width in (*WIDTHS, "whole"):
                widths.setdefault(anchor(case, leader, message, width), str(width))
            for width in widths.values():
                cap = min(SPAN_SECONDS, start + budget - awake() - .25, remaining() - RESERVE - 8)
                if cap < TIME_SLACK + 2:
                    return finish("CASE_CAP")
                stem = f"{name}_TAILOPT_span{len(spans)+1:03}"
                seed = WORK / "inputs" / f"{stem}.json"
                dest = WORK / "outputs" / f"{stem}.json"
                write(seed, dict(witness=leader))
                timing = yield Job(
                    stem, cap,
                    lambda begun: [PYTHON, "-B", TAIL_SCRIPT, packet, seed, "TAILOPT", dest,
                                   library, begun + cap - .35, message+1, width, "panel"],
                )
                span = collect_span(dest, cap, timing["watchdog"]) if dest.exists() else None
                candidates = span["candidates"] if span else []
                for row in candidates:
                    validate_witness(case, row)
                all_tails.extend(candidates)
                best = max(candidates, key=lambda row: row["R2"], default=None)
                improved = best is not None and best["R2"] > value
                if improved:
                    leader, value = best["witness"], best["R2"]
                spans.append(dict(message=message+1, width=width, candidates=len(candidates), accepted=improved,
                                  status=span["status"] if span else "BEFORE_SNAPSHOT", child=timing,
                                  output=pin(dest) if dest.exists() else None))
    return finish("CASE_CAP")


def grade(tag, diagnostic=False):
    mode = "oracle" if diagnostic else "case"
    timing = yield Job(f"grade_{tag}", GRADING_SECONDS,
                       lambda _: [PYTHON, "-B", EVALUATE_SCRIPT, mode, tag])
    check(timing["returncode"] == 0, f"{tag}: grading timed out")
    return dict(child=timing, **read(WORK / "outputs" / f"{tag}.grade.json"))


def union(suffix, include_fi0=False):
    timing = solo(Job(f"union_{suffix}", GRADING_SECONDS, lambda _: [
        PYTHON, "-B", EVALUATE_SCRIPT, "union", suffix, str(int(include_fi0)),
    ]))
    check(timing["returncode"] == 0, "Union audit timed out")
    return dict(child=timing, **read(WORK / "outputs" / f"union_{suffix}.json"))


def batch(tags, search, repair_seconds):
    runs = supervise(**{tag: pipeline(tag, opened_case(tag), search, repair_seconds) for tag in tags})
    grades = supervise(**{tag: grade(tag) for tag in tags})
    return {tag: dict(solver=runs[tag], grade=grades[tag]) for tag in tags}


def oracle():
    case = opened_case("en0")
    truth = answer("en0")
    letters = sorted({x for x in case.crib[0] if x is not None} - {0})
    strengthened = replace(case, moves={x: truth["T"][x] for x in letters})
    solver = supervise(single=pipeline("en0", strengthened, 1200, 0, diagnostic=True))["single"]
    graded = supervise(single=grade("en0_oracle", diagnostic=True))["single"]
    return dict(solver=solver, grade=graded)


def main():
    setup()
    freeze = OUT / "FREEZE.json"
    publish_check(freeze, "origin/main")
    protocol = read(freeze)
    for spec in [protocol["stage0"], *protocol["implementation"]]:
        verified(spec)
    pins = read(OUT / "STAGE0.json")
    for files in pins["packets"].values():
        for key in ("local_copy", "answer_copy"):
            if key in files:
                verified(files[key])
    for result in pins["fresh"].values():
        verified(result["full_witness_archive"])
    verified(pins["shuffled"]["input"])
    load_numpy()

    stage = sys.argv[1]
    if stage in ("2", "3", "4"):
        check((OUT / f"STAGE{int(stage)-1}.json").exists(), f"Stage {int(stage)-1} must finish first")
    if stage == "1":
        check(not (OUT / "STAGE1_START.json").exists(), "Stage 1 already began")
        checkpoint("STAGE1_START", status="RUNNING", cases=["en1", "fi1"])
        cases = batch(("en1", "fi1"), SEARCH_SECONDS, REPAIR_SECONDS)
        checkpoint("STAGE1", status="COMPLETE", cases=cases)
    elif stage == "2":
        check(not (OUT / "STAGE2_START.json").exists(), "Stage 2 already began")
        checkpoint("STAGE2_START", status="RUNNING", cases=[NULL, SHUFFLED])
        full = ROOT_SECONDS + SEARCH_SECONDS + REPAIR_SECONDS + 2 * GRADING_SECONDS + RESERVE + 30
        search, repair_cap = (SEARCH_SECONDS, REPAIR_SECONDS) if remaining() >= full else (720, 480)
        cases = batch((NULL, SHUFFLED), search, repair_cap)
        clean = all(item["grade"]["clause_c1"]["c1"] is None for item in cases.values())
        checkpoint("STAGE2", status="CLEAN" if clean else "CONTROL_RETURN", cases=cases,
                   search_budget_seconds=search, repair_budget_seconds=repair_cap)
    elif stage == "3":
        checkpoint("STAGE3_START", status="RUNNING")
        checkpoint("STAGE3", **union("primary"))
    elif stage == "4":
        start = checkpoint("STAGE4_START", status="CONSIDERING")
        if start["remaining_seconds"] < 3000:
            checkpoint("STAGE4", status="TIME_LIMIT", oracle=None, fi0=None)
            return
        diagnosis = oracle()
        checkpoint("STAGE4_ORACLE", status="COMPLETE", **diagnosis)
        reserve = ROOT_SECONDS + SEARCH_SECONDS + REPAIR_SECONDS + 2 * GRADING_SECONDS + RESERVE + 30
        left = checkpoint("STAGE4_FI0_START", status="CONSIDERING")["remaining_seconds"]
        fi0 = batch(("fi0",), SEARCH_SECONDS, REPAIR_SECONDS)["fi0"] if left >= reserve else None
        if fi0 is not None:
            coverage_union = union("with_fi0", include_fi0=True)
            checkpoint("STAGE4_FI0_UNION", **coverage_union)
        checkpoint("STAGE4", status="COMPLETE", oracle=diagnosis, fi0=fi0,
                   fi0_status="COMPLETE" if fi0 else "INSUFFICIENT_FULL_BUDGET")
    else:
        raise ValueError(f"Unknown stage {stage}")


if __name__ == "__main__":
    main()
