"""Measure the frozen practice-puzzle stack and apply the declared 840-letter floor rule."""

from dataclasses import replace
import json
import os
from pathlib import Path
from shutil import disk_usage
import subprocess
import sys
from unittest.mock import patch

from fm1577_common import GIB, LENGTHS, ROOT, awake, read, replay, utc, write
from se1669_run import (CUTS, HISTORICAL, HISTORICAL_WORK, OUT as PILOT,
                        committed, crop, cuts, full_shuffle,
                        preflight as preflight_pilot, reframe)
from ore1638_checks import legal_witness
from ore1638_search import native_records
import s770_1650_panel as shape
import sr1652_panel as stack
from sr1652_pool import opens_more_bodies, reopen_codec
from sr1652_rule import select
import sr1652_runtime as runtime
from sr1652_runtime import checked, pin, stage

WORK = ROOT / "generated/calib840_1670"
OUT = ROOT / "results/calib840_1670_20261123"
CALIBRATION = ("trial-fi0", "trial-en1", "trial-fi1")
HELD_OUT = "trial-en0"
NULLS = ("null0", "null1")
ORDER = (*CALIBRATION, *(label + "-shuffle" for label in (*CALIBRATION, HELD_OUT)))
CALIBRATION_CONTROLS = tuple((label, role) for parent in CALIBRATION
                             for label in (parent, parent + "-shuffle") for role in ("query", *NULLS)
                             if label != parent or role != "query")
HELD_OUT_CONTROLS = (tuple((HELD_OUT, role) for role in NULLS)
                     + tuple((HELD_OUT + "-shuffle", role) for role in ("query", *NULLS)))
DEVELOPMENT_LABELS = ("dev-en0", "dev-en0-shuffle", "dev-en1", "dev-fi0", "dev-fi0-shuffle",
                      "dev-fi1", "en-shuffle", "en0", "en1", "fi-shuffle", "fi0", "fi1",
                      "opened-en0")
FALLBACK_PATHS = (*(runtime.HIST / (name + "_SEAL.json") for name in ("DEV", "TEST", "ARCHIVE")),
                  *(HISTORICAL / f"DEV_PANEL_{label}.json" for label in DEVELOPMENT_LABELS),
                  HISTORICAL / "SEALED_DECISIONS.json")
MIN_CORRECT = 1007


def worker(label, script, cap, arguments):
    modes = {"sr1652_prefix": "prefix", "sr1652_pool": "pool"}
    return runtime.child(label, lambda stop, budget: [sys.executable, "-B",
        "scripts/ca1670_worker.py", modes[script], *arguments(stop, budget)], cap,
        uses_deadline=True, allowed_cap=True)


def configure():
    import ctypes

    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    start = read(OUT / "START.json")
    runtime.WORK, runtime.OUT, runtime.START = WORK, OUT, start
    runtime.STOP = start["start_awake"] + start["cap_seconds"]
    runtime.ENV.update({key: str(WORK / "tmp") for key in ("TMPDIR", "TMP", "TEMP")})
    runtime.ENV.update(XDG_CACHE_HOME=str(WORK / "cache"),
                       PYTHONPYCACHEPREFIX=str(WORK / "cache/pyc"))
    os.environ.update(runtime.ENV)
    stack.WORK, stack.OUT, stack.crop = WORK, OUT, crop
    stack.worker = worker


def stage_check():
    if disk_usage(WORK).free < 6 * GIB:
        raise OSError("Below 6 GiB free disk")


def protocol():
    path = OUT / "PROTOCOL.json"
    result = read(checked(committed(path)))
    for spec in result["scripts"]:
        checked(spec)
    return result


