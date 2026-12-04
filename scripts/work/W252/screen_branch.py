"""Run and independently verify the one registered Eye branch."""

import argparse
import gzip
import hashlib
import itertools
import json
from math import prod
from random import Random
from time import perf_counter, process_time

from interval_branch import (ANCHOR, BRANCH, GENERATED, LABELS, NAMES, PHASES, RESULTS, ROOT,
                             Glucose42, build, derive_clauses, independent_clauses, lazy,
                             literal_cut_options, prepare_paths, prior, progress, query, save_proof)
from full_prefix import entering_one_hot

PROJECTION_CAP = 1800
LAZY_CAP = 1200
FULL_CAP = 600
PROOF_REPLAY_CAP = 900


def pin(path):
    with path.open("rb") as stream:
        return {"path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size,
                "sha256": hashlib.file_digest(stream, "sha256").hexdigest()}


def formula_hash(clauses):
    digest = hashlib.sha256()
    for clause in clauses:
        digest.update((" ".join(map(str, clause)) + " 0\n").encode())
    return digest.hexdigest()


def eye_inputs():
    messages_path = ROOT / "data/derived/messages.json"
    csv_path = ROOT / "data/derived/trigrams.csv"
    data = prior.read(messages_path)["messages"]
    bodies = [data[name]["values"][1:] for name in NAMES]
    if sum(map(len, bodies)) != 1027 or set().union(*map(set, bodies)) != set(LABELS):
        raise ValueError("unexpected body inventory")
    tapes = prior.make_tapes(bodies, BRANCH)
    independently_read, taped_from_rows, physical = prior.physical_tapes(BRANCH)
    if bodies != independently_read or tapes != taped_from_rows:
        raise ValueError("raw orientations and CSV do not reproduce the search tapes")
    sizes = [[len(tape) for _, tape in options] for options in tapes]
    framing = {"inputs": [pin(messages_path), pin(csv_path)], "order": NAMES, "body_trim": prior.TRIM,
               "raw_trigrams_checked": sum(map(len, physical)), "phase_options": BRANCH,
               "complete_triplets": sizes, "phase_vectors": prod(map(len, BRANCH)),
               "phase_and_cut_vectors": prod(map(sum, sizes)),
               "untrimmed_body_lengths": list(map(len, bodies))}
    return bodies, tapes, taped_from_rows, physical, framing


def save_records(records):
    path = GENERATED / "interval_reasons.jsonl.gz"
    with path.open("wb") as file, gzip.GzipFile(
            fileobj=file, mode="wb", filename="", compresslevel=3, mtime=0) as stream:
        for record in records:
            stream.write((json.dumps(record, separators=(",", ":")) + "\n").encode())
    return pin(path)


def load_records(path):
    with gzip.open(path, "rt", encoding="ascii") as file:
        yield from map(json.loads, file)


def select_tape(encoding, panel, phase):
    return next(tape for tape in encoding.panels[panel] if tape.phase == phase)


def learned_formula(encoding, records, independent):
    all_rules = dict.fromkeys(encoding.clauses)
    for panel, phase, pair in records:
        tape = select_tape(encoding, panel, phase)
        rules = (independent_clauses(tape, pair, encoding.variables, encoding.kind)
                 if independent else derive_clauses(tape, pair, encoding.kind))
        all_rules.update(dict.fromkeys(rules))
    return list(all_rules)


