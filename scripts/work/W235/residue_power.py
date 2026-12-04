"""Exhaust the W099 residue-table family for source forecast and core power."""

import sys
from collections import Counter, defaultdict
from itertools import combinations, product
from time import perf_counter

import crib
from scripts.work.W235 import replay

sys.path.insert(0, str(crib.ROOT / "scripts/work/W099"))
from table_bank import histories, make_bank


VERSIONS = "AB"
INCOMING = tuple(product(range(3), repeat=2))


def canonical(items):
    unique = tuple(dict.fromkeys(items))
    return tuple(unique.index(item) for item in items)


def all_types(source, table, incoming):
    residues = incoming + tuple(crib.model.RANK[letter] % 3 for letter in source.full)
    tagged = tuple((letter, table[older * 3 + newer])
                   for letter, older, newer in zip(source.full, residues, residues[1:]))
    return dict(enumerate(tagged, source.start))


def clean_histories(source, table):
    candidates = [all_types(source, table, incoming) for incoming in INCOMING]
    return [typed for typed in candidates if crib.no_doubles(list(typed.values()))]


def reference_positions(typed, stop):
    seen = {}
    for r in range(stop):
        seen.setdefault(typed[r], r)
    return {r: seen[item] for r, item in typed.items() if not 0 <= r < stop and item in seen}


def source_power(typed, stop):
    train_a, train_b = [tuple(typed[v][r] for r in range(stop)) for v in VERSIONS]
    compatible = canonical(train_a) == canonical(train_b)
    references = [reference_positions(typed[v], stop) for v in VERSIONS]
    a, b = references
    differences = tuple(r for r in sorted(a.keys() & b.keys()) if a[r] != b[r]) if compatible else ()
    return compatible, references, differences


def audit_power(typed, stop, actual):
    shared = [tuple(typed[v][r] for r in range(stop)) for v in VERSIONS]
    same = replay.equality_pairs(dict(enumerate(shared[0]))) == replay.equality_pairs(dict(enumerate(shared[1])))
    golden_refs = []
    expected_forecasts = []
    # Bind the same emitted glyphs to both proposed variants for the alternate-forecast comparison.
    alphabet = sorted(set(shared[0]))
    glyphs = [82 - alphabet.index(item) for item in shared[0]]
    for version, train in zip(VERSIONS, shared):
        buckets = defaultdict(list)
        for i, item in enumerate(train):
            buckets[item].append(i)
        known = {r: buckets[item][0] for r, item in typed[version].items()
                 if r not in range(stop) and item in buckets}
        golden_refs.append(known)
        expected_forecasts.append({r: glyphs[i] for r, i in known.items()})
    a, b = expected_forecasts
    differences = tuple(r for r in sorted(a.keys() & b.keys()) if a[r] != b[r]) if same else ()
    assert actual == (same, golden_refs, differences)


def core_slice(typed, first, stop):
    return {r: item for r, item in typed.items() if first <= r < stop}


def distinct_core_histories(histories, offset, width):
    shapes = {}
    for typed in histories:
        visible = core_slice(typed, -offset, width - offset)
        shapes.setdefault(canonical(tuple(visible.values())), typed)
    return tuple(shapes.values())


def latent_core(visible, offset, width):
    first, stop = -offset, width - offset
    covered = [core_slice(typed, first, stop) for typed in visible]
    parents = {r: r for r in range(first, stop)}

    def root(r):
        while parents[r] != r:
            r = parents[r]
        return r

    for half in covered:
        references = {}
        for r, item in half.items():
            earlier = references.setdefault(item, r)
            parents[root(r)] = root(earlier)
    by_position = {r: root(r) for r in parents}
    for half in covered:
        if len(set(half.values())) != len({by_position[r] for r in half}):
            return None
    core = canonical(tuple(by_position.values()))
    return core if crib.no_doubles(core) else None