def prepare():
    stage_check()
    assert not (OUT / "PROTOCOL.json").exists()
    # Use the pilot's pin/round-trip implementation verbatim with owned outputs.
    import se1669_run as pilot

    with (patch.object(pilot, "WORK", WORK), patch.object(pilot, "OUT", OUT),
          patch.object(pilot, "write") as write_protocol):
        preflight_pilot()
    (_, base), _ = write_protocol.call_args
    frozen = read(checked(base["prior_freeze"]))
    manifest_pin = committed(HISTORICAL / "TRIAL_INPUTS.json")
    manifest = read(checked(manifest_pin))
    pilot_inputs = read(checked(committed(PILOT / "PILOT_INPUTS.json")))
    cases = {}
    for label in (*CALIBRATION, HELD_OUT):
        control = label + "-shuffle"
        item = manifest[label]
        packet, truth, original = (read(checked(spec)) for spec in
                                   (item["packet"], item["answer"], manifest[control]["packet"]))
        seed = frozen["trial"]["full_shuffle_seeds"][label]
        assert seed == manifest[control]["seed"]
        old_shuffle, old_details = full_shuffle(packet, seed, cuts(770))
        assert old_shuffle == original
        assert json.loads(json.dumps(old_details)) == manifest[control]["shuffles"]
        plant = reframe(packet, truth)
        shuffled, details = full_shuffle(plant, seed, CUTS)
        assert crop(plant) == crop(shuffled)
        for case, target in ((label, plant), (control, shuffled)):
            path = WORK / "packets" / f"{case}.json"
            write(path, target)
            cases[case] = dict(packet=pin(path), language=item["language"],
                               null_seeds=frozen["trial"]["matched_null_seeds"][case])
        cases[label].update(opened_answer=item["answer"], source_packet=item["packet"])
        cases[control].update(reproduced_770=manifest[control]["packet"],
                              full_shuffle_seed=seed, shuffles=details)
        if label == HELD_OUT:
            assert plant == read(checked(pilot_inputs["plant"]))
            assert shuffled == read(checked(pilot_inputs["shuffle"]))
    sources = [ROOT / "scripts" / name for name in (
        "ca1670_calibrate.py", "ca1670_worker.py", "se1669_run.py", "se1669_worker.py")]
    recorded = {key: base[key] for key in (
        "start", "free_disk_bytes", "disk_floor_bytes", "prior_freeze", "direct_pins_verified",
        "prefix", "stock", "absolute", "row_pool", "retained_libraries", "models", "law",
        "apportionment", "known_key_toy", "budgets", "controls")}
    write(OUT / "PROTOCOL.json", recorded | dict(
        step=1670, utc=utc(), synthetic_only=True, scripts=[pin(path) for path in sources],
        trial_inputs=manifest_pin, cases=cases, run_order=ORDER, calibration=CALIBRATION,
        calibration_controls=[list(pair) for pair in CALIBRATION_CONTROLS],
        held_out=dict(plant=HELD_OUT, controls=[list(pair) for pair in HELD_OUT_CONTROLS],
                      receipts=[committed(PILOT / name) for name in (
                          "PILOT_INPUTS.json", "PILOT_EN0.json", "PILOT_REPLAY.json", "RETENTION.json")]),
        fallback_receipts=[committed(path) for path in FALLBACK_PATHS],
        rule=dict(statistic="Unchanged 1648 five-gram best minus pool 95th percentile.",
                  secondary="1652 absolute lift versus letter shuffles, descriptive only.",
                  required_correct=MIN_CORRECT, minimum_calibration_plants=2,
                  minimum_gap=0.5,
                  floor="Midpoint of lowest qualifying calibration leader margin and highest defined calibration control margin.",
                  qualification="A unique qualifying leader has at least 1007 correct letters and nine exact re-encryptions. A capped prefix or complete pool lacking any qualifying reading drops that plant. Require two comparable qualifying leaders. If a remaining plant has a qualifying pool reading but no comparable qualifying leader, stop.",
                  controls="Capped or dependent unrun pools are unevaluated. Use every defined margin from complete calibration control pools. A singleton has no five-gram margin. If all evaluated calibration controls are empty, use the highest five-gram margin in the named historical control receipts. If no control completed, or only singleton controls are nonempty and no margin is defined, stop.",
                  held_out="EN0 and its paired shuffle/nulls are separate from calibration. Apply the new floor to all controls only after committing it. EN0 query and its two nulls reuse the 1669 pool receipts.",
                  fixed="Use unchanged 1652 selector, null reference sets, runner-up guard, singleton scoring, prefix and pool caps. Re-run the stock prefix once per new query or full shuffle with its own budget.",
                  deadline="Single worker. Abort before dependent work if fewer than two plants can still qualify. Fresh panel requires a committed floor and at least 2400 awake seconds remaining."),
        panel=dict(source_rule="Four new public works (2 EN, 2 FI), checked against committed source manifests and reservations including 1669 and the permitted step 1668 results. Use seeded independent windows, fresh legal keys, 840 crop, four full shuffles, and 16 matched null recipes.",
                   seal_rule="Commit sources, packet and answer hashes before any fresh panel search.",
                   benchmark_rule="At least three of four with 1007 correct and nine legal re-encryptions, certified differences, and all controls evaluated and silent.")))


