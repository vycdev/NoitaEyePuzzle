"""Freeze, draw, run, and grade a sealed 840-letter width-four puzzle panel."""

from contextlib import contextmanager
from pathlib import Path
from random import Random
from secrets import randbits
import subprocess
import sys
from unittest.mock import patch

from fm1577_common import LENGTHS, awake, decrypt, encrypt, read, replay, utc, write
from ore1638_checks import legal_witness
from ore1638_run import plant_key
from se1669_run import CUTS, SITES, full_shuffle, pack
import s770_1650_panel as shape
import sr1652_panel as stack
import sr1652_runtime as runtime

from lf1672_run import (OUT, POOL_CAP, PREFIX_CAP, RESERVE, ROOT, ROLES, SHUFFLES, WORK,
                        checked, committed, configure, crop, lifted_select, metrics, pin, stages)
import lf1672_sources as sources

FREEZE = OUT / "FREEZE.json"
INPUTS = OUT / "INPUT_SEAL.json"
DECISIONS = OUT / "DECISIONS.json"
OUTPUT_SEAL = OUT / "OUTPUT_SEAL.json"
PLANTS = ("en0", "fi0", "en1", "fi1")
MIN_CORRECT = 1007


def git_published(path):
    committed(path)
    recorded = subprocess.check_output(
        ["git", "show", f"origin/main:{path.relative_to(ROOT)}"], cwd=ROOT, timeout=15)
    assert recorded == path.read_bytes(), f"Unpublished commitment: {path.name}"
    return read(path)


def assert_software(frozen):
    for spec in (*frozen["code"], *frozen["models"], *frozen["native"]):
        checked(spec)


def code_pins(prior):
    old = read(checked(prior["prior_freeze"]))
    selector = read(ROOT / "results/poolselect_1648_20261123/FREEZE.json")
    prefix = read(ROOT / "results/boundaryread29_1619_20261122/FREEZE.json")
    stock = read(ROOT / "results/freshgate960_1605_20261122/PINS.json")
    pins = {spec["path"]: spec for spec in (
        *old["files"], *selector["code"], *prefix["code"], *stock["files"], *prior["scripts"])
        if spec["path"].startswith("scripts/")}
    for name in ("run", "sources", "worker", "panel"):
        path = ROOT / "scripts" / f"lf1672_{name}.py"
        info = pin(path)
        pins[info["path"]] = info
    for spec in pins.values():
        checked(spec)
    return [pins[name] for name in sorted(pins)]


def calibration_cases(precheck, shuffles):
    planted, controls = [], []
    for label, archived in precheck["replay"].items():
        raw = {role: read(checked(spec["raw"])) for role, spec in archived["results"].items()}
        for role, result in raw.items():
            refs = stack.refs_for(raw, [name for name in ROLES if name != role])
            (planted if role == "query" else controls).append((label + "/" + role, result, refs))
    for label in SHUFFLES:
        row = shuffles[label]
        if row["status"] == "COMPLETE":
            controls.append((label, read(checked(row["raw"])), []))
    return planted, controls


