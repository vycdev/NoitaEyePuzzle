"""Closed-form completion of adjacent-pair requirements from clipped blocks."""

from functools import cache, lru_cache
from itertools import product
import json
from typing import NamedTuple

import cut_model as model
import independent
import run
import wider


class Need(NamedTuple):
    forced: int = 0
    first_middle: int = 0
    middle_last: int = 0
    first: int = 0
    middle: int = 0
    last: int = 0


def combine(left, right):
    return Need(*(a | b for a, b in zip(left, right)))


def value_bits(mask):
    return [bit.bit_length() - 1 for bit in model.bits(mask)]


@cache
def features(radix):
    return tuple(
        Need(1 << word, 1 << (b * radix + a), 1 << (b * radix + c), 1 << a, 1 << b, 1 << c)
        for word, (a, b, c) in enumerate(independent.words(radix))
    )


@lru_cache(maxsize=16384)
def forced_features(mask, radix):
    known = Need()
    table = features(radix)
    for word in value_bits(mask):
        known = combine(known, table[word])
    return known


@cache
def partial_features(radix):
    mapped = {}
    for n in range(radix):
        for axis in range(3):
            pattern = [None] * 3
            pattern[axis] = n
            slots = [0] * len(Need._fields)
            slots[3 + axis] = 1 << n
            mapped[model.domain(tuple(pattern), radix)] = Need(*slots)
    for b, value in product(range(radix), repeat=2):
        bit = 1 << (b * radix + value)
        mapped[model.domain((value, b, None), radix)] = Need(first_middle=bit)
        mapped[model.domain((None, b, value), radix)] = Need(middle_last=bit)
    return mapped


def convert(phase, radix):
    known = Need(forced=phase.forced)
    mapped = partial_features(radix)
    for domain in phase.partial:
        # A non-adjacent two-coordinate observation cannot arise in this model.
        known = combine(known, mapped[domain])
    return known


@lru_cache(maxsize=65536)
def completion_stats(known, radix):
    coverage = forced_features(known.forced, radix)
    remaining = Need(*(wanted & ~seen for wanted, seen in zip(known, coverage)))
    widths = []
    lane = (1 << radix) - 1
    seen_first = seen_last = 0
    for b in range(radix):
        a = (remaining.first_middle >> (b * radix)) & lane
        c = (remaining.middle_last >> (b * radix)) & lane
        slots = max(model.count_bits(a), model.count_bits(c), (remaining.middle >> b) & 1)
        widths.append((a, c, slots))
        seen_first |= a
        seen_last |= c
    single_first = remaining.first & ~seen_first
    single_last = remaining.last & ~seen_last
    paired = sum(slots for _, _, slots in widths)
    additional = max(
        paired,
        model.count_bits(remaining.first_middle) + model.count_bits(single_first),
        model.count_bits(remaining.middle_last) + model.count_bits(single_last),
    )
    return model.count_bits(known.forced) + additional, tuple(widths), single_first, single_last


def catalogue(known, radix):
    size, widths, first_pending, last_pending = completion_stats(known, radix)
    want_first = iter(value_bits(first_pending))
    want_last = iter(value_bits(last_pending))
    result = set(value_bits(known.forced))
    for b, (first, last, slots) in enumerate(widths):
        first_values = value_bits(first)
        last_values = value_bits(last)
        first_values.extend(next(want_first, 0) for _ in range(slots - len(first_values)))
        last_values.extend(next(want_last, 0) for _ in range(slots - len(last_values)))
        result.update((a * radix + b) * radix + c for a, c in zip(first_values, last_values))
    a = next(want_first, None)
    c = next(want_last, None)
    while a is not None or c is not None:
        result.add((a or 0) * radix**2 + (c or 0))
        a = next(want_first, None)
        c = next(want_last, None)
    assert len(result) == size
    return sorted(result or {0})


def controls(budget):
    radix = 2
    partial = tuple(sorted(partial_features(radix)))
    catalogue_masks = sorted(range(1 << radix**3), key=lambda mask: (model.count_bits(mask), mask))
    domains_by_catalogue = {
        domain: sum(1 << i for i, mask in enumerate(catalogue_masks) if mask & domain)
        for domain in partial
    }
    checked = 0
    for forced in (0, 1, 0b01001100, 0b10101011):
        initial = sum(1 << i for i, mask in enumerate(catalogue_masks) if mask & forced == forced)
        for subset in range(1 << len(partial)):
            budget.check()
            domains = [partial[pos] for pos in value_bits(subset)]
            combination_mask = initial
            for requirement in domains:
                combination_mask &= domains_by_catalogue[requirement]
            i = (combination_mask & -combination_mask).bit_length() - 1
            exact = model.count_bits(catalogue_masks[i])
            known = convert(model.Offset(0, 0, forced, tuple(domains)), radix)
            assert completion_stats(known, radix)[0] == exact
            constructed = sum(1 << word for word in catalogue(known, radix))
            assert constructed & forced == forced
            assert all(constructed & required for required in domains)
            assert model.count_bits(constructed) == max(1, exact)
            checked += 1
    return checked


