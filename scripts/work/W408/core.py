"""Independent scoring and replay for the fixed numeric prime-field chart."""

from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
WORK = ROOT / "generated/work_W408"
RESULTS = ROOT / "results/work/W408"
sys.path.insert(0, str(ROOT / "scripts"))
from projective_coordinate_probe import apply as matrix_action, three_point_action


def chart(q, index):
    if index < q * (q - 1):
        a, b = divmod(index, q)
        return tuple(((a + 1) * x + b) % q for x in range(q)) + (q,)
    t, b = divmod(index - q * (q - 1), q)
    h, k = divmod(t, q - 1)
    return tuple(q if x == h else (b + (k + 1) * pow((x - h) % q, -1, q)) % q
                 for x in range(q)) + (b,)


def validated_pairs(q, pairs):
    pairs = tuple(sorted(tuple(edge) for edge in pairs))
    if any(not (0 <= x < q and 0 <= y < q) for x, y in pairs):
        raise ValueError("pair outside the finite field")
    if len({x for x, _ in pairs}) != len(pairs) or len({y for _, y in pairs}) != len(pairs):
        raise ValueError("expected a partial injection")
    return pairs


def native(q, batch, rank_only=False):
    records = [f"{q} {len(batch)} {int(rank_only)}"]
    for pairs in batch:
        pairs = validated_pairs(q, pairs)
        records.append(" ".join([str(len(pairs))] + [str(v) for edge in pairs for v in edge]))
    result = subprocess.run([WORK / "menu"], input="\n".join(records) + "\n",
                            capture_output=True, check=True, text=True)
    keys = ["rank"] if rank_only else ["observed", "permutation_ceiling", "complete_ceiling", "rank"]
    output = []
    for line in result.stdout.splitlines():
        values = list(map(int, line.split()))
        assert len(values) == 6 * len(keys)
        fields = {}
        index = 0
        for name in ("affine", "projective"):
            fields[name] = {}
            for key in keys:
                value, chart_index, ties = values[index:index + 3]
                fields[name][key] = {"value": value, "chart": chart_index, "ties": ties}
                index += 3
        output.append(fields)
    assert len(output) == len(batch)
    return output


def vote_max(counts, arity, exposure, field_menu):
    if exposure < arity:
        return exposure, field_menu[exposure]
    highest = max(counts.values())
    agreements = next(n for n in range(arity, exposure + 1) if comb(n, arity) == highest)
    return agreements, sum(v == highest for v in counts.values())


def interpolation_prefixes(q, pairs):
    """Interpolate through pairs/triples and count equal charts by their votes."""
    affine, projective = Counter(), Counter()
    field = tuple(range(q + 1))
    yield (0, q * (q - 1)), (0, q * (q * q - 1))
    for i, (x, y) in enumerate(pairs):
        for u, v in pairs[:i]:
            a = (y - v) * pow((x - u) % q, -1, q) % q
            affine[a, (y - a * x) % q] += 1
        for f, g in combinations(pairs[:i], 2):
            matrix = three_point_action((f, g, (x, y)), field, q)
            assert all(matrix_action(matrix, u, q) == v for u, v in (f, g, (x, y)))
            projective[matrix] += 1
        yield (vote_max(affine, 2, i + 1, (q * (q - 1), q - 1)),
               vote_max(projective, 3, i + 1, (q * (q * q - 1), q * (q - 1), q - 1)))


def interpolation(q, pairs):
    return list(interpolation_prefixes(q, pairs))[-1]


def complete(q, perm):
    return len(set(perm)) == q and len({(x + y) % q for x, y in enumerate(perm)}) == q


def permutation_ceiling_witness(q, pairs, map_):
    fixed = dict(pairs)
    free_outputs = set(range(q)) - set(fixed.values())
    matches = {x: map_[x] for x in range(q) if x not in fixed and map_[x] in free_outputs}
    fixed.update(matches)
    fixed.update(zip(sorted(set(range(q)) - fixed.keys()), sorted(free_outputs - set(matches.values()))))
    return tuple(fixed[x] for x in range(q))


