"""Minimum alphabet for consecutive parameterized-period sets and crop nulls."""

import json
from collections import Counter
from itertools import product
from time import perf_counter, process_time

from overlap import atlas_graph, component_groups, slice_leg
from replay import pairwise_periods
from screen import OUT, canonical_words, load_atlas, write_report
from solver import CpuLimit, check_limit
from ternary import contains_border
from work.W007.delayed_parity import no_doubles


def alphabet_minimum(n, k):
    return 1 if k == 1 else max(2, n - 2 * k + 2)


def construct_tail(n, k):
    if k == 1:
        return (0,) * n
    step = n - 2 * k + 1
    if step <= 0:
        exceptional = n - 1 - k
        return tuple(int(i > exceptional) for i in range(n))
    # Split the modulo-step class of k-1 across its next edge.
    residue = (k - 1) % step
    return tuple(step if i % step == residue and i > k - 1 else i % step for i in range(n))


def verify_formula(deadline):
    samples = []
    for n in range(2, 11):
        minima = {}
        partitions = 0
        for word in canonical_words(n, n):
            check_limit(deadline)
            partitions += 1
            periods = pairwise_periods(word)
            if periods == tuple(range(periods[0], n)):
                k = periods[0]
                q = max(word) + 1
                minima[k] = min(q, minima.get(k, n + 1))
        assert minima == {k: alphabet_minimum(n, k) for k in range(1, n)}
        samples.append({"length": n, "partitions": partitions, "minimum_by_first_period": minima})

    constructs = 0
    for n in range(2, 65):
        for k in range(1, n):
            check_limit(deadline)
            word = construct_tail(n, k)
            assert len(word) == n and len(set(word)) == alphabet_minimum(n, k)
            assert pairwise_periods(word) == tuple(range(k, n))
            constructs += 1
    return {"partition_checks": samples, "constructs": constructs}


def verify_three_alphabet(deadline):
    """Independent full-letter enumeration for each relevant small crop length."""
    counts = {}
    for n in range(5, 14):
        realizations = 0
        # The first symbol can be made zero by a global renaming. Unlike the
        # ternary search this enumerates all remaining raw assignments.
        for tail in product((0, 1, 2), repeat=n - 1):
            check_limit(deadline)
            word = (0,) + tail
            if contains_border(word, 1):
                continue
            if all(contains_border(word, p) for p in range(2, n)):
                assert pairwise_periods(word) == tuple(range(2, n))
                realizations += 1
        assert bool(realizations) == (n == 5)
        counts[n] = {"words": 3 ** (n - 1), "realizations": realizations}
    return counts


def tail_crops(word):
    """Report all matching cuts once, via near-repeat gaps and two diagonals."""
    length = len(word)
    for start in range(length - 4):
        latest = {}
        near_repeat = length
        for position in range(start, length):
            label = word[position]
            if label in latest:
                near_repeat = min(near_repeat, position - latest[label])
            latest[label] = position
            end = position + 1
            n = end - start
            if n < 5 or end - start == length or near_repeat < n - 3:
                continue
            first = word[start] == word[end - 3]
            middle = word[start + 1] == word[end - 2]
            last = word[start + 2] == word[end - 1]
            unequal = (word[start] == word[end - 2]) != (word[start + 1] == word[end - 1])
            if first == last and (first != middle or unequal):
                yield start, end


def reference_crops(word):
    for start in range(len(word) - 4):
        for end in range(start + 5, len(word) + 1):
            if end - start < len(word) and pairwise_periods(word[start:end]) == tuple(range(2, end - start)):
                yield start, end


def crop_packet(words, entries, deadline, verify_all=False):
    largest = 0
    matches = []
    distribution = Counter()
    for word, entry in zip(words, entries):
        check_limit(deadline)
        hits = list(tail_crops(word))
        if verify_all:
            assert hits == list(reference_crops(word))
        for start, end in hits:
            n = end - start
            distribution[n] += 1
            if n > largest:
                matches = []
                largest = n
            if n == largest:
                matches.append({"id": entry["id"], "crop": [start, end],
                                "signature": list(word[start:end])})
    for hit in matches:
        assert pairwise_periods(hit["signature"]) == tuple(range(2, largest))
    check_limit(deadline)
    return {"maximum": largest, "minimum_alphabet_at_maximum": alphabet_minimum(largest, 2) if largest else 0,
            "maxima": matches, "length_counts": distribution}


def iid_words(primary, entries):
    for packet in primary["controls"]:
        words = []
        for slot, entry in zip(packet["slots"], entries):
            assert sorted(slot["order"]) == list(range(len(entry["signature"])))
            word = tuple(entry["signature"][i] for i in slot["order"])
            assert no_doubles(word)
            words.append(word)
        yield words


def overlap_words(overlap, entries, original):
    graph, roles, _ = atlas_graph(entries)
    movable = [group for group in component_groups(graph, roles) if len(group) > 1]
    for packet in overlap["controls"]:
        candidate = {body: list(word) for body, word in original.items()}
        for mapping, group in zip(packet["orders"], movable):
            assert sorted(mapping) == list(range(len(group)))
            for source, target in zip(mapping, group):
                for left, right in zip(group[source], target):
                    candidate[right[0]][right[1]] = original[left[0]][left[1]]
        assert all(map(no_doubles, candidate.values()))
        yield [slice_leg(candidate, entry["legs"][0]) for entry in entries]


def compare(words, entries, target):
    rows = []
    for number, packet in enumerate(words, 1):
        cpu = process_time()
        try:
            row = crop_packet(packet, entries, cpu + 2)
        except CpuLimit:
            row = {"maximum": None}
        rows.append({"packet": number, **row, "cpu_seconds": process_time() - cpu})
    completed = [row for row in rows if row["maximum"] is not None]
    return {"packets": rows, "score_counts": Counter(row["maximum"] for row in completed),
            "complete": len(completed), "ties": sum(row["maximum"] == target for row in completed),
            "upper_tail": [1 + sum(row["maximum"] >= target for row in completed), 1 + len(rows)]}


def main():
    start = perf_counter()
    cpu = process_time()
    formula = verify_formula(cpu + 180)
    independent = verify_three_alphabet(process_time() + 180)
    small = 0
    for length in range(1, 9):
        for word in canonical_words(length, 3):
            assert list(reference_crops(word)) == list(tail_crops(word))
            small += 1

    entries, original = load_atlas()
    primary = json.loads((OUT / "screen.json").read_text(encoding="utf-8"))
    overlap = json.loads((OUT / "overlap.json").read_text(encoding="utf-8"))
    target = crop_packet([entry["signature"] for entry in entries], entries, process_time() + 90,
                         verify_all=True)
    threshold = target["maximum"]
    fixed = compare(iid_words(primary, entries), entries, threshold)
    shared = compare(overlap_words(overlap, entries, original), entries, threshold)
    report = {"formula": formula, "independent_three_label_enum": independent,
              "small_prefilter_checks": small, "eye": target,
              "independent_leg_controls": fixed, "overlap_preserving_controls": shared,
              "wall_seconds": perf_counter() - start, "cpu_seconds": process_time() - cpu}
    write_report("alphabet.json", report, compact=True)
    for name in ("eye", "independent_leg_controls", "overlap_preserving_controls"):
        print(name, {k: v for k, v in report[name].items() if k != "packets"})
    print("Runtime", report["wall_seconds"], flush=True)


if __name__ == "__main__":
    main()
