"""Ablate complementary propagation and test transfer to unconditioned plants."""

import argparse
import importlib.util
from collections import Counter, defaultdict
import json
from pathlib import Path
from random import Random
import secrets
import subprocess
import sys
import tempfile
from time import perf_counter, process_time
from unittest.mock import patch

from pysat.solvers import Minisat22

import audit334
from cohort import GEN, NOTE, RESULTS, TICKETS, lead_with_66, valid_packet
from coupled import decode
import exact_join
import lift
from packets316 import CHOICES, digest, dump, nominal, prior, read, utc
from run316 import choose_candidates
from verify316 import literal, profiles_for, replay_full, streaming_tapes

spec = importlib.util.spec_from_file_location("w334_primary", Path(__file__).with_name("run.py"))
primary = importlib.util.module_from_spec(spec)
spec.loader.exec_module(primary)

FAMILY = GEN / "followup"
METHODS = ("baseline", "coupled", "class0", "exact")
ADDITIONAL = METHODS[2:]
QUALIFICATION = RESULTS / "exact_qualification.json"


def files(cohort):
    return FAMILY / cohort


def qualify():
    primary.require_absent(QUALIFICATION)
    started = process_time()
    rng = Random(334002)
    counts = Counter()
    labels = tuple(range(5))
    from itertools import product
    charts = [dict(enumerate((0, *tail))) for tail in product(range(3), repeat=4) if set(tail) >= {1, 2}]
    for i in range(72):
        bodies = []
        for _ in range(2):
            body = [rng.choice(labels)]
            for _ in range(rng.randrange(9, 24)):
                body.append(rng.choice([g for g in labels if g != body[-1]]))
            bodies.append(body)
        phases = ((0,), (0, 1, 2)) if i % 2 else ((0,), (i % 3,))
        tapes = streaming_tapes(bodies, phases, trim=0)
        for chart in charts:
            members = {g for g, color in chart.items() if not color}
            model = exact_join.build(tapes, members, labels, anchor=0)
            exact = [{p: literal(profiles_for(tape, chart, 3), 3) for p, tape in options} for options in tapes]
            possible = all(any(domain.values()) for domain in exact)
            assumptions = model.assumptions(chart)
            with Minisat22(bootstrap_with=model.clauses) as kernel:
                ok = kernel.solve(assumptions=assumptions)
                if ok != possible:
                    raise ValueError("exact fixed-membership lift disagreed on a tiny chart")
                counts["anchored_charts"] += 1
                if ok:
                    found = decode(model, kernel.get_model())
                    if not all(c in options[p] for options, p, c in zip(
                            exact, found["phases"], found["cuts"], strict=True)):
                        raise ValueError("exact selector model failed literal one-hot trace replay")
                    counts["replayed_exact_models"] += 1
                # The two panels share a fixed chart, so their phase/cut
                # choices factor. Check each local choice explicitly as well.
        for options in tapes:
            for chart in charts:
                members = {g for g, color in chart.items() if not color}
                model = exact_join.build([options], members, labels, anchor=0)
                by_phase = {p.phase: p for p in model.panels[0]}
                assumptions = model.assumptions(chart)
                with Minisat22(bootstrap_with=model.clauses) as kernel:
                    for p, tape in options:
                        wanted = set(literal(profiles_for(tape, chart, 3), 3))
                        phase = by_phase.get(p)
                        for cut in (None, *range(1, len(tape))):
                            got = False
                            if phase is not None:
                                bound = [phase.gate] if phase.gate is not None else []
                                bound += [m if j == cut else -m for j, m in enumerate(phase.cuts, 1)]
                                got = kernel.solve(assumptions=assumptions + bound)
                            if got != (cut in wanted):
                                raise ValueError("exact cut/phase support differed from literal trace enumeration")
                            counts["explicit_phase_cut_checks"] += 1
    relaxed_only = read(primary.QUALIFICATION)["relaxation_only"]
    origin = exact_join.build([((0, relaxed_only),)], {0}, (0, 1, 2), anchor=0)
    with Minisat22(bootstrap_with=origin.clauses) as kernel:
        if kernel.solve(assumptions=origin.assumptions({0: 0, 1: 1, 2: 2})):
            raise ValueError("the exact kernel accepted the relaxed-only trap")
    result = {"utc": utc(), "counts": counts, "cpu": process_time() - started,
              "seeds": 334002, "excluded_relaxed_only_trap": True}
    dump(QUALIFICATION, result)
    print(result, flush=True)