def independent_feasible(visible, offset, width):
    first, end = -offset, width - offset
    a, b = (core_slice(seq, first, end) for seq in visible)
    overlap = sorted(a.keys() & b.keys())
    if any((a[i] == a[j]) != (b[i] == b[j]) for i, j in combinations(overlap, 2)):
        return False
    for i in range(first, end - 1):
        j = i + 1
        if (i in a and j in a and a[i] == a[j]) or (i in b and j in b and b[i] == b[j]):
            return False
        if i in a and j in b and any(a[i] == a[k] and b[j] == b[k] for k in overlap):
            return False
        if i in b and j in a and any(b[i] == b[k] and a[j] == a[k] for k in overlap):
            return False
    return True


def realize(typed, core, offset):
    first = -offset
    core_by_pos = dict(enumerate(core, first))
    chart = {item: core_by_pos[pos] for pos, item in typed.items() if pos in core_by_pos}
    for item in typed.values():
        if item not in chart:
            chart[item] = max((*core, *chart.values())) + 1
    assert max(chart.values()) < 83
    full = {pos: chart[item] for pos, item in typed.items()}
    inverse = {glyph: item for item, glyph in chart.items()}
    assert len(chart) == len(inverse)
    assert all(inverse[full[pos]] == item for pos, item in typed.items())
    assert crib.no_doubles(list(full.values()))
    assert all(full[pos] == glyph for pos, glyph in core_by_pos.items() if pos in full)
    whole_core = {r: full.get(r, glyph) for r, glyph in core_by_pos.items()}
    assert crib.no_doubles(list(whole_core.values()))
    return full


def projection(visible, first, end, observed):
    types = core_slice(visible, first, end)
    tags = tuple(types.values())
    glyphs = tuple(observed[r - first] for r in types)
    equal = canonical(tags) == canonical(glyphs)
    audited = replay.equality_pairs(dict(enumerate(tags))) == replay.equality_pairs(dict(enumerate(glyphs)))
    assert audited == equal
    return equal


def check_distinction_inside_core(typed, stop, differences, refs, offset, width):
    first, end = -offset, width - offset
    for site in differences:
        a, b = refs[0][site], refs[1][site]
        if all(first <= r < end for r in (site, a, b)):
            assert typed["A"][site] == typed["A"][a] and typed["B"][site] != typed["B"][a]
            assert typed["B"][site] == typed["B"][b] and typed["A"][site] != typed["A"][b]
            return True
    return False


