"""Exact atlas-row withdrawal bounds and physically disjoint cycle witnesses."""

from collections import Counter, defaultdict
from itertools import combinations
import time

import replay as audit
import periodic as primary

FIELD = 83


def supported_subsets(all_observations, row_count, period):
    """Grow only the subsets whose immediate predecessors are all feasible."""
    equations = primary.phase_edges(all_observations, period, primary.ZERO)
    support = [sum(1 << (row - 1) for row in obs.pair.rows) for obs in all_observations]
    viable = {()}
    tested = Counter()
    retained_sizes = {}

    for width in range(1, row_count + 1):
        next_level = set()
        for subset in sorted(viable):
            start = subset[-1] + 1 if subset else 1
            for row in range(start, row_count + 1):
                candidate = (*subset, row)
                if width > 1 and any(candidate[:i] + candidate[i+1:] not in viable
                                     for i in range(width - 1)):
                    continue
                bits = sum(1 << (item - 1) for item in candidate)
                terms = [edge for edge, provenance in zip(equations, support) if provenance & bits]
                tested[width] += 1
                system = primary.forest(period, terms)
                if not system.residuals:
                    next_level.add(candidate)
                    retained_sizes[candidate] = len(terms)
        if not next_level:
            break
        viable = next_level
    return retained_sizes, manual_rank_summary(viable, retained_sizes, tested)


def manual_rank_summary(maximal_size, sizes, tested):
    return {
        "checked": sum(tested.values()),
        "checked_by_row_count": dict(tested),
        "compatible_by_row_count": {0: 1, **Counter(map(len, sizes))},
        "largest": [{"rows": subset, "pairs": sizes.get(subset, 0)} for subset in sorted(maximal_size)],
        "minimum_rows_withdrawn": None,
    }


def independent_subsets(raw_rows, bodies, period):
    """Independent literal mask enumeration with singleton and pair pruning."""
    def exact(kept):
        rows = {r: raw_rows[r] for r in kept}
        pairs = audit.registration(rows)
        obs = audit.observations(bodies, pairs)
        _, _, _, errors = audit.check_system(obs, period, audit.ZERO)
        return None if errors else len(obs)

    safe = {}
    singletons = [row for row in raw_rows if exact((row,)) is not None]
    pair_conflicts = {
        sum(1 << singletons.index(row) for row in pair)
        for pair in combinations(singletons, 2) if exact(pair) is None
    }
    evaluated = 0
    for bits in range(1, 1 << len(singletons)):
        if any(bits & clash == clash for clash in pair_conflicts):
            continue
        kept = tuple(row for i, row in enumerate(singletons) if bits & (1 << i))
        count = exact(kept)
        evaluated += 1
        if count is not None:
            safe[kept] = count
    return safe, {
        "singletons": singletons, "incompatible_pairs_within_singletons": len(pair_conflicts),
        "masks_considered": (1 << len(singletons)) - 1, "eliminations_after_pair_pruning": evaluated,
    }


def parallel_losses(readings, period):
    buckets = defaultdict(Counter)
    for a, b, d in primary.phase_edges(readings, period, primary.ZERO):
        if a <= b:
            buckets[(a, b)][d] += 1
        else:
            buckets[(b, a)][-d % FIELD] += 1
    max_retained = sum(counts[0] if a == b else max(counts.values())
                       for (a, b), counts in buckets.items())
    return {
        "phase_buckets": len(buckets), "modal_retained": max_retained,
        "pair_withdrawal_lower_bound": len(readings) - max_retained,
        "conflicting_buckets": sum(any(label != 0 for label in counts) if a == b else len(counts) > 1
                                   for (a, b), counts in buckets.items()),
    }


def independent_parallel(readings, period):
    # Accumulate in a dense label table independently of the dictionary tally.
    classes = [[0] * FIELD for _ in range(period * period)]
    for (a, b, _), glyph_a, glyph_b in readings:
        left, right = a[1] % period, b[1] % period
        if left <= right:
            classes[left * period + right][(glyph_b - glyph_a) % FIELD] += 1
        else:
            classes[right * period + left][(glyph_a - glyph_b) % FIELD] += 1
    occupied = conflicts = best = 0
    for i, row in enumerate(classes):
        if not any(row):
            continue
        occupied += 1
        left, right = divmod(i, period)
        if left == right:
            best += row[0]
            conflicts += bool(sum(row[1:]))
        else:
            best += max(row)
            conflicts += sum(n > 0 for n in row) > 1
    return {
        "phase_buckets": occupied, "modal_retained": best, "pair_withdrawal_lower_bound": len(readings) - best,
        "conflicting_buckets": conflicts,
    }


