"""Minimum shared alphabet for P12/P13 and a fixed overlapping-pair screen."""

import json
from collections import Counter, defaultdict
from itertools import combinations, product
from time import perf_counter, process_time

from overlap import atlas_graph, component_groups
from replay import add_row, pairwise_periods, reduce_row
from screen import OUT, load_atlas, write_report
from solver import CpuLimit, check_limit
from work.W007.delayed_parity import ORDER, no_doubles


def gap_edges(arms, gap):
    for left, right, periods in arms:
        for period in periods:
            for i in range(left, right - gap - period):
                yield i, i + period


def reach(start, end, edges):
    links = defaultdict(list)
    for left, right in edges:
        links[left].append(right)
        links[right].append(left)
    reached = {start}
    pending = [start]
    while pending:
        for neighbor in links[pending.pop()]:
            if neighbor not in reached:
                reached.add(neighbor)
                pending.append(neighbor)
    assert all(start <= i < end for i in reached)
    return reached


def independent_constant(start, end, edges):
    basis = {}
    for left, right in edges:
        add_row((1 << (left - start)) | (1 << (right - start)), basis)
    return all(reduce_row(1 | (1 << (i - start)), basis) == 0 for i in range(start + 1, end))


def short_gap_bound(arms, replay=False):
    start = min(left for left, _, _ in arms)
    end = max(right for _, right, _ in arms)
    diagnostics = []
    for gap in range(1, end - start):
        edges = sorted(set(gap_edges(arms, gap)))
        stop = end - gap
        reached = reach(start, stop, edges)
        constant = len(reached) == stop - start
        if replay:
            assert constant == independent_constant(start, stop, edges)
        diagnostics.append({"gap": gap, "constant": constant, "reached": sorted(reached),
                            "diagonal_size": stop - start, "edges": edges})
        if not constant:
            break
    bound = sum(row["constant"] for row in diagnostics) + 2
    assert bound <= end - start
    return bound, diagnostics


def bounded_gap_words(length, alphabet, gap, word=(0,), used=1):
    if len(word) == length:
        yield word
        return
    for bit in range(min(used + 1, alphabet)):
        if bit not in word[-gap:]:
            yield from bounded_gap_words(length, alphabet, gap, word + (bit,), max(used, bit + 1))


def prove_primary(primary):
    rows = {row["id"]: row for row in primary["targets"]}
    fixed = []
    for pid in ("P12", "P13"):
        row = rows[pid]
        leg = row["legs"][0]
        assert leg["body"] == "E4" and row["periods"][0] == 17
        fixed.append((leg["start"] - 67, leg["end"] - 67, tuple(row["periods"])))
    arms = [(a, b - 17, tuple(p - 17 for p in periods if p > 17))
            for a, b, periods in fixed]
    lower, diagnostics = short_gap_bound(arms, replay=True)
    assert lower == 5
    four = list(bounded_gap_words(14, 4, lower - 2))
    assert four and not any(all(pairwise_periods(word[a:b]) == periods for a, b, periods in arms)
                            for word in four)
    first = tuple(4 if i % 4 == 1 and i > 5 else i % 4 for i in range(14))
    assert all(pairwise_periods(first[a:b]) == periods for a, b, periods in arms)
    bridge_checks = 0
    for bridge in product(range(5), repeat=3):
        bridge_checks += 1
        word = first + bridge + first
        if all(pairwise_periods(word[a:b]) == periods for a, b, periods in fixed):
            assert len(set(word)) == lower
            return {"full_legs": fixed, "first_arms": arms, "lower_bound": lower,
                    "short_gap_checks": diagnostics, "four_label_words": four,
                    "bridge_checks": bridge_checks, "witness": word, "minimum": lower}
    return {"full_legs": fixed, "first_arms": arms, "lower_bound": lower,
            "short_gap_checks": diagnostics, "four_label_words": four, "bridge_checks": bridge_checks}


def coordinate_menu(entries):
    intervals = {
        (leg["body"], leg["start"], leg["end"])
        for entry in entries for leg in entry["legs"]
    }
    by_body = defaultdict(list)
    for body, left, right in sorted(intervals):
        by_body[body].append((left, right))
    return [(body, first, second) for body in ORDER
            for first, second in combinations(by_body[body], 2)
            if second[0] < first[1]]