def main():
    started = perf_counter()
    hashes = {}
    sources, _ = crib.prior.load_sources(hashes)
    rows = crib.framing.passages(hashes)
    bodies = crib.framing.eye_bodies(hashes)
    actual_windows = crib.framing.atlas_windows(bodies, rows)
    tables, fixed_id, _, _, _ = make_bank()
    assert len(tables) == 3281 and list(tables) == sorted(tables)
    assert {canonical(seq) for seq in product(range(3), repeat=9)} == set(tables)
    for source in sources.values():
        assert histories(source.full) == tuple(
            (crib.model.RANK[("AA" + source.full)[i]] % 3) * 3 + crib.model.RANK[("AA" + source.full)[i + 1]] % 3
            for i in range(len(source.full))
        )
    shape_bases = sorted({(offset, row.width) for offset in crib.prior.OFFSETS for row in rows})
    lengths = range(len(sources["A"].clause), len(sources["A"].clause + sources["A"].noun) + 1)
    assert tuple(lengths) == tuple(range(15, 22))
    counts = {stop: Counter() for stop in lengths}
    forecasts = {stop: Counter() for stop in lengths}
    row_capacity = {stop: Counter() for stop in lengths}
    registration_counts = {stop: Counter() for stop in lengths}
    samples = {}
    fixed = {}
    rigid_counts = Counter()
    for number, table in enumerate(tables):
        clean_types = {v: clean_histories(source, table) for v, source in sources.items()}
        known = {v: {r: item for r, item in all_types(source, table, (0, 0)).items()
                     if r >= source.start + 2} for v, source in sources.items()}
        both_clean = all(clean_types.values())
        rigid_counts["A_no_double"] += bool(clean_types["A"])
        rigid_counts["B_no_double"] += bool(clean_types["B"])
        rigid_counts["both_no_double"] += both_clean
        powers = {}
        for stop in lengths:
            assessment = source_power(known, stop)
            audit_power(known, stop, assessment)
            compatible, refs, diffs = assessment
            can_distinguish = compatible and bool(diffs) and min(map(len, refs)) >= 2
            counts[stop].update(clause_partitions_equal=int(compatible), enough_forecasts=int(min(map(len, refs)) >= 2),
                                distinct_forecast=int(can_distinguish),
                                source_qualified=int(can_distinguish and both_clean))
            forecasts[stop][f"{len(refs[0])},{len(refs[1])}"] += 1
            if can_distinguish and both_clean:
                powers[stop] = (refs, diffs)
            if number == fixed_id:
                fixed[stop] = dict(clause_partitions_equal=compatible, references=refs, differences=diffs,
                                   clean_history_counts={v: len(x) for v, x in clean_types.items()})
        if not powers:
            continue
        feasible = {}
        for offset, width in shape_bases:
            branches = [distinct_core_histories(clean_types[v], offset, width) for v in VERSIONS]
            for a, b in product(*branches):
                core = latent_core((a, b), offset, width)
                assert (core is not None) == independent_feasible((a, b), offset, width)
                rigid_counts["history_pair_checks"] += 1
                if core is not None:
                    realized = [realize(types, core, offset) for types in (a, b)]
                    feasible[offset, width] = (core, realized, (a, b))
                    break
            if rigid_counts["powered_tables"] < 16:
                # Check that grouping histories by their realized core partitions preserves the decision.
                direct = any(independent_feasible((a, b), offset, width)
                             for a, b in product(clean_types["A"], clean_types["B"]))
                assert direct == ((offset, width) in feasible)
                rigid_counts["ungrouped_shape_audits"] += 1
        rigid_counts["powered_tables"] += 1
        for stop, (refs, differences) in powers.items():
            supported_rows = set()
            edges = set()
            projected = []
            for row in rows:
                windows = actual_windows[row.identifier]
                for offset in crib.prior.OFFSETS:
                    orders = [order for order in ("AB", "BA") if all(
                        0 <= start + offset + sources[v].start <= start + offset + sources[v].stop <= len(bodies[panel])
                        for (panel, start), v in zip(row.legs, order))]
                    is_feasible = (offset, row.width) in feasible
                    if check_distinction_inside_core(known, stop, differences, refs, offset, row.width):
                        assert not is_feasible
                    if not (is_feasible and orders):
                        continue
                    supported_rows.add((row.identifier, offset))
                    registration_counts[stop][f"{row.identifier}:{offset}"] += 1
                    edges.add(tuple(sorted(row.body_pair)))
                    for order in orders:
                        if all(projection(known[v], -offset, row.width - offset, window)
                               for v, window in zip(order, windows)):
                            projected.append((row.identifier, offset, order))
                    if stop not in samples:
                        core, full, visible = feasible[offset, row.width]
                        assert visible[0].keys() == full[0].keys()
                        for r in differences:
                            for item in full:
                                assert item[refs[0][r]] != item[refs[1][r]]
                        samples[stop] = dict(table=table, table_index=number, row=row.identifier, offset=offset,
                                             core=core, full=full, types=visible, differences=differences)
            capacity = replay.max_disjoint(tuple(sorted(edges)))
            row_capacity[stop][capacity] += 1
            counts[stop].update(
                some_isomorphic_core=int(bool(supported_rows)), at_least_two_disjoint=int(capacity >= 2),
                supported_registrations=len(supported_rows), actual_core_proposals=len(projected),
                some_actual_core_proposal=int(bool(projected)),
            )
    report = dict(input_sha256=hashes, fixed_table=tables[fixed_id], fixed_id=fixed_id, tables=len(tables),
                  no_double=rigid_counts, counts=counts, forecast_counts=forecasts, capacity=row_capacity,
                  registrations=registration_counts, fixed=fixed, samples=samples, wall_seconds=perf_counter() - started)
    crib.save("residue_power.json", report)
    for stop in lengths:
        print(stop, counts[stop], "capacity", row_capacity[stop])
    print("history", rigid_counts, "runtime", report["wall_seconds"])


if __name__ == "__main__":
    main()
