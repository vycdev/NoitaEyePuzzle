"""Recheck the sealed phase certificates with bounded learned-clause retention."""

import gzip
from collections import Counter
from time import perf_counter

from pysat.solvers import Minisat22

from artifacts import sha, verify_formula
from replay import physical_eyes, read
from screen import GENERATED, RESULTS, ROOT, write_json
from shadow import body_tapes, encode

BLOCK_ADDITIONS = 8192
BODY_FORMULA = "7e380e1744f17316e6cdddbd9b79a416a0f0c2c17980748be01b75fb409c3b5c"
BODY_PROOF = "42a11d1d2efdfa59ef38193b525472d0965f08cff94c403a026a2bc844269d6e"


def check(clauses, nvars, proof_path, cap):
    start = perf_counter()
    active = Counter()
    verified = deletions = rebuilds = 0
    peak_active = 0
    kernel = Minisat22(bootstrap_with=clauses)
    try:
        with gzip.open(proof_path, "rt", encoding="ascii") as proof:
            for line_number, line in enumerate(proof, start=1):
                if perf_counter() - start > cap:
                    return {"status": "UNKNOWN", "verified_additions": verified,
                            "deletions": deletions, "rebuilds": rebuilds,
                            "peak_active_learned": peak_active, "seconds": perf_counter() - start}
                fields = line.split()
                if not fields:
                    continue
                delete = fields[0] == "d"
                tokens = fields[1:] if delete else fields
                literals = [int(field) for field in tokens]
                if not literals or literals[-1] != 0 or any(not 0 < abs(v) <= nvars for v in literals[:-1]):
                    raise ValueError(f"invalid proof syntax at line {line_number}")
                clause = tuple(literals[:-1])
                key = tuple(sorted(set(clause)))
                if delete:
                    if active[key]:
                        active[key] -= 1
                        if active[key] == 0:
                            del active[key]
                    deletions += 1
                    continue
                permissible, _ = kernel.propagate(assumptions=[-literal for literal in clause])
                if permissible:
                    raise ValueError(f"sealed proof clause is not RUP at line {line_number}")
                verified += 1
                if not clause:
                    return {"status": "UNSAT", "verified_additions": verified,
                            "deletions": deletions, "rebuilds": rebuilds,
                            "peak_active_learned": peak_active, "seconds": perf_counter() - start}
                active[key] += 1
                peak_active = max(peak_active, len(active))
                if verified % BLOCK_ADDITIONS == 0:
                    kernel.delete()
                    kernel = Minisat22(bootstrap_with=clauses)
                    kernel.append_formula(active.keys())
                    rebuilds += 1
                else:
                    kernel.add_clause(clause)
    finally:
        kernel.delete()
    raise ValueError("the sealed proof ends without its verified empty clause")


def main():
    from phase import ANCHOR, assemble, groupings

    start = perf_counter()
    bodies, _ = physical_eyes()
    labels = sorted({g for body in bodies for g in body})
    work = []
    for row in read(RESULTS / "shadow_eyes.json")["results"]:
        clauses, nvars, *_ = encode(body_tapes(bodies, row["phase"]))
        work.append((f"common_{row['phase']}", row, clauses, nvars, 60))
    for row in read(RESULTS / "phase_eyes.json")["results"]:
        groups = groupings(len(bodies), row["kind"])
        clauses, nvars, _ = assemble(bodies, labels, ANCHOR, groups, [0, 1, 2])
        work.append((row["kind"], row, clauses, nvars, 420 if row["kind"] == "body" else 60))
    rows = []
    for name, row, clauses, nvars, cap in work:
        verify_formula(clauses, nvars, row)
        proof = row["certificate"]
        proof_path = ROOT / proof["file"]
        if proof_path.parent != GENERATED or sha(proof_path.read_bytes()) != proof["sha256"]:
            raise ValueError("sealed proof digest differs")
        if name == "body" and (row["formula_sha256"], proof["sha256"]) != (BODY_FORMULA, BODY_PROOF):
            raise ValueError("independent-panel seal differs")
        verified = check(clauses, nvars, proof_path, cap)
        if name != "body" and verified["status"] != "UNSAT":
            raise ValueError("the clause-deletion check could not reproduce a small known proof")
        rows.append({"kind": name, "formula_sha256": row["formula_sha256"],
                     "proof_sha256": proof["sha256"], **verified})
        write_json(RESULTS, "rup_replay.json", {"results": rows, "seconds": perf_counter() - start})
        print(name, verified["status"], verified["verified_additions"], round(verified["seconds"], 3),
              flush=True)


if __name__ == "__main__":
    main()
