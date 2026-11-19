"""Run the gated root audit, block pilot and synthetic panel."""
from dataclasses import replace
import sys

from cf1453_evaluate import passed
from cn1420_stages import validate_witness
from lr1434_score import Model
from pf1451_pool import decide
from sc1409_replay_io import native_input, parse, pin, read, write

from cs1464_common import (
    Job, OUT, PYTHON, WORK, checkpoint, group, remaining, require_frozen, setup, watchdog,
)
from cs1464_engine import prefix_packet
from cs1464_inputs import CONTROLS
from cs1464_preflight import old

ENGINE = "scripts/cs1464_engine.py"
ENDPOINT = "scripts/er1459_search.py"
OPENED = old.OPENED
DEV = old.DEVELOPMENT
PILOT = ("opened_en0", "opened_fi1")
NULL, SHUFFLED = CONTROLS
GRADE_CAP = 240


def dest(name):
    return WORK / "outputs" / f"{name}.json"


def input_for(freeze, label, rung, shape):
    spec = (freeze["controls"][label]["packet"] if label in CONTROLS
            else freeze["packets"][label][rung][shape])
    return old.verified(spec)


def root_export(freeze, packet, stem):
    source = WORK / "inputs" / f"{stem}.root.txt"
    target = dest(f"{stem}.root")
    cap = freeze["budget"]["root_export"]
    prefix_packet(parse(packet), source, cap)
    program = old.verified(freeze["root_program"])
    timing = yield Job(f"{stem}_root_export", cap, lambda _: [program, source, target, "root"])
    assert timing["returncode"] == 0 and read(target)["status"] in ("ROOT_COMPLETE", "UNSAT"), stem
    return target, dict(input=pin(source), output=pin(target), timing=timing)


def audit_case(freeze, label, rung, shape):
    packet = input_for(freeze, label, rung, shape)
    stem = f"audit_{label}_{rung}_{shape}"
    root, export = yield from root_export(freeze, packet, stem)
    output = dest(stem)
    timing = yield Job(stem, freeze["budget"]["audit"], lambda _: [
        PYTHON, "-B", ENGINE, "audit", packet, root, output,
    ])
    if timing["returncode"] != 0 or not output.exists():
        return dict(status="INCOMPLETE_ROOT", timing=timing, export=export)
    return dict(read(output), timing=timing, export=export, output=pin(output))


def audit(freeze):
    checkpoint("STAGE2_ROOT_START", status="RUNNING")
    results = {}
    for rung in ("38", "14"):
        results[rung] = {}
        for label in OPENED:
            results[rung][label] = watchdog.supervise(**{
                shape: audit_case(freeze, label, rung, shape) for shape in ("P", "B")
            })
            print("root", rung, label,
                  *(results[rung][label][s].get("fixed_move_rows") for s in ("P", "B")), flush=True)
    completed = all(cell["status"] == "ROOT_COMPLETE" for samples in results.values()
                    for pair in samples.values() for cell in pair.values())
    gains = []
    for label, pair in results["38"].items():
        if all(cell["status"] == "ROOT_COMPLETE" for cell in pair.values()):
            if 4 * pair["B"]["fixed_move_rows"] >= 5 * pair["P"]["fixed_move_rows"]:
                gains.append(label)
    checkpoint("STAGE2_ROOT", status="COMPLETE" if completed else "PARTIAL",
               audit=results, qualifying_38_root_gains=gains, complete=completed)


def repair(freeze, label, rung, packet, rows):
    if not rows:
        return [], dict(status="NO_CLAUSE_LEADER", budget_seconds=freeze["budget"]["repair"])
    case = parse(packet)
    model = Model(case)
    leader = max(rows, key=lambda row: model.score(row["witness"]["plaintext"]))
    plain = leader["witness"]["plaintext"]
    ends = [max(i + 1 for i, x in enumerate(line) if x is not None) for line in case.crib]
    message = max(range(len(ends)), key=lambda m: len(case.crib[m]) - ends[m])
    start = ends[message]
    assert all(x is None for x in case.crib[message][start:])
    proxy_crib = [line.copy() for line in plain]
    proxy_crib[message][start:] = [None] * (len(plain[message]) - start)
    proxy = replace(case, crib=proxy_crib)
    validate_witness(proxy, leader)
    stem = f"{label}_{rung}_repair"
    source, seed, output = WORK / "inputs" / f"{stem}.txt", dest(f"{stem}.seed"), dest(stem)
    native_input(proxy, source, freeze["budget"]["repair"], stop_first=False)
    write(seed, leader)
    cap, library = freeze["budget"]["repair"], old.verified(freeze["endpoint_library"])
    timing = yield Job(stem, cap, lambda begin: [
        PYTHON, "-B", ENDPOINT, source, seed, library, output, "whole", begin + cap - .75,
    ])
    result = read(output) if output.exists() else dict(status="BEFORE_SNAPSHOT", candidates=[])
    if output.exists():
        assert result["message"] == message + 1 and result["start"] == start
    candidates = [row for row in result["candidates"] if row["seconds"] <= cap]
    for row in candidates:
        validate_witness(case, row)
    return candidates, dict(status=result["status"], message=message+1, start=start,
                            suffix_letters=len(plain[message]) - start, candidate_count=len(candidates),
                            output=pin(output) if output.exists() else None, timing=timing,
                            leader=pin(seed))


