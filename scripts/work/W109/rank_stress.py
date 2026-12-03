"""Audit every hidden-rank single substitution in the sealed rank cohort."""

from collections import Counter
import sys
from time import perf_counter, process_time

from check import field_rows, transitions
from common import DISCLOSED, GENERATED, ORDER, RESULTS, digest, read_json, write_json
from complete import exact_decision, verify_key
from rank_fixture import build_rank
from rank_solver import seek_ranks

from coverage import witness_degrees_raw
from screen import difference_audit


CPU_LIMIT = 360
NODES = 20_000
CALL_LIMIT = 2


class Limit(Exception):
    """Stop the independent rank-offset replay at its declared budget."""


def second_rank_search(rows, deadline):
    names = {b for _, b, _ in rows}
    parent = {b: b for b in names}
    offsets = dict.fromkeys(names, 0)
    previous = {}

    def find(label):
        rank = 0
        while parent[label] != label:
            rank += offsets[label]
            label = parent[label]
        return label, rank % ORDER

    for s, b, t in rows:
        increment = (t - s) % ORDER
        if increment in previous:
            prev_s, a = previous[increment]
            a_root, av = find(a)
            b_root, bv = find(b)
            required = (s - prev_s + av - bv) % ORDER
            if a_root == b_root:
                if required:
                    return False
            else:
                parent[b_root] = a_root
                offsets[b_root] = required
        previous[increment] = (s, b)

    coordinates = {b: find(b) for b in names}
    group_names, group_differences = {}, {}
    for b, (root, offset) in coordinates.items():
        relative_ranks = group_names.setdefault(root, set())
        if offset in relative_ranks:
            return False
        relative_ranks.add(offset)
    for s, b, t in rows:
        root, value = coordinates[b]
        by_increment = group_differences.setdefault(root, {})
        increment = (t - s) % ORDER
        rel_d = (value - s) % ORDER
        assert by_increment.setdefault(increment, rel_d) == rel_d

    patterns = {}
    for root, letters in group_names.items():
        by_increment = group_differences[root]
        differences = set(by_increment.values())
        reduced = {(y - d) % ORDER for y, d in by_increment.items()}
        if len(differences) != len(by_increment) or len(reduced) != len(by_increment):
            return False
        patterns[root] = (letters, differences, reduced)
    if len(patterns) == 1:
        return True

    def translate(pattern, value):
        letters, differences, reduced = pattern
        return {(b + value) % ORDER for b in letters}, {(d + value) % ORDER for d in differences}, {
            (z - value) % ORDER for z in reduced
        }

    anchor = max(patterns, key=lambda group: (len(patterns[group][1]), -group))
    remaining = sorted(set(patterns) - {anchor}, key=lambda group: (-len(patterns[group][1]), group))
    nodes = 0

    def place(i, occupied):
        nonlocal nodes
        nodes += 1
        if nodes > NODES or process_time() >= deadline:
            raise Limit
        if i == len(remaining):
            return True
        for offset in range(ORDER):
            translated = translate(patterns[remaining[i]], offset)
            if all(a.isdisjoint(b) for a, b in zip(occupied, translated)):
                if place(i + 1, tuple(a | b for a, b in zip(occupied, translated))):
                    return True
        return False

    try:
        return place(0, patterns[anchor])
    except Limit:
        return None


def altered_packet(rows, index, wrong):
    s, _, t = rows[index]
    return rows[:index] + [(s, wrong, t)] + rows[index + 1:]


def verify_hidden_example(trial, true_mapping, deadline):
    rank_menu = seek_ranks(
        trial, ORDER, 256, NODES, min(deadline, process_time() + CALL_LIMIT)
    )
    outcomes = Counter()
    saved = None
    for ranks in rank_menu["solutions"]:
        altered = [(s, ranks[b], t) for s, b, t in trial]
        partial, report = difference_audit(altered, ORDER)
        assert not any(item["count"] for item in report.values())
        status, key, _ = exact_decision(altered, partial, deadline)
        outcomes[status] += 1
        if status == "SAT":
            verify_key(altered, key)
            shift = true_mapping[min(ranks)]
            assert any(ranks[b] != (true_mapping[b] - shift) % ORDER for b in ranks)
            saved = {"rank_map": ranks, "key_hex": bytes(key).hex()}
            break

    if saved is not None:
        status = "SAT"
    elif rank_menu["closed"] and not outcomes["UNKNOWN"]:
        assert outcomes["UNSAT"] == len(rank_menu["solutions"])
        status = "UNSAT"
    else:
        status = "UNKNOWN"
    return {
        "status": status, "assignment_search_closed": rank_menu["closed"],
        "assignments_reached": len(rank_menu["solutions"]),
        "exact": outcomes, "witness": saved,
    }


