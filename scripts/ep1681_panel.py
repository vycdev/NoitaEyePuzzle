"""Freeze, seal, solve and grade the 780-letter practice-puzzle panel."""

from contextlib import contextmanager
import json
from pathlib import Path
from secrets import randbits
from sys import addaudithook, argv, exc_info
from unittest.mock import patch

from br1619_prefix import independent_positions
from ep1681_run import (CUTS, DECISIONS, FREEZE, INPUTS, OLD_1678, OUT, OUTPUT_SEAL, PLANTS,
                       ROLES, ROOT, RULE, SHUFFLES, WORK, checked, configure, crop, fallback,
                       pin, select_record)
from fm1577_common import LENGTHS, awake, decrypt, read, replay, utc, write
import lf1672_panel as panel
import lf1672_run as selector
import lf1672_sources as sources
from ore1638_checks import legal_witness
import rg1676_panel as generator
import rg1678_panel as previous
import s770_1650_panel as shape
import sr1652_panel as stack
import sr1652_runtime as runtime

WORKS = {"en": [4599, 421, 840, 107, 41020], "fi": [14292, 11879, 42054, 13593]}
LANE2 = ROOT.parent / "NoitaEyePuzzle-lane2/results/hardrows37_1677_20261123"
OUTCOMES = (*PLANTS, *SHUFFLES, *(f"{name}-{role}" for name in PLANTS for role in ROLES))


def finalize_development():
    path = OUT / "DEVELOPMENT.json"
    report = read(path)
    if report["status"] not in {"PASS", "STOP"}:
        return report
    rows = report["cases"]
    historic = read(OLD_1678 / "DECISIONS.json")["cases"]
    frozen = read(OLD_1678 / "FREEZE.json")
    for name, row in rows.items():
        if not name.startswith("1678-") or row["status"] != "COMPLETE":
            continue
        refs = []
        for reference in previous.reference_names(name.removeprefix("1678-")):
            ref = rows.get("1678-" + reference)
            if ref is not None and ref["status"] == "COMPLETE":
                raw = read(checked(ref["raw"]))
                refs.append(raw["profiles"]["5"]["evidence"])
            elif ref is None:
                refs.append(historic[reference]["pool"]["stock"])
        if refs == row["references"]:
            continue
        from ep1681_run import opened_truth
        request = read(checked(row["request"]))
        raw = read(checked(row["raw"]))
        revised = select_record(name, request["packet"], raw, refs, frozen)
        if name == "1678-en1":
            spec = revised["decision"]["selection"]
            revised["evaluation"] = shape.grade(request["packet"], opened_truth("1678", "en1"),
                                                read(checked(spec)) if spec else None)
        rows[name] = row | revised | dict(archived_reference_decision=row["decision"])
    accepted = [name for name, row in rows.items() if name != "1678-en1" and row["decision"]["selection"]]
    passed = (rows.get("1678-en1", {}).get("evaluation", {}).get("qualified") and not accepted
              and not report["capped_controls"] and not report["overflow_controls"] and not report["unrun"])
    updated = report | dict(status="PASS" if passed else "STOP", accepted_controls=accepted,
                            references_finalized_utc=utc())
    write(path, updated)
    return updated


