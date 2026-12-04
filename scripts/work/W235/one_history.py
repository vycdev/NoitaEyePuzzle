"""Measure the minimum tested exact-history refinements of a residue table."""

from collections import Counter
from itertools import combinations, product
from time import perf_counter

import crib
import full_history
import residue_power as power
from scripts.work.W235 import replay

ALPHABET = tuple(replay.ALPHABET)
HISTORY_RANKS = {a + b: (i % 3) * 3 + j % 3
                 for i, a in enumerate(ALPHABET) for j, b in enumerate(ALPHABET)}


def choose_tag(history, base, overrides):
    return overrides.get(history, base[HISTORY_RANKS[history]])


def alternatives(history, table):
    count = min(max(table) + 2, 3)
    return tuple(tag for tag in range(count) if tag != table[HISTORY_RANKS[history]])


def refinements(table, histories, size):
    for histories_to_change in combinations(histories, size):
        for tags in product(*(alternatives(h, table) for h in histories_to_change)):
            yield dict(zip(histories_to_change, tags))


def known_cells(sources, compiled, table, overrides):
    return {
        v: {r: (letter, choose_tag(older + previous, table, overrides))
            for r, (letter, older, previous) in compiled[v].items() if r >= source.start + 2}
        for v, source in sources.items()
    }


def independent_types(source, incoming, table, overrides, trim):
    text = incoming + source.full
    result = {}
    for n, letter in enumerate(source.full):
        if n < trim:
            continue
        h = text[n:n + 2]
        a = ALPHABET.index(h[0]) % 3
        b = ALPHABET.index(h[1]) % 3
        result[source.start + n] = letter, overrides[h] if h in overrides else table[3 * a + b]
    return result


def incoming_choices(source, known, table, overrides):
    options = {}
    for a, b in product(ALPHABET, repeat=2):
        first = (source.full[0], choose_tag(a + b, table, overrides))
        second = (source.full[1], choose_tag(b + source.full[0], table, overrides))
        options.setdefault((first, second), a + b)
    completed = []
    for (first, second), history in options.items():
        typed = {source.start: first, source.start + 1: second, **known}
        assert typed == independent_types(source, history, table, overrides, 0)
        if crib.no_doubles(list(typed.values())):
            completed.append((history, typed))
    return completed


def common_partition(known, relative_positions):
    a = tuple(known["A"][r] for r in relative_positions)
    b = tuple(known["B"][r] for r in relative_positions)
    return power.canonical(a) == power.canonical(b)


def mask_upper_bound(known, shape_positions):
    return frozenset(shape for shape, positions in shape_positions.items() if common_partition(known, positions))


def independent_bound(known, shapes):
    return frozenset((offset, width) for offset, width in shapes
                     if power.independent_feasible((known["A"], known["B"]), offset, width))


def resolve_lower_bound(sources, known, table, overrides, shapes):
    choices = [incoming_choices(sources[v], known[v], table, overrides) for v in "AB"]
    first = {}
    for offset, width in sorted(shapes):
        for (incoming_a, a), (incoming_b, b) in product(*choices):
            core = power.latent_core((a, b), offset, width)
            assert (core is not None) == power.independent_feasible((a, b), offset, width)
            if core is not None:
                # The two charts are legal and their full encoded streams contain no doubles.
                realized = [power.realize(typed, core, offset) for typed in (a, b)]
                first[offset, width] = dict(incoming=[incoming_a, incoming_b],
                                            core=core, full=realized)
                break
    return first


def build_shape_positions(registered, known):
    candidates = {(offset, row.width) for row, offset, _, _ in registered}
    out = {}
    for offset, width in candidates:
        views = [set(range(-offset, width - offset)) & set(known[v]) for v in "AB"]
        assert views[0] <= views[1]
        out[offset, width] = tuple(sorted(views[0]))
    return out