def test_score_witnesses(q, pairs, scores):
    """Read and replay each selected chart or completion independently."""
    seen_sums = {(x + y) % q for x, y in pairs}
    seen_inputs = {x for x, _ in pairs}
    seen_outputs = {y for _, y in pairs}
    for row in scores.values():
        obs = row["observed"]
        map_ = chart(q, obs["chart"])
        assert sum(map_[x] == y for x, y in pairs) == obs["value"]
        ceiling = row["permutation_ceiling"]
        map_ = chart(q, ceiling["chart"])
        perm = permutation_ceiling_witness(q, pairs, map_)
        assert sorted(perm) == list(range(q))
        assert all(perm[x] == y for x, y in pairs)
        assert sum(y == map_[x] for x, y in enumerate(perm)) == ceiling["value"]
        complete_ceiling = row["complete_ceiling"]
        map_ = chart(q, complete_ceiling["chart"])
        new_sums = {(x + map_[x]) % q for x in range(q)
                    if x not in seen_inputs and map_[x] != q and map_[x] not in seen_outputs}
        bound = sum(map_[x] == y for x, y in pairs) + len(new_sums - seen_sums)
        assert complete_ceiling["value"] == (bound if len(seen_sums) == len(pairs) else -1)


def partial_residual(q, pairs, map_):
    """Construct the least-star-cost residual by retaining cycles and joining paths."""
    residual = {map_[x]: y for x, y in pairs}
    residual[map_[q]] = q
    ends = []
    for head in sorted(residual.keys() - set(residual.values())):
        tail = head
        while tail in residual:
            tail = residual[tail]
        ends.append((head, tail))
    if ends:
        for (_, tail), (next_head, _) in zip(ends, ends[1:] + ends[:1]):
            residual[tail] = next_head
    return tuple(residual.get(x, x) for x in range(q + 1))


def star_decomposition(q, residual):
    """Reduce by left swaps, decreasing the star distance by one at each step."""
    current = list(residual)
    original = list(range(q + 1))
    swaps = []
    while current != original:
        if current[q] == q:
            a = next(x for x in range(q) if current[x] != x)
        else:
            a = current.index(q)
        i, j = current.index(a), current.index(q)
        current[i], current[j] = current[j], current[i]
        swaps.append(a)
    return swaps


def inversion_word(q, map_, stars):
    """Convert a left-star representation into finite affine/inversion factors."""
    projective = tuple(map_)
    remaining = list(stars)
    outer = []
    while remaining:
        a = remaining.pop()
        outer.append(a)

        def projective_inversion(x):
            if x == q:
                return a
            if x == a:
                return q
            return (a + pow((x - a) % q, -1, q)) % q

        projective = tuple(projective_inversion(x) for x in projective)
        remaining = [a if x == a else projective_inversion(x) for x in remaining]
    assert projective[q] == q
    a, b = (projective[1] - projective[0]) % q, projective[0]
    assert a and all(projective[x] == (a * x + b) % q for x in range(q))
    return {"affine": [a, b], "outer_inversions": outer}


def replay_word(q, word):
    a, b = word["affine"]
    values = [(a * x + b) % q for x in range(q)]
    for center in reversed(word["outer_inversions"]):
        values = [(center + pow((x - center) % q, q - 2, q)) % q for x in values]
    return tuple(values)


def replay_rank(q, pairs, result):
    map_ = chart(q, result["chart"])
    residual = partial_residual(q, pairs, map_)
    assert sorted(residual) == list(range(q + 1))
    perm = tuple(residual[map_[x]] for x in range(q))
    assert sorted(perm) == list(range(q)) and all(perm[x] == y for x, y in pairs)
    swaps = star_decomposition(q, residual)
    assert len(swaps) == result["value"]
    word = inversion_word(q, map_, swaps)
    assert replay_word(q, word) == perm
    return {"completion": perm, "stars": swaps, "finite_word": word}
