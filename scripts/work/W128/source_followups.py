"""Exact weak-profile reassignment and occurrence-level source locality."""

from bisect import bisect_left
from collections import Counter, defaultdict, deque
from fractions import Fraction
from itertools import combinations, product
from math import comb, prod
import time

from screen import (PAIRS, RESULTS, corpus_slots, form, mask_table, occupied_rows,
                    possible_rows, source, utc, write)


def pair_vector(weak):
    mask = weak | 2
    return tuple(int((mask >> a) & (mask >> b) & 1) for a, b in PAIRS)


ZERO = (0,) * len(PAIRS)


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def score(vector):
    return sum(comb(n, 2) for n in vector)


def choose_donors(profiles, recipients):
    choices = Counter()
    for selected in combinations(profiles, recipients):
        counts = ZERO
        for mask in selected:
            counts = add(counts, pair_vector(mask))
        choices[counts] += 1
    return choices


def combinations_by_type(profiles, recipients):
    palette = sorted(Counter(profiles).items())
    choices = Counter()
    for doses in product(*(range(min(recipients, count) + 1) for _, count in palette)):
        if sum(doses) != recipients:
            continue
        counts = tuple(sum(dose * pair_vector(mask)[index] for (mask, _), dose in zip(palette, doses))
                       for index in range(len(PAIRS)))
        choices[counts] += prod(comb(count, dose) for (_, count), dose in zip(palette, doses))
    return choices


def convolve(left, right, combine):
    counts = Counter()
    for a, count_a in left.items():
        for b, count_b in right.items():
            counts[combine(a, b)] += count_a * count_b
    return counts


def profile_null(rows, masks, banded):
    endpoints = Counter(stem for row in rows for stem in row[:2])
    groups = defaultdict(list)
    observed = {"back": ZERO, "front": ZERO}
    for strong, weak, side, *_ in rows:
        if endpoints[strong] != 1 or endpoints[weak] != 1:
            continue
        length = len(strong)
        length_key = (0 if length <= 5 else 1 if length <= 8 else 2) if banded else length
        anchor = bool(masks[strong] & 2)
        profile = masks[weak] & 13
        groups[side, strong[-1], length_key].append((anchor, profile))
        if anchor:
            observed[side] = add(observed[side], pair_vector(profile))
    by_harmony = {"back": Counter({ZERO: 1}), "front": Counter({ZERO: 1})}
    active = []
    audits = []
    for (side, vowel, length), group in sorted(groups.items()):
        slots = sum(anchor for anchor, _ in group)
        profiles = [profile for _, profile in group]
        expected_weight = comb(len(profiles), slots)
        distribution = choose_donors(profiles, slots)
        independent = combinations_by_type(profiles, slots)
        assert distribution == independent and sum(distribution.values()) == expected_weight
        by_harmony[side] = convolve(by_harmony[side], distribution, add)
        if len(distribution) > 1:
            active.append(len(group))
        audits.append([side, vowel, length, len(group), slots, len(distribution), expected_weight])
    by_score = []
    for counts in by_harmony.values():
        weights = Counter()
        for vector, mass in counts.items():
            weights[score(vector)] += mass
        by_score.append(weights)
    combined = convolve(by_score[0], by_score[1], lambda a, b: a + b)
    observed_score = sum(map(score, observed.values()))
    tail = sum(mass for value, mass in combined.items() if value >= observed_score)
    total = sum(combined.values())
    assert total == prod(group[-1] for group in audits)
    return {
        "edges": sum(map(len, groups.values())), "strata": len(groups),
        "active_strata": len(active), "edges_in_active_strata": sum(active),
        "group_audits": audits, "score_mass": dict(sorted(combined.items())),
        "observed": observed_score, "tail_mass": tail, "total_mass": total,
        "exact_tail": str(Fraction(tail, total)), "p": tail / total,
    }


def enumerate_grids(masks, rows):
    groups = defaultdict(list)
    for row, mask in occupied_rows(masks, rows):
        for a, b in PAIRS:
            if (mask >> a) & (mask >> b) & 1:
                groups[row[2], a, b].append(row)
    return sorted((one, two, a, b)
                  for (_, a, b), members in groups.items()
                  for one, two in combinations(members, 2))


def grid_words(grid):
    first, second, a, b = grid
    return [form(row, role) for row in (first, second) for role in (a, b)]


def window(occurrences):
    events = sorted((line, kind) for kind, lines in enumerate(occurrences) for line in lines)
    counter = Counter()
    queue = deque()
    best = None
    for event in events:
        queue.append(event)
        counter[event[1]] += 1
        while len(counter) == len(occurrences):
            low, kind = queue.popleft()
            candidate = event[0] - low + 1, low, event[0]
            best = candidate if best is None else min(best, candidate)
            counter[kind] -= 1
            if counter[kind] == 0:
                del counter[kind]
    return best


def successor_span(occurrences):
    best = None
    if not all(occurrences):
        return None
    for start in sorted(set().union(*occurrences)):
        indexes = [bisect_left(lines, start) for lines in occurrences]
        if any(index == len(lines) for index, lines in zip(indexes, occurrences)):
            break
        stop = max(lines[index] for index, lines in zip(indexes, occurrences))
        candidate = stop - start + 1, start, stop
        best = candidate if best is None else min(best, candidate)
    return best


