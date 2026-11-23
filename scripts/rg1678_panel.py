"""Draw, solve, seal and grade the synthetic 800-letter practice cases."""

from contextlib import contextmanager
import json
from secrets import randbits
from sys import argv, exc_info
from unittest.mock import patch

from br1619_prefix import independent_positions
from fm1577_common import LENGTHS, awake, decrypt, read, replay, utc, write
import lf1672_panel as panel
import lf1672_run as previous
import lf1672_sources as sources
from ore1638_checks import legal_witness
import rg1676_panel as opened_panel
import rg1676_run as opened
from rg1678_freeze import eligibility
from rg1678_run import (CUTS, DECISIONS, FREEZE, INPUTS, OUT, OUTPUT_SEAL, PLANTS, ROLES, ROOT,
                        SHUFFLES, WORK, checked, configure, pin, published)
import s770_1650_panel as shape
import se1669_run as pilot
import sr1652_panel as stack
import sr1652_runtime as runtime

EVALUATOR = WORK / "evaluator"


def case_controls(label, packet, frozen):
    shuffled, proof = pilot.full_shuffle(packet, frozen["shuffle_seeds"][label], CUTS)
    assert opened.crop(shuffled) == opened.crop(packet)
    assert all(a != b for a, b in zip(packet["ciphertext"], shuffled["ciphertext"], strict=True))
    yield f"{label}-shuffle", shuffled, proof
    with patch.multiple(shape, CUTS=CUTS, check_crop=opened.crop):
        for weak in range(len(LENGTHS)):
            ciphertexts = set()
            for role, seed in frozen["null_seeds"][label].items():
                control, proof = shape.shuffle_body(packet, weak, seed)
                ciphertexts.add(tuple(control["ciphertext"][weak]))
                yield f"{label}-b{weak+1}-{role}", control, proof
            assert len(ciphertexts) == len(ROLES)


def draw(deadline):
    frozen = published(FREEZE)
    assert frozen["status"] == "READY" and not INPUTS.exists()
    panel.assert_software(frozen)
    assert frozen["law"]["supplied_cuts"] == list(CUTS)
    with patch.object(sources, "WORK", WORK):
        chosen, attempts = sources.choose(frozen)
    packets, works = {}, {}
    for label in PLANTS:
        text, meta = chosen[label]
        seed = randbits(128)
        packet, truth, windows = opened_panel.seeded_plant(text, seed, deadline)
        assert sum(map(len, opened.crop(packet)["crib"])) == 800
        assert decrypt(packet["ciphertext"], truth["q"], truth["T"], opened.SITES) == truth["plaintext"]
        assert legal_witness(packet, truth) == replay(packet, truth, "W4") == 9
        answer = EVALUATOR / f"{label}.answer.json"
        assert not answer.exists()
        write(answer, truth | dict(seed=seed, windows=windows, source=meta))
        answer.chmod(0o400)
        controls = {}
        for name, target, proof in case_controls(label, packet, frozen):
            controls[name] = dict(packet=panel.save_packet(name, target), recipe=proof)
        full_name = f"{label}-shuffle"
        packets[full_name] = controls.pop(full_name) | dict(language=label[:2])
        packets[label] = dict(packet=panel.save_packet(label, packet), answer=pin(answer),
                              language=label[:2], controls=controls, round_trips=9)
        works[label] = meta
    assert awake() < deadline
    write(OUT / "SOURCES.json", dict(works=works, checks=frozen["reservations"], attempts=attempts))
    write(INPUTS, dict(utc=utc(), freeze=pin(FREEZE), sources=pin(OUT / "SOURCES.json"),
                       packets=packets, sealed_candidate_packets=sum(1+len(row.get("controls", {}))
                                                                     for row in packets.values())))