def band_replay(tapes, physical, witness, classes):
    trace = prior.replay_witness(tapes, witness, classes, LABELS)
    chart = dict(witness["chart"])
    for row, options, triangles in zip(trace, tapes, physical, strict=True):
        triples = dict(options)[row["phase"]]
        cut = row["cut"]
        literal = literal_cut_options(triples, chart, classes)
        if cut not in literal:
            raise ValueError("chosen cut failed independent literal entering-state replay")
        row["literal_cut_options"] = literal
        row["physical_cut"] = prior.cut_origin(triangles, row["phase"], cut)
        if classes == 3:
            events = prior.class_events(triples, chart)
            bands = [c for c in (None, *range(1, len(triples)))
                     if all(entering_one_hot(s) for s in prior.split_at(events, c))]
            if bands != literal:
                raise ValueError("full-witness prefix bands did not match named-state replay")
            states = []
            for segment in prior.split_at(events, cut):
                for entry in PHASES:
                    state = entry
                    timeline = [state]
                    for profile in segment:
                        if profile != (1, 1, 1):
                            if sorted(profile) != [0, 1, 2] or profile[state] != 2:
                                break
                            state = profile.index(0)
                        timeline.append(state)
                    else:
                        states.append(timeline)
                        break
                else:
                    raise ValueError("none of the named entering states emitted the full trace")
            row["missing_class_at_each_triplet_boundary"] = states
    return trace


def check_closure(clauses, top, row):
    started = process_time()
    proof_path = ROOT / row["proof"]["path"]
    if pin(proof_path) != row["proof"]:
        raise ValueError("RUP artifact digest changed")
    try:
        row["rup"] = prior.check_rup(clauses, top, proof_path, PROOF_REPLAY_CAP)
    except ValueError as exc:
        row["rup"] = {"status": "UNKNOWN", "error": str(exc)}
    row["rup_cpu_seconds"] = process_time() - started
    return row["rup"]["status"]


def projection(tapes, physical_tapes, physical):
    started = perf_counter()
    first = build(tapes)
    print("lazy projection base", first.top, len(first.clauses), flush=True)
    row, records = lazy(first, LAZY_CAP, progress=progress)
    row["base_variables"] = first.top
    row["base_clauses"] = len(first.clauses)
    row["base_sha256"] = formula_hash(first.clauses)
    row["reason_artifact"] = save_records(records)
    row["reason_pairs"] = len(records)
    prior.write_json(RESULTS, "projection_lazy_solver.json", row)
    print("lazy provisional", row["status"], row["cpu_seconds"], "auditing clauses", flush=True)

    audit_start = process_time()
    second = build(physical_tapes)
    sealed = list(load_records(ROOT / row["reason_artifact"]["path"]))
    if pin(ROOT / row["reason_artifact"]["path"]) != row["reason_artifact"]:
        raise ValueError("sealed interval reasons digest changed")
    search_clauses = learned_formula(first, records, independent=False)
    verified_clauses = learned_formula(second, sealed, independent=True)
    if search_clauses != verified_clauses or first.top != second.top:
        raise ValueError("independently rebuilt lazy formula differs")
    if len(verified_clauses) != len(first.clauses) + row["learned_clauses"]:
        raise ValueError("independent reason manifest misses added clauses")
    row["verified_learned_clauses"] = row["learned_clauses"]
    row["verified_formula_sha256"] = formula_hash(verified_clauses)
    row["reason_replay_cpu_seconds"] = process_time() - audit_start
    if row["status"] == "UNSAT_CANDIDATE":
        row["status"] = check_closure(verified_clauses, second.top, row)
    elif row["status"] == "SAT":
        row["physical_replay"] = band_replay(physical_tapes, physical, row["witness"], 1)
    prior.write_json(RESULTS, "projection_lazy.json", row)
    print("lazy projection", row["status"], "checked", row["verified_learned_clauses"], flush=True)
    attempts = [row]

    if row["status"] == "UNKNOWN":
        cap = max(0, PROJECTION_CAP - row["cpu_seconds"])
        origin = build(tapes, kind="carry")
        independent = build(physical_tapes, kind="carry")
        original = learned_formula(origin, records, independent=False)
        rebuilt = learned_formula(independent, sealed, independent=True)
        if original != rebuilt or origin.top != independent.top:
            raise ValueError("independently rebuilt linked-carry formula differs")
        print("linked-carry follow-up base", origin.top, len(original), "cap", cap, flush=True)
        carry = static_solve(original, cap, "projection_carry")
        carry.update(base_variables=origin.top, base_clauses=len(original),
                     base_sha256=formula_hash(original), replayed_window_records=len(sealed),
                     translated_interval_clauses=len(original) - len(origin.clauses))
        model = carry.pop("model")
        if carry["status"] == "UNSAT_CANDIDATE":
            carry["status"] = check_closure(rebuilt, independent.top, carry)
        elif carry["status"] == "SAT":
            plain = prior.assemble(tapes, LABELS, anchor=ANCHOR)
            carry["witness"] = plain.witness(model)
            carry["physical_replay"] = band_replay(physical_tapes, physical, carry["witness"], 1)
        prior.write_json(RESULTS, "projection_carry.json", carry)
        attempts.append(carry)
        print("carry projection", carry["status"], carry["cpu_seconds"], flush=True)

    return {"status": attempts[-1]["status"], "attempts": attempts,
            "wall_seconds": perf_counter() - started}


