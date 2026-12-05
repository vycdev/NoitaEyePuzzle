"""Count and independently verify the Euler control orbit for the pinned chart."""

from collections import Counter
from fractions import Fraction
from itertools import chain, pairwise, permutations, product
from math import factorial, prod

from support import ANCHOR, OUT, ROOT, cpu, load, reference, save, sha
from packets import PROTECTED, no_doubles

CASES = tuple(product((61, 62), (0, 1, 2)))


def movable(word, frozen):
    prefix_end = max(0, frozen - 1)
    return word[:prefix_end], word[prefix_end:]


def edge_walks(word):
    successors = {}
    for a, b in pairwise(word):
        successors.setdefault(a, Counter())[b] += 1
    trace = [word[0]]

    def enumerate_from(a):
        if len(trace) == len(word):
            if a == word[-1]:
                yield tuple(trace)
            return
        edges = successors.get(a, {})
        for b in edges:
            if edges[b]:
                edges[b] -= 1
                trace.append(b)
                yield from enumerate_from(b)
                trace.pop()
                edges[b] += 1

    yield from enumerate_from(word[0])


def tree_determinant(matrix):
    """Compute an integer determinant by fraction-free elimination."""
    matrix = [row.copy() for row in matrix]
    sign, previous = 1, 1
    for i in range(len(matrix) - 1):
        pivot_row = next((j for j in range(i, len(matrix)) if matrix[j][i]), None)
        if pivot_row is None:
            return 0
        if pivot_row != i:
            matrix[pivot_row], matrix[i] = matrix[i], matrix[pivot_row]
            sign = -sign
        pivot = matrix[i][i]
        for j in range(i + 1, len(matrix)):
            for k in range(i + 1, len(matrix)):
                value = pivot * matrix[j][k] - matrix[j][i] * matrix[i][k]
                matrix[j][k], rem = divmod(value, previous)
                assert rem == 0
            matrix[j][i] = 0
        previous = pivot
    return sign * matrix[-1][-1] if matrix else 1


def support_count(word):
    outgoing = Counter(word[:-1])
    multiplicities = Counter(pairwise(word))
    root = word[-1]
    others = sorted(set(word) - {root})
    matrix = [[outgoing[a] * (a == b) - multiplicities[a, b] for b in others] for a in others]
    correction = prod(factorial(outgoing[a] - 1) for a in others) * factorial(outgoing[root])
    numerator = tree_determinant(matrix) * correction
    count, remainder = divmod(numerator, prod(map(factorial, multiplicities.values())))
    assert count > 0 and not remainder
    return count


def row_words(word, frozen):
    fixed, trail = movable(word, frozen)
    yield from ((*fixed, *rest) for rest in edge_walks(trail))


def qualify(deadline):
    checks = 0
    for width in range(1, 8):
        for word in product(range(3), repeat=width):
            if not no_doubles(word):
                continue
            original = Counter(pairwise(word))
            for frozen in range(width + 1):
                _, trail = movable(word, frozen)
                permutation_start = max(frozen, 1)
                expected = {
                    (*word[:permutation_start], *tail)
                    for tail in set(permutations(word[permutation_start:]))
                    if (tail[-1] if tail else word[-1]) == word[-1]
                    and Counter(pairwise((*word[:permutation_start], *tail))) == original
                }
                listed = list(row_words(word, frozen))
                assert len(listed) == len(expected) == support_count(trail)
                assert set(listed) == expected
                checks += 1
            if cpu() >= deadline:
                raise TimeoutError("qualification CPU cap")
    return checks


def compatible(offset, word, cutoff, phase, chart):
    certain = None
    profiles = []
    for i in range(phase, len(word) - 2, 3):
        if offset + i < cutoff:
            continue
        colors = tuple(chart[g] for g in word[i:i + 3])
        profiles.append(Counter(colors))
        if certain == -1 or len(set(colors)) == 3:
            continue
        if len(set(colors)) == 1:
            certain = -1
            continue
        doubled = next(c for c in colors if colors.count(c) == 2)
        if certain is not None and certain != doubled:
            certain = -1
        else:
            certain = 3 - sum(set(colors))

    viable = set()
    for entry in range(3):
        balance = [int(c == entry) for c in range(3)]
        for profile in profiles:
            balance = [balance[c] + 1 - profile[c] for c in range(3)]
            if sorted(balance) != [0, 0, 1]:
                break
        else:
            viable.add(balance.index(1))
    assert bool(viable) == (certain != -1)
    if certain not in (None, -1):
        assert viable == {certain}
    return bool(viable)


def audit(eye, chart, deadline):
    masks = Counter({63: 1})
    counts = []
    for panel_index, panel in enumerate(eye):
        offset = 0
        for line, word in enumerate(panel):
            fixed = min(len(word), max(0, PROTECTED - offset))
            _, tail = movable(word, fixed)
            expected = support_count(tail)
            if sum(item["words"] for item in counts) + expected > 150000 or cpu() >= deadline:
                raise TimeoutError("orbit enumeration cap")
            local = Counter()
            for variant in row_words(word, fixed):
                if cpu() >= deadline:
                    raise TimeoutError("orbit CPU cap")
                mask = sum(1 << bit for bit, (cutoff, phase) in enumerate(CASES)
                           if compatible(offset, variant, cutoff, phase, chart))
                local[mask] += 1
            assert sum(local.values()) == expected
            counts.append({"panel": panel_index, "row": line, "words": expected, "masks": local})
            combined = Counter()
            for mask, a in masks.items():
                for local_mask, b in local.items():
                    combined[mask & local_mask] += a * b
            masks = combined
            offset += len(word)
    total = sum(masks.values())
    assert total == prod(row["words"] for row in counts)
    compatible_counts = [sum(n for mask, n in masks.items() if mask & bits) for bits in (7, 56)]
    return {"rows": counts, "support": total, "masks": masks,
            "compatible_counts": dict(zip((61, 62), compatible_counts, strict=True)),
            "compatibility_fractions": {c: str(Fraction(n, total))
                                        for c, n in zip((61, 62), compatible_counts, strict=True)}}


def main():
    start = cpu()
    ready = load(OUT / "eye_replay.json")
    path = ROOT / "results/work/W392/accepted_upper.json"
    assert sha(path) == ready["witness_sha256"]
    chart = {int(g): c for g, c in load(path)["chart"].items()}
    assert chart[ANCHOR] == 0
    eye, physical, _ = reference()
    assert eye == physical
    result = {"witness_sha256": sha(path)}
    try:
        deadline = start + 30
        result["tiny_checks"] = qualify(deadline)
        result.update(status="complete", **audit(eye, chart, deadline))
    except TimeoutError as error:
        result.update(status="UNKNOWN", reason=str(error))
    result["cpu_seconds"] = cpu() - start
    save(OUT / "euler_orbit.json", result)
    print({k: v for k, v in result.items() if k not in ("rows", "masks")}, flush=True)


if __name__ == "__main__":
    main()