def raw_from(case, role):
    label = f"{case}-{role}"
    return read(WORK / "tmp" / f"{label}-pool-output.json")


def pool_membership(packet, truth, result, leader_grade):
    if leader_grade["qualified"]:
        return True
    if not result["sweep"]["distinct_texts"]:
        return False
    request = read(checked(result["request"]))
    key, fixed, weak = (request[name] for name in ("key", "fixed", "weak"))
    assert request["packet"] == packet
    answer = tuple(map(bytes, truth["plaintext"]))
    max_errors = sum(LENGTHS) - MIN_CORRECT
    mask = sum(x is not None and x != y for row, original in zip(fixed, answer, strict=True)
               for x, y in zip(row, original, strict=True))
    if mask > max_errors:
        return False
    multiple = opens_more_bodies(fixed, weak)
    decode = reopen_codec(packet, key) if multiple else None
    fixed_text = tuple(bytes(body) if b != weak else b"" for b, body in enumerate(fixed)) if not multiple else None
    stream = checked(result["streams"][0])
    for index, (letter, row, weak_text) in enumerate(native_records(stream, packet["n"])):
        if index % 4096 == 0 and runtime.remaining() <= runtime.RESERVE:
            raise TimeoutError("Measured-awake reserve while grading complete pool")
        if multiple:
            candidate = decode(letter, row)
        else:
            candidate = fixed_text[:weak] + (bytes(weak_text),) + fixed_text[weak+1:]
        if sum(a != b for line, original in zip(candidate, answer, strict=True)
               for a, b in zip(line, original, strict=True)) <= max_errors:
            certificate = dict(q=key["q"], T=key["T"].copy(), plaintext=[list(line) for line in candidate])
            if letter >= 0:
                certificate["T"][letter] = row
            assert shape.grade(packet, truth, certificate)["qualified"]
            return True
    return False


def measure_case(label, item):
    packet = read(checked(item["packet"]))
    prefix, key = stack.prefix(label, packet)
    case = dict(prefix=prefix, pools=None)
    if key is None:
        return case
    with patch.object(shape, "CUTS", CUTS), patch.object(shape, "check_crop", crop):
        panel = stack.test_panel(label, packet, key, item["language"], item["null_seeds"], roles=NULLS)
    summary = {}
    for role, result in panel["results"].items():
        summary[role] = stack.summary(result)
        if role != "query":
            request = read(checked(result["request"]))
            path = WORK / "packets" / f"{label}-{role}.json"
            write(path, request["packet"])
            summary[role]["packet"] = pin(path)
    if label in CALIBRATION:
        result = panel["results"]["query"]
        if result["status"] == "COMPLETE":
            truth = read(checked(item["opened_answer"]))
            profile = result["profiles"]["5"]
            eligible = result["absolute"]["eligible"]
            leader = profile["best"]
            if profile["evidence"]["candidates"] == 1:
                leader = eligible["certificate"]
            grade = shape.grade(packet, truth, leader)
            summary["query"].update(leader_grade=grade,
                                    qualifying_reading_exists=pool_membership(packet, truth, result, grade))
    return case | dict(pools=summary, weak_body=panel["weak_body"], shuffles=panel["shuffles"],
                       direct_suffix_scores=panel["scores"])