def generate_natural(seed):
    rng = Random(int(seed, 16))
    inputs, answers = [], []
    for i in range(TICKETS):
        phase_mode = "zero" if i % 12 < 6 else "independent"
        plant_type = "continuous" if i < 12 else "reset"
        source_seed = rng.getrandbits(128)
        slot_seeds = [rng.getrandbits(64) for _ in range(9)]
        identifier = f"{rng.getrandbits(64):016x}"
        bodies, witness = nominal(source_seed, phase_mode, plant_type)
        lead_with_66(bodies)
        known = {"id": identifier, "source_seed": source_seed, "phase_mode": phase_mode, "type": plant_type,
                 "witness": witness, "available": valid_packet(bodies)}
        answers.append(known)
        if known["available"]:
            inputs.append({"id": identifier, "bodies": bodies, "slot_seeds": slot_seeds})
    rng.shuffle(inputs)
    if len({a["id"] for a in answers}) != TICKETS:
        raise ValueError("natural opaque identifier collision")
    return inputs, {"seed": seed, "packets": answers}


def freeze():
    primary.require_absent(FAMILY / "freeze.json")
    for cohort in ("main", "natural"):
        (files(cohort) / "proofs").mkdir(parents=True, exist_ok=True)
    (files("natural") / "evaluator").mkdir(exist_ok=True)
    protocol = FAMILY / "protocol.md"
    protocol.write_bytes(NOTE.read_bytes())
    registered = {"utc": utc(), "protocol": digest(protocol), "main": digest(primary.COMMIT),
                  "source": digest(Path(__file__)), "exact_source": digest(Path(exact_join.__file__)),
                  "qualification": digest(QUALIFICATION)}
    dump(FAMILY / "predraw.json", registered)
    packets, truth = generate_natural(secrets.token_hex(32))
    dump(files("natural") / "packets.json", packets)
    dump(files("natural") / "evaluator/answers.json", truth)
    dump(FAMILY / "freeze.json", {**registered, "packets": digest(files("natural") / "packets.json"),
                                 "answers": digest(files("natural") / "evaluator/answers.json"),
                                 "seal_utc": utc()})
    print(f"sealed {len(packets)} opaque natural packets", flush=True)


def inputs(cohort):
    meta = read(FAMILY / "freeze.json")
    for path, key in ((FAMILY / "protocol.md", "protocol"), (primary.COMMIT, "main"),
                      (Path(__file__), "source"), (Path(exact_join.__file__), "exact_source"),
                      (QUALIFICATION, "qualification")):
        primary.check_digest(path, meta[key])
    if cohort == "main":
        packets, rows, seal = primary.sealed()
        return packets, {row["id"]: row for row in rows}, seal
    # Authenticate the shared native proposer and baseline sources as well.
    prior_packets = primary.inputs()
    path = files("natural") / "packets.json"
    primary.check_digest(path, meta["packets"])
    packets = read(path)
    if {p["id"] for p in prior_packets} & {p["id"] for p in packets}:
        raise ValueError("natural packets reuse a main opaque ID")
    return packets, {}, None


def class0_only(tapes, row, origin, end, packet_id):
    started = lift.cpu_now()
    survivors = lift.filter_radius(tapes, row["pair"], origin)
    elapsed = lift.cpu_now() - started
    if lift.cpu_now() >= end:
        row.update(census="LATE", filter_cpu=elapsed)
        return None, None, None
    row.update(census="CHECKED", survivors=survivors, queries=[], removed=[], filter_cpu=elapsed)
    return survivors, None, None


def run_extra(cohort, data, reverse):
    packet = data["packet"]
    # The natural controls execute the unchanged baseline and relaxed arms on
    # the fresh proposal transcript. The main ablation uses the existing seal.
    if cohort == "natural":
        elapsed = lift.cpu_now()
        # Include the framing in the shared proposal charge as in the main runner.
        tapes = prior.make_tapes(packet["bodies"], CHOICES)
        rows, ranked = lift.propose(packet, tapes, elapsed)
        proposal_cpu = lift.cpu_now() - elapsed
        response = {"id": packet["id"], "proposals": rows, "proposal_cpu": proposal_cpu}
        order = METHODS[::-1] if reverse else METHODS
    else:
        tapes = prior.make_tapes(packet["bodies"], CHOICES)
        original = data["primary"]
        response = {k: original[k] for k in ("id", "proposals", "proposal_cpu")}
        rows, proposal_cpu = response["proposals"], response["proposal_cpu"]
        ranked = choose_candidates(rows)
        order = ADDITIONAL[::-1] if reverse else ADDITIONAL
    for method in order:
        solver_method = "baseline" if method == "baseline" else "coupled"
        branch = class0_only if method == "class0" else lift.coupled_filter
        builder = exact_join.build if method == "exact" else lift.build
        proof_dir = files(cohort) / "proofs"
        if method == "exact":
            proof_dir = proof_dir / "exact"
        elif method == "coupled":
            proof_dir = proof_dir / "coupled"
        proof_dir.mkdir(exist_ok=True)
        with patch.object(lift, "build", builder), patch.object(lift, "coupled_filter", branch), \
             patch.object(lift, "PROOFS", proof_dir):
            result = lift.run_arm(packet, tapes, rows, ranked, proposal_cpu, solver_method)
        result.pop("rows")
        response[method] = result
    return response


