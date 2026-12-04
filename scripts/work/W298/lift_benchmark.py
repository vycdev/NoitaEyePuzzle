"""Measure exact full-model completion at four levels of supplied information."""

import argparse
from collections import Counter
import itertools
from random import Random
import secrets
import sys
from time import perf_counter, process_time

from pysat.solvers import Minisat22

from audit import frames, full
from benchmark import share
from fixtures import (
    ANCHOR, E2, GENERATED, LABELS, PHASES, RESULTS, ROOT, W1, digest, dump, init,
    planted_packet, prior, read, utc, w252,
)
from full_links import assemble_links, witness as link_witness
from models import branch_menu, branch_name, branch_rules, lift_assumptions
sys.path.append(str(ROOT))
from scripts.work.W298.qualify import TINY_LABELS, TINY_PHASES, support, tiny_packet

METHODS = ("linked", "links")
RUNGS = (("blind", 30), ("phase_pair", 20), ("all_phases", 15), ("projection_and_phases", 10))
METHOD_SCOPE = "two_phase"


def qualify():
    count = Counter()
    charts = [dict(enumerate((0, *tail))) for tail in itertools.product(PHASES, repeat=4)
              if set(tail) >= {1, 2}]
    for index in range(12):
        tapes = frames(tiny_packet(298001 + index, plant=index % 2 == 0), TINY_PHASES, trim=0)
        formula = assemble_links(tapes, TINY_LABELS, anchor=0)
        for branch in branch_menu(METHOD_SCOPE):
            with w252.Glucose42(bootstrap_with=[*formula.clauses, *branch_rules(formula, METHOD_SCOPE, branch)]) as solver:
                for chart in charts:
                    observed = solver.solve(assumptions=formula.assumptions(chart))
                    if observed != support(tapes, chart, METHOD_SCOPE, branch):
                        raise ValueError("implicit full model disagreed with a tiny chart/cut oracle")
                    count["supplied_chart"] += 1
                expected = any(support(tapes, chart, METHOD_SCOPE, branch) for chart in charts)
                found = solver.solve()
                if found != expected:
                    raise ValueError("implicit full model disagreed with a tiny free-chart oracle")
                count["free_chart"] += 1
                if found:
                    full(link_witness(formula, solver.get_model(), tapes), tapes,
                         METHOD_SCOPE, branch, TINY_LABELS, 0)
                    count["literal_full_witnesses"] += 1
    dump(RESULTS / "lift_qualification.json", {"utc": utc(), "check_counts": count})
    print("full implicit qualification", dict(count), flush=True)


def create():
    if (GENERATED / "lift_commitment.json").exists():
        raise FileExistsError("full-lift cohort already frozen")
    paths = [ROOT / "notes/work/WORK_W298.md", *sorted((ROOT / "scripts/work/W298").glob("*.py"))]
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
        packets.append({"id": identifier, "bodies": bodies})
        truth[identifier] = {"seed": seed, "witness": witness, "phase_mode": phase_mode, "type": type_}
    rng.shuffle(packets)
    input_path = GENERATED / "lift_packets.json"
    truth_path = GENERATED / "evaluator" / "lift_answers.json"
    dump(input_path, packets)
    dump(truth_path, {"master": master.hex(), "packets": truth})
    dump(GENERATED / "lift_commitment.json",
         {"registered_utc": started, "sealed_utc": utc(), "inputs_sha256": digest(input_path),
          "answers_sha256": digest(truth_path), "sources": sources, "packets": len(packets)})


def solve(clauses, assumptions, deadline):
    began = process_time()
    if began >= deadline:
        return None, 0, "UNKNOWN"
    with Minisat22(bootstrap_with=clauses) as kernel:
        verdict = None
        while process_time() < deadline:
            # MiniSat's query propagation target bounds the native quantum.
            kernel.conf_budget(128)
            kernel.prop_budget(15_000)
            verdict = kernel.solve_limited(assumptions=assumptions)
            if verdict is not None:
                break
        model = kernel.get_model() if verdict is True else None
    status = {True: "SAT", False: "UNSAT_CANDIDATE", None: "UNKNOWN"}[verdict]
    if process_time() > deadline:
        return None, process_time() - began, "UNKNOWN"
    return model, process_time() - began, status


def fit(packet, method, rung, cap, disclosure):
    began, wall = process_time(), perf_counter()
    deadline = began + cap
    tapes = frames(packet["bodies"])
    formula = (assemble_links(tapes) if method == "links"
               else prior.assemble(tapes, LABELS, classes=3, anchor=ANCHOR))
    chosen, rows = None, []
    menu = branch_menu(METHOD_SCOPE)
    assumptions = []
    if rung != "blind":
        phases = disclosure["phases"]
        if rung == "phase_pair":
            menu = (tuple(phases),)
        else:
            menu = ((phases[W1], phases[E2]),)
            assumptions = lift_assumptions(formula, disclosure, rung == "projection_and_phases")
    for number, branch in enumerate(menu):
        limit = share(deadline, len(menu) - number)
        clauses = [*formula.clauses, *branch_rules(formula, METHOD_SCOPE, branch)]
        model, cpu, status = solve(clauses, assumptions, limit)
        rows.append({"branch": branch_name(branch), "cpu": cpu, "status": status})
        if model is not None:
            physical = link_witness(formula, model, tapes) if method == "links" else formula.witness(model)
            if rung in ("all_phases", "projection_and_phases") and physical["phases"] != disclosure["phases"]:
                raise ValueError("lift did not preserve supplied phases")
            if rung == "projection_and_phases":
                got = {g for g, color in physical["chart"] if color == 0}
                expected = {g for g, color in disclosure["chart"] if color == 0}
                if got != expected:
                    raise ValueError("lift did not preserve supplied projected membership")
            chosen = {"branch": branch_name(branch), "witness": physical}
            if process_time() > deadline:
                chosen = None
            break
    return {"rung": rung, "id": packet["id"], "attempts": rows, "cap": cap,
            "dimensions": [formula.size, len(formula.clauses)], "cpu": process_time() - began,
            "wall": perf_counter() - wall, "selected": chosen}


