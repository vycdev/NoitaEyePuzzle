"""Run the independent physical projector on a predeclared toy subset."""

from hashlib import sha256
from collections import defaultdict
from itertools import permutations, product
from math import log2, perm
from resource import RUSAGE_CHILDREN, RUSAGE_SELF, getrusage
import subprocess

import numpy as np
from pysat.solvers import Solver

from un1893_core import OUT, WORK, clock, emit, eye_geometry, menu, pin, read, receipt, verify
from un1893_count import Puzzle, Scores, canonical, mappings
from un1893_source import Frame, toy_frame, toy_models
from un1893_toy import CPU_LIMIT, seed_replay

SOURCE = OUT / "un1893_project.cpp"
BINARY = WORK / "un1893_project"
SUPPLEMENT = OUT / "un1893_SUPPLEMENT_PROTOCOL_V3.json"
# Round one enumerates the long end first. Once all needed rows are reused,
# long exact counts can be cheaper than the high-ambiguity early range.
JOBS = (
    (6, 4, (4, 203, 145, 105, 75, 52, 36, 24, 8), (0,), ("natural", "shuffle")),
    (6, 4, (4, 203, 145, 105, 75, 52, 36, 24, 8), (1, 2), ("natural",)),
    (6, 5, (4, 203, 105, 52), (0,), ("natural",)),
    (7, 4, (4, 203, 105, 52), (0,), ("natural",)),
    (8, 4, (4, 203, 105, 52), (0,), ("natural",)),
)
MAX_PER_POINT = 8
MAX_PROJECTIONS = 200_000


def freeze():
    return receipt("SUPPLEMENT_PROTOCOL_V3", **clock(), order=JOBS,
                   preceding_protocol=pin(OUT / "un1893_SUPPLEMENT_PROTOCOL_V2.json"),
                   amendment="Repeat the four frozen seed-zero matched shuffles at N6/A4 "
                             "with the same physical engine. Measure this control alongside "
                             "natural sources under the same dose and CPU ceilings.",
                   development=pin(OUT / "un1893_NATIVE_DEV.json"),
                   source=pin(SOURCE), script=pin(__file_path()), max_point_cpu=MAX_PER_POINT,
                   max_projections=MAX_PROJECTIONS,
                   class_count="Count fixed planted plaintext key classes after the rotational gauge "
                               "at 203 for the seed-0 cross. All named sites are enumerated. "
                               "This is a finite class-size diagnostic, with no retuning of K.",
                   original_toy_gate="Unchanged. This independently repeats selected frozen "
                                     "cases. It does not replace capped counts or affect the scorecard.",
                   algorithm="Traverse all reset orders and read sets with reader zero fixed to "
                             "site zero. Sort other readers by coordinate under name symmetry. "
                             "Branch on compatible move when first needed in the active frontier. "
                             "Complete physical keys agreeing on named plaintext form one class. "
                             "CPU charged to original Stage 1 and this supplement together. "
                             "First validate complete sets against the primary solver on short doses.")


def __file_path():
    from pathlib import Path
    return Path(__file__).resolve()


def workers_cpu():
    return sum(sum(getrusage(mode)[:2]) for mode in (RUSAGE_SELF, RUSAGE_CHILDREN))


def compile():
    subprocess.run(["clang++", "-std=c++20", "-O3", str(SOURCE), "-o", str(BINARY)], check=True)