def summarize_candidates(name, candidates, sources, compiled, registered, shape_positions, sample_size, cache):
    counts = Counter()
    upper_counts = Counter()
    checked_lower = Counter()
    attained = 0
    example = None

    def matching(shapes):
        shapes = frozenset(shapes)
        if shapes not in cache:
            usable = [site for site in registered if (site[1], site[0].width) in shapes]
            cache[shapes] = full_history.capacity_matching(usable)
        return cache[shapes]

    for index, (table, overrides) in enumerate(candidates):
        counts["cases"] += 1
        known = known_cells(sources, compiled, table, overrides)
        clean = all(crib.no_doubles(list(view.values())) for view in known.values())
        audit = index < sample_size
        if audit:
            for version in "AB":
                assert known[version] == independent_types(
                    sources[version], full_history.INCOMING[version], table, overrides, 2)
            counts["known_type_audits"] += 1
            audited_power = power.source_power(known, 15)
            power.audit_power(known, 15, audited_power)
            for shape, positions in shape_positions.items():
                direct = all((known["A"][i] == known["A"][j]) == (known["B"][i] == known["B"][j])
                             for i, j in combinations(positions, 2))
                assert direct == common_partition(known, positions), shape
            counts["geometry_audits"] += 1
        if not clean:
            continue
        counts["clean_scored"] += 1
        source_assessment = power.source_power(known, 15)
        if audit:
            power.audit_power(known, 15, source_assessment)
        compatible, forecasts, differing = source_assessment
        qualified = compatible and differing and min(map(len, forecasts)) >= 2
        if not qualified:
            continue
        counts["powered"] += 1
        upper = mask_upper_bound(known, shape_positions)
        if audit:
            assert upper == independent_bound(known, shape_positions)
        limit = len(matching(upper))
        upper_counts[limit] += 1
        if limit <= attained:
            continue
        assert upper == independent_bound(known, shape_positions)
        lower = resolve_lower_bound(sources, known, table, overrides, upper)
        witness = matching(lower)
        size = len(witness)
        checked_lower[size] += 1
        assert size <= limit
        if size > attained:
            attained = size
            example = dict(
                base=table, exceptions=overrides, forecasts=forecasts, differing=differing,
                matching=[(row.identifier, offset, order, legs) for row, offset, order, legs in witness],
                geometry=[lower[offset, row.width] for row, offset, _, _ in witness],
            )
    ceiling = max(upper_counts, default=0)
    assert attained <= ceiling
    # All candidates above the attainable maximum were evaluated at full history.
    report = dict(counts=counts, upper_capacity=upper_counts, checked_lower=checked_lower,
                  exact_maximum=attained, masked_ceiling=ceiling, witness=example)
    print(name, {k: v for k, v in report.items() if k != "witness"}, flush=True)
    return report


def main():
    started = perf_counter()
    hashes = {}
    sources, _ = crib.prior.load_sources(hashes)
    rows = crib.framing.passages(hashes)
    lengths = {panel: len(body) for panel, body in crib.framing.eye_bodies(hashes).items()}
    registered = full_history.candidate_sites(sources, rows, lengths)
    compiled = full_history.contexts(sources)
    tables, fixed_number, *_ = power.make_bank()
    fixed = tables[fixed_number]
    assert fixed == tuple((b + 2 * a) % 3 for a, b in product(range(3), repeat=2))
    histories = tuple(sorted({a + b for v, source in sources.items() for r, (_, a, b) in compiled[v].items()
                              if r >= source.start + 2}))
    known = known_cells(sources, compiled, fixed, {})
    assert known == crib.types(sources)
    positions = build_shape_positions(registered, known)
    experiments = {
        "fixed_0": (((fixed, changes) for changes in refinements(fixed, histories, 0)), 1),
        "fixed_1": (((fixed, changes) for changes in refinements(fixed, histories, 1)), 8),
        "fixed_2": (((fixed, changes) for changes in refinements(fixed, histories, 2)), 8),
        "arbitrary_1": (((table, changes) for table in tables for changes in refinements(table, histories, 1)), 16),
    }
    match_cache = {}
    results = {name: summarize_candidates(name, cohort, sources, compiled, registered, positions, samples, match_cache)
               for name, (cohort, samples) in experiments.items()}
    report = dict(histories=histories, results=results, wall_seconds=perf_counter() - started, input_sha256=hashes)
    crib.save("one_history.json", report)
    print("seconds", report["wall_seconds"])


if __name__ == "__main__":
    main()
