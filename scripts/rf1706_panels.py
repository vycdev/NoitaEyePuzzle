"""Generate, blind, and grade 660-letter synthetic practice panels."""

import asyncio
import json
from secrets import randbits
from unittest.mock import patch

from rf1706_runtime import OUT, WORK, FREEZE, begin, checkpoint, checked, committed, pin, runtime
from fm1577_common import awake, read, replay, utc, write
from pr1688_run import Case
from tk1693_selector import references
from sl1685_run import ORDER, ROLES, draw, exact_check
import sl1685_panel as archived
from sr1652_inputs import parse_text
from rf1706_run import Pipeline
from fb1701_selector import resolve

RUNG = 660
OPENED = OUT/"OPENED.json"
OPENED_NAMES = ORDER
PROTOCOL = OUT/"SEALED_FREEZE.json"
INPUTS = OUT/"INPUT_SEAL.json"
DECISIONS = OUT/"DECISIONS.json"
SEAL = OUT/"OUTPUT_SEAL.json"


def source_identity(rule, sealed):
    from lf1672_sources import SourceIdentity
    records = rule["source_reservations"]["sealed" if sealed else "opened"].copy()
    if sealed:
        records.append(committed(OUT/"OPENED_SOURCES.json"))
    identity = SourceIdentity()
    for spec in records:
        identity.record(read(checked(spec)))
    return identity, records


async def get_sources(workers, frozen, stop, cohort):
    with patch.multiple(archived, WORK=WORK, OUT=OUT, source_identity=source_identity):
        return await archived.obtain(workers, frozen, stop, cohort)


def order(names):
    return (*names, *(f"{name}-shuffle" for name in names), *(f"{name}-{role}" for name in names for role in ROLES))


def panel_inputs(books, frozen, stop, sealed):
    names = ORDER if sealed else OPENED_NAMES
    prefix = "sealed" if sealed else "open660"
    packets, hidden = {}, {}
    with patch.multiple(archived, WORK=WORK, OUT=OUT):
        for name in names:
            text, meta = books[name]
            label = f"{prefix}-{name}"
            seed = randbits(128) if sealed else frozen["opened_seeds"][name]
            packet, truth, windows = draw(text, seed, RUNG, stop)
            hidden[name] = archived.save_answer(label, truth, seed, windows, meta)
            controls = {control:dict(packet=archived.save_packet(control, target), recipe=proof)
                        for control, target, proof in archived.control_packets(label, packet,
                            remap(frozen, label, name, sealed), RUNG)}
            packets[name] = dict(packet=archived.save_packet(label, packet), controls=controls)
            packets[f"{name}-shuffle"] = controls.pop(f"{label}-shuffle")
    assert sum(1+len(item.get("controls", {})) for item in packets.values()) == 38*len(names)
    return packets, hidden


def remap(frozen, label, name, sealed):
    # Separate opened and sealed shuffle schedules deterministically.
    extra = 0 if sealed else 1 << 128
    return frozen | dict(sealed_shuffle_seeds={label:frozen["sealed_shuffle_seeds"][name]+extra},
                         sealed_null_seeds={label:{role:seed+extra for role, seed in
                                                 frozen["sealed_null_seeds"][name].items()}})


async def solve(workers, frozen, stop, packets, sealed):
    names = ORDER if sealed else OPENED_NAMES
    prefix = "sealed" if sealed else "open660"
    pipeline = Pipeline(workers, frozen, RUNG, stop)

    async def group(name):
        item = packets[name]
        packet = read(checked(item["packet"]))
        label = f"{prefix}-{name}"
        case, setup = await pipeline.parent(name, label, packet)
        case.row["packet"] = item["packet"]
        cases = [case]
        if name.endswith("-shuffle"):
            return cases
        for role in ROLES:
            tag = f"{name}-{role}"
            if setup is None:
                control = Case(tag, f"{prefix}-{tag}", {}, dict(status=case.row["status"],
                    parent=name, shared_refutation=case.row["status"] == "RADIUS_UNSAT"), None)
            else:
                spec = item["controls"][f"{label}-b{setup[-1]+1}-{role}"]["packet"]
                control = await pipeline.null(tag, f"{prefix}-{tag}", read(checked(spec)), case, setup)
                control.row["packet"] = spec
            cases.append(control)
        return cases

    groups = await asyncio.gather(*(group(n) for n in (*names, *(f"{n}-shuffle" for n in names))))
    combined = {case.name:case for group_cases in groups for case in group_cases}
    return await pipeline.evaluate([combined[name] for name in order(names)])


