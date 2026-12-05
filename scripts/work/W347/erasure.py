"""Bound aligned crib damage without estimating a chart for the Eye Messages."""

import json
import random
import sys
from collections import Counter, defaultdict
from itertools import combinations
from time import perf_counter

from all_starts import coordinates, disjoint_score, grouping
from screen import (
    LABELS, OUT, Arm, Slice, atlas_rows, drawn_chart, first_indices,
    interval_disjoint, menu, read_eyes, source_arms, stage_opportunities,
)

BUDGET = 4


def indices(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def conflicts(tokens, glyphs):
    adjacency = [0] * len(tokens)
    for i, j in combinations(range(len(tokens)), 2):
        if (tokens[i] == tokens[j]) != (glyphs[i] == glyphs[j]):
            adjacency[i] |= 1 << j
            adjacency[j] |= 1 << i
    return adjacency


def sparse_search(a, b, left, right, threshold, terminal, cap):
    """Use a position conflict graph. Deletion of either endpoint is necessary."""
    split = len(a)
    glyphs = left + right
    known = defaultdict(int)
    for i, observation in enumerate(zip(a, left)):
        known[observation] |= 1 << i
    supported = [(1 << (split + j), known[(token, glyph)], j in terminal)
                 for j, (token, glyph) in enumerate(zip(b, right)) if (token, glyph) in known]
    need_terminal = bool(terminal)
    if len(supported) < threshold or (need_terminal and not any(end for _, _, end in supported)):
        return None
    adjacency = conflicts(a + b, glyphs)

    def enough(keep):
        retained = [end for bit, first, end in supported if keep & bit and keep & first]
        return len(retained) >= threshold and (not need_terminal or any(retained))

    def branch(keep, remaining):
        if supported and not enough(keep):
            return False
        degrees = [bit_count(adjacency[i] & keep) for i in range(len(glyphs))]
        # Degree is only defined on vertices still retained.
        first = max(indices(keep), key=degrees.__getitem__, default=None)
        if first is None or degrees[first] == 0:
            return True
        if remaining == 0:
            return False
        # Any vertex cover must hit as many cells as this disjoint-edge packing.
        unfinished = keep
        for _ in range(remaining + 1):
            pivot = next((i for i in indices(unfinished) if adjacency[i] & unfinished), None)
            if pivot is None:
                break
            other = next(indices(adjacency[pivot] & unfinished))
            unfinished ^= (1 << pivot) | (1 << other)
        else:
            return False
        second = max(indices(adjacency[first] & keep), key=degrees.__getitem__)
        return branch(keep ^ (1 << first), remaining - 1) or branch(keep ^ (1 << second), remaining - 1)

    universe = (1 << len(glyphs)) - 1
    return next((k for k in range(cap + 1) if branch(universe, k)), None)


def matching_search(a, b, left, right, threshold, terminal, cap):
    """Independent weighted matching objective with no chart kept or returned."""
    early, late = Counter(zip(a, left)), Counter(zip(b, right))
    closing = {(token, glyph) for j, (token, glyph) in enumerate(zip(b, right)) if j in terminal}
    rows, columns = defaultdict(dict), defaultdict(set)
    for token, glyph in early.keys() | late.keys():
        first, second = early[token, glyph], late[token, glyph]
        rows[token][glyph] = (first + second, second if first else 0, bool(first and (token, glyph) in closing))
        columns[glyph].add(token)
    used = set()
    global_profile = {(0, False): 0}
    for head in rows:
        if head in used:
            continue
        component = {head}
        pending = [head]
        while pending:
            token = pending.pop()
            adjacent = set().union(*(columns[glyph] for glyph in rows[token])) - component
            component.update(adjacent)
            pending.extend(adjacent)
        used.update(component)
        ordered = sorted(component, key=lambda token: (len(rows[token]), token))
        states = {(frozenset(), 0, False): 0}
        for token in ordered:
            choices = rows[token]
            weight = sum(item[0] for item in choices.values())
            next_states = {}
            for (occupied, cost, has_end), found in states.items():
                for glyph, (kept, predictions, is_end) in [*choices.items(), (None, (0, 0, False))]:
                    new_cost = cost + weight - kept
                    if new_cost > cap or glyph in occupied:
                        continue
                    new_occupied = occupied | {glyph} if glyph is not None else occupied
                    key = (new_occupied, new_cost, has_end or is_end)
                    next_states[key] = max(next_states.get(key, 0), found + predictions)
            states = next_states
        component_profile = {}
        for (_, cost, has_end), found in states.items():
            component_profile[cost, has_end] = max(component_profile.get((cost, has_end), 0), found)
        update = {}
        for (prior_cost, prior_end), prior_found in global_profile.items():
            for (cost, end), found in component_profile.items():
                if prior_cost + cost <= cap:
                    key = (prior_cost + cost, prior_end or end)
                    update[key] = max(update.get(key, 0), prior_found + found)
        global_profile = update
        if not global_profile:
            return None
    return min((cost for (cost, end), found in global_profile.items()
                if found >= threshold and (not terminal or end)), default=None)


def brute_erasures(a, b, left, right, threshold, terminal, cap):
    tokens, glyphs = a + b, left + right
    for k in range(cap + 1):
        for dropped in combinations(range(len(tokens)), k):
            remaining = tuple(i for i in range(len(tokens)) if i not in dropped)
            if first_indices(tuple(tokens[i] for i in remaining)) != first_indices(tuple(glyphs[i] for i in remaining)):
                continue
            known = {(tokens[i], glyphs[i]) for i in remaining if i < len(a)}
            linked = [i - len(a) for i in remaining if i >= len(a) and (tokens[i], glyphs[i]) in known]
            if len(linked) >= threshold and (not terminal or set(linked) & terminal):
                return k
    return None


def verify_minimum(a, b, left, right, threshold, terminal, cap):
    original = sparse_search(a, b, left, right, threshold, terminal, cap)
    assert original == matching_search(a, b, left, right, threshold, terminal, cap)
    return original


def controls(arms):
    rng = random.Random("W347:erasure-controls:v1")
    tiny = Counter()
    for i in range(96):
        a, b = [tuple(rng.choices("ABCDE", k=rng.randrange(2, 6))) for _ in range(2)]
        chart = drawn_chart(a + b, rng)
        left = tuple(chart[token] for token in a)
        right = [chart[token] for token in b]
        for j in rng.sample(range(len(b)), i % min(4, len(b))):
            right[j] = rng.choice(LABELS) if i % 2 else rng.choice(left)
        right = tuple(right)
        threshold = i % 3
        terminal = set(range(len(b) - 2, len(b))) if i % 2 else set()
        found = verify_minimum(a, b, left, right, threshold, terminal, BUDGET)
        assert found == brute_erasures(a, b, left, right, threshold, terminal, BUDGET)
        tiny[str(found)] += 1
    records = {}
    for arm in arms:
        a, b = arm.first, arm.second
        terminal = set(stage_opportunities(arm)["all_knowledge_cells"])
        results = []
        for planned in (*([1, 2, 3, 4] * 4), *([5] * 8), *([None] * 8)):
            chart = drawn_chart(a + b, rng)
            left = tuple(chart[token] for token in a)
            right = [chart[token] for token in b]
            if planned is None:
                types = tuple(dict.fromkeys(b))
                available = [glyph for glyph in LABELS if glyph not in left]
                other = dict(zip(types, rng.sample(available, len(types))))
                right = [other[token] for token in b]
            elif arm.width == 1:
                common = tuple(dict.fromkeys(token for token in b if token in a))
                available = [glyph for glyph in LABELS if glyph not in chart.values()]
                for token, fresh in zip(rng.sample(common, planned), rng.sample(available, planned)):
                    right[b.index(token)] = fresh
            else:
                isolated = [index for index, token in enumerate(b) if token not in a and b.count(token) == 1]
                selected = rng.sample(isolated, 2 * planned)
                pairs = list(zip(selected[::2], selected[1::2]))
                while any(abs(p - q) == 1 for p, q in pairs):
                    selected = rng.sample(isolated, 2 * planned)
                    pairs = list(zip(selected[::2], selected[1::2]))
                for x, y in pairs:
                    right[x] = right[y]
            right = tuple(right)
            assert all(x != y for x, y in zip(right, right[1:]))
            found = verify_minimum(a, b, left, right, arm.threshold, terminal, BUDGET)
            expected = planned if planned in (1, 2, 3, 4) else None
            assert found == expected
            if planned == 5:
                assert verify_minimum(a, b, left, right, arm.threshold, terminal, 5) == 5
            results.append([planned, found])
        records[arm.name] = results
    return {"tiny": tiny, "full": records}


def feasible_local(tokens, eyes, csv_eyes):
    viable = []
    for panel, body in enumerate(eyes):
        for start in range(1, len(body) - len(tokens) + 1):
            place = Slice(panel, start, start + len(tokens))
            glyphs = place.take(eyes)
            predicted = sparse_search(tokens, (), glyphs, (), 0, set(), BUDGET)
            independently = matching_search(tokens, (), place.take(csv_eyes), (), 0, set(), BUDGET)
            assert predicted == independently
            if predicted is not None:
                viable.append((place, glyphs, predicted))
    return viable


def prepared(arm, eyes, replay):
    left = feasible_local(arm.first, eyes, replay)
    right = feasible_local(arm.second, eyes, replay)
    glyph_index = [defaultdict(int) for _ in arm.second]
    for j, (_, glyphs, _) in enumerate(right):
        for table, glyph in zip(glyph_index, glyphs):
            table[glyph] |= 1 << j
    left_entries = []
    for a, glyphs, floor in left:
        prefilter = 0
        for j, (b, _, right_floor) in enumerate(right):
            if floor + right_floor <= BUDGET and interval_disjoint(a, b):
                prefilter |= 1 << j
        choices = defaultdict(set)
        for token, glyph in zip(arm.first, glyphs):
            choices[token].add(glyph)
        left_entries.append((a, glyphs, prefilter, choices))
    return left_entries, right, glyph_index


def quick_pairs(arm, left, right, glyph_index, terminal):
    found = []
    for a, left_glyphs, admitted, choices in left:
        if not admitted:
            continue
        counts = [admitted] + [0] * arm.threshold
        end = 0
        for i, token in enumerate(arm.second):
            if token not in choices:
                continue
            population = 0
            for glyph in choices[token]:
                population |= glyph_index[i].get(glyph, 0)
            if i in terminal:
                end |= population
            for k in range(arm.threshold, 0, -1):
                counts[k] |= counts[k - 1] & population
        for j in indices(counts[arm.threshold] & end):
            b, right_glyphs, _ = right[j]
            found.append((a, b, left_glyphs, right_glyphs))
    return found


def full_audit(arm, eyes, replay, local_left, local_right, terminal, candidates):
    left_lookup = {a: matching_search(arm.first, (), a.take(replay), (), 0, set(), BUDGET)
                   for a, _, _, _ in local_left}
    right_lookup = {b: floor for b, _, floor in local_right}
    n, m = len(arm.first), len(arm.second)
    raw_left = [Slice(p, i, i + n) for p, body in enumerate(replay) for i in range(1, len(body) - n + 1)]
    raw_right = [Slice(p, j, j + m) for p, body in enumerate(replay) for j in range(1, len(body) - m + 1)]
    right = [(slab, tuple(zip(arm.second, slab.take(replay))), right_lookup.get(slab)) for slab in raw_right]
    raw_max, raw_max_terminal, pair_count = 0, 0, 0
    viable = []
    for a in raw_left:
        supports = set(zip(arm.first, a.take(replay)))
        floor = left_lookup.get(a)
        for b, observed, right_floor in right:
            if a.panel == b.panel and max(a.start, b.start) < min(a.stop, b.stop):
                continue
            pair_count += 1
            matched = [j for j, item in enumerate(observed) if item in supports]
            raw_max = max(raw_max, len(matched))
            has_end = any(j in terminal for j in matched)
            if has_end:
                raw_max_terminal = max(raw_max_terminal, len(matched))
            if (has_end and len(matched) >= arm.threshold and floor is not None and right_floor is not None
                    and floor + right_floor <= BUDGET):
                viable.append((a, b, a.take(eyes), b.take(eyes)))
    assert viable == candidates
    return {"raw_prediction_max": raw_max, "raw_prediction_max_with_terminal": raw_max_terminal,
            "ordered_nonoverlapping_pairs": pair_count}


def register_rows(arm, eyes, replay, terminal):
    rows = []
    for placement in menu(arm, atlas_rows()):
        a, b = placement.first, placement.second
        x, y = a.take(eyes), b.take(eyes)
        assert (x, y) == (a.take(replay), b.take(replay))
        minimum = verify_minimum(arm.first, arm.second, x, y, arm.threshold, terminal, BUDGET)
        rows.append([placement.name, minimum])
    return rows


def renamed(arm, rng):
    groups, _, _, _, _ = grouping(arm)
    names = {}
    for group in groups.values():
        after = list(group)
        rng.shuffle(after)
        names.update(zip(group, after))
    return Arm(arm.name, arm.first, tuple(names[token] for token in arm.second), arm.width)


def bit_count(value):
    if hasattr(int, "bit_count"):
        return value.bit_count()
    return bin(value).count("1")


def main(start_utc):
    start = perf_counter()
    arms = source_arms()[:2]
    control = controls(arms)
    eyes, replay = read_eyes()
    libraries = {arm.name: prepared(arm, eyes, replay) for arm in arms}
    terminals = {arm.name: set(stage_opportunities(arm)["all_knowledge_cells"]) for arm in arms}
    observed = {}
    for arm in arms:
        left, right, glyph_index = libraries[arm.name]
        terminal = terminals[arm.name]
        candidates = quick_pairs(arm, left, right, glyph_index, terminal)
        audit = full_audit(arm, eyes, replay, left, right, terminal, candidates)
        successes = defaultdict(list)
        for a, b, x, y in candidates:
            assert (x, y) == (a.take(replay), b.take(replay))
            need = verify_minimum(arm.first, arm.second, x, y, arm.threshold, terminal, BUDGET)
            if need is not None:
                successes[need].append((a, b))
        calls = [pair for group in successes.values() for pair in group]
        registered = register_rows(arm, eyes, replay, terminal)
        observed[arm.name] = {"local_viable": [len(left), len(right)],
                              "local_pair_menu": sum(bit_count(entry[2]) for entry in left),
                              "joint_candidates_audited": len(candidates), "raw_audit": audit,
                              "by_minimum_erasures": {k: coordinates(group) for k, group in successes.items()},
                              "registered": registered, "score": disjoint_score(calls)}
    selection = max(value["score"] for value in observed.values())
    rng = random.Random("W347:erasure-null:v1")
    nulls = []
    for repeat in range(399):
        record = []
        for arm in arms:
            fake = renamed(arm, rng)
            terminal = terminals[arm.name]
            candidates = quick_pairs(fake, *libraries[arm.name], terminal)
            matches = []
            for a, b, x, y in candidates:
                need = sparse_search(fake.first, fake.second, x, y, fake.threshold, terminal, BUDGET)
                if repeat % 19 == 0 or need is not None:
                    assert need == matching_search(fake.first, fake.second, x, y, fake.threshold, terminal, BUDGET)
                if need is not None:
                    matches.append((a, b))
            record.append([disjoint_score(matches), len(matches), len(candidates)])
        nulls.append(record)
    null_maxima = Counter(max(entry[0] for entry in row) for row in nulls)
    upper_tail = (1 + sum(n for score, n in null_maxima.items() if score >= selection)) / 400
    result = {"started_utc": start_utc, "wall_seconds": perf_counter() - start, "controls": control,
              "eye": observed, "eye_score": selection, "nulls": nulls,
              "null_score_histogram": null_maxima, "inclusive_tail": upper_tail}
    OUT.joinpath("erasures.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in ("eye_score", "null_score_histogram", "inclusive_tail", "wall_seconds")}))


if __name__ == "__main__":
    main(sys.argv[1])