def static_solve(clauses, cap, name, with_proof=True):
    started = process_time()
    wall = perf_counter()
    proof = model = None
    with Glucose42(bootstrap_with=clauses, with_proof=with_proof) as solver:
        decision = query(solver, started + cap)
        cpu = process_time() - started
        stats = solver.accum_stats()
        if decision is True:
            model = solver.get_model()
        elif decision is False and with_proof:
            _, proof = save_proof(solver, name)
    status = {True: "SAT", False: "UNSAT_CANDIDATE", None: "UNKNOWN"}[decision]
    return {"status": status, "model": model, "proof": proof, "cpu_seconds": cpu, "cap": cap,
            "stats": stats, "wall_seconds": perf_counter() - wall}


def full(tapes, reconstructed, physical, preferred_phases):
    attempts = []
    remaining = FULL_CAP
    for name, phases, cap in (("preferred", preferred_phases, 120), ("all", None, FULL_CAP)):
        if remaining <= 0:
            break
        if phases is not None:
            current = [((phase, dict(panel)[phase]),)
                       for panel, phase in zip(tapes, phases, strict=True)]
            independent = [((phase, dict(panel)[phase]),)
                           for panel, phase in zip(reconstructed, phases, strict=True)]
        else:
            current, independent = tapes, reconstructed
        formula = prior.assemble(current, LABELS, classes=3, anchor=ANCHOR)
        rebuilt = prior.assemble(independent, LABELS, classes=3, anchor=ANCHOR)
        if rebuilt.clauses != formula.clauses or rebuilt.size != formula.size:
            raise ValueError("independently rebuilt three-class formula differs")
        print("full law", name, "cap", min(cap, remaining), flush=True)
        row = static_solve(formula.clauses, min(cap, remaining), f"full_{name}")
        row.update(phase_options=[[p for p, _ in panel] for panel in current],
                   variables=formula.size, clauses=len(formula.clauses),
                   formula_sha256=formula_hash(formula.clauses))
        remaining -= row["cpu_seconds"]
        model = row.pop("model")
        if row["status"] == "SAT":
            row["witness"] = formula.witness(model)
            row["physical_replay"] = band_replay(independent, physical, row["witness"], 3)
        elif row["status"] == "UNSAT_CANDIDATE":
            row["status"] = check_closure(rebuilt.clauses, rebuilt.size, row)
        attempts.append(row)
        prior.write_json(RESULTS, f"full_{name}.json", row)
        if row["status"] == "SAT":
            break
    return {"status": attempts[-1]["status"], "attempts": attempts}


def panel_relabels(bodies, seed):
    rng = Random(seed)
    changed = []
    for body in bodies:
        for _ in range(1000):
            images = list(LABELS)
            rng.shuffle(images)
            if images[body[prior.TRIM]] != body[prior.TRIM - 1]:
                break
        else:
            raise ValueError("panel relabel null failed the no-double join")
        row = body[:prior.TRIM] + [images[g] for g in body[prior.TRIM:]]
        if any(a == b for a, b in itertools.pairwise(row)):
            raise ValueError("panel relabel null has a double")
        changed.append(row)
    return changed