def freeze(deadline):
    assert not INPUTS.exists() and not FREEZE.exists()
    development = finalize_development()
    if development["status"] != "PASS":
        return
    prior = read(OLD_1678 / "FREEZE.json")
    parents = read(OUT / "CHECKS.json")["inherited"]
    receipts = [*prior["reservations"], pin(OLD_1678 / "SOURCES.json")]
    extra = (
        "freshgate960_1605_20261122/STAGE1_SOURCES.json",
        "freshgate770b_1609_20261122/STAGE1_SOURCES.json",
        "cube31_1651_20261123/FI29_SEAL.json",
    )
    receipts.extend(pin(ROOT / "results" / name) for name in extra)
    rule1677 = LANE2 / "RULE.json"
    data1677 = read(rule1677)
    source1677 = data1677["fresh_source"]
    assert source1677 == "PG:21583"
    audit = OUT / "SOURCE_1677.json"
    write(audit, dict(rule=pin(rule1677), fresh_source=source1677,
                      inherited_1668=pin(ROOT / "results/sealed37_1668_20261123/SOURCES.json")))
    receipts.append(pin(audit))
    code = [pin(ROOT / "scripts" / name) for name in ("cw1656_worker.py", "cw1656_deadline.cpp")] + [pin(path) for path in sorted((ROOT / "scripts").glob("ep1681_*"))
            if path.suffix in {".py", ".cpp"}]
    budgets = dict(hard_awake=14400, stage0=900, stage1=4500, stage2=1800, prefix=900, pool=300,
                   workers=1, grade_and_closeout_reserve=420)
    rule = read(RULE)
    assert awake() < deadline
    fields = ("stock", "decision", "absolute", "row_pool", "models", "versions", "threshold", "generator",
              "crop_rule", "full_shuffle", "matched_nulls", "references", "null_order", "pass_rule")
    write(FREEZE, {field: prior[field] for field in fields} | dict(
        step=1681, utc=utc(), status="READY", synthetic_only=True,
        native_deadline_check=pin(OUT / "TIMER_CHECK.json"),
        law=prior["law"] | dict(supplied_cuts=CUTS, supplied_letters=780, hidden_letters=247),
        parent_1672=parents["1672"]["freeze"], parent_1678=parents["1678"]["freeze"],
        code=prior["code"] + code, native=[pin(WORK / "tmp" / name)
            for name in ("sweep.dylib", "replay.dylib", "reopen.dylib")],
        fallback=rule, fallback_rule=pin(RULE), checks=pin(OUT / "CHECKS.json"),
        development=pin(OUT / "DEVELOPMENT.json"), start=pin(OUT / "START.json"), budgets=budgets,
        reservations=receipts, source_candidates=WORKS,
        source_rule="Select two works per language by pinned 1672 metadata and digest checks, in the frozen candidate order.",
        plant_order=PLANTS, shuffle_order=SHUFFLES, null_roles=ROLES,
        shuffle_seeds={name: 1681250+i for i, name in enumerate(PLANTS)},
        null_seeds={name: dict(zip(ROLES, (1681400+4*i+j for j in range(4)), strict=True))
                    for i, name in enumerate(PLANTS)},
        selection_references="Use each reference's completed effective pool after any applicable fallback.",
        backbone_preparation="Build one incremental stock formula per distinct crop and recovered key. "
                             "A 20-second cached single-row sweep may suggest complete SAT witnesses. "
                             "Every used row still gets a stock formula query with its recovered value blocked. "
                             "A row-query timeout is treated as unforced. A whole-pool cap disqualifies a control.",
        answer_policy="Keep truth, legal planted keys, window offsets and seeds in evaluator-only files. "
                      "Publish freeze and input hashes before solve. Block evaluator and source access "
                      "in the solver and workers. Publish all blind outputs before grading."))


@contextmanager
def framing():
    with patch.multiple(previous, WORK=WORK, OUT=OUT, CUTS=CUTS, EVALUATOR=WORK / "evaluator"),          patch.multiple(previous.opened, CUTS=CUTS, crop=crop),          patch.object(panel, "WORK", WORK):
        yield


def draw(deadline):
    frozen = panel.git_published(FREEZE)
    panel.assert_software(frozen)
    assert not INPUTS.exists()
    with patch.object(sources, "WORK", WORK):
        chosen, attempts = sources.choose(frozen)
    packets, works = {}, {}
    with framing():
        for name in PLANTS:
            text, meta = chosen[name]
            seed = randbits(128)
            packet, truth, windows = generator.seeded_plant(text, seed, deadline)
            assert sum(map(len, crop(packet)["crib"])) == 780
            assert decrypt(packet["ciphertext"], truth["q"], truth["T"], packet["sites"]) == truth["plaintext"]
            assert legal_witness(packet, truth) == replay(packet, truth, "W4") == 9
            answer = WORK / "evaluator" / f"{name}.answer.json"
            assert not answer.exists()
            write(answer, truth | dict(seed=seed, windows=windows, source=meta))
            answer.chmod(0o400)
            controls = {}
            for label, target, proof in previous.case_controls(name, packet, frozen):
                controls[label] = dict(packet=panel.save_packet(label, target), recipe=proof)
            full_name = name + "-shuffle"
            packets[full_name] = controls.pop(full_name) | dict(language=name[:2])
            packets[name] = dict(packet=panel.save_packet(name, packet), answer=pin(answer),
                                 language=name[:2], controls=controls, round_trips=9)
            works[name] = meta
    assert awake() < deadline
    write(OUT / "SOURCES.json", dict(works=works, checks=frozen["reservations"], attempts=attempts))
    write(INPUTS, dict(utc=utc(), freeze=pin(FREEZE), sources=pin(OUT / "SOURCES.json"),
                       packets=packets, sealed_candidate_packets=sum(1+len(row.get("controls", {}))
                                                                     for row in packets.values())))


