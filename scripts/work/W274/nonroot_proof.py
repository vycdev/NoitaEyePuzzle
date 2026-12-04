"""Find a tiny literal scope control that exercises learned RUP additions."""

import itertools
from random import Random
from time import process_time

import split_reset as split
from proof_audit import root_unit_conflict

prior, w252 = split.prior, split.w252
LABELS = tuple(range(5))
PHASE_MENU = [(0,), split.PHASES, split.PHASES]
CHARTS = [dict(enumerate((0, *tail))) for tail in itertools.product((0, -1), repeat=4)]
SEEDS = range(274301, 274685)


def body(rng):
    cells = [rng.choice(LABELS)]
    for _ in range(rng.randrange(9, 24)):
        cells.append(rng.choice([g for g in LABELS if g != cells[-1]]))
    return cells


def possibilities(tapes):
    supported = set()
    for chart in CHARTS:
        if not all(any(w252.literal_cut_options(tape, chart, 1) for _, tape in tapes[i])
                   for i in (0, 2)):
            continue
        for phase, tape in tapes[1]:
            for cut in w252.literal_cut_options(tape, chart, 1):
                supported.add(split.choice_branch(phase, cut, len(tape)))
    return supported


def run():
    split.prepare()
    begin = process_time()
    for seed in SEEDS:
        rng = Random(seed)
        bodies = [body(rng) for _ in PHASE_MENU]
        tapes = prior.make_tapes(bodies, PHASE_MENU, trim=0)
        exact = possibilities(tapes)
        if not exact:
            continue
        base = prior.assemble(tapes, LABELS, anchor=0)
        for negative in split.BRANCHES:
            if negative in exact:
                continue
            clauses = [*base.clauses, *split.branch_clauses(base.panels[split.W1], negative)]
            if root_unit_conflict(clauses):
                continue
            positive = next(branch for branch in split.BRANCHES if branch in exact)
            rebuilt_tapes = [tuple((phase, [cells[i:i + 3] for i in range(phase, len(cells) - 2, 3)])
                                   for phase in options)
                             for cells, options in zip(bodies, PHASE_MENU, strict=True)]
            if tapes != rebuilt_tapes:
                raise ValueError("the independently framed fixture tapes differ")
            check = prior.assemble(rebuilt_tapes, LABELS, anchor=0)
            rows = {}
            for name, branch in (("negative", negative), ("positive", positive)):
                search = [*base.clauses, *split.branch_clauses(base.panels[split.W1], branch)]
                replay = [*check.clauses, *split.independent_branch_clauses(check.panels[split.W1], branch)]
                if search != replay:
                    raise ValueError("independently rebuilt non-root formula differs")
                row, model = split.solve(search, 5, "nonroot_" + name)
                row.update(branch=branch.name, formula_sha256=split.formula_hash(replay))
                if name == "negative" and row["status"] == "UNSAT_CANDIDATE":
                    row["rup"] = split.replay_proof(replay, check.size, row["proof"], 5)
                    if row["rup"]["status"] != "UNSAT" or row["rup"].get("verified_additions", 0) < 2:
                        raise ValueError("non-root negative did not yield a learned and empty RUP addition")
                    row["status"] = "UNSAT"
                elif name == "positive" and model is not None:
                    witness = base.witness(model)
                    split.require_branch(witness, branch, rebuilt_tapes)
                    prior.replay_witness(rebuilt_tapes, witness, 1, LABELS, anchor=0)
                    row["witness"] = witness
                else:
                    raise ValueError("selected branch contradicted the exhaustive literal oracle")
                rows[name] = row
            return {"status": "PASS", "seed": seed, "menu_size": len(SEEDS), "tried": seed - SEEDS.start + 1,
                    "bodies": bodies, "feasible_branches": sorted(b.name for b in exact),
                    "results": rows, "cpu_seconds": process_time() - begin}
    return {"status": "UNKNOWN", "menu_size": len(SEEDS), "tried": len(SEEDS),
            "cpu_seconds": process_time() - begin}


if __name__ == "__main__":
    result = run()
    split.write_json("nonroot_proof.json", result)
    print(result, flush=True)