def freeze(_deadline):
    assert not FREEZE.exists() and not INPUTS.exists()
    precheck, shuffles = (read(OUT / name) for name in ("PRECHECK.json", "SHUFFLES.json"))
    prior = read(checked(precheck["protocol"]))
    rule = prior["stock"]["rule"]
    mean_floor = prior["absolute"]["min_mean_log2_bits"]
    planted, controls = calibration_cases(precheck, shuffles)
    stop_reasons = [f"{name}: {shuffles[name]['status']}" for name in SHUFFLES
                    if shuffles[name]["status"] != "COMPLETE"]
    minimum = min(metrics(result)["absolute_lift_bits"] for _, result, _ in planted)
    maximum = max(metrics(result)["absolute_lift_bits"] for _, result, _ in controls
                  if metrics(result)["absolute_lift_bits"] is not None)
    gap = minimum - maximum
    threshold = (minimum + maximum) / 2
    if gap < 1.0:
        stop_reasons.append("Absolute lift gap below 1 bit")
    rows = {}
    for is_plant, group in ((True, planted), (False, controls)):
        for name, result, refs in group:
            choice, reason = lifted_select(result, refs, rule, mean_floor, threshold)
            rows[name] = dict(**metrics(result), accepted=bool(choice), reason=reason,
                              expected_acceptance=is_plant)
            if bool(choice) != is_plant:
                stop_reasons.append(f"{name}: {reason}")
    decision = dict(utc=utc(), status="STOP" if stop_reasons else "READY",
                    min_opened_lift=minimum, max_control_lift=maximum, gap_bits=gap,
                    midpoint=threshold, stop_reasons=stop_reasons, rows=rows)
    write(OUT / "CALIBRATION.json", decision)
    if stop_reasons:
        return
    write(FREEZE, dict(step=1672, utc=utc(), synthetic_only=True,
        calibration=pin(OUT / "CALIBRATION.json"), shuffle_queries=pin(OUT / "SHUFFLES.json"),
        precheck=pin(OUT / "PRECHECK.json"), start=pin(OUT / "START.json"),
        parent_freeze=prior["prior_freeze"], code=code_pins(prior), models=prior["models"],
        native=[pin(WORK / "tmp" / Path(spec["path"]).name) for spec in prior["retained_libraries"]],
        versions=prior["prefix"]["versions"], law=prior["law"], row_pool=prior["row_pool"],
        stock={name: value for name, value in rule.items() if name != "min_lift"},
        removed_guard="stock min_lift = 3.5 bits (within-pool upper tail)",
        absolute=prior["absolute"], threshold=threshold, gap_bits=gap,
        decision="Use the sole legal reading or unique stock five-gram leader; keep all stock and fallback guards except min_lift. Apply both 1652 absolute guards and the calibrated absolute shuffle lift to all acceptances.",
        source_candidates=sources.CANDIDATES, reservations=sources.reservations(),
        generator="1652 normalization, one independent seeded random window per ninth, then the 1652 width-four repeat-free key draw; seeds generated and sealed only after this freeze.",
        plant_order=PLANTS, shuffle_order=[f"{label}-shuffle" for label in PLANTS],
        shuffle_seeds={label: 1672250+i for i, label in enumerate(PLANTS)},
        null_seeds={label: [1672400+2*i, 1672401+2*i] for i, label in enumerate(PLANTS)},
        full_shuffle="Same 1652 repeat-free glyph permutation within each of the nine unsupplied suffixes, preserving counts and the crop.",
        matched_nulls="Seal both 1652 one-body shuffle recipes for all nine possible weak bodies. Use the weak body chosen from the parent's recovered prefix key, with its fixed-body constraints unchanged.",
        references="Evaluate plants and shuffles first. Provisionally accept plants with no references only for null scheduling. Score accepted candidates finally with both completed plant nulls, and each null with the other; apply original fallback if insufficient. Evaluate full shuffles with the original no-reference fallback, the permissive path of the revised rule. Do not borrow nulls from another query.",
        null_order="Two nulls for each provisionally accepted plant in plant order, then both for each other plant in plant order until the measured-awake limit.",
        budgets=dict(hard_awake=14400, stage0=900, stage1=3600, stage3=1800,
                     prefix=PREFIX_CAP, pool=POOL_CAP, workers=1, closeout_reserve=RESERVE),
        pass_rule="At least three of four accepted with at least 1007/1027 correct and exact nine-body legal re-encryption for every residual. All four shuffles plus both nulls of each accepted plant must resolve, and every evaluated control must be silent. A cap is unresolved; unrun optional nulls are not counted as silent.",
        answer_policy="Keep source windows, private random seeds and answers out of solver processes. Publish commitments before searching and a decision seal before grading."))


def save_packet(label, packet):
    path = WORK / "packets" / f"{label}.json"
    assert not path.exists()
    write(path, packet)
    return pin(path)