def case_run(freeze, label, rung):
    packet = input_for(freeze, label, rung, "B")
    stem = f"{label}_{rung}_B"
    prior = OUT / "STAGE2_ROOT.json"
    if label in OPENED and prior.exists():
        root_record = read(prior)["audit"][rung][label]["B"]["export"]
        root = old.verified(root_record["output"])
    else:
        root, root_record = yield from root_export(freeze, packet, stem)
    output = dest(f"{stem}.search")
    cap = freeze["budget"]["clause"]
    timing = yield Job(f"{stem}_search", cap, lambda begin: [
        PYTHON, "-B", ENGINE, "solve", packet, root, output, begin + cap - .8,
        freeze["budget"]["certificate_limit"], begin,
    ])
    raw = read(output) if output.exists() else dict(status="BEFORE_SNAPSHOT", certificates=[])
    clauses = [row for row in raw["certificates"] if row["seconds"] <= cap
               and row["peak_rss_bytes"] < 4 * watchdog.GIB]
    case = parse(packet)
    for row in clauses:
        validate_witness(case, row)
    repaired, repair_record = yield from repair(freeze, label, rung, packet, clauses)
    candidates = dest(f"{stem}.certificates")
    write(candidates, {"clause": clauses, "endpoint repair": repaired})
    run = dict(packet=pin(packet), certificates=pin(candidates), clause_candidates=len(clauses),
               search=dict(status=raw["status"], timing=timing, complete_models=raw.get("complete_sat_models", 0),
                           first_certificate_seconds=clauses[0]["seconds"] if clauses else None,
                           replay_depth=raw.get("deepest_model_replay_by_message"),
                           initial_cnf=raw.get("initial_cnf"), root_fixed=raw.get("root_fixed"),
                           fixed=raw.get("fixed"), sat=raw.get("sat"),
                           output=pin(output) if output.exists() else None),
               root=root_record, repair=repair_record)
    write(dest(f"{stem}.run"), run)
    print("search", label, rung, raw["status"], timing["watchdog"], len(clauses), len(repaired), flush=True)
    return run


def grade_one(label, rung, stage):
    case_run = read(OUT / f"{stage}_SEALED.json")["runs"][label]
    case = parse(old.verified(case_run["packet"]))
    baseline = read(OUT / "STAGE0.json")["cases"][label]
    truth = read(old.verified(baseline["answer"])) if baseline["answer"] else None
    candidates = read(old.verified(case_run["certificates"]))
    names = [("clause", candidates["clause"]), ("endpoint repair", candidates["endpoint repair"])]
    selected = decide(case, truth, names)
    write(dest(f"grade_{label}_{rung}"), dict(
        c1=selected["c1"], checks=selected["checks"], best_correct=selected["best_correct"],
        pass_98=truth is not None and passed(selected), equivalent_at_98=selected["equivalent_at_98"],
        replay_checks=selected["records_by_source"], unique_replayed=selected["unique_replayed"],
        per_source_best_correct=selected["per_source_best_correct"],
        top_digests=selected["top_digests"], prior_P_c1=baseline["c1"] if rung == "38" else None))


def grade(stage, rung, runs):
    checkpoint(f"{stage}_SEALED", status="SEALED_BEFORE_GRADING", runs=runs)
    jobs = [Job(f"grade_{label}_{rung}", GRADE_CAP, lambda _, label=label: [
        PYTHON, "-B", __file__, "grade", label, rung, stage,
    ]) for label in runs]
    timings = group(jobs)
    assert all(row["returncode"] == 0 for row in timings.values())
    return {label: read(dest(f"grade_{label}_{rung}")) for label in runs}, timings