def silent(row):
    return row["status"] in ("FLOOR_SILENT", "RADIUS_UNSAT", "COMPLETE") and not row.get(
        "decision", {}).get("selection")


def grades(cases, answers, names, required):
    plants, controls = {}, {}
    for case in cases:
        if case.name in names:
            truth = read(checked(answers[case.name]))
            assert replay(case.packet, truth, "W4") == 9
            grade = exact_check(case.packet, case.picked, truth)
            qualified = grade["correct"] is not None and grade["correct"] >= 1007 and grade["full_replays"] == 9
            changed = None
            if case.picked is not None:
                changed = [[b, p] for b, (actual, planted) in enumerate(zip(
                    case.picked["plaintext"], truth["plaintext"], strict=True), 1)
                    for p, (a, x) in enumerate(zip(actual, planted, strict=True), 1) if a != x]
                assert len(changed) + grade["correct"] == 1027
            plants[case.name] = case.row | grade | dict(qualified=qualified,
                differing_body_positions=changed, equivalence_certified=grade["full_replays"] == 9)
        else:
            controls[case.name] = case.row | dict(silent=silent(case.row))
    count = sum(row["qualified"] for row in plants.values())
    wrong = sum(row["correct"] is not None and not row["qualified"] for row in plants.values())
    return dict(plants=plants, controls=controls, exact=sum(row["exact"] for row in plants.values()),
                qualification_count=count, wrong_accepts=wrong, silent_controls=sum(r["silent"] for r in controls.values()),
                passed=count >= required and wrong == 0 and all(row["silent"] for row in controls.values()))


async def opened(workers, frozen):
    stop = begin("Stage 3 opened 660 panel", 3600)
    assert read(checked(committed(OUT/"BLOCKERS.json")))["passed"]
    books = await get_sources(workers, frozen, stop, "opened")
    packets, answers = panel_inputs(books, frozen, stop, sealed=False)
    write(OUT/"OPENED_INPUTS.json", dict(freeze=pin(FREEZE), sources=pin(OUT/"OPENED_SOURCES.json"),
                                        packets=packets, answers=answers))
    cases = await solve(workers, frozen, stop, packets, sealed=False)
    grade = grades(cases, answers, OPENED_NAMES, 3)
    write(OPENED, checkpoint("Stage 3 opened 660 panel", "PASS" if grade["passed"] else "STOP", **grade))


async def draw_sealed(workers, frozen):
    stop = begin("Stage 4 sealed packet generation")
    assert read(checked(committed(OUT/"BLOCKERS.json")))["passed"]
    opened_result = read(checked(committed(OPENED)))
    assert opened_result["passed"]
    authorized = runtime.hard_end()-awake() >= 4200
    write(PROTOCOL, dict(status="FROZEN", utc=utc(), freeze=committed(FREEZE), opened=committed(OPENED),
                         rung=RUNG, order=order(ORDER), sealed_gate=frozen["sealed_gate"],
                         solve_authorized=authorized))
    books = await get_sources(workers, frozen, stop, "sealed")
    packets, answers = panel_inputs(books, frozen, stop, sealed=True)
    # The decision process may read the commitment but has no answer paths.
    write(WORK/"evaluator/INDEX.json", answers)
    authorized = authorized and runtime.hard_end()-awake() >= 4200
    protocol = read(PROTOCOL)
    write(PROTOCOL, protocol | dict(solve_authorized=authorized))
    write(INPUTS, dict(status="SEALED", utc=utc(), protocol=pin(PROTOCOL), candidate_packets=152,
                       sources=pin(OUT/"SEALED_SOURCES.json"), packets=packets,
                       evaluator_commitment=pin(WORK/"evaluator/INDEX.json")["sha256"]))
    checkpoint("Stage 4 sealed packet generation", "SEALED", candidate_packets=152, solve_authorized=authorized)


