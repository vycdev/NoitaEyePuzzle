"""Optimize local shuffles under both block and ciphertext histogram constraints."""

import json
import sys
from collections import Counter
from itertools import permutations, product
from time import perf_counter, process_time

import followups
import gate


PREFIX = 30
NODE_CAP = 250_000
CPU_CAP = 2


def block_options(row, parity, prefix, require_no_doubles):
    tail = row[prefix + parity::2]
    target = Counter(tail)
    ranks = tuple(sorted(target))
    index = {rank: i for i, rank in enumerate(ranks)}
    blocks = []
    for front in range(prefix // 10 * 10, len(row), 10):
        positions = tuple(range(max(front, prefix) + parity, min(front + 10, len(row)), 2))
        original = tuple(row[i] for i in positions)
        plaintext = tuple((rank - i) % 83 for rank, i in zip(original, positions))
        forbidden = [{row[k] for k in (i - 1, i + 1) if 0 <= k < len(row)} for i in positions]
        options = []
        for perm in set(permutations(plaintext)):
            emitted = tuple((rank + i) % 83 for rank, i in zip(perm, positions))
            counts = Counter(emitted)
            if counts - target or (require_no_doubles and any(rank in bad for rank, bad in zip(emitted, forbidden))):
                continue
            changed = sum(a != b for a, b in zip(original, emitted))
            options.append((changed, emitted, tuple((index[rank], n) for rank, n in counts.items())))
        assert options
        blocks.append((front, positions, sorted(options, key=lambda x: (-x[0], x[1]))))
    blocks.sort(key=lambda block: (len(block[2]), block[0]))
    return blocks, [target[rank] for rank in ranks]


def optimize(row, parity, prefix=PREFIX, require_no_doubles=True):
    start = process_time()
    blocks, target = block_options(row, parity, prefix, require_no_doubles)
    count = len(blocks)
    upper_score = [0] * (count + 1)
    low = [[0] * len(target) for _ in range(count + 1)]
    high = [[0] * len(target) for _ in range(count + 1)]
    for depth in reversed(range(count)):
        options = blocks[depth][2]
        upper_score[depth] = upper_score[depth + 1] + options[0][0]
        vectors = [dict(option[2]) for option in options]
        for rank in range(len(target)):
            counts = [vector.get(rank, 0) for vector in vectors]
            low[depth][rank] = low[depth + 1][rank] + min(counts)
            high[depth][rank] = high[depth + 1][rank] + max(counts)

    best = -1
    best_choices = []
    partial = []
    remaining = target.copy()
    nodes = 0

    def visit(depth, changes):
        nonlocal best, best_choices, nodes
        nodes += 1
        if nodes >= NODE_CAP or nodes % 128 == 0 and process_time() - start >= CPU_CAP:
            raise TimeoutError
        if changes + upper_score[depth] <= best:
            return
        if any(need < min_count or need > max_count
               for need, min_count, max_count in zip(remaining, low[depth], high[depth])):
            return
        if depth == count:
            best = changes
            best_choices = partial.copy()
            return
        for gain, emitted, requirements in blocks[depth][2]:
            if changes + gain + upper_score[depth + 1] <= best:
                break
            if any(remaining[rank] < need for rank, need in requirements):
                continue
            for rank, need in requirements:
                remaining[rank] -= need
            partial.append(emitted)
            visit(depth + 1, changes + gain)
            partial.pop()
            for rank, need in requirements:
                remaining[rank] += need

    try:
        visit(0, 0)
        if process_time() - start >= CPU_CAP:
            raise TimeoutError
    except TimeoutError:
        return row.copy(), {"cap": True, "nodes": nodes, "cpu_seconds": process_time() - start}
    assert best >= 0
    changed = row.copy()
    for (_, positions, _), emitted in zip(blocks, best_choices):
        for i, rank in zip(positions, emitted):
            changed[i] = rank
    assert sum(a != b for a, b in zip(row, changed)) == best
    return changed, {"cap": False, "nodes": nodes, "maximum": best, "cpu_seconds": process_time() - start}


def brute_rail(row, parity, prefix=PREFIX, require_no_doubles=True):
    positions = []
    for front in range(0, len(row), 10):
        positions.append([i for i in range(front + parity, min(front + 10, len(row)), 2) if i >= prefix])
    decoded_blocks = [[(row[i] - i) % 83 for i in indices] for indices in positions]
    best = 0
    for parts in product(*(set(permutations(decoded)) for decoded in decoded_blocks)):
        candidate = row.copy()
        for indices, layout in zip(positions, parts):
            for i, rank in zip(indices, layout):
                candidate[i] = (rank + i) % 83
        if Counter(candidate[parity::2]) == Counter(row[parity::2]) and (not require_no_doubles or gate.no_doubles(candidate)):
            best = max(best, sum(x != y for x, y in zip(row, candidate)))
    return best


def verify_body(original, candidate, prefix=PREFIX, require_no_doubles=True):
    assert len(original) == len(candidate) and original[:prefix] == candidate[:prefix]
    assert not require_no_doubles or gate.no_doubles(candidate)
    changes = []
    for parity in (0, 1):
        assert Counter(original[parity::2]) == Counter(candidate[parity::2])
        for front in range(0, len(original), 10):
            indices = range(front + parity, min(front + 10, len(original)), 2)
            assert sorted((original[i] - i) % 83 for i in indices) == sorted((candidate[i] - i) % 83 for i in indices)
        changes.append(sum(x != y for x, y in zip(original[prefix + parity::2], candidate[prefix + parity::2])))
    return changes


def perturb(original):
    candidates = []
    for starting_rail in (0, 1):
        first, first_info = optimize(original, starting_rail)
        second, second_info = optimize(first, 1 - starting_rail)
        changes = verify_body(original, second)
        candidates.append((sum(changes), second, changes, [first_info, second_info]))
    winner = max(range(2), key=lambda direction: candidates[direction][0])
    _, row, changes, _ = candidates[winner]
    return row, {"first_rail": winner, "changes_by_rail": changes,
                 "searches": [candidate[3] for candidate in candidates]}


def run():
    start = perf_counter()
    freeze, model, _ = gate.check_freeze()
    known = followups.load_known()
    natural = json.loads((followups.PATH / "natural_parents.json").read_bytes())
    preflight = []
    for case in known:
        for length, parity in product((31, 34, 37, 40, 44, 49), (0, 1)):
            tiny = case["ciphertext"][0][:length]
            alternative, info = optimize(tiny, parity)
            assert not info["cap"] and info["maximum"] == brute_rail(tiny, parity)
            verify_body(tiny, alternative)
            preflight.append({"length": length, "parity": parity, "maximum": info["maximum"]})
    selected = known + [case for case in natural if case["case"] == 1]
    cases = []
    for parent in selected:
        label = f"joint_{parent['id']}"
        if "failure" in parent:
            cases.append({"label": label, "failure": "Missing parent"})
            continue
        original = parent["ciphertext"]
        rows, checks = map(list, zip(*(perturb(row) for row in original)))
        changes = sum(sum(info["changes_by_rail"]) for info in checks)
        capped = sum(result["cap"] for info in checks for run in info["searches"] for result in run)
        qualifies_changes = all(gate.enough_changes(before, after) for before, after in zip(original, rows))
        entry = {"label": label, "changes": changes, "capped_rails": capped, "quarter_change": qualifies_changes,
                 "language": parent["language"], "body_searches": checks}
        if changes and not capped:
            distance = followups.distance_summary(rows, parent["plaintext"])
            result = followups.score(label, rows, parent["plaintext"], freeze, model)
            entry.update({"distances": distance, **result})
        cases.append(entry)
        print(f"Joint histograms {label}: {changes} changed, {capped} caps.", flush=True)
    incompatible = sum(case.get("status") == "selected" and case["distances"]["minimum"] > 0 for case in cases)
    gate.write(gate.RESULT / "joint_histograms.json", {"utc": gate.now(), "cases": cases, "tiny_checks": preflight,
                                                      "selected_incompatible": incompatible,
                                                      "wall_seconds": perf_counter() - start})


def upper_bound():
    start = perf_counter()
    prefix = gate.PREFIX
    gate.check_freeze()
    known = followups.load_known()
    natural = json.loads((followups.PATH / "natural_parents.json").read_bytes())
    preflight = []
    for case in known:
        for length, parity in product((31, 34, 37, 40, 44, 49), (0, 1)):
            row = case["ciphertext"][0][:length]
            alternative, info = optimize(row, parity, prefix, require_no_doubles=False)
            assert not info["cap"] and info["maximum"] == brute_rail(row, parity, prefix, require_no_doubles=False)
            verify_body(row, alternative, prefix, require_no_doubles=False)
            preflight.append({"length": length, "parity": parity, "maximum": info["maximum"]})
    cases = []
    for parent in known + [case for case in natural if case["case"] == 1]:
        if "failure" in parent:
            cases.append({"id": parent["id"], "failure": "Missing parent"})
            continue
        rails = []
        for body, row in enumerate(parent["ciphertext"]):
            for parity in (0, 1):
                candidate, info = optimize(row, parity, prefix, require_no_doubles=False)
                changes = verify_body(row, candidate, prefix, require_no_doubles=False)
                needed = (len(row[prefix + parity::2]) + 3) // 4
                assert info["cap"] or changes[parity] == info["maximum"]
                rules_out = not info["cap"] and info["maximum"] < needed
                rails.append({"body": body, "parity": parity, "minimum_required": needed,
                              "rules_out_quarter_change": rules_out, **info})
        cases.append({"id": parent["id"], "rails": rails,
                      "obstructed_rails": sum(rail["rules_out_quarter_change"] for rail in rails)})
    obstructed = sum(case.get("obstructed_rails", 0) > 0 for case in cases)
    gate.write(gate.RESULT / "joint_histograms_bound.json", {
        "utc": gate.now(), "prefix": prefix, "cases": cases, "tiny_checks": preflight,
        "parents_obstructed": obstructed, "qualified": obstructed >= 10, "wall_seconds": perf_counter() - start,
    })
    print(f"Quarter-shuffle obstructed in {obstructed} of 12 parents.", flush=True)


if __name__ == "__main__":
    stage = sys.argv[1] if len(sys.argv) > 1 else "search"
    {"search": run, "upper-bound": upper_bound}[stage]()