def nulls(bodies):
    rows = []
    for seed in range(252900, 252939):
        changed = panel_relabels(bodies, seed)
        tapes = prior.make_tapes(changed, BRANCH)
        formula = prior.assemble(tapes, LABELS, classes=3, anchor=ANCHOR)
        row = static_solve(formula.clauses, 8, f"null_{seed}")
        model = row.pop("model")
        if row["status"] == "SAT":
            prior.replay_witness(tapes, formula.witness(model), 3, LABELS)
        elif row["status"] == "UNSAT_CANDIDATE":
            row["status"] = check_closure(formula.clauses, formula.size, row)
        row["seed"] = seed
        rows.append(row)
        prior.write_json(RESULTS, "eye_nulls_partial.json", rows)
    return {"results": rows, "conservative_tail": (1 + sum(r["status"] != "UNSAT" for r in rows)) / 40}


def run():
    prepare_paths()
    if prior.read(RESULTS / "qualification.json")["status"] != "PASS":
        raise ValueError("qualify the frozen test before accessing the Eye data")
    bodies, tape_arrays, physical_tapes, physical, framing = eye_inputs()
    prior.write_json(RESULTS, "framing.json", framing)
    projected = projection(tape_arrays, physical_tapes, physical)
    result = {"projection": projected, "full": None, "nulls": None}
    if projected["status"] == "SAT":
        phases = projected["attempts"][-1]["witness"]["phases"]
        result["full"] = full(tape_arrays, physical_tapes, physical, phases)
        if result["full"]["status"] == "SAT":
            result["nulls"] = nulls(bodies)
    prior.write_json(RESULTS, "eye.json", result)
    print("Eye branch", projected["status"], None if result["full"] is None else result["full"]["status"],
          flush=True)


def replay():
    prepare_paths()
    _, _, reconstructed, physical, framing = eye_inputs()
    recorded = prior.read(RESULTS / "framing.json")
    if json.loads(json.dumps(framing)) != recorded:
        raise ValueError("reconstruction differs from the stored framing manifest")
    result = prior.read(RESULTS / "eye.json")
    reasons = result["projection"]["attempts"][0]["reason_artifact"]
    if pin(ROOT / reasons["path"]) != reasons:
        raise ValueError("interval reason archive differs from sealed artifact")
    records = list(load_records(ROOT / reasons["path"]))
    for index, row in enumerate(result["projection"]["attempts"]):
        kind = "interval" if index == 0 else "carry"
        base = build(reconstructed, kind=kind)
        clauses = learned_formula(base, records, independent=True)
        expected = row["verified_formula_sha256"] if index == 0 else row["base_sha256"]
        if formula_hash(clauses) != expected:
            raise ValueError(f"{kind} physical formula digest differs")
        if row["status"] == "SAT":
            if json.loads(json.dumps(band_replay(reconstructed, physical, row["witness"], 1))) != row["physical_replay"]:
                raise ValueError("physical projection witness trace changed")
        if row["status"] == "UNSAT" and check_closure(clauses, base.top, row) != "UNSAT":
            raise ValueError("could not reproduce projection proof closure")
        print(kind, len(records), "verified records, digest", expected, flush=True)
    if result["full"] is not None:
        for row in result["full"]["attempts"]:
            allowed = [set(panel) for panel in row["phase_options"]]
            subset = [[(p, t) for p, t in panel if p in phases]
                      for panel, phases in zip(reconstructed, allowed, strict=True)]
            base = prior.assemble(subset, LABELS, classes=3, anchor=ANCHOR)
            if formula_hash(base.clauses) != row["formula_sha256"]:
                raise ValueError("physical full-chart formula digest differs")
            if row["status"] == "SAT":
                if json.loads(json.dumps(band_replay(subset, physical, row["witness"], 3))) != row["physical_replay"]:
                    raise ValueError("physical full witness trace changed")
            if row["status"] == "UNSAT" and check_closure(base.clauses, base.size, row) != "UNSAT":
                raise ValueError("could not reproduce full proof closure")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("eye", "replay"))
    action = parser.parse_args().stage
    (run if action == "eye" else replay)()