def offer_latin(bodies, width, candidates, budget):
    longest = max(range(len(bodies)), key=lambda index: len(bodies[index]))
    phases = wider.seam_phases(bodies, width)
    assert all(
        not model.project(digits, width, phases[i]).forced
        for i, digits in enumerate(bodies) if i != longest
    )
    # Every partial domain is covered by a Latin core. Only the longest
    # body's forced words can require additional entries at these seam phases.
    for core in wider.cores():
        budget.check()
        for phase, needed in candidates[longest]:
            proposed = core | needed.forced
            if model.count_bits(proposed) <= 30:
                phases[longest] = phase
                return {"phases": phases, "catalogue": value_bits(proposed)}
    return None


def search(candidates, budget):
    phases = [0] * len(candidates)
    nodes = evaluations = 0

    @lru_cache(maxsize=65536)
    def branch(remaining, aggregate):
        nonlocal nodes, evaluations
        budget.check()
        nodes += 1
        if not remaining:
            return (), catalogue(aggregate, 5)
        viable = None
        for index in remaining:
            options = []
            seen = set()
            for phase, needed in candidates[index]:
                combined = combine(aggregate, needed)
                if combined in seen:
                    continue
                seen.add(combined)
                bound = completion_stats(combined, 5)[0]
                evaluations += 1
                if bound <= 30:
                    options.append((bound, phase, combined))
            if not options:
                return None
            if viable is None or len(options) < len(viable):
                chosen, viable = index, options
        rest = tuple(index for index in remaining if index != chosen)
        for _, phase, successor in sorted(viable):
            answer = branch(rest, successor)
            if answer is not None:
                return ((chosen, phase),) + answer[0], answer[1]
        return None

    solution = branch(tuple(range(len(candidates))), Need())
    witness = None
    if solution is not None:
        assignments, recovered = solution
        for body, phase in assignments:
            phases[body] = phase
        witness = {"phases": phases, "catalogue": recovered}
    return witness, {"nodes": nodes, "bound_evaluations": evaluations}


def inspect_width(bodies, width, budget):
    projected, second = run.collect(bodies, width, budget)
    candidates = []
    certificates = []
    checked_survivors = []
    for digits, primary, checked in zip(bodies, projected, second):
        phase_profiles = [(phase.phase, convert(phase, 5)) for phase in primary]
        scores = [completion_stats(profile, 5)[0] for _, profile in phase_profiles]
        certificates.append(min(scores))
        viable = [phase for phase, score in zip(phase_profiles, scores) if score <= 30]
        for phase, profile in viable:
            words = catalogue(profile, 5)
            assert len(words) == scores[phase]
            independent.replay(digits, width, phase, words)
        candidates.append(viable)
        checked_survivors.append([record for record, score in zip(checked, scores) if score <= 30])
    row = {"width": width, "exact_local_minima": certificates,
           "exact_local_survivors": list(map(len, candidates))}
    try:
        if not all(candidates):
            bottleneck = candidates.index([])
            assert not independent.feasible([second[bottleneck]], 30, budget)
            return dict(row, status="excluded_local", witness=None)
        witness = offer_latin(bodies, width, candidates, budget)
        if witness:
            columns = run.check_witness(bodies, width, 30, witness)
            return dict(row, status="compatible_latin_core", witness=witness, replayed_columns=columns)
        witness, counts = search(candidates, budget)
        if witness:
            columns = run.check_witness(bodies, width, 30, witness)
            return dict(row, status="compatible_search", witness=witness, replayed_columns=columns, **counts)
        assert not independent.feasible(checked_survivors, 30, budget)
        return dict(row, status="excluded_joint", witness=None, **counts)
    except model.Capped:
        return dict(row, status="unknown", witness=None)


def main():
    previous = json.loads((run.RESULTS / "BLOCK_ORDERS.json").read_text())
    primary = json.loads((run.RESULTS / "EYE.json").read_text())
    budget = model.Budget(1200 - previous["seconds_cpu_combined"])
    exhaustive = controls(budget)
    bodies, hashes = run.load_eyes()
    assert hashes == primary["input_sha256"]
    rows = []
    for width in (96, 97, 98):
        segment = wider.SharedLimit(budget, 45)
        try:
            row = inspect_width(bodies, width, segment)
        except model.Capped:
            row = {"width": width, "status": "unknown", "witness": None}
        rows.append(row)
        print(width, row["status"], row.get("exact_local_minima"), flush=True)
    run.save(run.RESULTS / "EXACT_BOUNDARY.json", {
        "exhaustive_binary_catalogue_cases": exhaustive,
        "rows": rows,
        "per_width_cpu_seconds": 45,
        "seconds_cpu_followup": budget.elapsed(),
        "seconds_cpu_combined": previous["seconds_cpu_combined"] + budget.elapsed(),
    })


if __name__ == "__main__":
    main()