def measure():
    stage_check()
    frozen = protocol()
    names = frozen["run_order"]
    calibration = set(frozen["calibration"])
    failed = 0
    status = "COMPLETE"
    for label in names:
        if runtime.remaining() <= runtime.RESERVE + 1:
            status = "TIME_LIMIT"
            break
        with stage("Stage 1 " + label):
            result = measure_case(label, frozen["cases"][label])
            write(OUT / f"RUN_{label}.json", result)
            if label in calibration:
                query = (result["pools"] or {}).get("query", {})
                if query.get("stock", {}).get("lift") is None or not query.get("leader_grade", {}).get("qualified"):
                    failed += 1
                if len(calibration) - failed < 2:
                    status = "INSUFFICIENT_CALIBRATION"
                    break
    write(OUT / "MEASURE.json", dict(utc=utc(), status=status, run_order=names,
        completed_receipts=[pin(OUT / f"RUN_{label}.json") for label in names
                            if (OUT / f"RUN_{label}.json").exists()]))


def historical_controls(frozen):
    docs = {Path(pin["path"]).stem: read(checked(pin)) for pin in frozen["fallback_receipts"]}
    for type_ in ("DEV", "TEST"):
        name = type_ + "_SEAL"
        for label, row in docs[name].items():
            yield name, label, row["pool"]["control"]["evidence"]["5"]
    yield "ARCHIVE_SEAL", "archive-fi", docs["ARCHIVE_SEAL"]["pairs"]["control"]["highest"]
    for label in DEVELOPMENT_LABELS:
        name = "DEV_PANEL_" + label
        for role, row in docs[name]["pools"].items():
            if role != "query" or label.endswith("-shuffle"):
                yield name, role, row.get("stock", {})
    for label, result in docs["SEALED_DECISIONS"]["outcomes"].items():
        for role, row in (result["pools"] or {}).items():
            if role != "query" or label.endswith("-shuffle"):
                yield "SEALED_DECISIONS", f"{label}/{role}", row.get("stock", {})


def control_summary(outcomes, controls):
    rows = []
    for label, role in controls:
        outcome = outcomes.get(label, {})
        prefix = outcome.get("prefix", {})
        pool = (outcome.get("pools") or {}).get(role)
        status = pool["status"] if pool else prefix.get("solver_status", "NOT_RUN")
        # A proved UNSAT prefix refutes the entire case and its same-prefix nulls.
        if status == "UNSAT":
            status = "PREFIX_UNSAT"
        profile = (pool or {}).get("stock", {})
        lift = (((pool or {}).get("absolute") or {}).get("eligible") or {}).get("lift")
        rows.append(dict(label=label, role=role, status=status,
                         candidates=profile.get("candidates"), margin_bits=profile.get("lift"),
                         absolute_lift_bits=lift, raw_top_score=profile.get("best"),
                         prefix_awake_seconds=prefix.get("first_verified_awake_seconds")
                         or prefix.get("run", {}).get("awake_seconds")))
    return rows


def outcomes_for(names):
    return {label: read(path) for label in names if (path := OUT / f"RUN_{label}.json").exists()}


def calibrate():
    stage_check()
    frozen = protocol()
    plants = frozen["calibration"]
    outcomes = outcomes_for(frozen["run_order"])
    controls = control_summary(outcomes, frozen["calibration_controls"])
    usable, reserved = [], []
    for label in plants:
        query = (outcomes.get(label, {}).get("pools") or {}).get("query", {})
        margin = query.get("stock", {}).get("lift")
        if query.get("leader_grade", {}).get("qualified") and margin is not None:
            usable.append((margin, label))
        elif query.get("qualifying_reading_exists"):
            reserved.append(label)
    comparators = [(row["margin_bits"], "840", row["label"] + "/" + row["role"])
                   for row in controls if row["margin_bits"] is not None]
    evaluated = [row for row in controls if row["status"] in ("COMPLETE", "PREFIX_UNSAT")]
    if not comparators and evaluated and not any(row["candidates"] for row in evaluated):
        comparators = [(row["lift"], file, label)
                       for file, label, row in historical_controls(frozen) if row.get("lift") is not None]
    strongest = max(comparators, default=None)
    weakest = min(usable, default=None)
    gap = weakest[0] - strongest[0] if strongest and weakest else None
    passes = (len(usable) >= 2 and not reserved and gap is not None
              and gap >= frozen["rule"]["minimum_gap"])
    floor = (weakest[0] + strongest[0]) / 2 if passes else None
    write(OUT / "CALIBRATION.json", dict(utc=utc(), status="PASS" if passes else "STOP",
        floor=floor, gap=gap, usable=usable, eligible_but_without_comparable_leader=reserved,
        strongest_control=strongest, weakest_correct_leader=weakest, controls=controls,
        evaluated=len(evaluated), required_control_count=len(controls)))
    if passes:
        baseline = read(checked(frozen["prior_freeze"]))
        base_rule = baseline["stock"]["rule"]
        revised = base_rule | dict(min_lift=floor)
        new_freeze = baseline | dict(stock=baseline["stock"] | dict(rule=revised))
        write(OUT / "FREEZE840.json", new_freeze)
        write(WORK / "FREEZE840.json", new_freeze)


