"""One-glyph alternative witnesses and independent finite replay for W365."""

import json
import random
from collections import Counter
from itertools import product
from time import perf_counter

from replay import equality_matrix, equality_prefixes, physical_input
from screen import (
    ALPHABET, NULL_COUNT, OUT, PANELS, PREFIX, WIDTHS, dump, fingerprints, legal_draw,
    match, merge_components, no_doubles, planted_packet, read_eyes, shuffles,
)


def shape(tile):
    names = {}
    return tuple(names.setdefault(x, len(names)) for x in tile)


def segments(span, width):
    return span[:width], span[width:2 * width], span[2 * width:]


def exact_rule(span, width, minimum_ties, minimum_held):
    a, b, c = segments(span, width)
    if width - len(set(a)) < minimum_ties or not (shape(a) == shape(b) == shape(c)):
        return False
    held, forward, inverse = match(a, b, c)
    return len(held) >= minimum_held and not (forward or inverse)


def untouched_sources(a, b, start, width):
    first = {value for i, value in enumerate(a) if start not in (i, i + width)}
    second = {value for i, value in enumerate(b) if start not in (i + width, i + 2 * width)}
    return len(first & second)


def witnesses(span, width, outer, alphabet, minimum_ties, minimum_held):
    tiles = segments(span, width)
    forms = [shape(tile) for tile in tiles]
    results = []
    for tile_index, current in enumerate(tiles):
        i, j = sorted({0, 1, 2} - {tile_index})
        target = forms[i]
        if target != forms[j] or width - len(set(target)) < minimum_ties:
            continue
        for position, old_label in enumerate(current):
            kept = tuple(k for k in range(width) if k != position)
            if shape(tuple(current[k] for k in kept)) != shape(tuple(target[k] for k in kept)):
                continue
            equivalents = {current[k] for k in kept if target[k] == target[position]}
            options = equivalents or (set(alphabet) - {current[k] for k in kept})
            index = tile_index * width + position
            before = span[index - 1] if index else outer[0]
            after = span[index + 1] if index + 1 < len(span) else outer[1]
            for label in sorted(options - {old_label, before, after}):
                revised = span[:index] + (label,) + span[index + 1:]
                a, b, c = segments(revised, width)
                held, forward, inverse = match(a, b, c)
                if len(held) >= minimum_held and not (forward or inverse):
                    untouched = untouched_sources(a, b, index, width)
                    results.append((index, label, len(held), untouched))
    return sorted(results)


def scan(bodies, detail=False):
    totals = Counter()
    evidence = []
    for panel, body in zip(PANELS, bodies):
        cache = fingerprints(body, WIDTHS, PREFIX)
        repaired = []
        for width in WIDTHS:
            for start in range(PREFIX, len(body) - 3 * width + 1):
                totals["menu"] += 1
                end = start + 3 * width
                first = cache[start][:width]
                second = cache[start + width][:width]
                third = cache[start + 2 * width][:width]
                paired_forms = ((first, second), (first, third), (second, third))
                if not any(a == b and width - max(a) - 1 >= 3 for a, b in paired_forms):
                    continue
                totals["shortlisted"] += 1
                span = body[start:end]
                exact = exact_rule(span, width, 3, 3)
                found = [] if exact else witnesses(
                    span, width, (body[start - 1], body[end] if end < len(body) else None),
                    ALPHABET, 3, 3,
                )
                robust = any(untouched >= 3 for _, _, _, untouched in found)
                totals["already_exact"] += exact
                totals["repaired"] += bool(found)
                totals["robust"] += robust
                totals["witnesses"] += len(found)
                row = {
                    "panel": panel, "start": start, "width": width, "exact": exact,
                    "choices": [list(x) for x in found], "pass": robust,
                }
                if detail:
                    evidence.append(row)
                if found:
                    repaired.append(row)
        components = merge_components(repaired)
        count = sum(group["pass"] > 0 for group in components)
        totals["components"] += count
        totals["panel_calls"] += count > 0
    return dict(totals), evidence


def substitute(body, position, label):
    return body[:position] + (label,) + body[position + 1:]


def controls():
    result = []
    for i in range(24):
        rng = random.Random(36541000 + i)
        positive, negative, targets, _ = planted_packet(i)
        altered = [list(positive), list(negative)]
        edits = []
        for target in targets:
            p, lo, width = (target[k] for k in ("panel", "start", "width"))
            hi = lo + 3 * width

            def proposal(body, position=None):
                pos = rng.randrange(lo, hi) if position is None else position
                replacement = rng.choice([x for x in ALPHABET if x != body[pos]])
                return pos, replacement

            for arm, body in enumerate((positive[p], negative[p])):
                pos, new = legal_draw(
                    lambda: proposal(body, pos if arm else None),
                    lambda item: no_doubles(substitute(body, *item))
                    and not exact_rule(substitute(body, *item)[lo:hi], width, 3, 3),
                )
                altered[arm][p] = substitute(body, pos, new)
            edits.append((p, lo, width, pos, positive[p][pos]))
        result.append((i, altered, edits))
    return result


def control_scores(cases):
    scores = []
    for i, altered, edits in cases:
        true, false = [scan(packet, detail=True) for packet in altered]
        calls = []
        for p, lo, width, position, original in edits:
            match_row = next(
                row for row in true[1]
                if (row["panel"], row["start"], row["width"]) == (PANELS[p], lo, width)
            )
            held, untouched = next(
                (held, keep) for offset, label, held, keep in match_row["choices"]
                if (offset, label) == (position - lo, original)
            )
            calls.append(dict(panel=PANELS[p], start=lo, width=width, position=position,
                              correct_glyph=original, held=held, untouched=untouched,
                              repair_count=len(match_row["choices"])))
        scores.append({
            "index": i, "positive": true[0], "negative": false[0], "planted_sites": calls,
            "true_call": all(row["untouched"] >= 3 for row in calls),
            "false_call": false[0]["panel_calls"] >= 2,
        })
    return scores


