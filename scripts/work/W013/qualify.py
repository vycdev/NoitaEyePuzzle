"""Synthetic Parker move qualification. The script reads no data files."""

from collections import Counter, defaultdict
import hashlib
from itertools import combinations, permutations, product
import json
from pathlib import Path
import random
import sys
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from isomorph_sigma_deck_moves_20261024 import partial_components


P = 83
SEED = 20261203013
CASES = 8
LETTERS = 6
TRACE_ROWS = 512
TRAIN_DIFFERENCES = 32
NODE_LIMIT = 4096
ARMS = ("parker", "independent_permutations", "swapped_letters")
LEVELS = ("training", "trace", "complete_moves")
RECEIPT = ROOT / "results/work/W013/qualification.json"


class NodeLimit(Exception):
    pass


def orthomorphism_completion(partial, p):
    """Return status, witness and visited nodes for a bounded exact-cover call."""
    filled_y = set(partial.values())
    filled_z = {(y - d) % p for d, y in partial.items()}
    if len(filled_y) != len(partial) or len(filled_z) != len(partial):
        return "UNSAT", None, 0

    ds = sorted(set(range(p)) - partial.keys())
    ys = sorted(set(range(p)) - filled_y)
    zs = set(range(p)) - filled_z
    columns = [0] * (3 * p)
    active = sum(1 << d for d in ds)
    active |= sum(1 << (p + y) for y in ys)
    active |= sum(1 << (2 * p + z) for z in zs)
    choices = []
    for d, y in product(ds, ys):
        z = (y - d) % p
        if z in zs:
            covered = (d, p + y, 2 * p + z)
            row_bit = 1 << len(choices)
            for col in covered:
                columns[col] |= row_bit
            choices.append((d, y, covered))

    covered_masks = []
    conflicts = []
    for _, _, (d, y, z) in choices:
        covered_masks.append((1 << d) | (1 << y) | (1 << z))
        conflicts.append(columns[d] | columns[y] | columns[z])

    nodes = 0

    def search(remaining, available):
        nonlocal nodes
        if nodes == NODE_LIMIT:
            raise NodeLimit
        nodes += 1
        if not remaining:
            return ()

        smallest = len(choices) + 1
        candidates = 0
        scan = remaining
        while scan:
            col_bit = scan & -scan
            rows = columns[col_bit.bit_length() - 1] & available
            if not rows:
                return None
            size = bin(rows).count("1")  # Keep compatibility with Python 3.9.
            if size < smallest:
                smallest = size
                candidates = rows
            scan ^= col_bit

        while candidates:
            row_bit = candidates & -candidates
            row = row_bit.bit_length() - 1
            suffix = search(remaining ^ covered_masks[row], available & ~conflicts[row])
            if suffix is not None:
                return (row,) + suffix
            candidates ^= row_bit
        return None

    try:
        solution = search(active, (1 << len(choices)) - 1)
    except NodeLimit:
        return "UNKNOWN", None, nodes
    if solution is None:
        return "UNSAT", None, nodes
    extension = dict(partial)
    for row in solution:
        d, y, _ = choices[row]
        extension[d] = y
    witness = tuple(extension[d] for d in range(p))
    assert len(set(witness)) == p
    assert len({(y - d) % p for d, y in enumerate(witness)}) == p
    assert all(witness[d] == y for d, y in partial.items())
    return "SAT", witness, nodes


def partial_domains(p):
    if p < 7:
        yield from product(range(-1, p), repeat=p)
        return
    for size in range(p + 1):
        for ds in combinations(range(p), size):
            for ys in permutations(range(p), size):
                values = [-1] * p
                for d, y in zip(ds, ys):
                    values[d] = y
                yield tuple(values)


