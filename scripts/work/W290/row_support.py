"""Prove the row support of the relaxed period-34 chart collision."""

from itertools import combinations
import time

import replay as audit
import periodic as primary
import relaxations as relax


def run():
    began = time.monotonic()
    evidence = primary.load("chart_robustness")["deletions"]["34"]["decisions"]
    verified = {tuple(row["deleted"]): bool(row["forced_equalities"]) for row in evidence}
    absent_obstruction = [(11,), (15,), (9, 10)]
    assert all(not verified[removed] for removed in absent_obstruction)

    raw = audit.passages()
    bodies, physical = audit.reconstruct_eye()
    dense_atlas = primary.atlas_rows()
    candidate_supports = [(9, 11, 15), (10, 11, 15)]
    proofs = {}
    for subset in candidate_supports:
        sparse = [row for row in dense_atlas if int(row[0][1:]) in subset]
        dense = {id_: raw[id_] for id_ in subset}
        result = relax.audit_case(bodies, sparse, dense, 34, (True, True, True), physical)
        proofs["/".join(map(str, subset))] = result

    complete = all(proof["forced_equalities"] for proof in proofs.values())
    result = {
        "triple_checks": proofs, "necessary_absence_checks": absent_obstruction,
        "subset_classification_complete": complete,
    }
    if complete:
        count = 0
        for width in range(19):
            for subset in combinations(range(1, 19), width):
                retained = set(subset)
                positive = 11 in retained and 15 in retained and (9 in retained or 10 in retained)
                count += positive
                if width >= 16:
                    deleted = tuple(sorted(set(range(1, 19)) - retained))
                    assert verified[deleted] == positive
        assert count == 3 * (1 << 14)
        result["subsets_forcing_equality"] = count
        result["subsets_without_forced_equality"] = (1 << 18) - count
        result["withdrawal_cases_confirmed"] = len(verified)

    result["elapsed_seconds"] = time.monotonic() - began
    result["finished"] = primary.utc()
    primary.save("row_support", result)
    print({name: row["forced_equalities"] for name, row in proofs.items()}, complete)


if __name__ == "__main__":
    run()
