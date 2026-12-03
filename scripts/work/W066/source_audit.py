"""Verify the list transcriptions and clock conventions on Hitt's public samples."""

import itertools
import re
import time
from collections import defaultdict, deque

from pypdf import PdfReader

import replay
from screen import GENERATED, PRINTED, RESULTS, pin, write_json

Q = 26
METHODS = ("post-emission", "pre-emission", "absolute")
MEMO_GROUPS = ((3,), (5, 7), (9, 11), (13, 15), (17, 19), (21,), (23, 25))


def compact(row):
    return "".join(row.split())


def letter(symbol):
    return "A" <= symbol <= "Z"


def historical_inputs():
    notes_path, memo_path = [GENERATED / f"hitt{number}.pdf" for number in (2, 3)]
    notes, memo = PdfReader(notes_path), PdfReader(memo_path)
    gear_page = notes.pages[11].extract_text()
    result_page = notes.pages[12].extract_text().splitlines()
    memo_page = memo.pages[3].extract_text()
    notes_numbers = re.search(r"whole series is\s*([0-9, ]+),?\nmaking", gear_page)[1]
    memo_numbers = re.search(r"KEY A TO O, SHIFT ([0-9\s-]+)\n[A-Z]", memo_page)[1]
    numbers = [tuple(map(int, re.findall(r"\d+", s))) for s in (notes_numbers, memo_numbers)]
    assert numbers == list(PRINTED.values())
    assert tuple(map(int, result_page[1].split())) == PRINTED["1929-17"]
    ring = re.search(r"(?m)^\s*(KXIB[A-Z?]+)$", gear_page)[1][:Q].replace("?", "U")
    assert len(set(ring)) == Q
    pair_rows = [compact(row) for row in result_page[2:18]]
    notes_rows = list(zip(pair_rows[::2], pair_rows[1::2]))
    assert [len(c) for c, _ in notes_rows] == [17] * 7 + [16]
    assert all(len(c) == len(p) for c, p in notes_rows)
    lines = memo_page.splitlines()
    memo_rows = [
        ("".join(compact(lines[i]) for i in group),
         "".join(compact(lines[i + 1]) for i in group))
        for group in MEMO_GROUPS
    ]
    assert list(map(lambda pair: len(pair[0]), memo_rows)) == [60, 80, 85, 75, 79, 60, 70]
    assert all(len(c) == len(p) and all(map(letter, c)) for c, p in memo_rows)
    return ring, notes_rows, memo_rows, [pin(notes_path), pin(memo_path)]


def displacement(steps, method, t, phase=0):
    if method == "absolute":
        return steps[(t + phase) % len(steps)]
    return replay.prefix(steps, t + (method == "pre-emission"), phase)


def iterative_shifts(steps, method, length, phase=0):
    shift = 0
    for t in range(length):
        step = steps[(t + phase) % len(steps)]
        if method == "pre-emission":
            shift += step
        yield (step if method == "absolute" else shift) % Q
        if method == "post-emission":
            shift += step


def notes_check(ring, rows):
    observed = "".join(c for c, _ in rows)
    known = "".join(p for _, p in rows)
    output = []
    for bias, method, sign in itertools.product((0, 3, 4), METHODS, (1, -1)):
        if bias and method == "absolute":
            continue
        schedule = tuple(x + bias for x in PRINTED["1929-17"])
        constraints = [(t, p, (ring.index(c) - sign * displacement(schedule, method, t)) % Q)
                       for t, (c, p) in enumerate(zip(observed, known)) if letter(p)]
        first_row = [(p, rank) for t, p, rank in constraints if t < len(rows[0][0])]
        first_map = dict(first_row)
        first_valid = (len(set(first_row)) == len(first_map) == len(set(first_map.values())))
        pairs = {(p, rank) for _, p, rank in constraints}
        total_valid = len(pairs) == len({p for p, _ in pairs}) == len({r for _, r in pairs})
        compared, match = 0, 0
        for t, shift in enumerate(iterative_shifts(schedule, method, len(known))):
            p = known[t]
            if t >= 17 and p in first_map:
                compared += 1
                match += ring[(first_map[p] + sign * shift) % Q] == observed[t]
        output.append({
            "bias": bias, "method": method, "sign": sign, "known_letter_pairs": len(constraints),
            "first_row_injective_consistency": first_valid, "all_pairs_injective_consistency": total_valid,
            "held_out_comparable": compared, "held_out_replayed": match,
            "qualified": first_valid and total_valid and compared >= 60 and match == compared,
        })
    return output


def constraints_for(samples, method, iterative=False, phase=0):
    schedule = PRINTED["1930-23"]
    equations = []
    for c, p in samples:
        shifts = (iterative_shifts(schedule, method, len(c), phase) if iterative else
                  (displacement(schedule, method, t, phase) % Q for t in range(len(c))))
        equations.extend((("plain", pp), ("cipher", cc), d) for cc, pp, d
                         in zip(c, p, shifts) if letter(pp))
    return equations


def graph_coordinates(equations):
    edges = defaultdict(list)
    for a, b, delta in equations:
        edges[a].append((b, delta))
        edges[b].append((a, -delta))
    assigned = {}
    for root in edges:
        if root in assigned:
            continue
        assigned[root] = root, 0
        queue = deque([root])
        seen = set()
        while queue:
            a = queue.popleft()
            _, x = assigned[a]
            side_and_rank = a[0], x
            if side_and_rank in seen:
                return None
            seen.add(side_and_rank)
            for b, delta in edges[a]:
                required = root, (x + delta) % Q
                if b in assigned:
                    if assigned[b] != required:
                        return None
                else:
                    assigned[b] = required
                    queue.append(b)
    return assigned


