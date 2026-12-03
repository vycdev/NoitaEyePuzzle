"""Generate evaluator-side certificates for finite-degree search caps."""

from collections import Counter
from itertools import combinations
from time import perf_counter

from fixed_degree_audit import check_counterkey
from reader_returns import GENERATED, RESULTS, chronological_image, digest, read, utc, write
from replay import product


def swaps(key, operations):
    rows = [list(action) for action in key]
    for label, x, y in operations:
        rows[label][x], rows[label][y] = rows[label][y], rows[label][x]
    return tuple(tuple(row) for row in rows)


def post_reveal(packet, answers, queries, negative):
    key = answers["key"]
    positive = [tuple(word) for word in packet["positive"]]
    negative = [tuple(word) for word in negative]
    unresolved = {i: tuple(packet["holdout"][i]) for i in queries}
    evidence = {}
    attempted = Counter()
    compatible = Counter()
    operators = [(label, x, y) for label in range(4) for x, y in combinations(range(11), 2)]

    def try_key(witness, operations):
        attempted[len(operations)] += 1
        if not all(chronological_image(word, witness) == 0 for word in positive):
            return
        if any(chronological_image(word, witness) == 0 for word in negative):
            return
        compatible[len(operations)] += 1
        for i, word in list(unresolved.items()):
            if chronological_image(word, witness) != 0:
                check_counterkey(positive, [*negative, word], witness)
                assert all(product(crib, witness)[0] == 0 for crib in positive)
                assert all(product(crib, witness)[0] != 0 for crib in (*negative, word))
                evidence[i] = operations
                del unresolved[i]

    try_key(key, ())
    for length in (1, 2):
        for operations in combinations(operators, length):
            if not unresolved:
                break
            try_key(swaps(key, operations), operations)
    return {"unknown_in_frozen_search": len(queries), "witnesses": evidence,
            "still_unknown": list(unresolved), "attempted": dict(attempted),
            "compatible": dict(compatible)}


def main():
    start = perf_counter()
    parent = GENERATED / "fixed_degree_full.json"
    rows = {}
    summary = {}
    for arm, cohort in read(parent).items():
        rows[arm] = []
        counts = Counter()
        for packet, outcomes, answers in zip(cohort["packets"], cohort["outcomes"], cohort["answers"]):
            queries = [i for i, row in enumerate(outcomes["conclusions"]) if row["conclusion"] == "UNKNOWN"]
            if not queries:
                continue
            negative = packet["negative"] if arm == "fresh_with_nonreturns" else ()
            row = post_reveal(packet, answers, queries, negative)
            row["seed"] = packet["seed"]
            rows[arm].append(row)
            counts["queries"] += len(queries)
            counts["unknown"] += len(row["still_unknown"])
            counts.update(f"swap_depth_{len(operations)}" for operations in row["witnesses"].values())
        summary[arm] = dict(counts)
    receipt = {"written_utc": utc(), "seconds": perf_counter() - start, "parent_sha256": digest(parent),
               "summary": summary, "rows": rows}
    write(RESULTS / "capped_countermodels.json", receipt)
    print(summary, flush=True)


if __name__ == "__main__":
    main()