def audit_edits(packet, answer, deadline):
    rows = field_rows(transitions(packet["glyphs"], answer["codes"][:DISCLOSED]), packet["chart"])
    actual_ranks = answer["rank_by_code"]
    letters = sorted({b for _, b, _ in rows})
    charted = [(s, actual_ranks[b], t) for s, b, t in rows]
    ds = Counter((b - s) % ORDER for s, b, _ in charted)
    ys = Counter((t - s) % ORDER for s, _, t in charted)
    zs = Counter((t - b) % ORDER for _, b, t in charted)
    symbols = Counter(b for _, b, _ in rows)
    first, strata = None, {}
    for i, (s, code, t) in enumerate(rows):
        true_rank = actual_ranks[code]
        prior_d_count = ds[(true_rank - s) % ORDER]
        raw = witness_degrees_raw(charted, i)
        for wrong in letters:
            if wrong == code:
                continue
            new_rank = actual_ranks[wrong]
            count = ys[(t - s) % ORDER] - 1 + ds[(new_rank - s) % ORDER] + zs[(t - new_rank) % ORDER]
            assert raw[(new_rank - true_rank) % ORDER - 1] == count
            areas = ("all", "repeated_d" if prior_d_count > 1 else "singleton_d",
                     "letter_once" if symbols[code] == 1 else "letter_two_to_four" if symbols[code] <= 4 else "letter_five_plus")
            if count == 0:
                outcome = "known_rank_survivor"
            elif process_time() >= deadline:
                outcome = "unknown"
            else:
                trial = altered_packet(rows, i, wrong)
                result = seek_ranks(trial, ORDER, 1, NODES, min(deadline, process_time() + CALL_LIMIT))
                primary = True if result["solutions"] else False if result["closed"] else None
                second = second_rank_search(trial, min(deadline, process_time() + CALL_LIMIT))
                if None in (primary, second):
                    outcome = "unknown"
                else:
                    assert primary == second
                    outcome = "hidden_rescue" if primary else "rejected_by_both"
                    if primary and first is None:
                        first = {
                            "row": i, "old_code": code, "new_code": wrong,
                            "physical_glyphs": packet["glyphs"][i:i + 2],
                            "known_rank_conflicts": count, "original_d_occurrences": prior_d_count,
                            "exact_example": verify_hidden_example(trial, actual_ranks, deadline),
                        }
            for area in areas:
                strata.setdefault(area, Counter())[outcome] += 1
    assert sum(strata["all"].values()) == DISCLOSED * (len(letters) - 1)
    return {
        "language": answer["language"], "case": answer["case"], "arm": answer["arm"],
        "counts": strata, "first_rescue": first,
    }


def main():
    before, cpu = perf_counter(), process_time()
    stored = read_json(GENERATED / "rank_packets.json")
    reconstructed, omitted = build_rank()
    assert stored == reconstructed and stored["commitment"] == digest(omitted)
    cases, totals, exact = {}, {}, {}
    for identity, packet in stored["packets"].items():
        case = audit_edits(packet, omitted["cases"][identity], cpu + CPU_LIMIT)
        cases[identity] = case
        for strata, counts in case["counts"].items():
            totals.setdefault(case["arm"], {}).setdefault(strata, Counter()).update(counts)
        first = case["first_rescue"]
        if first:
            exact.setdefault(case["arm"], Counter())[first["exact_example"]["status"]] += 1
        if len(cases) % 8 == 0:
            print(f"{len(cases)} of {len(stored['packets'])} packets completed", flush=True)
    receipt = {"cases": cases, "counts": totals, "exact_examples": exact,
               "seconds": perf_counter() - before, "cpu_seconds": process_time() - cpu}
    write_json(RESULTS / "rank_stress.json", receipt)
    print({name: dict(value["all"]) for name, value in totals.items()})
    print({name: dict(value) for name, value in exact.items()})
    print(f"{receipt['seconds']:.3f}s wall, {receipt['cpu_seconds']:.3f}s CPU")


if __name__ == "__main__":
    main()
