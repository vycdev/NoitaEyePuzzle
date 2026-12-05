"""Exact edit distances of the fixed one-change near misses."""

import json
import random
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, permutations
from time import perf_counter

from replay import equality_matrix, physical_input
from screen import OUT, PANELS, dump


def make_options(template, alphabet, neighbors, known=None):
    if known is None:
        known = {}
    reserved = set(known.values())
    shape_labels = set(template)
    options = {
        x: {known[x]} if x in known else set(alphabet) - reserved
        for x in shape_labels
    }
    options[template[0]].discard(neighbors[0])
    options[template[-1]].discard(neighbors[1])
    if not all(options.values()):
        return None
    free = shape_labels - known.keys()
    assert all(len(options[x]) >= len(free) for x in free)
    return options


def subset_optimum(template, observed, options):
    width = len(template)
    allowed = [i for i in range(width) if observed[i] in options[template[i]]]
    incompatible = {i: set() for i in allowed}
    for i, j in combinations(allowed, 2):
        if (template[i] == template[j]) != (observed[i] == observed[j]):
            incompatible[i].add(j)
            incompatible[j].add(i)
    for count in range(len(allowed), -1, -1):
        for selected in combinations(allowed, count):
            kept = set(selected)
            if all(not incompatible[i] & kept for i in selected):
                return count
    raise AssertionError("an empty subset must be compatible")


def matching_optimum(template, observed, options):
    """Solve positive-weight assignment separately on each connected subgraph."""
    weights = defaultdict(Counter)
    sharing = defaultdict(set)
    for x, y in zip(template, observed):
        if y in options[x]:
            weights[x][y] += 1
            sharing[y].add(x)
    left = set(weights)
    total = 0
    while left:
        component = {left.pop()}
        frontier = component
        while frontier:
            following = {
                x for row in frontier for y in weights[row] for x in sharing[y] if x in left
            }
            left.difference_update(following)
            component |= following
            frontier = following
        order = sorted(component, key=lambda x: (len(weights[x]), x))

        @lru_cache(maxsize=None)
        def best(row, claimed):
            if row == len(order):
                return 0
            answer = best(row + 1, claimed)
            for y, gain in weights[order[row]].items():
                if y not in claimed:
                    answer = max(answer, gain + best(row + 1, claimed | {y}))
            return answer

        total += best(0, frozenset())
    return total


def exact(template, observed, alphabet, neighbors, known=None):
    options = make_options(template, alphabet, neighbors, known)
    if options is None:
        return None
    keep = subset_optimum(template, observed, options)
    assert keep == matching_optimum(template, observed, options)
    return len(template) - keep


def brute(template, observed, alphabet, neighbors, known):
    names = sorted(set(template))
    answer = None
    for target in permutations(alphabet, len(names)):
        assignment = dict(zip(names, target))
        if any(assignment[x] != known[x] if x in known else assignment[x] in known.values() for x in names):
            continue
        alternate = tuple(assignment[x] for x in template)
        if alternate[0] == neighbors[0] or alternate[-1] == neighbors[1]:
            continue
        difference = sum(x != y for x, y in zip(alternate, observed))
        answer = difference if answer is None else min(answer, difference)
    return answer


def toy_audit():
    rng = random.Random(36601000)
    alphabet = tuple(range(8))
    count = 0
    engine = Counter()
    for _ in range(160):
        distinct = rng.randint(2, 3)
        temple = list(range(distinct))
        while len(temple) < 7:
            temple.append(rng.choice([x for x in range(distinct) if x != temple[-1]]))
        observed = tuple(rng.choices(alphabet, k=len(temple)))
        neighbors = tuple(rng.choices(alphabet, k=2))
        inputs = rng.sample(alphabet, distinct)
        outputs = rng.sample(alphabet, distinct)
        first_hop = dict(zip(inputs, outputs))
        for known in ({}, first_hop):
            answer = exact(temple, observed, alphabet, neighbors, known)
            assert answer == brute(temple, observed, alphabet, neighbors, known)
            engine[str(answer)] += 1
            count += 1
    return {"toy_systems": count, "distance_histogram": dict(engine)}


def analyze(body, start, width):
    tiles = [body[start + i * width:start + (i + 1) * width] for i in range(3)]
    result = []
    for i, j in combinations(range(3), 2):
        a, b = tiles[i], tiles[j]
        if width - len(set(a)) < 3 or equality_matrix(a) != equality_matrix(b):
            continue
        changed = 3 - i - j
        c = tiles[changed]
        lo = start + changed * width
        hi = lo + width
        neighbors = body[lo - 1], body[hi] if hi < len(body) else None
        row = {
            "fixed_tiles": [i + 1, j + 1], "repeated_ties": width - len(set(a)),
            "changed_tile": changed + 1,
            "shape_edits": exact(a, c, range(83), neighbors),
        }
        if j == i + 1:
            if changed == 0:
                a, b = b, a
            first_hop = dict(zip(a, b))
            row["conditioned_edits"] = exact(b, c, range(83), neighbors, first_hop)
            row["conditioned_held"] = len(set(b) & set(a))
        result.append(row)
    return result


def group_runs(rows, body_by_name):
    runs = defaultdict(list)
    for row in rows:
        key = row["panel"], row["width"], tuple(row["fixed_tiles"])
        runs[key].append(row["start"])
    output = []
    for (panel, width, (a, b)), starts in sorted(runs.items()):
        groups = []
        for start in sorted(starts):
            if groups and groups[-1][-1] + 1 == start:
                groups[-1].append(start)
            else:
                groups.append([start])
        for group in groups:
            body = body_by_name[panel]
            i, j = group[0] + (a - 1) * width, group[0] + (b - 1) * width
            length = group[-1] - group[0] + width
            left, right = body[i:i + length], body[j:j + length]
            witness = next((
                [i + x, i + y, j + x, j + y, left[x], left[y], right[x], right[y]]
                for x, y in combinations(range(length), 2)
                if (left[x] == left[y]) != (right[x] == right[y])
            ), None)
            assert (witness is None) == (equality_matrix(left) == equality_matrix(right))
            output.append({
                "panel": panel, "width": width, "fixed_tiles": [a, b], "starts": group,
                "occupied": [[i, i + length], [j, j + length]], "union_map": witness is None,
                "first_conflict": witness,
            })
    return output


def main():
    before = perf_counter()
    fixed = json.loads((OUT / "one_change.json").read_text())["eye_rows"]
    bodies, _ = physical_input()
    by_name = dict(zip(PANELS, bodies))
    rows = []
    for shortlist in fixed:
        p, w, start = (shortlist[k] for k in ("panel", "width", "start"))
        for candidate in analyze(by_name[p], start, w):
            rows.append({"panel": p, "start": start, "width": w, **candidate})
    result = {
        "sites": len(fixed), "pairs": rows, "groups": group_runs(rows, by_name), "tiny": toy_audit(),
        "seconds": perf_counter() - before,
    }
    dump("near_misses.json", result)
    print(result["groups"])
    print("minimum shape edits", min(row["shape_edits"] for row in rows))
    print("elapsed seconds", result["seconds"])


if __name__ == "__main__":
    main()
