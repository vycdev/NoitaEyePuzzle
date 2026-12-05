"""Check the width-preserving, ordered ciphertext-digraph reading of W347."""

import json
import random
import sys
from collections import defaultdict
from fractions import Fraction
from time import perf_counter

from all_starts import coordinates, disjoint_score, event_census, show_probability
from screen import (
    LABELS, OUT, Slice, atlas_rows, carrier, first_indices, independent_pair,
    interval_disjoint, menu, read_eyes, source_arms, stage_opportunities, verified_pair,
)

BASE = 125


def unpack(code):
    return (code,) if code < BASE else divmod(code - BASE, BASE)


def from_widths(raw, tokens):
    """Use explicit widths and a disjoint integer type for ciphertext digraphs."""
    codes = []
    begin = 0
    for token in tokens:
        width = len(token)
        codes.append(raw[begin] if width == 1 else BASE + BASE * raw[begin] + raw[begin + 1])
        begin += width
    assert begin == len(raw)
    return tuple(codes)


def as_ordered_tuples(raw):
    """Independent ordered raw glyph pairs, plus final singleton if needed."""
    even = len(raw) - len(raw) % 2
    return tuple(zip(raw[:even:2], raw[1:even:2])) + ((raw[-1],),) * (len(raw) % 2)


def replay_pair(arm, raw, oracle):
    codes = tuple(from_widths(slab, tokens) for slab, tokens in zip(raw, (arm.first, arm.second)))
    tuples = tuple(as_ordered_tuples(slab) for slab in oracle)
    assert tuple(tuple(unpack(code) for code in part) for part in codes) == tuples
    result = verified_pair(arm, codes, codes)
    assert (result[0], result[1] is None, result[2]) == independent_pair(arm, *tuples)
    if result[1] is None:
        assert tuple(tuple(glyph for code in part for glyph in unpack(code)) for part in codes) == oracle
    return result


def pair_chart(tokens, rng):
    types = tuple(dict.fromkeys(tokens))
    glyph_pairs = [(a, b) for a in LABELS for b in LABELS if a != b]
    pairs = [token for token in types if len(token) == 2]
    singles = [token for token in types if len(token) == 1]
    mapping = dict(zip(pairs, rng.sample(glyph_pairs, len(pairs))))
    mapping.update(zip(singles, ((glyph,) for glyph in rng.sample(LABELS, len(singles)))))
    return mapping


def emit(tokens, chart):
    return tuple(glyph for token in tokens for glyph in chart[token])


def no_double(raw):
    return all(a != b for a, b in zip(raw, raw[1:]))