@contextmanager
def task_panel():
    with patch.multiple(panel, WORK=WORK, OUT=OUT, FREEZE=FREEZE, INPUTS=INPUTS,
                        DECISIONS=DECISIONS, OUTPUT_SEAL=OUTPUT_SEAL, CUTS=CUTS, crop=opened.crop):
        yield


def guard_evaluator():
    from pathlib import Path
    import sys

    def audit(event, args):
        if event == "open" and isinstance(args[0], (str, bytes, Path)):
            path = Path(args[0].decode() if isinstance(args[0], bytes) else args[0]).resolve()
            if path.is_relative_to(EVALUATOR):
                raise PermissionError(f"Sealed puzzle answer: {path.name}")

    panel.guard_answers()
    sys.addaudithook(audit)


def pool_record(name, raw, prefix):
    return dict(status=panel.outcome_status(raw, prefix), prefix=prefix,
                raw=panel.raw_receipt(name) if raw is not None else None,
                pool=stack.summary(raw) if raw is not None else None,
                metrics=previous.metrics(raw) if raw is not None else None)


def prefix_query(label, packet, language):
    prefix, key = stack.prefix(label, packet)
    if key is None:
        return pool_record(label+"-query", None, prefix), None, None
    fixed, weak, means = stack.constraints(packet, key, language)
    raw = stack.pool(label+"-query", packet, key, fixed, weak, language)
    record = pool_record(label+"-query", raw, prefix)
    return record | dict(weak_body=weak+1, suffix_scores=means), raw, (key, fixed, weak)


def reference_names(label):
    if label in PLANTS:
        return [f"{label}-{role}" for role in ROLES[:2]]
    parent, _, role = label.partition("-")
    counterparts = dict(zip(ROLES, (ROLES[1], ROLES[0], ROLES[3], ROLES[2]), strict=True))
    return [f"{parent}-{counterparts[role]}"] if role in counterparts else []


def references(label, pools):
    return [raw["profiles"]["5"]["evidence"] for name in reference_names(label)
            if (raw := pools.get(name)) is not None and raw["status"] == "COMPLETE"]


def solve(deadline):
    frozen, seal = published(FREEZE), published(INPUTS)
    assert frozen["status"] == "READY" and seal["freeze"] == pin(FREEZE)
    panel.assert_software(frozen)
    guard_evaluator()
    assert not DECISIONS.exists() and not OUTPUT_SEAL.exists()
    inputs = seal["packets"]
    rows, pools, setups = {}, {}, {}
    null_order = tuple(f"{name}-{role}" for name in PLANTS for role in ROLES)
    order = (*PLANTS, *SHUFFLES, *null_order)
    status = "COMPLETE"
    try:
        for name in order:
            if awake() >= deadline:
                status = "TIME_LIMIT"
                break
            with runtime.stage("Stage 3 " + name):
                if name not in null_order:
                    spec = inputs[name]
                    target = read(checked(spec["packet"]))
                    row, raw, setups[name] = prefix_query(name, target, spec["language"])
                else:
                    parent, _, role = name.partition("-")
                    setup = setups[parent]
                    if setup is None:
                        rows[name] = dict(status="PARENT_PREFIX_UNRESOLVED", parent=parent)
                        continue
                    key, fixed, weak = setup
                    spec = inputs[parent]["controls"][f"{parent}-b{weak+1}-{role}"]
                    target = read(checked(spec["packet"]))
                    prefix = rows[parent]["prefix"]
                    cropped = opened.crop(target)
                    assert cropped == read(checked(prefix["cropped"]))
                    verified = independent_positions(cropped, key | dict(plaintext=cropped["crib"]))
                    assert verified == prefix["independent_replay"]
                    raw = stack.pool(name, target, key, fixed, weak, inputs[parent]["language"])
                    row = pool_record(name, raw, prefix) | dict(parent=parent, shared_verified_prefix=True)
                pools[name] = raw
                rows[name] = row | dict(packet=spec["packet"])
    except TimeoutError:
        status = "TIME_LIMIT"
    finally:
        if exc_info()[0] and status != "TIME_LIMIT":
            status = "ERROR"
        for name in order:
            if name not in rows:
                rows[name] = dict(status="NOT_RUN")
            row = rows[name]
            raw = pools.get(name)
            if raw is None or raw["status"] != "COMPLETE":
                continue
            refs = references(name, pools)
            row["references"] = refs
            row["guard_check"] = eligibility(raw, refs, frozen)
            row["decision"] = panel.store_decision(name, read(checked(row["packet"])), raw, refs, frozen)
        write(DECISIONS, dict(status=status, utc=utc(), freeze=pin(FREEZE),
                              input_seal=pin(INPUTS), order=order, cases=rows))
        write(OUTPUT_SEAL, dict(utc=utc(), decisions=pin(DECISIONS), answer_reads_by_solver=0))