def tiny_audit():
    reports = []
    for p in (3, 5, 7):
        # Oracle: enumerate every permutation directly, then erase arbitrary cells
        # of every legal one. The solver instead searches a three-column constraint.
        legal = [perm for perm in permutations(range(p))
                 if len({(perm[d] - d) % p for d in range(p)}) == p]
        restrictions = {
            tuple(perm[d] if mask & (1 << d) else -1 for d in range(p))
            for perm, mask in product(legal, range(1 << p))
        }
        counts = Counter()
        first_gap = None
        max_nodes = 0
        for values in partial_domains(p):
            partial = {d: y for d, y in enumerate(values) if y >= 0}
            status, _, nodes = orthomorphism_completion(partial, p)
            assert status == ("SAT" if values in restrictions else "UNSAT"), (p, values)
            counts[status] += 1
            max_nodes = max(max_nodes, nodes)
            if status == "UNSAT" and nodes:
                counts["locally_consistent_UNSAT"] += 1
                if first_gap is None:
                    first_gap = sorted(partial.items())
        reports.append({"field": p, "legal_full": len(legal), "counts": dict(counts),
                        "max_nodes": max_nodes, "first_locally_consistent_UNSAT": first_gap})
    assert any(report["first_locally_consistent_UNSAT"] for report in reports)
    return reports


def difference_audit(rows, p):
    columns = {key: defaultdict(dict) for key in ("d_to_y", "y_to_d", "z_to_d")}
    table = {}
    for s, b, t in rows:
        d = (b - s) % p
        y = (t - s) % p
        z = (t - b) % p
        table.setdefault(d, y)
        for name, left, right in (("d_to_y", d, y), ("y_to_d", y, d), ("z_to_d", z, d)):
            columns[name][left].setdefault(right, (s, b, t))

    inconsistencies = {}
    for name, column in columns.items():
        conflicts = [list(images.values())[:2] for images in column.values() if len(images) > 1]
        inconsistencies[name] = {"count": len(conflicts), "first_pair": next(iter(conflicts), None)}
    return table, inconsistencies


def admit_distinct_fixed(domains):
    assigned = {}

    def augment(b, seen):
        for s in sorted(domains[b]):
            if s in seen:
                continue
            seen.add(s)
            if s not in assigned or augment(assigned[s], seen):
                assigned[s] = b
                return True
        return False

    return all(augment(b, set()) for b in sorted(domains, key=lambda b: (len(domains[b]), b)))


def structural_audit(rows, letters, p):
    maps = {b: {} for b in letters}
    for s, b, t in rows:
        assert maps[b].setdefault(s, t) == t
    states = set(range(p))
    domains = {}
    fixed_hits = {}
    closed_cycles = {}
    required_cycles = Counter({1: 1})
    for b, move in maps.items():
        assert len(set(move.values())) == len(move)
        fixed = {s for s, t in move.items() if s == t}
        unused = states - move.keys() - set(move.values())
        domains[b] = unused if not fixed else (fixed if len(fixed) == 1 else set())
        fixed_hits[b] = sorted(fixed)
        closed, _ = partial_components(move, p)
        closed_cycles[b] = closed
        required_cycles |= Counter(closed)

    common_offsets = states.intersection(*({(b - s) % p for s in domains[b]} for b in letters))
    minimum_cycle_mass = sum(length * count for length, count in required_cycles.items())
    complete = all(len(move) == p for move in maps.values())
    translated = None
    if complete:
        normalized = {tuple((move[(s + b) % p] - b) % p for s in range(p))
                      for b, move in maps.items()}
        translated = len(normalized) == 1

    fixed_per_move = all(domains.values())
    distinct_fixed = fixed_per_move and admit_distinct_fixed(domains)
    cycles_compatible = minimum_cycle_mass <= p
    return {
        "cells_by_letter": {b: len(move) for b, move in maps.items()},
        "observed_fixed": fixed_hits,
        "possible_fixed_counts": {b: len(domain) for b, domain in domains.items()},
        "closed_cycles": closed_cycles,
        "cycle_mass_minimum": minimum_cycle_mass,
        "fixed_count_compatible": fixed_per_move,
        "distinct_fixed_compatible": distinct_fixed,
        "cycle_compatible": cycles_compatible,
        "chart_free_compatible": distinct_fixed and cycles_compatible,
        "common_fixed_offsets": sorted(common_offsets),
        "translated_complete_moves": translated,
    }