def draw(deadline):
    frozen = git_published(FREEZE)
    assert_software(frozen)
    assert not INPUTS.exists()
    chosen, attempts = sources.choose(frozen)
    packet_specs, works = {}, {}
    for label in PLANTS:
        text, meta = chosen[label]
        works[label] = meta
        seed = randbits(128)
        rng = Random(seed)
        windows = [rng.randrange(len(text)*b//9, len(text)*(b+1)//9-length)
                   for b, length in enumerate(LENGTHS)]
        letters = [list(text[at:at+length]) for at, length in zip(windows, LENGTHS, strict=True)]
        truth = plant_key(letters, SITES, rng, min(deadline, awake()+60))
        packet = pack(letters) | dict(ciphertext=encrypt(letters, truth["q"], truth["T"], SITES))
        assert sum(map(len, crop(packet)["crib"])) == 840
        assert decrypt(packet["ciphertext"], truth["q"], truth["T"], SITES) == letters
        assert legal_witness(packet, truth) == replay(packet, truth, "W4") == 9
        answer = WORK / "keys" / f"{label}.answer.json"
        write(answer, truth | dict(seed=seed, windows=windows, source=meta))
        answer.chmod(0o400)
        shuffle, evidence = full_shuffle(packet, frozen["shuffle_seeds"][label], CUTS)
        assert crop(shuffle) == crop(packet)
        assert all(a != b for a, b in zip(packet["ciphertext"], shuffle["ciphertext"], strict=True))
        trials = []
        with patch.multiple(shape, CUTS=CUTS, check_crop=crop):
            for body in range(9):
                branch = {}
                for role, null_seed in zip(ROLES, frozen["null_seeds"][label], strict=True):
                    control, proof = shape.shuffle_body(packet, body, null_seed)
                    branch[role] = dict(packet=save_packet(f"{label}-b{body+1}-{role}", control),
                                        recipe=proof)
                trials.append(branch)
        packet_specs[label] = dict(packet=save_packet(label, packet), answer=pin(answer),
                                   language=label[:2], shelf=trials, round_trips=9)
        name = label + "-shuffle"
        packet_specs[name] = dict(packet=save_packet(name, shuffle), language=label[:2], recipe=evidence)
    assert awake() < deadline
    write(OUT / "SOURCES.json", dict(works=works, prior=frozen["reservations"], attempts=attempts))
    write(INPUTS, dict(utc=utc(), freeze=pin(FREEZE), sources=pin(OUT / "SOURCES.json"),
                       packets=packet_specs))


def guard_answers():
    def guard(event, args):
        if event == "open" and isinstance(args[0], (str, bytes, Path)):
            path = Path(args[0].decode() if isinstance(args[0], bytes) else args[0]).resolve()
            if path.is_relative_to(WORK / "sources") or path.name.endswith(".answer.json"):
                raise PermissionError(f"Sealed practice input: {path.name}")

    sys.addaudithook(guard)


def decide(raw, refs, frozen):
    if raw is None or raw["status"] != "COMPLETE":
        return None, "unresolved"
    return lifted_select(raw, refs, frozen["stock"],
                         frozen["absolute"]["min_mean_log2_bits"], frozen["threshold"])


def store_decision(name, packet, raw, refs, frozen):
    candidate, reason = decide(raw, refs, frozen)
    spec = None
    if candidate is not None:
        assert legal_witness(packet, candidate) == replay(packet, candidate, "W4") == 9
        path = WORK / "keys" / f"{name}-selection.json"
        write(path, candidate)
        spec = pin(path)
    return dict(selection=spec, reason=reason,
                reading_sha256=stack.reading_hash(candidate) if candidate else None)


def outcome_status(raw, prefix):
    if raw is None:
        return {"UNSAT": "PREFIX_UNSAT", "TIME_CAP": "PREFIX_TIME_CAP"}.get(
            prefix.get("solver_status"), "NOT_RUN")
    return "COMPLETE" if raw["status"] == "COMPLETE" else "POOL_TIME_CAP"


def raw_receipt(name):
    path = WORK / "tmp" / f"{name}-pool-output.json"
    return pin(path) if path.is_file() else None


def solve(deadline):
    frozen = git_published(FREEZE)
    seal = git_published(INPUTS)
    assert seal["freeze"] == pin(FREEZE)
    assert_software(frozen)
    assert not DECISIONS.exists() and not OUTPUT_SEAL.exists()
    guard_answers()
    inputs = seal["packets"]
    queries, nulls, setups, raw_queries, raw_nulls = {}, {}, {}, {}, {}
    order = frozen["plant_order"] + frozen["shuffle_order"]
    status = "COMPLETE"
    try:
        for label in order:
            if awake() >= deadline:
                status = "TIME_LIMIT"
                break
            with runtime.stage(f"Stage 4 {label}"):
                spec = inputs[label]
                packet = read(checked(spec["packet"]))
                prefix, key = stack.prefix(label, packet)
                raw = None
                if key is not None:
                    with patch.object(shape, "CUTS", CUTS):
                        fixed, weak, means = stack.constraints(packet, key, spec["language"])
                    setups[label] = (key, fixed, weak)
                    if awake() < deadline:
                        raw = stack.pool(label+"-query", packet, key, fixed, weak, spec["language"])
                raw_queries[label] = raw
                queries[label] = dict(prefix=prefix, status=outcome_status(raw, prefix),
                                      pool=stack.summary(raw) if raw else None,
                                      raw=raw_receipt(label+"-query") if raw else None,
                                      metrics=metrics(raw) if raw else None,
                                      decision=None)
                if key is not None:
                    queries[label].update(weak_body=weak+1, suffix_scores=means)
        provisional = [label for label in PLANTS if decide(raw_queries.get(label), [], frozen)[0]]
        null_order = provisional + [label for label in PLANTS if label not in provisional]
        for label in null_order:
            prefix = queries.get(label, {}).get("prefix", {})
            for role in ROLES:
                name = f"{label}-{role}"
                nulls[name] = dict(status=outcome_status(None, prefix), omitted=True)
                if label not in setups:
                    continue
                if awake() >= deadline:
                    status = "TIME_LIMIT"
                    continue
                with runtime.stage(f"Stage 4 {name}"):
                    spec = inputs[label]
                    key, fixed, weak = setups[label]
                    target_spec = spec["shelf"][weak][role]["packet"]
                    target = read(checked(target_spec))
                    raw = stack.pool(name, target, key, fixed, weak, spec["language"])
                    raw_nulls[name] = raw
                    nulls[name] = dict(status=outcome_status(raw, prefix), packet=target_spec,
                                       pool=stack.summary(raw), raw=raw_receipt(name),
                                       metrics=metrics(raw))
    except TimeoutError:
        status = "TIME_LIMIT"
    finally:
        if sys.exc_info()[0] and status != "TIME_LIMIT":
            status = "ERROR"
        for label, outcome in queries.items():
            raw = raw_queries.get(label)
            refs = null_references(label, raw_nulls) if label in PLANTS else []
            outcome["selection_references"] = refs
            outcome["decision"] = store_decision(
                label, read(checked(inputs[label]["packet"])), raw, refs, frozen)
        for name, raw in raw_nulls.items():
            label, role = name.rsplit("-", 1)
            refs = null_references(label, raw_nulls, exclude=role)
            outcome = nulls[name]
            outcome["selection_references"] = refs
            outcome["decision"] = store_decision(
                name, read(checked(outcome["packet"])), raw, refs, frozen)
        write(DECISIONS, dict(status=status, utc=utc(), freeze=pin(FREEZE), input_seal=pin(INPUTS),
                              queries=queries, nulls=nulls,
                              unrun_queries=[name for name in order if name not in queries],
                              provisional_accepts=[label for label in PLANTS if
                                  decide(raw_queries.get(label), [], frozen)[0]]))
        write(OUTPUT_SEAL, dict(utc=utc(), decisions=pin(DECISIONS), answer_reads_by_solver=0))


def null_references(label, raw_nulls, exclude=None):
    return [raw["profiles"]["5"]["evidence"] for role in ROLES if role != exclude
            if (raw := raw_nulls.get(f"{label}-{role}")) and raw["status"] == "COMPLETE"]


def grade(_deadline):
    frozen = git_published(FREEZE)
    sealed = git_published(OUTPUT_SEAL)
    decisions = read(checked(sealed["decisions"]))
    assert decisions["freeze"] == pin(FREEZE) and decisions["input_seal"] == pin(INPUTS)
    for outcome in (*decisions["queries"].values(), *decisions["nulls"].values()):
        if outcome.get("raw"):
            checked(outcome["raw"])
    inputs = read(INPUTS)["packets"]
    plants, controls = {}, {}
    for label in PLANTS:
        spec = inputs[label]
        packet, truth = (read(checked(spec[field])) for field in ("packet", "answer"))
        assert legal_witness(packet, truth) == replay(packet, truth, "W4") == 9
        query = decisions["queries"].get(label, {})
        picked = (query.get("decision") or {}).get("selection")
        candidate = read(checked(picked)) if picked else None
        evaluation = shape.grade(packet, truth, candidate)
        if candidate:
            assert evaluation["reading_sha256"] == query["decision"]["reading_sha256"]
        pool = query.get("pool") or {}
        result = query.get("status", "NOT_RUN")
        if result == "COMPLETE":
            raw = read(checked(query["raw"]))
            assert stack.summary(raw) == pool
            best = (raw["absolute"]["eligible"] or {}).get("certificate")
            leader_grade = shape.grade(packet, truth, best)
        else:
            leader_grade = None
        plants[label] = dict(state=("qualified" if evaluation["qualified"] else
                                    "wrong accept" if picked else
                                    "abstention" if result == "COMPLETE" else result),
                             prefix_awake_seconds=query.get("prefix", {}).get("first_verified_awake_seconds"),
                             metrics=query.get("metrics"), leader=leader_grade, selection=evaluation)
    for name in (*frozen["shuffle_order"], *(f"{label}-{role}" for label in PLANTS for role in ROLES)):
        result = decisions["queries"].get(name) or decisions["nulls"].get(name) or {}
        status = result.get("status", "NOT_RUN")
        picked = (result.get("decision") or {}).get("selection")
        controls[name] = dict(
            state=("wrong accept" if picked else "silent" if status == "COMPLETE"
                   else status),
            status=status, prefix_awake_seconds=result.get("prefix", {}).get("first_verified_awake_seconds"),
            metrics=result.get("metrics"))
    qualified = sum(row["state"] == "qualified" for row in plants.values())
    required = [*frozen["shuffle_order"], *(f"{label}-{role}" for label in PLANTS for role in ROLES
        if plants[label]["state"] in {"qualified", "wrong accept"})]
    every_evaluated_silent = all(row["state"] == "silent" for row in controls.values()
                               if row["status"] != "NOT_RUN")
    passed = qualified >= 3 and every_evaluated_silent and all(
        controls[name]["state"] == "silent" for name in required)
    write(OUT / "GRADE.json", dict(utc=utc(), sealed_decisions=sealed["decisions"], passed=passed,
                                   qualified=qualified, plants=plants, controls=controls,
                                   required_controls=required, owner_eye_gate_credit=0))


if __name__ == "__main__":
    configure()
    name, action, limit = {
        "freeze": ("Stage 2 freeze", freeze, None),
        "inputs": ("Stage 3 sealed practice packets", draw, 1800),
        "solve": ("Stage 4 blind practice run", solve, None),
        "grade": ("Stage 4 post-seal grade", grade, None),
    }[sys.argv[1]]
    with stages(name, limit) as stop:
        action(stop)