def execute(name, spec, prefix, setup, frozen):
    target = read(checked(spec["packet"]))
    if setup is None:
        return dict(status="PARENT_PREFIX_UNRESOLVED", prefix=prefix, packet=spec["packet"]), None
    key, fixed, weak = setup
    assert crop(target) == read(checked(prefix["cropped"]))
    assert independent_positions(crop(target), key | dict(plaintext=crop(target)["crib"])) == prefix["independent_replay"]
    stock = stack.pool(name, target, key, fixed, weak, spec["language"])
    request = read(checked(stock["request"]))
    effective, extra = fallback(name, request, stock, frozen["fallback"])
    row = dict(status=effective["status"], prefix=prefix, packet=spec["packet"], weak_body=weak+1,
               stock_raw=pin(WORK / "tmp" / f"{name}-pool-output.json")
               if (WORK / "tmp" / f"{name}-pool-output.json").exists() else None,
               stock_metrics=selector.metrics(stock), fallback=extra,
               attempts=effective.get("attempts"), union_size=effective.get("union_size"))
    return row, effective


def guard_solver_inputs():
    blocked = (WORK / "sources", WORK / "evaluator")

    def audit(event, arguments):
        if event != "open" or not isinstance(arguments[0], (str, bytes, Path)):
            return
        raw = arguments[0].decode() if isinstance(arguments[0], bytes) else arguments[0]
        path = Path(raw).resolve()
        if path.name.endswith(".answer.json") or any(path.is_relative_to(base) for base in blocked):
            raise PermissionError(f"Sealed practice input: {path.name}")

    addaudithook(audit)
    for base in blocked:
        try:
            (base / "guard-sentinel").open()
        except PermissionError:
            continue
        raise AssertionError("Practice evaluator inputs must be inaccessible in the solver")

def solve(deadline):
    frozen, inputs = panel.git_published(FREEZE), panel.git_published(INPUTS)
    assert inputs["freeze"] == pin(FREEZE)
    panel.assert_software(frozen)
    guard_solver_inputs()
    assert not DECISIONS.exists() and not OUTPUT_SEAL.exists()
    specs = inputs["packets"]
    rows, pools, setups = {}, {}, {}
    status = "COMPLETE"
    try:
        for name in OUTCOMES:
            if awake() >= deadline:
                status = "TIME_LIMIT"
                break
            with runtime.stage("Stage 3 sealed " + name):
                if name in specs:
                    spec = specs[name]
                    packet = read(checked(spec["packet"]))
                    prefix, key = stack.prefix(name, packet)
                    if key is None:
                        setups[name] = (prefix, None)
                        rows[name] = dict(status=panel.outcome_status(None, prefix), prefix=prefix, packet=spec["packet"])
                        continue
                    with patch.object(shape, "CUTS", CUTS):
                        fixed, weak, means = stack.constraints(packet, key, spec["language"])
                    setup = (key, fixed, weak)
                    setups[name] = (prefix, setup)
                    row, raw = execute(name, spec, prefix, setup, frozen)
                    row["suffix_scores"] = means
                else:
                    parent, _, role = name.partition("-")
                    prefix, setup = setups[parent]
                    if setup is None:
                        rows[name] = dict(status="PARENT_PREFIX_UNRESOLVED", parent=parent, prefix=prefix)
                        continue
                    spec = specs[parent]["controls"][f"{parent}-b{setup[2]+1}-{role}"]
                    row, raw = execute(name, spec | dict(language=specs[parent]["language"]), prefix, setup, frozen)
                    row["parent"] = parent
                rows[name], pools[name] = row, raw
                write(WORK / "tmp" / "progress.json", dict(cases=rows))
                print(name, row["status"], row["stock_metrics"]["legal_readings"], row["union_size"], flush=True)
    except TimeoutError:
        status = "TIME_LIMIT"
    finally:
        if exc_info()[0] is not None:
            status = "ERROR"
        for name in OUTCOMES:
            row = rows.setdefault(name, dict(status="NOT_RUN"))
            raw = pools.get(name)
            if raw is not None:
                refs = previous.references(name, pools)
                target = read(checked(row["packet"]))
                row.update(select_record(name, target, raw, refs, frozen))
        write(DECISIONS, dict(status=status, utc=utc(), freeze=pin(FREEZE), input_seal=pin(INPUTS),
                              order=OUTCOMES, cases=rows))
        write(OUTPUT_SEAL, dict(utc=utc(), decisions=pin(DECISIONS), answer_reads_by_solver=0))