def translated_move(theta, p):
    base_move = tuple((s + theta[-s % p]) % p for s in range(p))
    assert sorted(base_move) == list(range(p))
    return lambda s, b: (base_move[(s - b) % p] + b) % p


def audit_disclosure(rows, letters, p):
    table, conflicts = difference_audit(rows, p)
    local = not any(item["count"] for item in conflicts.values())
    status, witness, nodes = orthomorphism_completion(table, p) if local else ("UNSAT", None, 0)
    if status == "SAT":
        replay = translated_move(witness, p)
        assert all(replay(s, b) == t for s, b, t in rows)
    return {
        "rows": len(rows),
        "distinct_differences": len(table),
        "local_difference_consistent": local,
        "conflicts": conflicts,
        "completion_status": status,
        "completion_nodes": nodes,
        "completion_witness": witness,
        "structure": structural_audit(rows, letters, p),
    }


def ordered_trace(moves, start, letter_sequence):
    rows = []
    s = start
    for b in letter_sequence:
        t = moves[b][s]
        rows.append((s, b, t))
        s = t
    return rows


def score_arm(trace, maps, letters):
    assert trace == ordered_trace(maps, trace[0][0], [b for _, b, _ in trace])
    table = {}
    training = []
    cutoff = len(trace)
    for index, (s, b, t) in enumerate(trace):
        d = (b - s) % P
        if d not in table:
            table[d] = (t - s) % P
            training.append((s, b, t))
            if len(table) == TRAIN_DIFFERENCES:
                cutoff = index + 1
                break

    correct = 0
    predictions = 0
    first_miss = None
    for index, (s, b, t) in enumerate(trace[cutoff:], start=cutoff):
        d = (b - s) % P
        if d in table:
            predicted = (s + table[d]) % P
            predictions += 1
            correct += predicted == t
            if predicted != t and first_miss is None:
                first_miss = {"index": index, "row": (s, b, t), "predicted": predicted}

    full_rows = [(s, b, t) for b in letters for s, t in enumerate(maps[b])]
    return {
        "input_sha256": hashlib.sha256(json.dumps([trace, full_rows]).encode()).hexdigest(),
        "training_prefix_rows": cutoff,
        "training_assignments": sorted(table.items()),
        "holdouts": {"predictions": predictions, "correct": correct,
                     "unknown_difference": len(trace) - cutoff - predictions,
                     "first_miss": first_miss},
        "training": audit_disclosure(training, letters, P),
        "trace": audit_disclosure(trace, letters, P),
        "complete_moves": audit_disclosure(full_rows, letters, P),
    }


def run_suite():
    rng = random.Random(SEED)
    squares = {x * x % P for x in range(1, P)}
    pairs = [(a, b) for a, b in product(range(2, P), repeat=2)
             if a != b and a * b % P in squares and (a - 1) * (b - 1) % P in squares]
    reports = []
    for a_q, a_n in rng.sample(pairs, CASES):
        c = rng.randrange(P)
        letters = sorted(rng.sample(range(P), LETTERS))
        start = rng.randrange(P)
        sequence = rng.choices(letters, k=TRACE_ROWS)
        independent = {b: rng.sample(range(P), P) for b in letters}
        left, right = sorted(rng.sample(letters, 2))
        swapped = {b: b for b in letters}
        swapped[left], swapped[right] = right, left

        theta = tuple((c + (a_q if d in squares else a_n) * d) % P for d in range(P))
        assert len(set(theta)) == len({(y - d) % P for d, y in enumerate(theta)}) == P
        planted = {b: tuple((s + theta[(b - s) % P]) % P for s in range(P)) for b in letters}
        true_trace = ordered_trace(planted, start, sequence)
        mislabeled = [(s, swapped[b], t) for s, b, t in true_trace]
        maps_mislabeled = {b: planted[swapped[b]] for b in letters}
        arms = {
            "parker": score_arm(true_trace, planted, letters),
            "independent_permutations": score_arm(ordered_trace(independent, start, sequence),
                                                  independent, letters),
            "swapped_letters": score_arm(mislabeled, maps_mislabeled, letters),
        }
        full = arms["parker"]["complete_moves"]
        expected_cycle_lengths, _ = partial_components(
            {d: (d - y) % P for d, y in enumerate(theta)}, P)
        if full["completion_status"] == "SAT":
            assert full["completion_witness"] == theta
            for b in letters:
                assert full["structure"]["closed_cycles"][b] == expected_cycle_lengths
                assert full["structure"]["observed_fixed"][b] == [(b - theta.index(0)) % P]
            replay = translated_move(full["completion_witness"], P)
            s = start
            for expected, b in zip(true_trace, sequence):
                t = replay(s, b)
                assert (s, b, t) == expected
                s = t
        reports.append({"multipliers": (a_q, a_n), "shift": c, "letters": letters,
                        "start": start, "swapped_letters": (left, right), "arms": arms})
    return len(pairs), reports