def run(cohort):
    path = files(cohort) / "outputs.json"
    seal = files(cohort) / "outputs_seal.json"
    primary.require_absent(seal)
    packets, original, source = inputs(cohort)
    rows = read(path) if path.exists() else []
    if [row["id"] for row in rows] != [p["id"] for p in packets[:len(rows)]]:
        raise ValueError("attribution checkpoint left the sealed packet order")
    started = perf_counter()
    methods = METHODS if cohort == "natural" else ADDITIONAL
    for index, packet in enumerate(packets[len(rows):], start=len(rows)):
        command = [sys.executable, "-B", __file__, "packet", cohort]
        if index % 2:
            command.append("--reverse")
        data = {"packet": packet, "primary": original.get(packet["id"])}
        job = subprocess.run(command, input=json.dumps(data), text=True, capture_output=True, check=True)
        row = json.loads(job.stdout)
        rows.append(row)
        dump(path, rows)
        scores = " / ".join(f"{m} {'full' if row[m]['full'] else 'UNKNOWN'} {row[m]['cpu']:.3f}s"
                            for m in methods)
        print(f"{cohort} {index + 1}/{len(packets)} {packet['id']} {scores}", flush=True)
    dump(seal, {"utc": utc(), "sha256": digest(path), "root": source, "wall_this_invocation": perf_counter() - started})


def outcomes(cohort):
    packets, original, source = inputs(cohort)
    path = files(cohort) / "outputs.json"
    seal = read(files(cohort) / "outputs_seal.json")
    primary.check_digest(path, seal["sha256"])
    rows = read(path)
    if seal["root"] != source or [r["id"] for r in rows] != [p["id"] for p in packets]:
        raise ValueError("follow-up output seal did not cover its frozen menu")
    return packets, rows, seal


def audit(cohort):
    packets, rows, seal = outcomes(cohort)
    path = files(cohort) / "audit.json"
    seal_path = files(cohort) / "audit_seal.json"
    primary.require_absent(seal_path)
    start, wall = process_time(), perf_counter()
    audits = {}
    methods = METHODS if cohort == "natural" else ADDITIONAL
    for i, (packet, row) in enumerate(zip(packets, rows, strict=True), start=1):
        audited = {}
        for method in methods:
            builder = exact_join.build if method == "exact" else audit334.build
            proof_dir = files(cohort) / "proofs" / method
            with patch.object(audit334, "build", builder), patch.object(lift, "PROOFS", proof_dir):
                evidence = audit334.audit_packet(packet, row, (method,))
            audited[method] = {"grade": evidence["methods"][method], "filter": evidence["filter"]}
        audits[packet["id"]] = audited
        print(f"{cohort} follow-up audit {i}/{len(packets)} {packet['id']}", flush=True)
    dump(path, {"utc": utc(), "output_seal": seal, "rows": audits,
                "cpu": process_time() - start, "wall": perf_counter() - wall})
    dump(seal_path, {"utc": utc(), "sha256": digest(path)})