def independent_equations(equations):
    """Check all equations using component merges and explicit rank translations."""
    partitions = {node: {node: 0} for a, b, _ in equations for node in (a, b)}
    for a, b, delta in equations:
        left, right = partitions[a], partitions[b]
        correction = (left[a] + delta - right[b]) % Q
        if left is right:
            if correction:
                return False
            continue
        combined = {**left, **{node: (x + correction) % Q for node, x in right.items()}}
        if len(set((side, x) for (side, _), x in combined.items())) != len(combined):
            return False
        for node in combined:
            partitions[node] = combined
    return True


def memo_check(samples):
    output = []
    for method in METHODS:
        train = constraints_for(samples[:3], method)
        holdout = constraints_for(samples[3:], method, iterative=True)
        assignment = graph_coordinates(train)
        comparable, matches = 0, 0
        if assignment is not None:
            for a, b, delta in holdout:
                if a in assignment and b in assignment and assignment[a][0] == assignment[b][0]:
                    comparable += 1
                    matches += (assignment[b][1] - assignment[a][1]) % Q == delta
        full = independent_equations(constraints_for(samples, method, iterative=True))
        output.append({
            "method": method, "train_pairs": len(train), "holdout_pairs": len(holdout),
            "training_consistent": assignment is not None, "all_pairs_consistent": full,
            "held_out_comparable": comparable, "held_out_replayed": matches,
            "qualified": full and comparable == matches and 100 * comparable >= 95 * len(holdout),
        })
    return output


def exact_notes_conflicts(ring, samples):
    observed = "".join(c for c, _ in samples)
    known = "".join(p for _, p in samples)
    steps = PRINTED["1929-17"]
    by_letter, by_rank = defaultdict(list), defaultdict(list)
    for t, (c, p, shift) in enumerate(zip(observed, known, iterative_shifts(steps, "post-emission", len(known)))):
        if letter(p):
            rank = (ring.index(c) + shift) % Q
            row = {"cell_zero_based": t, "printed_letter": p, "cipher_letter": c, "rank": rank}
            by_letter[p].append(row)
            by_rank[rank].append(row)
    return {
        "same_letter_different_rank": [
            rows for rows in by_letter.values() if len({r["rank"] for r in rows}) > 1
        ],
        "different_letters_same_rank": [
            rows for rows in by_rank.values() if len({r["printed_letter"] for r in rows}) > 1
        ],
    }


def memo_phase_check(samples):
    output = []
    for sample_index, sample in enumerate(samples, 1):
        survivors = []
        for method, phase in itertools.product(("post-emission", "absolute"), range(23)):
            equations = constraints_for([sample], method, phase=phase)
            independently = constraints_for([sample], method, iterative=True, phase=phase)
            consistent = graph_coordinates(equations) is not None
            assert consistent == independent_equations(independently)
            if consistent:
                survivors.append([method, phase])
        output.append({"example": sample_index, "settings": 46, "compatible": survivors})
    return output


def memo_compatible_subset(samples):
    examples = (3, 5, 6, 7)
    sample_training = [samples[i - 1] for i in examples]
    method = "post-emission"
    assignment = graph_coordinates(constraints_for(sample_training, method))
    consistent = independent_equations(constraints_for(sample_training, method, iterative=True))
    assert consistent == (assignment is not None)
    result = {"selected_examples": examples, "common_chart_consistency": consistent}
    if assignment is None:
        return result
    result["component_sizes"] = sorted([
        sum(root == chosen_root for root, _ in assignment.values())
        for chosen_root in {root for root, _ in assignment.values()}
    ], reverse=True)
    a, o = assignment.get(("plain", "A")), assignment.get(("cipher", "O"))
    result["printed_a_to_o_alignment"] = a == o if a and o and a[0] == o[0] else None
    checks = []
    steps = PRINTED["1930-23"]
    for i in (1, 2, 4):
        c, p = samples[i - 1]
        comparable, known = 0, 0
        disagreements = []
        for t, (cc, pp, d) in enumerate(zip(c, p, iterative_shifts(steps, method, len(c)))):
            if not letter(pp):
                continue
            known += 1
            a, b = assignment.get(("plain", pp)), assignment.get(("cipher", cc))
            if a is not None and b is not None and a[0] == b[0]:
                comparable += 1
                if (b[1] - a[1]) % Q != d:
                    disagreements.append(t)
        checks.append({"example": i, "known_letters": known, "comparable": comparable,
                       "disagreement_cells_zero_based": disagreements})
    result["unselected_examples"] = checks
    return result


def main():
    started = time.perf_counter()
    ring, first, second, paths = historical_inputs()
    notes = notes_check(ring, first)
    memo = memo_check(second)
    aliased_notes = [(cipher, plain.replace("J", "I")) for cipher, plain in first]
    aliased_memo = [(cipher, plain.replace("J", "I")) for cipher, plain in second]
    record = {
        "command": "python3 -B scripts/work/W066/source_audit.py",
        "sources": paths, "lists": PRINTED, "modulus": Q,
        "1929-17": notes, "1930-23": memo,
        "1929_conflicts": exact_notes_conflicts(ring, first),
        "1930_individual_phase_checks": memo_phase_check(second),
        "1930_compatible_subset_diagnostic": memo_compatible_subset(second),
        "plaintext_ij_alias_diagnostic": {
            "1929_conflicts": exact_notes_conflicts(ring, aliased_notes),
            "1930_original_split": [row for row in memo_check(aliased_memo)
                                    if row["method"] == "post-emission"][0],
        },
        "elapsed_seconds": time.perf_counter() - started,
    }
    write_json(RESULTS / "historical_sources.json", record)
    print("1929:", [s for s in notes if s["qualified"]])
    print("1930:", [s for s in memo if s["qualified"]])


if __name__ == "__main__":
    main()
