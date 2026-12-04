"""Ablate W1/E2 partitioning in an unchanged native projection witness kernel."""

import argparse
from collections import Counter
import itertools
from random import Random
from resource import RUSAGE_CHILDREN, getrusage
import secrets
import subprocess
from time import perf_counter, process_time

from audit import binary, cut_options, frames, full
from fixtures import (
    ANCHOR, E2, GENERATED, LABELS, RESULTS, ROOT, W1, digest, dump, init,
    planted_packet, prior, read, utc, w252,
)
from full_links import assemble_links, witness as link_witness
from lift_benchmark import solve
from models import branch_menu, branch_name, branch_rules

METHODS = ("unsplit", "partitioned")
PAIRS = branch_menu("two_phase")
SOURCE = ROOT / "scripts/work/W236/witness.cpp"
NATIVE = GENERATED / "witness_search"
RESTARTS, MOVES = 8, 80_000


def create():
    commitment = GENERATED / "witness_commitment.json"
    if commitment.exists():
        raise FileExistsError("witness-ablation cohort already frozen")
    paths = [ROOT / "notes/work/WORK_W298.md", SOURCE,
             *sorted((ROOT / "scripts/work/W298").glob("*.py"))]
    sources = {str(path.relative_to(ROOT)): digest(path) for path in paths}
    started = utc()
    master = secrets.token_bytes(32)
    rng = Random(int.from_bytes(master))
    packets, truth = [], {}
    for i in range(16):
        phase_mode = "zero" if i % 8 < 4 else "independent"
        type_ = "continuous" if i < 8 else "reset"
        seed = rng.getrandbits(128)
        bodies, witness = planted_packet(seed, phase_mode, type_)
        identifier = f"{rng.getrandbits(64):016x}"
        packets.append({"id": identifier, "bodies": bodies,
                        "slot_seeds": [rng.getrandbits(64) for _ in PAIRS]})
        truth[identifier] = {"seed": seed, "witness": witness, "phase_mode": phase_mode, "type": type_}
    rng.shuffle(packets)
    input_path = GENERATED / "witness_packets.json"
    truth_path = GENERATED / "evaluator" / "witness_answers.json"
    dump(input_path, packets)
    dump(truth_path, {"master": master.hex(), "packets": truth})
    dump(commitment, {"registered_utc": started, "sealed_utc": utc(),
                      "inputs_sha256": digest(input_path), "answers_sha256": digest(truth_path),
                      "native_sha256": digest(NATIVE), "sources": sources, "packets": len(packets)})