def held_out():
    stage_check()
    frozen = protocol()
    applied = read(checked(committed(OUT / "FREEZE840.json")))
    prior = read(checked(frozen["prior_freeze"]))
    rule = applied["stock"]["rule"]
    assert applied == prior | dict(stock=prior["stock"] | dict(
        rule=prior["stock"]["rule"] | dict(min_lift=rule["min_lift"])))
    assert read(WORK / "FREEZE840.json") == applied
    for spec in frozen["held_out"]["receipts"]:
        checked(spec)
    archive = {Path(spec["path"]).name: spec for spec in read(PILOT / "RETENTION.json")["files"]}
    pilot = read(PILOT / "PILOT_EN0.json")["outcome"]
    outcomes = outcomes_for(frozen["run_order"]) | {HELD_OUT: pilot}
    selections = {}
    for label, outcome in outcomes.items():
        pools = outcome["pools"]
        if not pools:
            continue
        if label == HELD_OUT:
            raw = {role: read(checked(archive[f"pilot-{label}-{role}-pool-output.json"]))
                   for role in pools}
        else:
            raw = {role: raw_from(label, role) for role in pools}
        for role, row in pools.items():
            if row["status"] != "COMPLETE":
                raw[role]["status"] = row["status"]
        decisions = {}
        for role, result in raw.items():
            peers = [peer for peer in NULLS if peer != role]
            candidate, reason, branch = select(result, stack.refs_for(raw, peers), rule,
                                                applied["absolute"]["min_mean_log2_bits"])
            digest = None
            if candidate:
                target = read(checked(pools[role]["request"]))["packet"]
                assert legal_witness(target, candidate) == replay(target, candidate, "W4") == 9
                digest = stack.reading_hash(candidate)
            decisions[role] = dict(selected_sha256=digest, reason=reason, branch=branch)
        selections[label] = decisions
    en0 = selections[HELD_OUT]["query"]
    truth = read(checked(frozen["cases"][HELD_OUT]["opened_answer"]))
    candidate = read(checked(archive[f"pilot-{HELD_OUT}-query-pool-output.json"]))["profiles"]["5"]["best"]
    grade = shape.grade(read(checked(frozen["cases"][HELD_OUT]["packet"])), truth, candidate)
    if en0["selected_sha256"]:
        assert en0["selected_sha256"] == grade["reading_sha256"]
    controls = control_summary(outcomes, frozen["calibration_controls"] + frozen["held_out"]["controls"])
    for row in controls:
        complete = row["status"] in ("COMPLETE", "PREFIX_UNSAT")
        decision = selections.get(row["label"], {}).get(row["role"])
        row.update(evaluated=complete, silent=complete and not (decision or {}).get("selected_sha256"),
                   decision=decision)
    write(OUT / "HELD_OUT.json", dict(utc=utc(), freeze=pin(OUT / "FREEZE840.json"), en0=en0,
        leader_grade=grade, en0_margin=pilot["pools"]["query"]["stock"]["lift"],
        en0_lift=pilot["pools"]["query"]["absolute"]["eligible"]["lift"], controls=controls,
        evaluated=sum(row["evaluated"] for row in controls), silent=sum(row["silent"] for row in controls),
        all_silent=all(row["silent"] for row in controls), decisions=selections))


if __name__ == "__main__":
    configure()
    mode, = sys.argv[1:]
    action, name = {
        "prepare": (prepare, "Stage 0 protocol and known-key replay"),
        "measure": (measure, "Stage 1 calibration cases"),
        "calibrate": (calibrate, "Stage 2 floor determination"),
        "held-out": (held_out, "Stage 2 held-out decisions after commit"),
    }[mode]
    with stage(name):
        action()