def locality(slots, grids):
    by_word = defaultdict(lambda: defaultdict(set))
    for token, _, _, _ in slots:
        by_word[token.word][token.rune].add(token.line)
    for family in by_word.values():
        for rune, lines in family.items():
            family[rune] = sorted(lines)
    observed = []
    for grid in grids:
        words = grid_words(grid)
        families = [by_word[word] for word in words]
        # A rare spelling collision still needs distinct token word types in a grid.
        if len(set(words)) != 4:
            raise RuntimeError(f"non-distinct corpus grid words {words}")
        pooled = [sorted(line for lines in family.values() for line in lines) for family in families]
        pooled_min = window(pooled)
        assert pooled_min == successor_span(pooled)
        same_rune = []
        for rune in sorted(set.intersection(*(set(family) for family in families))):
            observed_lines = [family[rune] for family in families]
            decision = window(observed_lines)
            assert decision == successor_span(observed_lines)
            same_rune.append((*decision, rune))
        observed.append({"grid": grid, "words": words, "pooled": pooled_min,
                         "within_rune": min(same_rune) if same_rune else None,
                         "runes_with_grid": len(same_rune)})
    return observed


def disjoint(records):
    seen_stems = set()
    seen_words = set()
    picked = []
    for record in records:
        grid = record["grid"]
        stems = set(grid[0][:2] + grid[1][:2])
        words = set(grid_words(grid))
        if len(stems) == len(words) == 4 and not stems & seen_stems and not words & seen_words:
            picked.append(record)
            seen_stems.update(stems)
            seen_words.update(words)
    return picked


def directional(train, test, rows):
    train_grids = enumerate_grids(mask_table(train), rows)
    by_stem = defaultdict(set)
    first_token = {}
    for token, stem, _, role in test:
        by_stem[stem].add(role)
        first_token.setdefault(token.word, token.line)
    candidates = []
    for grid in train_grids:
        row_one, row_two, a, b = grid
        if 1 not in by_stem[row_one[0]] or 1 not in by_stem[row_two[0]]:
            continue
        words = grid_words(grid)
        if all(word in first_token for word in words[:3]):
            candidates.append({"grid": grid, "words": words,
                               "known_lines": [first_token[word] for word in words[:3]]})
    picked = disjoint(candidates)
    for record in candidates:
        record["completion_line"] = first_token.get(record["words"][3])
        row, _, role = record["grid"][1:]
        cell_stem = row[0 if role == 1 else 1]
        assert bool(record["completion_line"]) == (role in by_stem[cell_stem])
    return {
        "train_grids": len(train_grids), "opportunities": len(candidates),
        "completions": sum(record["completion_line"] is not None for record in candidates),
        "disjoint": picked, "disjoint_completions": sum(record["completion_line"] is not None
                                                       for record in picked),
        "records": candidates,
    }


if __name__ == "__main__":
    absolute_start = utc()
    start = time.monotonic()
    _, tokens = source()
    slots = corpus_slots(tokens)
    masks = mask_table(slots)
    rows = possible_rows(masks)
    nulls = {label: profile_null(rows, masks, banded)
             for label, banded in (("exact-length", False), ("length-band", True))}
    result = {"followup": "B", "started_utc": absolute_start, "finished_utc": utc(),
              "seconds": time.monotonic() - start, "nulls": nulls,
              "robust_enrichment": all(entry["p"] <= .025 for entry in nulls.values())}
    write(RESULTS / "profile_null.json", result)
    print({name: (value["observed"], value["p"], value["edges_in_active_strata"])
           for name, value in nulls.items()})

    absolute_start = utc()
    start = time.monotonic()
    grids = enumerate_grids(masks, rows)
    windows = locality(slots, grids)
    independent = disjoint(windows)
    limits = {}
    for name, subset in (("pooled-grids", windows), ("disjoint-grids", independent)):
        limits[name] = {scope: [sum(r[scope] is not None and r[scope][0] <= cap for r in subset)
                                for cap in (4, 16, 128)] for scope in ("pooled", "within_rune")}
    half1, half2 = ([slot for slot in slots if slot[0].half == h] for h in range(2))
    transfer = {"I–XXV to XXVI–L": directional(half1, half2, rows),
                "XXVI–L to I–XXV": directional(half2, half1, rows)}
    result = {
        "followup": "C", "started_utc": absolute_start, "finished_utc": utc(),
        "seconds": time.monotonic() - start, "caps_inclusive_lines": [4, 16, 128],
        "counts": limits, "windows": windows, "directional": transfer,
        "locality_qualified": limits["disjoint-grids"]["within_rune"][-1] >= 8,
        "directional_qualified": all(len(t["disjoint"]) >= 8
                                     and 4 * t["disjoint_completions"] >= 3 * len(t["disjoint"])
                                     for t in transfer.values()),
    }
    write(RESULTS / "locality.json", result)
    print(limits)
    print({name: (counts["opportunities"], counts["completions"], len(counts["disjoint"]),
                  counts["disjoint_completions"]) for name, counts in transfer.items()})