def child_cpu():
    usage = getrusage(RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def cpu_now():
    return process_time() + child_cpu()


def recompute(tapes, chart):
    phases, cuts, fails, breaks = [], [], 0, 0
    legal_tapes = 0
    for panel in tapes:
        candidates = []
        for phase, tape in panel:
            counts = [sum(chart[g] == 0 for g in triple) for triple in tape]
            signs = [count for count in counts if count in (0, 2)]
            repeat = sum(left == right for left, right in itertools.pairwise(signs))
            defects = counts.count(3) + max(0, repeat - 1)
            options = cut_options(counts)
            if (defects == 0) != bool(options):
                raise ValueError("native score and direct projected feasibility disagree")
            candidates.append((defects, int(repeat > 0), phase, options))
        defect, has_break, phase, options = min(candidates)
        fails += defect
        breaks += has_break
        legal_tapes += bool(options)
        phases.append(phase)
        cuts.append(options[0] if options else None)
    if fails == 0 and legal_tapes != len(tapes):
        raise ValueError("zero defects did not replay all panels")
    return 32 * fails + breaks, phases, cuts


def native(tapes, seed, timeout):
    lines = [f"{len(LABELS)} {len(tapes)} {ANCHOR} {RESTARTS} {MOVES} {seed}"]
    for panel in tapes:
        lines.append(str(len(panel)))
        for _, triples in panel:
            lines.append(str(len(triples)))
            lines.extend(" ".join(map(str, triple)) for triple in triples)
    started = cpu_now()
    try:
        job = subprocess.run([NATIVE], input="\n".join(lines) + "\n", text=True,
                             capture_output=True, check=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"status": "UNKNOWN", "cpu": cpu_now() - started, "proposals": None}
    cost, proposals, *members = map(int, job.stdout.split())
    if not (proposals <= RESTARTS * MOVES and ANCHOR in members and len(members) == len(set(members))):
        raise ValueError("native search did not preserve its cap or anchor")
    chart = {g: 0 if g in members else -1 for g in LABELS}
    direct, phases, cuts = recompute(tapes, chart)
    if cost != direct:
        raise ValueError("native projection score failed scalar replay")
    selected = {"chart": sorted(chart.items()), "phases": phases, "cuts": cuts}
    if cost < 32:
        binary(selected, tapes)
    return {"status": "SAT" if cost < 32 else "UNKNOWN", "cpu": cpu_now() - started,
            "score": cost, "proposals": proposals, "candidate": selected}


def neighborhood(formula, selected):
    literals = [-formula.glyphs[g][0] if c == 0 else formula.glyphs[g][0]
                for g, c in selected["chart"]]
    return prior.at_most(literals, 2, formula.size)[0]


def check_radius():
    phases = [(0, [[0, 1, 2], [2, 3, 4], [4, 5, 0]])]
    formula = assemble_links([phases], labels=tuple(range(6)), anchor=0)
    # Test the radius clauses alone: no carry constraints can hide a counterexample.
    checks = 0
    for center in itertools.product((0, -1), repeat=5):
        chart = [(0, 0), *enumerate(center, 1)]
        rules = neighborhood(formula, {"chart": chart})
        with w252.Glucose42(bootstrap_with=rules) as solver:
            for vals in itertools.product((0, -1), repeat=5):
                candidate = [(0, 0), *enumerate(vals, 1)]
                assume = [formula.glyphs[g][0] * (1 if c == 0 else -1) for g, c in candidate]
                distance = sum(a != b for a, b in zip(center, vals, strict=True))
                if solver.solve(assumptions=assume) != (distance <= 2):
                    raise ValueError("signed Hamming radius disagreed with the exhaustive oracle")
                checks += 1
    dump(RESULTS / "witness_qualification.json", {"utc": utc(), "signed_hamming_checks": checks})


def search(packet, method):
    started, wall = cpu_now(), perf_counter()
    tapes = frames(packet["bodies"])
    rows = []
    for slot, pair in enumerate(PAIRS):
        remaining = started + 15 - cpu_now()
        if remaining <= 0:
            break
        framed = tapes
        if method == "partitioned":
            permitted = dict(zip((W1, E2), pair, strict=True))
            framed = [tuple((phase, tape) for phase, tape in panel
                            if i not in permitted or phase == permitted[i])
                      for i, panel in enumerate(tapes)]
        row = native(framed, packet["slot_seeds"][slot], min(15, remaining))
        row.update(slot=slot, conditioned_pair=pair if method == "partitioned" else None)
        if cpu_now() > started + 15:
            row.update(status="UNKNOWN", candidate=None)
        rows.append(row)

    ranked, seen = [], set()
    for row in sorted(rows, key=lambda x: (x.get("score", float("inf")), x["slot"])):
        candidate = row.get("candidate")
        if not candidate or row["score"] // 32 > 3:
            continue
        phases = candidate["phases"]
        key = (tuple(c for _, c in candidate["chart"]), phases[W1], phases[E2])
        if key in seen:
            continue
        seen.add(key)
        ranked.append((row["slot"], key[1:], candidate))
        if len(ranked) == 3:
            break

    lifts, picked = [], None
    if ranked:
        lift_end = min(started + 30, cpu_now() + 15)
        formula = assemble_links(tapes)
        for i, (slot, pair, candidate) in enumerate(ranked):
            remaining = max(0, lift_end - cpu_now()) / (len(ranked) - i)
            limit = process_time() + remaining
            clauses = [*formula.clauses, *branch_rules(formula, "two_phase", pair),
                       *neighborhood(formula, candidate)]
            found, cpu, status = solve(clauses, [], limit)
            lifts.append({"slot": slot, "pair": pair, "status": status, "cpu": cpu})
            if found is not None:
                witness = link_witness(formula, found, tapes)
                evidence = full(witness, tapes, "two_phase", pair)
                fitted = {g for g, c in witness["chart"] if c == 0}
                reference = {g for g, c in candidate["chart"] if c == 0}
                if len(fitted ^ reference) > 2:
                    raise ValueError("exact lift left the registered Hamming neighborhood")
                if cpu_now() <= lift_end:
                    picked = {"slot": slot, "branch": branch_name(pair), "witness": witness,
                              "emission": evidence, "chart_changes": len(fitted ^ reference)}
                break
    return {"id": packet["id"], "rows": rows, "lifts": lifts, "full": picked,
            "cpu": cpu_now() - started, "wall": perf_counter() - wall}


def run(method):
    commitment = read(GENERATED / "witness_commitment.json")
    input_path = GENERATED / "witness_packets.json"
    if digest(input_path) != commitment["inputs_sha256"] or digest(NATIVE) != commitment["native_sha256"]:
        raise ValueError("witness inputs changed after freeze")
    packets = read(input_path)
    if method == "partitioned":
        packets.reverse()
    path = GENERATED / f"witness_{method}.json"
    seal = GENERATED / f"witness_{method}_seal.json"
    if seal.exists():
        raise FileExistsError("witness arm already sealed")
    rows = read(path) if path.exists() else []
    for packet in packets[len(rows):]:
        row = search(packet, method)
        rows.append(row)
        dump(path, rows)
        scores = [r["score"] for r in row["rows"] if r.get("candidate")]
        print(method, packet["id"], "best", min(scores, default=None), "full",
              bool(row["full"]), "cpu", round(row["cpu"], 3), flush=True)
    dump(seal, {"utc": utc(), "sha256": digest(path), "rows": len(rows)})


def audit():
    raw = {}
    seals = {}
    for method in METHODS:
        path = GENERATED / f"witness_{method}.json"
        seals[method] = read(GENERATED / f"witness_{method}_seal.json")
        if digest(path) != seals[method]["sha256"]:
            raise ValueError("witness arm changed after sealing")
        raw[method] = {r["id"]: r for r in read(path)}
    commitment = read(GENERATED / "witness_commitment.json")
    path = GENERATED / "evaluator" / "witness_answers.json"
    if digest(path) != commitment["answers_sha256"]:
        raise ValueError("witness answer reveal changed after freeze")
    truth = read(path)
    packets = {p["id"]: p for p in read(GENERATED / "witness_packets.json")}
    aggregate = {method: Counter() for method in METHODS}
    transitions = Counter()
    for identifier, known in truth["packets"].items():
        bodies, witness = planted_packet(known["seed"], known["phase_mode"], known["type"])
        if bodies != packets[identifier]["bodies"]:
            raise ValueError("witness cohort seed replay differed")
        tapes = frames(bodies)
        full(witness, tapes)
        target_pair = (witness["phases"][W1], witness["phases"][E2])
        target_members = {g for g, c in witness["chart"] if c == 0}
        grades = []
        for method in METHODS:
            row = raw[method][identifier]
            trials = [r for r in row["rows"] if r.get("candidate")]
            charts = set()
            for trial in trials:
                candidate = trial["candidate"]
                selected_pair = (candidate["phases"][W1], candidate["phases"][E2])
                members = {g for g, c in candidate["chart"] if c == 0}
                trial["actual_hamming"] = len(members ^ target_members)
                trial["actual_pair"] = selected_pair == target_pair
                if trial["status"] == "SAT":
                    binary(candidate, tapes)
                    charts.add((tuple(sorted(members)), tuple(candidate["phases"])))
            picked = row["full"]
            if picked:
                selected_pair = {branch_name(pair): pair for pair in PAIRS}[picked["branch"]]
                picked["independent_emission"] = full(picked["witness"], tapes, "two_phase", selected_pair)
            row["distinct_zero_projections"] = len(charts)
            counts = aggregate[method]
            counts["packets_with_zero_projection"] += bool(charts)
            counts["distinct_zero_projections"] += len(charts)
            counts["full"] += bool(picked)
            counts["proposals_known"] += sum(r["proposals"] or 0 for r in row["rows"])
            counts["slot_timeouts"] += sum(r["proposals"] is None for r in row["rows"])
            candidate = min(trials, key=lambda r: (r["score"], r["slot"]), default=None)
            if candidate is not None:
                counts["best_matches_pair"] += candidate["actual_pair"]
                counts["best_chart_within_two"] += candidate["actual_hamming"] <= 2
            grades.append((bool(charts), bool(picked)))
        transitions[f"{grades[0]}_to_{grades[1]}"] += 1
    dump(RESULTS / "witness_benchmark.json", {"utc": utc(), "truth": truth, "commitment": commitment,
                                            "seals": seals, "rows": raw, "counts": aggregate,
                                            "transitions": transitions})
    print("witness ablation", aggregate, transitions, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("qualify", "create", "run", "audit"))
    parser.add_argument("--method", choices=METHODS)
    args = parser.parse_args()
    init()
    if args.stage == "run":
        if args.method is None:
            parser.error("--method is required for a search stage")
        run(args.method)
    else:
        {"qualify": check_radius, "create": create, "audit": audit}[args.stage]()


if __name__ == "__main__":
    main()