def qualify(arm, places, rng):
    rows = []
    for i in range(24):
        if i % 2:
            index = 9 + 2 * (i // 2) + (i // 2) % 2
        else:
            index = i % 9
        place = places[index]
        while True:
            chart = pair_chart(arm.first + arm.second, rng)
            left, right = emit(arm.first, chart), emit(arm.second, chart)
            if no_double(left) and no_double(right) and (place.first.start != 1 or left[0] != 66):
                break
        raw, replay = carrier(place, left, right, rng)
        good = replay_pair(arm, raw, replay)
        assert good[1] is None
        if i < 12:
            changed = emit(arm.second, pair_chart(arm.second, rng))
            while not no_double(changed):
                changed = emit(arm.second, pair_chart(arm.second, rng))
        else:
            once = rng.choice([glyph for glyph in LABELS if glyph not in (right[-2], right[-1])])
            changed = (*right[:-1], once)
        bad_raw, bad_replay = carrier(place, left, changed, rng)
        bad = replay_pair(arm, bad_raw, bad_replay)
        rows.append([place.name, good[2], bad[2], bad[1] is None])
    good = sum(row[1] for row in rows)
    bad = sum(row[2] for row in rows)
    return {"positive_calls": good, "negative_calls": bad, "calibrated": good >= 18 and bad <= 2, "rows": rows}


def packed_starts(tokens, eyes, csv_eyes):
    width = sum(map(len, tokens))
    pattern = first_indices(tokens)
    primary, replay = {}, {}
    for panel, body in enumerate(eyes):
        for start in range(1, len(body) - width + 1):
            place = Slice(panel, start, start + width)
            packed = from_widths(place.take(eyes), tokens)
            tuples = as_ordered_tuples(place.take(csv_eyes))
            assert tuple(map(unpack, packed)) == tuples
            if first_indices(packed) == pattern:
                primary[place] = packed
            # Independently test repetition using the actual tuple values.
            if all((t == tokens[i]) == (g == tuples[i])
                   for i in range(len(tokens)) for t, g in zip(tokens[:i], tuples[:i])):
                replay[place] = tuple(g[0] if len(g) == 1 else (g[0] + 1) * BASE + g[1] for g in tuples)
    assert primary == replay
    return primary, replay


def projected_true_matches(arm, left, right, eyes):
    """Independent exact bridge index over observed raw ordered tuples."""
    common = tuple(token for token in arm.second if token in arm.first)
    first_positions = [arm.first.index(token) for token in common]
    second_positions = [arm.second.index(token) for token in common]
    for_side = defaultdict(list)
    for b in right:
        tuples = as_ordered_tuples(b.take(eyes))
        for_side[tuple(tuples[i] for i in second_positions)].append((b, tuples))
    matches = []
    for a in left:
        tuples = as_ordered_tuples(a.take(eyes))
        key = tuple(tuples[i] for i in first_positions)
        for b, other in for_side.get(key, []):
            if interval_disjoint(a, b) and len(set(tuples).intersection(other)) == len(common):
                assert independent_pair(arm, tuples, other)[2]
                matches.append((a, b))
    return matches


def main(start_utc):
    clock = perf_counter()
    rng = random.Random("W347:glyph-pairs:v1")
    main_arms = source_arms()
    atlas = atlas_rows()
    specs = [(main_arms[i], menu(main_arms[i - 1], atlas)) for i in (1, 3)]
    qualifications = {arm.name: qualify(arm, places, rng) for arm, places in specs}
    assert qualifications[main_arms[1].name]["calibrated"]
    eyes, replay = read_eyes()
    result = {"started_utc": start_utc, "controls": qualifications, "registered": {}}
    for arm, places in specs:
        rows = []
        for place in places:
            slabs = (place.first, place.second)
            raw = tuple(slab.take(eyes) for slab in slabs)
            from_csv = tuple(slab.take(replay) for slab in slabs)
            matches, conflict, call = replay_pair(arm, raw, from_csv)
            tokens = (arm.first, arm.second)
            local = [first_indices(sequence) == first_indices(as_ordered_tuples(glyphs))
                     for sequence, glyphs in zip(tokens, from_csv)]
            rows.append({"placement": place.name, "core": place.within_core, "local": local,
                         "matches": matches, "conflict": conflict, "call": call})
        result["registered"][arm.name] = {"opportunities": stage_opportunities(arm), "rows": rows}
    arm = main_arms[1]
    left, ref_left = packed_starts(arm.first, eyes, replay)
    right, ref_right = packed_starts(arm.second, eyes, replay)
    nulls, observed, denominator, overlap = event_census(arm, left, right, ref_left, ref_right)
    assert projected_true_matches(arm, left, right, replay) == observed
    for a, b in observed:
        raw = (a.take(eyes), b.take(eyes))
        from_csv = (a.take(replay), b.take(replay))
        assert replay_pair(arm, raw, from_csv)[2]
    disjoint = sum(disjoint_score(rows) == 2 for rows in nulls.values())
    arm_score = disjoint_score(observed)
    tail = (Fraction(1), Fraction(len(nulls), denominator), Fraction(disjoint, denominator))
    result["all_starts"] = {"local_matches": [len(left), len(right)],
                            "nonoverlapping_locally_compatible_pairs": len(left) * len(right) - overlap,
                            "full_hits": coordinates(observed), "score": arm_score,
                            "null_signatures": denominator, "signatures_with_hit": len(nulls),
                            "signatures_with_disjoint_hits": disjoint,
                            "inclusive_tail": show_probability(tail[arm_score])}
    result["wall_seconds"] = perf_counter() - clock
    OUT.joinpath("glyph_pairs.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in ("all_starts", "wall_seconds")}))


if __name__ == "__main__":
    main(sys.argv[1])