def summarize(cohort):
    target = RESULTS / ("attribution.json" if cohort == "main" else "natural.json")
    primary.require_absent(target)
    packets, rows, seal = outcomes(cohort)
    seal_obj = read(files(cohort) / "audit_seal.json")
    path = files(cohort) / "audit.json"
    primary.check_digest(path, seal_obj["sha256"])
    checked = read(path)
    if checked["output_seal"] != seal:
        raise ValueError("follow-up audit has a different raw seal")
    if cohort == "main":
        main = read(RESULTS / "benchmark.json")
        truth = main["truth"]
        roles = {identifier: role for t in truth["sets"] for role, identifier in t["ids"].items()}
        known = {t["ids"]["positive"]: t["witness"] for t in truth["sets"] if "witness" in t}
    else:
        path = files(cohort) / "evaluator/answers.json"
        primary.check_digest(path, read(FAMILY / "freeze.json")["answers"])
        truth = read(path)
        regenerated, regenerated_truth = generate_natural(truth["seed"])
        if regenerated != packets or json.dumps(regenerated_truth, sort_keys=True) != json.dumps(truth, sort_keys=True):
            raise ValueError("the sealed natural draw did not regenerate")
        roles = {p["id"]: "positive" for p in packets}
        known = {t["id"]: t["witness"] for t in truth["packets"] if t["available"]}
    counts = {method: Counter() for method in METHODS}
    by_stratum = defaultdict(Counter)
    transitions = defaultdict(Counter)
    retained = {}
    accounted = {p["id"]: p["bodies"] for p in packets}
    missing = TICKETS - len(known)
    transitions["positive"]["0000"] = missing
    strata = ({t["ids"]["positive"]: f"{t['type']}/{t['phase_mode']}" for t in truth["sets"]}
              if cohort == "main" else {t["id"]: f"{t['type']}/{t['phase_mode']}" for t in truth["packets"]})
    for row in rows:
        identifier = row["id"]
        role = roles[identifier]
        audited = checked["rows"][identifier]
        proposals = row["proposals"]
        if cohort == "main":
            previous = main["packets"][identifier]
            for method in METHODS[:2]:
                row[method] = previous[method]
                audited[method] = {"grade": previous["audit"]["methods"][method]}
        grades = []
        if cohort == "natural" and identifier in known:
            replay_full(streaming_tapes(accounted[identifier]), known[identifier])
        for method in METHODS:
            metrics = counts[method]
            won = audited[method]["grade"]["grade"] == "WITNESS"
            metrics[f"{role}_witnesses"] += won
            metrics["wrong"] += won and role == "negative"
            metrics["cpu"] += row[method]["cpu"]
            metrics["lift_cpu"] += row[method]["lift_cpu"]
            metrics["pruned_radii"] += sum(l["status"] == "RADIUS_PRUNED" for l in row[method]["lifts"])
            metrics["scored_proposals"] += audited[method]["grade"]["scored_proposals"]
            if role == "positive":
                by_stratum[strata[identifier]][method] += won
            for branch in row[method]["lifts"]:
                if role != "positive" or branch.get("census") != "CHECKED":
                    continue
                plant = known[identifier]
                center = proposals[branch["slot"]]["candidate"]
                flips = sorted(lift.reference(plant) ^ lift.reference(center))
                if len(flips) > 2 or plant["phases"][1:3] != branch["pair"]:
                    continue
                metrics["in_scope_plant_checks"] += 1
                if flips not in [f for f, _ in branch["survivors"]] or flips in branch["removed"]:
                    metrics["wrong"] += 1
            grades.append("1" if won else "0")
        transitions[role]["".join(grades)] += 1
        retained[identifier] = {"role": role, "audit": audited, "proposal_cpu": row["proposal_cpu"],
                                "zero_score": any(p.get("score", 32) < 32 for p in proposals),
                                "eligible": len(choose_candidates(proposals)),
                                **{method: primary.compact_arm(row[method]) for method in METHODS}}
    passed = {}
    for method, ref in (("coupled", "class0"), ("exact", "coupled")):
        if cohort == "natural":
            ref = "baseline"
        wins = counts[method]["positive_witnesses"]
        delta = wins - counts[ref]["positive_witnesses"]
        passed[method] = (delta >= 3 if cohort == "main" else wins >= 18 and delta >= 5) and not any(
            g["wrong"] for g in counts.values())
    kept_truth = truth if cohort == "natural" else {"source": "benchmark.json", "pairs": len(known)}
    summary = {"utc": utc(), "freeze": read(FAMILY / "freeze.json"), "outcomes_seal": seal, "audit_seal": seal_obj,
               "audit_timing": {k: checked[k] for k in ("cpu", "wall")}, "truth": kept_truth,
               "methods": METHODS, "counts": counts, "transitions": transitions, "strata": by_stratum,
               "missing": missing, "passed": passed, "packets": retained}
    dump(target, summary)
    print(json.dumps({k: summary[k] for k in ("counts", "transitions", "strata", "missing", "passed")},
                     sort_keys=True), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("qualify", "freeze", "run", "packet", "audit", "summarize"))
    parser.add_argument("cohort", nargs="?", choices=("main", "natural"))
    parser.add_argument("--reverse", action="store_true")
    args = parser.parse_args()
    tempfile.tempdir = str(GEN)
    if args.stage in ("qualify", "freeze"):
        {"qualify": qualify, "freeze": freeze}[args.stage]()
    elif args.stage == "packet":
        print(json.dumps(run_extra(args.cohort, json.load(sys.stdin), args.reverse)))
    else:
        {"run": run, "audit": audit, "summarize": summarize}[args.stage](args.cohort)


if __name__ == "__main__":
    main()