def run_batch(freeze, labels, rung):
    return watchdog.supervise(**{label: case_run(freeze, label, rung) for label in labels})


def pilot(freeze):
    roots = read(OUT / "STAGE2_ROOT.json")
    checkpoint("STAGE2_PILOT_START", status="RUNNING", root_checkpoint=pin(OUT / "STAGE2_ROOT.json"))
    runs = run_batch(freeze, PILOT, "38")
    grades, timings = grade("PILOT", "38", runs)
    baseline = read(OUT / "STAGE0.json")["cases"]
    qualifies = [label for label, result in grades.items()
                 if result["equivalent_at_98"] and (baseline[label]["best_correct"] or 0) < 1007]
    any_certificate = any(run["clause_candidates"] or run["repair"].get("candidate_count", 0)
                          for run in runs.values())
    root_gain = len(roots["qualifying_38_root_gains"]) >= 3
    go = bool(qualifies or (root_gain and any_certificate))
    wall = None if go else "root gain without search gain" if root_gain else "no qualifying root gain"
    checkpoint("STAGE2", status="GO" if go else "STOP", go=go, wall=wall, root_gain=root_gain,
               qualifying_new_certificates=qualifies, any_pilot_certificate=any_certificate,
               grades=grades, grade_timings=timings)


def batch_budget(freeze, batches):
    budgets = freeze["budget"]
    return batches * (budgets["clause"] + budgets["repair"] + budgets["root_export"] + GRADE_CAP)


def run_optional(freeze, stage, labels, rung):
    checkpoint(f"{stage}_START", status="CONSIDERING")
    if remaining() < batch_budget(freeze, 2) + watchdog.RESERVE:
        checkpoint(stage, status="AWAKE_LIMIT", grades={})
        return {}
    runs = run_batch(freeze, labels[:2], rung)
    runs.update(run_batch(freeze, labels[2:], rung))
    grades, timings = grade(stage, rung, runs)
    checkpoint(stage, status="COMPLETE", pass_98=sum(x["pass_98"] for x in grades.values()),
               grades=grades, grade_timings=timings)
    return grades


def panel(freeze):
    assert read(OUT / "STAGE2.json")["go"]
    checkpoint("STAGE3_START", status="RUNNING")
    runs = dict(read(OUT / "PILOT_SEALED.json")["runs"])
    runs.update(run_batch(freeze, tuple(label for label in OPENED if label not in PILOT), "38"))
    controls = (NULL, SHUFFLED) if remaining() >= batch_budget(freeze, 1) + watchdog.RESERVE + GRADE_CAP else (NULL,)
    runs.update(run_batch(freeze, controls, "38"))
    grades, timings = grade("PANEL", "38", runs)
    opened_count = sum(grades[label]["pass_98"] for label in OPENED)
    controls_clean = len(controls) == 2 and all(grades[label]["c1"] is None for label in controls)
    checkpoint("STAGE3", status="COMPLETE", opened_pass=opened_count, controls_clean=controls_clean,
               controls_tested=controls, search_budget_seconds=freeze["budget"]["clause"],
               repair_budget_seconds=freeze["budget"]["repair"], grades=grades, grade_timings=timings)
    dev = run_optional(freeze, "DEV", DEV, "38")
    quarter = run_optional(freeze, "QUARTER", OPENED, "14") if opened_count >= 3 else {}
    handoff = opened_count >= 3 and controls_clean and len(dev) == 4 and all(
        item["pass_98"] for item in dev.values())
    checkpoint("STAGE4", status="HANDOFF_ELIGIBLE" if handoff else "BELOW_HANDOFF",
               handoff=handoff, opened_pass=opened_count, dev_pass=sum(item["pass_98"] for item in dev.values()),
               controls_clean=controls_clean, quarter_pass=sum(item["pass_98"] for item in quarter.values()))


def main():
    setup()
    freeze = require_frozen()
    for spec in [*freeze["implementation"], *freeze["assets"], freeze["stage0"], freeze["root_program"],
                 freeze["endpoint_library"]]:
        old.verified(spec)
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    audit(freeze)
    pilot(freeze)
    if read(OUT / "STAGE2.json")["go"]:
        panel(freeze)
    else:
        checkpoint("STAGE4", status="STOPPED_AT_PILOT", handoff=False)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        assert sys.argv[1] == "grade"
        grade_one(*sys.argv[2:])
    else:
        main()