def seal_path(method, stage):
    return GENERATED / f"lift_{method}_{stage}_seal.json"


def authenticate(method, stage):
    path = GENERATED / f"lift_{method}_{stage}.json"
    seal = read(seal_path(method, stage))
    if digest(path) != seal["sha256"]:
        raise ValueError("full-lift sealed grades changed")
    return read(path)


def run(method, stage):
    path = GENERATED / "lift_packets.json"
    commitment = read(GENERATED / "lift_commitment.json")
    if digest(path) != commitment["inputs_sha256"]:
        raise ValueError("full-lift input packet changed after freeze")
    packets = read(path)
    if method == "links":
        packets.reverse()
    output_path = GENERATED / f"lift_{method}_{stage}.json"
    if seal_path(method, stage).exists():
        raise FileExistsError("full-lift arm already sealed")
    rows = read(output_path) if output_path.exists() else []
    disclosures = read(GENERATED / "lift_disclosures.json") if stage == "disclosed" else {}
    subset = RUNGS[:1] if stage == "blind" else RUNGS[1:]
    work = [(rung, cap, packet) for rung, cap in subset for packet in packets]
    for rung, cap, packet in work[len(rows):]:
        disclosure = disclosures.get(packet["id"], {}).get(rung)
        result = fit(packet, method, rung, cap, disclosure)
        rows.append(result)
        dump(output_path, rows)
        print(method, rung, packet["id"], bool(result["selected"]), round(result["cpu"], 3), flush=True)
    dump(seal_path(method, stage), {"utc": utc(), "sha256": digest(output_path), "rows": len(rows)})


def disclose():
    for method in METHODS:
        authenticate(method, "blind")
    path = GENERATED / "evaluator" / "lift_answers.json"
    commitment = read(GENERATED / "lift_commitment.json")
    if digest(path) != commitment["answers_sha256"]:
        raise ValueError("full-lift answers changed")
    truth = read(path)["packets"]
    disclosures = {}
    for identifier, item in truth.items():
        witness = item["witness"]
        phases = witness["phases"]
        disclosures[identifier] = {
            "phase_pair": {"phases": [phases[W1], phases[E2]]},
            "all_phases": {"phases": phases},
            "projection_and_phases": {"phases": phases,
                                      "chart": [[g, 0 if c == 0 else -1] for g, c in witness["chart"]]},
        }
    dump(GENERATED / "lift_disclosures.json", disclosures)


def audit():
    raw = {method: authenticate(method, "blind") + authenticate(method, "disclosed") for method in METHODS}
    commitment = read(GENERATED / "lift_commitment.json")
    path = GENERATED / "evaluator" / "lift_answers.json"
    if digest(path) != commitment["answers_sha256"]:
        raise ValueError("full-lift answers changed")
    answer = read(path)
    bodies = {p["id"]: p["bodies"] for p in read(GENERATED / "lift_packets.json")}
    counts = {method: Counter() for method in METHODS}
    transitions = Counter()
    rows = {}
    by_key = {method: {(row["id"], row["rung"]): row for row in raw[method]} for method in METHODS}
    for identifier, truth in answer["packets"].items():
        regenerated, known = planted_packet(truth["seed"], truth["phase_mode"], truth["type"])
        if regenerated != bodies[identifier]:
            raise ValueError("full-lift deterministic input replay differed")
        tapes = frames(regenerated)
        full(known, tapes)
        rows[identifier] = {}
        for rung, _ in RUNGS:
            grades = []
            rows[identifier][rung] = {}
            for method in METHODS:
                row = by_key[method][identifier, rung]
                selected = row["selected"]
                if selected:
                    branch = {branch_name(b): b for b in branch_menu(METHOD_SCOPE)}[selected["branch"]]
                    row["emission"] = full(selected["witness"], tapes, METHOD_SCOPE, branch)
                result = "SAT" if selected else "UNKNOWN"
                grades.append(result)
                counts[method][f"{rung}_{result}"] += 1
                counts[method][f"{rung}_{truth['type']}_{result}"] += 1
                rows[identifier][rung][method] = row
            transitions[f"{rung}_{grades[0]}_to_{grades[1]}"] += 1
    dump(RESULTS / "lift_benchmark.json", {"utc": utc(), "commitment": commitment, "truth": answer,
                                         "rows": rows, "counts": counts, "transitions": transitions,
                                         "seals": {str((m, s)): read(seal_path(m, s))
                                                   for m in METHODS for s in ("blind", "disclosed")}})
    print("full-lift counts", counts, "transitions", transitions, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("qualify", "create", "blind", "disclose", "disclosed", "audit"))
    parser.add_argument("--method", choices=METHODS)
    args = parser.parse_args()
    init()
    if args.stage in ("blind", "disclosed"):
        if args.method is None:
            parser.error("--method is required for a search stage")
        run(args.method, args.stage)
    else:
        {"qualify": qualify, "create": create, "disclose": disclose, "audit": audit}[args.stage]()


if __name__ == "__main__":
    main()