def project(frame, n, a, family, glyphs, dose, cpu_cap, fixed=None):
    sizes = frame.end_at[dose]
    moves = sorted(menu(n, family))
    header = [n, a, dose, sizes, len(moves), cpu_cap, MAX_PROJECTIONS, int(fixed is not None)]
    packet = [" ".join(map(str, header))]
    packet.extend(f"{pa} {q} {g}" for (pa, q, _, _), g in zip(frame.nodes[:sizes], glyphs))
    packet.extend(" ".join(map(str, row)) for row in moves)
    if fixed is not None:
        packet.append(" ".join(map(str, fixed[:dose])))
    result = subprocess.run([str(BINARY)], input="\n".join(packet)+"\n", text=True,
                            stdout=subprocess.PIPE, check=True, timeout=max(40, 8 * cpu_cap))
    headline, *lines = result.stdout.splitlines()
    verdict, steps, projected, cpp_cpu, keys = headline.split()
    values = [tuple(map(int, r)) for r in lines]
    assert int(projected) == len(values) == len(set(values))
    assert all(len(p) == dose and p == canonical(p, family) for p in values)
    return values, dict(exact=verdict == "EXACT", native_steps=int(steps),
                        cpp_cpu_seconds=float(cpp_cpu), projected_count=int(projected), physical_keys=int(keys))


def exact_short_crosscheck(frame, n, a, family, glyphs, dose, expected):
    """Check the entire anonymous projection set in the independently encoded CNF."""
    allowed = set(menu(n, family))
    puzzle = Puzzle(frame, n, a, family, glyphs, dose, allowed)
    remaining = set(expected)
    with Solver(name="cadical195", bootstrap_with=puzzle.rows) as solver:
        while solver.solve():
            plain = puzzle.witness(solver.get_model())
            remaining.remove(plain)
            solver.add_clause(puzzle.block(plain))
    assert not remaining