def pair_arms(first, second, spectra):
    first_periods, second_periods = spectra[first], spectra[second]
    if first_periods[0] != second_periods[0]:
        return None
    shift = first_periods[0]
    arms = []
    nontrivial = False
    for (a, b), periods in zip((first, second), (first_periods, second_periods)):
        width = b - shift - a
        if width > shift:
            return None
        required = tuple(period - shift for period in periods if period > shift)
        if width > 1 and 1 not in required:
            nontrivial = True
        arms.append((a, b - shift, required))
    if not nontrivial or arms[1][0] >= arms[0][1]:
        return None
    return arms, shift


def score(bodies, menu, deadline, replay=False):
    signatures = {body: {} for body in ORDER}
    highest = 0
    eligible = []
    for body, first, second in menu:
        check_limit(deadline)
        sequences = signatures[body]
        for a, b in (first, second):
            if (a, b) not in sequences:
                sequences[(a, b)] = pairwise_periods(bodies[body][a:b])
        result = pair_arms(first, second, sequences)
        if result is None:
            continue
        arms, shift = result
        lower, _ = short_gap_bound(arms, replay)
        if replay:
            for a, b, periods in arms:
                assert pairwise_periods(bodies[body][a:b]) == periods
            first_a = arms[0][0]
            last_b = max(arm[1] for arm in arms)
            assert lower <= len(set(bodies[body][first_a:last_b]))
        eligible.append({"body": body, "first": first, "second": second, "shortest_shift": shift,
                         "first_arms": arms, "lower_bound": lower, "gap_count": lower - 2})
        highest = max(highest, lower)
    check_limit(deadline)
    return {"maximum": highest, "eligible": eligible}


def run_controls(original, entries, menu, overlap, eye):
    graph, roles, _ = atlas_graph(entries)
    movable = [group for group in component_groups(graph, roles) if len(group) > 1]
    result = []
    for packet in overlap["controls"]:
        started = process_time()
        deadline = started + 2
        try:
            candidate = {body: list(word) for body, word in original.items()}
            for mapping, group in zip(packet["orders"], movable):
                assert sorted(mapping) == list(range(len(group)))
                for source, target in zip(mapping, group):
                    for left, right in zip(group[source], target):
                        candidate[right[0]][right[1]] = original[left[0]][left[1]]
            assert all(map(no_doubles, candidate.values()))
            complete = score(candidate, menu, deadline, replay=True)
        except CpuLimit:
            complete = {"maximum": None}
        result.append({"packet": packet["packet"], **complete, "cpu_seconds": process_time() - started})
    counts = Counter(row["maximum"] for row in result)
    hits = sum(count for score, count in counts.items() if score is not None and score >= eye)
    bounds = [1 + hits, 1 + hits + counts[None]]
    return {"controls": result, "max_counts": counts, "upper_tail_numerators": bounds,
            "denominator": 1 + len(result)}


def main():
    before = perf_counter()
    entries, original = load_atlas()
    primary = json.loads((OUT / "screen.json").read_text(encoding="utf-8"))
    overlap = json.loads((OUT / "overlap.json").read_text(encoding="utf-8"))
    proof = prove_primary(primary)
    menu = coordinate_menu(entries)
    eye = score(original, menu, process_time() + 90, replay=True)
    controls = run_controls(original, entries, menu, overlap, eye["maximum"])
    report = {"primary_pair": proof, "fixed_pair_menu": menu, "eye": eye, **controls,
              "wall_seconds": perf_counter() - before}
    write_report("shared_bound.json", report, compact=True)
    print("Pair minimum:", proof.get("minimum"), "witness:", proof.get("witness"))
    print("Pair menu size:", len(menu), "Eye maximum:", eye["maximum"], "eligible:", len(eye["eligible"]))
    print("Control maxima:", controls["max_counts"], "tail:", controls["upper_tail_numerators"],
          "denom:", controls["denominator"], "wall seconds:", report["wall_seconds"])


if __name__ == "__main__":
    main()