def replay_packets(label, spec, shuffle, answer, frozen, deadline):
    meta = answer["source"]
    text, provenance = sources.stock.parse_text(meta["work"], spec["language"], checked(meta["raw"]),
                                                meta["catalog"], meta["fetch_url"])
    assert provenance == meta
    packet, truth, windows = opened_panel.seeded_plant(text, answer["seed"], deadline)
    assert answer == truth | dict(seed=answer["seed"], windows=windows, source=meta)
    assert packet == read(checked(spec["packet"]))
    count = 1
    for name, target, proof in case_controls(label, packet, frozen):
        record = shuffle if name.endswith("-shuffle") else spec["controls"][name]
        assert target == read(checked(record["packet"]))
        assert json.loads(json.dumps(proof)) == record["recipe"]
        count += 1
    return count


def grade(deadline):
    frozen, seal, output = published(FREEZE), published(INPUTS), published(OUTPUT_SEAL)
    decisions = read(checked(output["decisions"]))
    assert decisions["freeze"] == pin(FREEZE) and decisions["input_seal"] == pin(INPUTS)
    specs, rows = seal["packets"], decisions["cases"]
    plants, controls, raw_pools = {}, {}, {}
    for name, row in rows.items():
        if row.get("raw") is None:
            continue
        raw = read(checked(row["raw"]))
        if row["status"] == "COMPLETE":
            pool = row["pool"]
            assert stack.summary(raw | {field: pool[field] for field in ("request", "run")}) == pool
            raw_pools[name] = raw
    for name, row in rows.items():
        status = row["status"]
        selected, leader = None, None
        decision = row.get("decision", {})
        reason = decision.get("reason")
        if status == "COMPLETE":
            raw = raw_pools[name]
            refs = references(name, raw_pools)
            assert row["references"] == refs and row["guard_check"] == eligibility(raw, refs, frozen)
            choice, replay_reason = panel.decide(raw, refs, frozen)
            selected = read(checked(decision["selection"])) if decision["selection"] else None
            assert choice == selected and reason == replay_reason
            leader = (previous.leader(raw) or {}).get("certificate")
            if selected:
                target = read(checked(row["packet"]))
                assert legal_witness(target, selected) == replay(target, selected, "W4") == 9
                assert stack.reading_hash(selected) == decision["reading_sha256"]
        prefix = row.get("prefix") or {}
        common = dict(status=status, prefix_seconds=prefix.get("first_verified_awake_seconds"),
                      metrics=row.get("metrics"), reason=reason)
        if name in PLANTS:
            spec = specs[name]
            packet, truth = (read(checked(spec[field])) for field in ("packet", "answer"))
            assert legal_witness(packet, truth) == replay(packet, truth, "W4") == 9
            regenerated = replay_packets(name, spec, specs[name+"-shuffle"], truth, frozen, deadline)
            evaluation = shape.grade(packet, truth, selected)
            state = ("qualified" if evaluation["qualified"] else "wrong accept" if selected else
                     "abstention" if status in {"COMPLETE", "PREFIX_UNSAT"} else status)
            diagnostic = pilot.row_diagnostic(dict(prefix=prefix), truth) if prefix else None
            plants[name] = common | dict(state=state, selection=evaluation, prefix_rows=diagnostic,
                                          leader=shape.grade(packet, truth, leader), regenerated=regenerated,
                                          lift_branch=bool(selected and row["metrics"]["legal_readings"] > 1))
        else:
            state = ("wrong accept" if selected else "silent" if status in {"COMPLETE", "PREFIX_UNSAT"}
                     else status)
            controls[name] = common | dict(state=state, guard_check=row.get("guard_check"))
    assert list(plants) == list(PLANTS) and len(controls) == 20
    qualified = sum(row["state"] == "qualified" for row in plants.values())
    shuffles = {name: controls[name] for name in SHUFFLES}
    nulls = {name: row for name, row in controls.items() if name not in SHUFFLES}
    peak = max(((row["metrics"]["absolute_lift_bits"], name) for name, row in nulls.items()
                if row["metrics"] and row["metrics"]["absolute_lift_bits"] is not None),
               default=(None, None))
    passed = (qualified >= 3 and all(row["state"] == "silent" for row in controls.values())
              and decisions["status"] == "COMPLETE")
    write(OUT / "GRADE.json", dict(utc=utc(), passed=passed, qualified=qualified, plants=plants,
          shuffles=shuffles, nulls=nulls, highest_null_lift=peak, decisions=output["decisions"],
          run_status=decisions["status"], owner_eye_gate_credit=0, benchmark_letters=800 if passed else 840))