def score(frame, a, family, lang, arm, dose, plain, values, exact):
    scorer = Scores(frame, toy_models(lang, a)[int(arm == "shuffle")], dose)
    named = np.array(plain[:dose], dtype=np.int8)
    true_score = float(scorer.evaluate(named[np.newaxis, :])[0])
    counted = better = ties = 0
    plant = canonical(plain[:dose], family)
    records = set(values)
    if exact:
        assert plant in records
    else:
        records.add(plant)
    groups = defaultdict(list)
    for p in records:
        groups[max(p)].append(p)
    for used, blocks in groups.items():
        names = np.array(list(mappings(blocks[0], a, family)), dtype=np.int8)
        assert len(names) == perm(a-1, used)
        width = max(1, 64_000 // (len(names) * dose))
        for i in range(0, len(blocks), width):
            batch = np.array(blocks[i:i+width], dtype=np.int8)
            all_names = names[:, batch].reshape(-1, dose)
            scores = scorer.evaluate(all_names)
            counted += len(scores)
            better += int(np.sum(scores > true_score + 1e-9))
            ties += int(np.sum(np.abs(scores - true_score) <= 1e-9))
    return dict(named=counted, better=better, tied_other=ties-1, model_top=(
        "loses" if better else "tied" if exact and ties > 1 else "strict" if exact else "unknown"))


def fixed_control():
    frame = Frame((3, 3), ((0, 1, 1),), (((0, 1), (1, 2)),))
    raw = (0, 1, 0, 0)
    text = frame.expand(raw)
    reset, sites = (0, 1, 2, 3), (0, 2)
    identity = tuple(range(4))
    ct = emit(text, reset, [identity, (1, 2, 0, 3)], sites)
    glyphs = [ct[m][p] for _, _, m, p in frame.nodes]
    result = {}
    for law in ("L1249", "W4"):
        full_count = 0
        for q, reader, row in product(permutations(range(4)), range(1, 4), menu(4, law)):
            full_count += emit(text, q, [identity, row], (0, reader)) == ct
        _, actual = project(frame, 4, 2, law, glyphs, frame.class_count, 2, fixed=raw)
        assert actual["exact"] and actual["physical_keys"] == full_count > 0
        result[law] = full_count
    return result


def fixed_diagnostic(frame, originals, start, budget):
    out = []
    for n, a, lang, family in product((6, 7, 8), (4, 5, 6), ("EN", "FI"), ("L1249", "W4")):
        if workers_cpu() - start > min(budget / 3, 85):
            break
        candidates = originals[family, lang, n, a, 0, "natural"]
        plain, glyphs, digest = seed_replay(frame, n, a, family, lang, 0, "natural")
        _, counts = project(frame, n, a, family, glyphs, 203, 1, fixed=plain)
        size = max(1, counts["physical_keys"])
        out.append(dict(family=family, lang=lang, n=n, a=a, seed=0, dose=203,
                        ciphertext_sha256=digest, frozen_points=len(candidates),
                        replay_class_keys_at_least=size, replay_class_discount_at_least_bits=log2(size),
                        **counts))
    return out


def run():
    start = workers_cpu()
    stage1 = read(OUT / "un1893_STAGE1.json")
    development = read(OUT / "un1893_NATIVE_DEV.json")["cpu_seconds"]
    budget = CPU_LIMIT - stage1["cpu_seconds"] - development - 20
    protocol = read(SUPPLEMENT)
    for spec in (protocol["source"], protocol["script"]):
        verify(spec)
    if budget <= 30:
        return receipt("SUPPLEMENT", **clock(), status="NO_CPU_HEADROOM", cpu_seconds=0)
    compile()
    control = fixed_control()
    frame, _ = toy_frame(eye_geometry()[0])
    originals = {}
    for law in ("L1249", "W4"):
        for row in read(OUT / ("un1893_CURVES_" + law + ".json"))["curves"]:
            originals[law, row["lang"], row["n"], row["a"], row["seed"], row["arm"]] = row["curve"]
    diagnostics = fixed_diagnostic(frame, originals, start, budget)
    out = []
    for n, a, doses, seeds, arms in JOBS:
        for seed, family, lang, arm in product(seeds, ("L1249", "W4"), ("EN", "FI"), arms):
            raw, glyphs, digest = seed_replay(frame, n, a, family, lang, seed, arm)
            candidates = originals[family, lang, n, a, seed, arm]
            for dose in doses:
                available = budget - (workers_cpu() - start)
                if available <= 12:
                    break
                records, metrics = project(frame, n, a, family, glyphs, dose,
                                           min(MAX_PER_POINT, available - 8))
                agreement = next((r for r in candidates if r["independent_letters"] == dose), None)
                # Scoring long projected prefixes can itself be expensive. Short
                # and exhausted practical panels must retain exact named totals.
                if metrics["exact"] or len(records) <= 1024:
                    metrics.update(score(frame, a, family, lang, arm, dose, raw,
                                         records, metrics["exact"]))
                if metrics["exact"] and dose == 4:
                    exact_short_crosscheck(frame, n, a, family, glyphs, dose, records)
                    metrics["exact_short_set_agreement"] = True
                if metrics["exact"] and agreement and agreement["complete"]:
                    assert metrics["named"] == agreement["named"]
                    assert metrics["better"] == agreement["better"]
                    assert metrics["tied_other"] == agreement["tied_other"]
                out.append(dict(deck=n, alphabet=a, family=family, lang=lang, seed=seed, arm=arm,
                                dose=dose, ciphertext_sha256=digest,
                                independent_agreement=bool(metrics["exact"] and agreement
                                                           and agreement["complete"]),
                                **metrics))
            clock()
    return receipt("SUPPLEMENT", **clock(), status="MEASURED",
                   cpu_seconds=round(workers_cpu()-start, 3), attempts=len(out),
                   fixed_class_control=control, fixed_class_diagnostics=diagnostics,
                   exact=sum(r["exact"] for r in out),
                   exact_at_203=sum(r["exact"] and r["dose"] == 203 for r in out),
                   dual_agreements=sum(r["independent_agreement"] for r in out),
                   exact_short_sets=sum(r.get("exact_short_set_agreement", False) for r in out),
                   points=out)


if __name__ == "__main__":
    import sys
    print({"freeze": freeze, "run": run}[sys.argv[1]]())
