"""Call and qualify the exact small-coordinate slice solver."""

from itertools import product
import subprocess

from classify import GENERATED


def native(clauses, prime, sample, seconds):
    payload = [f"{prime} {len(sample)} {len(clauses)}", " ".join(map(str, sample))]
    for row in clauses:
        payload.append(" ".join([str(len(row)), *(f"{v} {c}" for v, c in row)]))
    result = subprocess.run([str(GENERATED / "slices"), str(seconds)], text=True,
                            input="\n".join(payload) + "\n", capture_output=True, check=True)
    summary, *records = result.stdout.splitlines()
    status, supports, nodes, cpu = summary.split()
    answer = list(map(int, records[0].split())) if records else None
    if answer is not None:
        assert len(answer) == len(sample)
    return answer, {"status": status, "supports": int(supports), "nodes": int(nodes),
                    "native_cpu": float(cpu), "changed_parameters": None if answer is None else
                    sum(x != y for x, y in zip(answer, sample))}


def qualify():
    from random import Random

    rng = Random(422203)
    n = 0
    for p in (3, 5):
        cases = [([((0, 1),), ((1, 1),), ((2, 1),)], [0, 0, 0]),
                 ([((0, 1), (1, 1))], [1, 0, 0]),
                 ([((0, 1),), ((1, 1),), ((2, 1),), ((3, 1),)], [0, 0, 0, 0])]
        for trial in range(40):
            width = 3 + trial % 2
            rows = []
            for _ in range(4 + trial % 6):
                values = [rng.randrange(p) for _ in range(width)]
                rows.append(tuple((i, c) for i, c in enumerate(values) if c))
            cases.append((rows, [rng.randrange(p) for _ in range(width)]))
        for clauses, center in cases:
            solutions = {x for x in product(range(p), repeat=len(center))
                         if sum(a != b for a, b in zip(center, x)) <= 3
                         and all(sum(x[v] * c for v, c in row) % p for row in clauses)}
            actual, details = native(clauses, p, center, 2)
            assert bool(solutions) == (actual is not None)
            if actual is not None:
                assert tuple(actual) in solutions
            else:
                assert details["status"] == "SLICE_MENU_MISS"
            n += 1
    return n
