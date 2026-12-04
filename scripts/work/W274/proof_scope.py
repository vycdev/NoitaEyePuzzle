"""Check that a non-root RUP proof has exactly its declared branch scope."""

import gzip
from time import process_time

import nonroot_proof as fixture
import split_reset as split


def must_reject(clauses, size, path):
    try:
        split.prior.check_rup(clauses, size, path, 5)
    except ValueError as error:
        return str(error)
    raise ValueError(f"an invalid proof was not rejected by the independent checker: {path.name}")


def main():
    started = process_time()
    old = split.prior.read(split.RESULTS / "nonroot_proof.json")
    fresh = fixture.run()
    if fresh["status"] != "PASS" or any(old[k] != fresh[k] for k in ("seed", "bodies", "feasible_branches")):
        raise ValueError("the non-root control could not be reproduced")
    old_results, rows = old["results"], fresh["results"]
    if rows["negative"]["proof"] != old_results["negative"]["proof"]:
        raise ValueError("the regenerated proof has a different seal")

    tapes = [tuple((phase, [body[i:i + 3] for i in range(phase, len(body) - 2, 3)])
                   for phase in options)
             for body, options in zip(old["bodies"], fixture.PHASE_MENU, strict=True)]
    base = split.prior.assemble(tapes, fixture.LABELS, anchor=0)
    formulas = {}
    for arm, row in rows.items():
        branch = next(b for b in split.BRANCHES if b.name == row["branch"])
        clauses = [*base.clauses, *split.independent_branch_clauses(base.panels[split.W1], branch)]
        if split.formula_hash(clauses) != row["formula_sha256"] or row["formula_sha256"] != old_results[arm]["formula_sha256"]:
            raise ValueError("the independently rebuilt proof scope differs from the saved receipt")
        formulas[arm] = clauses

    proof = split.ROOT / rows["negative"]["proof"]["path"]
    replay = split.prior.check_rup(formulas["negative"], base.size, proof, 5)
    if replay["status"] != "UNSAT":
        raise ValueError("the regenerated original proof did not close")
    wrong_scope = must_reject(formulas["positive"], base.size, proof)
    if "not RUP" not in wrong_scope:
        raise ValueError("the wrong-branch proof was rejected for an unexpected reason")

    with gzip.open(proof, "rt", encoding="ascii") as stream:
        lines = list(stream)
    truncated = split.GENERATED / "nonroot_without_empty.rup.gz"
    with truncated.open("wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", filename="", mtime=0) as stream:
        retained = [line for line in lines if line.strip() != "0"]
        if len(retained) != len(lines) - 1:
            raise ValueError("the fixture proof does not have exactly one empty clause")
        stream.write("".join(retained).encode("ascii"))
    missing_empty = must_reject(formulas["negative"], base.size, truncated)
    if "ends without its verified empty clause" not in missing_empty:
        raise ValueError("the truncated proof was rejected for an unexpected reason")

    split.write_json("proof_scope.json", {"status": "PASS", "seed": fresh["seed"],
                     "formula_sha256": {name: row["formula_sha256"] for name, row in rows.items()},
                     "proof": rows["negative"]["proof"], "without_empty": split.pin(truncated),
                     "original_replay": replay, "wrong_branch": wrong_scope, "missing_empty": missing_empty,
                     "cpu_seconds": process_time() - started})
    print("proof scope and terminal clause independently checked", flush=True)


if __name__ == "__main__":
    main()