def disjoint_cycle(readings, period):
    entries = primary.phase_edges(readings, period, primary.ZERO)
    adjacency = [[] for _ in range(period)]
    for index, (left, right, d) in enumerate(entries):
        if left != right:
            adjacency[left].append((right, index, 1, d))
            adjacency[right].append((left, index, -1, -d))

    for width in (3, 4):
        for start in range(period):
            def extend(vertices, terms, occupied, rows, groups, total):
                closing = len(vertices) == width
                for target, edge, sign, contribution in adjacency[vertices[-1]]:
                    if closing and target != start:
                        continue
                    if not closing and (target <= start or target in vertices):
                        continue
                    pair = readings[edge].pair
                    endpoints = {pair.left, pair.right}
                    if occupied & endpoints:
                        continue
                    support = next((row for row in pair.rows if row not in rows), None)
                    if support is None:
                        continue
                    with_groups = groups | {(pair.left[0], pair.right[0])}
                    with_terms = [*terms, (edge, sign, support)]
                    balance = (total + contribution) % FIELD
                    if closing:
                        if balance and len(with_groups) >= 2:
                            return width, balance, with_terms
                    else:
                        found = extend([*vertices, target], with_terms, occupied | endpoints,
                                       rows | {support}, with_groups, balance)
                        if found is not None:
                            return found
                return None

            witness = extend([start], [], set(), set(), set(), 0)
            if witness is not None:
                return witness
    return None


def replay_short(proof, readings, period, physical):
    if proof is None:
        return None
    width, remainder, terms = proof
    steps, endpoints, groups, legs, vertices = [], set(), set(), set(), []
    summed = 0
    for which, sign, row in terms:
        (a, b, provenance), g_a, g_b = readings[which]
        assert row in provenance and row not in legs and not endpoints.intersection((a, b))
        endpoints.update((a, b))
        legs.add(row)
        groups.add((a[0], b[0]))
        x, y = a[1] % period, b[1] % period
        start, end = (x, y) if sign == 1 else (y, x)
        if vertices:
            assert vertices[-1] == start
        else:
            vertices.append(start)
        vertices.append(end)
        difference = sign * (g_b - g_a) % FIELD
        summed = (summed + difference) % FIELD
        steps.append({
            "row": row, "left": [audit.PANELS[a[0]], a[1], g_a, physical[a]],
            "right": [audit.PANELS[b[0]], b[1], g_b, physical[b]], "sign": sign,
            "directed_phases": [start, end], "signed_difference": difference,
        })
    assert len(terms) == width and len(groups) >= 2 and len(set(vertices[:-1])) == width
    assert vertices[0] == vertices[-1] and summed == remainder != 0
    return {"terms": steps, "sum": remainder, "phases": vertices}


def run():
    began = time.monotonic()
    raw, train, _, all_pairs = audit.layouts()
    body, physical = audit.reconstruct_eye()
    (primary_train, _, primary_all), _ = primary.geometry()
    result = {}
    for period in primary.PERIODS:
        result[period] = {}
        for label, rows, pairs, main_pairs in (
            ("training", 9, train, primary_train), ("all_atlas", 18, all_pairs, primary_all)
        ):
            primary_obs = primary.observe(body, main_pairs)
            audit_obs = audit.observations(body, pairs)
            first, summary = supported_subsets(primary_obs, rows, period)
            second, independent = independent_subsets(
                {row: pairs for row, pairs in raw.items() if row <= rows}, body, period
            )
            assert first == second
            largest_width = len(summary["largest"][0]["rows"])
            summary["minimum_rows_withdrawn"] = rows - largest_width
            digest = primary.digest([[k, v] for k, v in sorted(first.items())])
            bound = parallel_losses(primary_obs, period)
            assert bound == independent_parallel(audit_obs, period)
            scope = {**summary, "independent": independent, "family_sha256": digest, "parallel": bound}
            if label == "training":
                short = disjoint_cycle(primary_obs, period)
                scope["short_disjoint_cycle"] = replay_short(short, audit_obs, period, physical)
            result[period][label] = scope
    primary.save("withdrawals", {
        "periods": result, "elapsed_seconds": time.monotonic() - began, "finished": primary.utc(),
    })
    for period, scopes in result.items():
        print(period, {name: {
            "minimum_rows_withdrawn": report["minimum_rows_withdrawn"],
            "largest": report["largest"], "parallel": report["parallel"],
            "short_cycle": report.get("short_disjoint_cycle"),
        } for name, report in scopes.items()})


if __name__ == "__main__":
    run()