def probe(deadline):
    assert read(OUT / "GRADE.json")["passed"] and runtime.remaining() >= 3000
    frozen = published(FREEZE)
    panel.assert_software(frozen)
    prior_inputs = read(checked(previous.committed(opened.OUT / "DEV_INPUTS.json")))["inputs"]
    probe_cuts = pilot.cuts(780)
    results = {}
    with patch.multiple(opened, CUTS=probe_cuts), patch.object(shape, "CUTS", probe_cuts), patch.object(pilot, "CUTS", probe_cuts):
        for label in PLANTS:
            if awake() >= deadline:
                break
            with runtime.stage("Stage 4 probe " + label):
                spec = prior_inputs[label]
                old, truth = (read(checked(spec[key])) for key in ("packet", "opened_answer"))
                packet = old | dict(crib=opened.pack(truth["plaintext"])["crib"])
                assert legal_witness(packet, truth) == replay(packet, truth, "W4") == 9
                name = "probe780-" + label
                packet_spec = panel.save_packet(name, packet)
                row, raw, _ = prefix_query(name, packet, spec["language"])
                candidate, reason = panel.decide(raw, [], frozen)
                leader = (previous.leader(raw) or {}).get("certificate") if raw else None
                results[label] = row | dict(packet=packet_spec, reason=reason,
                    decisions=panel.store_decision(name, packet, raw, [], frozen),
                    prefix_rows=pilot.row_diagnostic(row, truth),
                    selected=shape.grade(packet, truth, candidate), leader=shape.grade(packet, truth, leader))
                write(OUT / "PROBE780.json", dict(utc=utc(), cuts=probe_cuts, results=results))


if __name__ == "__main__":
    configure()
    action = argv[1]
    name, run, limit = {
        "draw": ("Stage 2 sealed draw", draw, 1800),
        "solve": ("Stage 3 sealed solver", solve, runtime.remaining()-300),
        "grade": ("Stage 3 post-seal grading", grade, None),
        "probe": ("Stage 4 opened 780 probe", probe, None),
    }[action]
    with task_panel():
        with previous.stages(name, limit) as stop:
            if action == "probe":
                probe(stop)
            else:
                with patch.object(shape, "CUTS", CUTS), patch.object(pilot, "CUTS", CUTS):
                    run(stop)