async def solve_sealed(workers, frozen):
    stop = begin("Stage 4 blind decisions")
    protocol, inputs = (read(checked(committed(path))) for path in (PROTOCOL, INPUTS))
    assert protocol["solve_authorized"] and inputs["protocol"] == pin(PROTOCOL)
    assert not DECISIONS.is_file() and not SEAL.is_file()
    archived.WORK = WORK
    archived.guard_answers()
    cases = await solve(workers, frozen, stop, inputs["packets"], sealed=True)
    rows = {case.name:case.row for case in cases}
    assert list(rows) == protocol["order"]
    write(DECISIONS, dict(status="SEALED", inputs=pin(INPUTS), protocol=pin(PROTOCOL), cases=rows))
    write(SEAL, dict(status="SEALED", utc=utc(), decisions=pin(DECISIONS), answer_reads_by_solver=0))
    checkpoint("Stage 4 blind decisions", "SEALED", cases=len(rows))


def effective_spec(row):
    pair = row.get("repair")
    if pair and pair["status"] in ("COMPLETE", "FLOOR_SILENT"):
        return pair["raw"]
    baseline = row.get("one_fallback", row)
    return baseline.get("raw")


async def grade_sealed(workers, frozen):
    stop = begin("Stage 4 post-seal grading")
    seal = read(checked(committed(SEAL)))
    decision = read(checked(committed(DECISIONS)))
    assert seal["decisions"] == pin(DECISIONS)
    inputs = read(checked(decision["inputs"]))
    packets = inputs["packets"]
    index = WORK/"evaluator/INDEX.json"
    assert pin(index)["sha256"] == inputs["evaluator_commitment"]
    answers = read(index)
    rows = decision["cases"]
    raw = {}
    statuses = {name:row.get("resolution", row["status"]) for name, row in rows.items()}
    for name, row in rows.items():
        if statuses[name] not in ("COMPLETE", "FLOOR_SILENT"):
            continue
        raw[name] = read(checked(effective_spec(row)))
        repair = row.get("repair") or {}
        if repair.get("status") == "NO_PAIR":
            raw[name]["floor_proof"] = repair.get("floor_proof")
    cases, checked_packets = [], 0
    for name, row in rows.items():
        packet = read(checked(row["packet"])) if "packet" in row else {}
        picked = None
        if name in raw:
            assert references(name, raw) == row["references"]
            picked, why, missing = resolve(name, raw[name], raw, statuses, frozen)
            spec = row["decision"]["selection"]
            assert missing == row.get("unresolved_references", [])
            assert (picked, why) == (read(checked(spec)) if spec else None, row["decision"]["reason"])
        if name in ORDER:
            answer = read(checked(answers[name]))
            meta = answer["source"]
            text, found = parse_text(meta["work"], name[:2], checked(meta["raw"]), meta["catalog"], meta["fetch_url"])
            target, truth, windows = draw(text, answer["seed"], RUNG, stop)
            assert target == packet and found == meta
            assert answer == truth | dict(seed=answer["seed"], windows=windows, source=found)
            checked_packets += 1
            label = f"sealed-{name}"
            for control, target, recipe in archived.control_packets(label, packet, remap(frozen, label, name, True), RUNG):
                spec = packets[f"{name}-shuffle"] if control.endswith("-shuffle") else packets[name]["controls"][control]
                assert target == read(checked(spec["packet"]))
                assert json.loads(json.dumps(recipe)) == spec["recipe"]
                checked_packets += 1
        cases.append(Case(name, name, packet, row, None, picked=picked))
    assert checked_packets == 152 and awake() < stop
    result = grades(cases, answers, ORDER, 3)
    write(OUT/"GRADE.json", checkpoint("Stage 4 post-seal grading", "PASS" if result["passed"] else "STOP",
          regeneration_count=checked_packets, decision_commitment=seal["decisions"], **result))