def grade(deadline):
    frozen, seal, output = (panel.git_published(path) for path in (FREEZE, INPUTS, OUTPUT_SEAL))
    decisions = read(checked(output["decisions"]))
    assert decisions["freeze"] == pin(FREEZE) and decisions["input_seal"] == pin(INPUTS)
    inputs, rows = seal["packets"], decisions["cases"]
    pools = {name: read(checked(row["raw"])) for name, row in rows.items() if row.get("raw")}
    plants, shuffles, nulls = {}, {}, {}
    with framing():
        for name, row in rows.items():
            status = row["status"]
            selected = None
            decision = row.get("decision", {})
            reason = decision.get("reason")
            if status == "COMPLETE":
                raw, refs = pools[name], previous.references(name, pools)
                assert refs == row["references"] and selector.metrics(raw) == row["metrics"]
                choice, check_reason = panel.decide(raw, refs, frozen)
                selected = read(checked(decision["selection"])) if decision.get("selection") else None
                assert selected == choice and reason == check_reason
                if selected:
                    target = read(checked(row["packet"]))
                    assert legal_witness(target, selected) == replay(target, selected, "W4") == 9
            common = dict(status=status, prefix_seconds=(row.get("prefix") or {}).get("first_verified_awake_seconds"),
                          stock_readings=(row.get("stock_metrics") or {}).get("legal_readings"),
                          union_size=row.get("union_size"), metrics=row.get("metrics"), reason=reason,
                          used_fallback=row.get("fallback") is not None, guard_check=row.get("guard_check"),
                          lift_branch=decision.get("lift_branch", False))
            if name in PLANTS:
                spec = inputs[name]
                packet, truth = (read(checked(spec[field])) for field in ("packet", "answer"))
                regenerated = previous.replay_packets(name, spec, inputs[name+"-shuffle"], truth, frozen, deadline)
                score = shape.grade(packet, truth, selected)
                state = ("qualified" if score["qualified"] else "wrong accept" if selected else
                         "abstention" if status in {"COMPLETE", "PREFIX_UNSAT", "OVERFLOW"} else status)
                plants[name] = common | dict(state=state, selection=score, regenerated=regenerated)
            else:
                state = ("wrong accept" if selected else "silent" if status in {"COMPLETE", "PREFIX_UNSAT"}
                         else status)
                group = shuffles if name in SHUFFLES else nulls
                group[name] = common | dict(state=state)
    peak = max(((row["metrics"]["absolute_lift_bits"], name) for name, row in nulls.items()
                if row["metrics"] and row["metrics"]["absolute_lift_bits"] is not None), default=(None, None))
    qualified = sum(row["state"] == "qualified" for row in plants.values())
    passed = (qualified >= 3 and decisions["status"] == "COMPLETE" and
              all(row["state"] == "silent" for row in (*shuffles.values(), *nulls.values())))
    write(OUT / "GRADE.json", dict(utc=utc(), passed=passed, qualified=qualified, plants=plants, shuffles=shuffles,
          nulls=nulls, highest_null_lift=dict(bits=peak[0], name=peak[1],
          guard=nulls[peak[1]]["reason"] if peak[1] else None), run_status=decisions["status"],
          decisions=output["decisions"], owner_eye_gate_credit=0, benchmark_letters=780 if passed else 800))


def main():
    configure()
    command = argv[1]
    if command == "devgate":
        result = finalize_development()
        print("Development gate", result["status"], flush=True)
        return
    action, title, cap = {
        "freeze": (freeze, "Stage 2 freeze", 1800),
        "draw": (draw, "Stage 2 input seal", 1800),
        "solve": (solve, "Stage 3 sealed run", runtime.remaining()-420),
        "grade": (grade, "Stage 3 post-seal grade", runtime.remaining()-90),
    }[command]
    if command == "draw":
        cap -= (awake() - read(OUT / "STAGE2_START.json")["awake_at"])
    assert cap > 0
    if command == "freeze":
        write(OUT / "STAGE2_START.json", dict(utc=utc(), awake_at=awake()))
    with selector.stages(title, cap) as deadline:
        action(deadline)


if __name__ == "__main__":
    main()