def brute_full(span, width, minimum_ties, minimum_held, edited=None):
    a, b, c = segments(span, width)
    edges = [equality_matrix(tile) for tile in (a, b, c)]
    if not (edges[0] == edges[1] == edges[2]):
        return None
    if len({j for i, j in edges[0]}) < minimum_ties:
        return None
    sources = a + b
    outcomes = b + c
    if equality_matrix(sources) != equality_matrix(outcomes):
        return None
    held = len(set(a) & set(b))
    if held < minimum_held:
        return None
    if edited is None:
        return held, held
    seen = [set(), set()]
    for left, right in enumerate(range(width, len(span))):
        if edited != left and edited != right:
            seen[int(left >= width)].add(span[left])
    return held, len(seen[0] & seen[1])


def brute_witnesses(span, width, outer, alphabet, minimum_ties, minimum_held):
    observed = []
    for i, old in enumerate(span):
        for label in alphabet:
            if old == label:
                continue
            alternate = substitute(span, i, label)
            with_joins = tuple(x for x in (outer[0], *alternate, outer[1]) if x is not None)
            if not no_doubles(with_joins):
                continue
            scored = brute_full(alternate, width, minimum_ties, minimum_held, edited=i)
            if scored is not None:
                observed.append((i, label, *scored))
    return sorted(observed)


def tiny_oracle():
    alphabet = range(3)
    count = repaired = 0
    for width in (3, 4):
        for seq in product(alphabet, repeat=3 * width):
            if not no_doubles(seq):
                continue
            count += 1
            if brute_full(seq, width, 1, 1) is not None:
                continue
            expected = brute_witnesses(seq, width, (None, None), alphabet, 1, 1)
            assert witnesses(seq, width, (None, None), alphabet, 1, 1) == expected
            repaired += bool(expected)
    return {"span_count": count, "repairable_count": repaired}


def independent_menu(bodies, targets=()):
    found = set()
    for panel, body in enumerate(bodies):
        prefix = equality_prefixes(body, 24, range(8, 35))
        def enough(mask, width):
            return sum(
                bool(mask & (((1 << j) - 1) << (j * (j - 1) // 2)))
                for j in range(1, width)
            ) >= 3

        for width in range(8, 35):
            counts = {mask[width] for mask in prefix.values() if len(mask) > width}
            qualified = {mask for mask in counts if enough(mask, width)}
            if not qualified:
                continue
            for start in range(24, len(body) - 3 * width + 1):
                first, second, third = (prefix[start + i * width][width] for i in range(3))
                same = {a for a, b in ((first, second), (first, third), (second, third)) if a == b}
                if same & qualified:
                    found.add((panel, start, width))
    score, rows = scan(bodies, detail=True)
    inferred = {(PANELS.index(row["panel"]), row["start"], row["width"]) for row in rows}
    assert found == inferred
    reference = {}
    for p, start, width in found | set(targets):
        body = bodies[p]
        end = start + 3 * width
        span = body[start:end]
        outer = (body[start - 1], body[end] if end < len(body) else None)
        repairs = [] if brute_full(span, width, 3, 3) is not None else brute_witnesses(
            span, width, outer, ALPHABET, 3, 3
        )
        reference[(p, start, width)] = repairs
    for row in rows:
        key = PANELS.index(row["panel"]), row["start"], row["width"]
        assert row["choices"] == [list(item) for item in reference[key]]
    assert all(not repairs for key, repairs in reference.items() if key not in found)
    return score, len(reference)


def main():
    before = perf_counter()
    cases = controls()
    scored = control_scores(cases)
    controls_seconds = perf_counter() - before
    eye = read_eyes()
    eye_stats, eye_rows = scan(eye, detail=True)
    null_scores = []
    for packet in shuffles(eye, seed=36542000):
        null_scores.append(scan(packet)[0])
    scan_seconds = perf_counter() - before - controls_seconds
    exact = tiny_oracle()
    replayed, _ = physical_input()
    assert replayed == eye
    score, candidate_checks = independent_menu(replayed)
    assert score == eye_stats
    for _, arms, edits in cases:
        targets = [(p, lo, width) for p, lo, width, _, _ in edits]
        for arm in arms:
            _, candidates = independent_menu(arm, targets)
            candidate_checks += candidates
    for packet, expected in zip(shuffles(replayed, seed=36542000), null_scores):
        score, candidates = independent_menu(packet)
        assert score == expected
        candidate_checks += candidates
    upper = sum(row["components"] >= eye_stats["components"] for row in null_scores)
    result = {
        "controls": scored, "true_calls": sum(row["true_call"] for row in scored),
        "false_calls": sum(row["false_call"] for row in scored),
        "eye": eye_stats, "eye_rows": eye_rows, "null_draws": len(null_scores),
        "null_shortlisted_histogram": dict(Counter(row.get("shortlisted", 0) for row in null_scores)),
        "null_component_histogram": dict(Counter(row["components"] for row in null_scores)),
        "inclusive_tail": (1 + upper) / (NULL_COUNT + 1), "tiny_oracle": exact,
        "independently_exhausted_candidates": candidate_checks,
        "controls_seconds": controls_seconds, "scan_seconds": scan_seconds,
        "seconds": perf_counter() - before,
    }
    dump("one_change.json", result)
    print({k: v for k, v in result.items() if k != "controls"})


if __name__ == "__main__":
    main()