def qualification(reports):
    positive = [report["arms"]["parker"] for report in reports]
    accurate = all(case["holdouts"]["correct"] == case["holdouts"]["predictions"]
                   for case in positive)
    sufficient = all(case["holdouts"]["predictions"] >= 20 for case in positive)
    positive_trace = [case["trace"]["completion_status"] for case in positive]
    full_invariants = all(
        case["complete_moves"]["local_difference_consistent"]
        and case["complete_moves"]["structure"]["chart_free_compatible"]
        and case["complete_moves"]["structure"]["common_fixed_offsets"]
        and case["complete_moves"]["structure"]["translated_complete_moves"]
        for case in positive
    )
    negatives = {
        arm: Counter(report["arms"][arm]["trace"]["completion_status"] for report in reports)
        for arm in ARMS[1:]
    }
    if (not accurate or not full_invariants or "UNSAT" in positive_trace
            or any(c["UNSAT"] + c["UNKNOWN"] < 7 for c in negatives.values())):
        return "NOTHING"
    if (not sufficient or "UNKNOWN" in positive_trace
            or any(c["UNSAT"] < 7 for c in negatives.values())):
        return "UNCLEAR"
    return "SIGNAL"


def aggregate(reports):
    summary = {}
    for arm in ARMS:
        trials = [report["arms"][arm] for report in reports]
        summary[arm] = {}
        for level in LEVELS:
            rows = [trial[level] for trial in trials]
            structures = [row["structure"] for row in rows]
            summary[arm][level] = {
                "local_rejections": sum(not row["local_difference_consistent"] for row in rows),
                "completion": dict(Counter(row["completion_status"] for row in rows)),
                "fixed_count_rejections": sum(not s["fixed_count_compatible"] for s in structures),
                "distinct_fixed_rejections": sum(not s["distinct_fixed_compatible"] for s in structures),
                "cycle_rejections": sum(not s["cycle_compatible"] for s in structures),
                "chart_free_rejections": sum(not s["chart_free_compatible"] for s in structures),
                "fixed_offset_rejections": sum(not s["common_fixed_offsets"] for s in structures),
                "translated_move_rejections": sum(s["translated_complete_moves"] is False
                                                  for s in structures) if level == "complete_moves" else None,
            }
    return summary


def main():
    start = perf_counter()
    tiny = tiny_audit()
    validated = perf_counter()
    pair_count, reports = run_suite()
    finished = perf_counter()
    summary = aggregate(reports)
    verdict = qualification(reports)
    receipt = {
        "verdict": verdict,
        "field": P, "seed": SEED, "eligible_ordered_multiplier_pairs": pair_count,
        "trace_rows_per_arm_per_case": TRACE_ROWS, "training_differences": TRAIN_DIFFERENCES,
        "completion_node_limit_per_call": NODE_LIMIT, "chart": "identity",
        "tiny_audit": tiny, "cases": reports, "summary": summary,
        "seconds": {"tiny_audit": validated - start, "suite": finished - validated,
                    "total": finished - start},
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: receipt[key] for key in ("verdict", "tiny_audit", "summary", "seconds")},
                     indent=2))


if __name__ == "__main__":
    main()
