"""Check exact glyph-to-token transfer when a token may have several glyphs."""

import json
import random
import sys
from collections import Counter, defaultdict
from time import perf_counter

from all_starts import coordinates, disjoint_score, grouping
from erasure import renamed
from screen import (
    LABELS, OUT, Slice, atlas_rows, carrier, drawn_chart, interval_disjoint,
    menu, read_eyes, source_arms, stage_opportunities,
)


def inverse(tokens, glyphs):
    decoding = dict(zip(glyphs, tokens))
    if tuple(decoding[glyph] for glyph in glyphs) != tokens:
        return None
    return decoding


def inverse_oracle(tokens, glyphs):
    ordered = sorted(zip(glyphs, tokens))
    return all(glyph != glyph2 or token == token2
               for (glyph, token), (glyph2, token2) in zip(ordered, ordered[1:]))


def checked(arm, readings, replay, terminal):
    left, right = readings
    trained = inverse(arm.first, left)
    early, late = replay
    assert (trained is not None) == inverse_oracle(arm.first, early)
    if trained is None:
        return None, False
    matches = tuple(j for j, glyph in enumerate(right) if glyph in trained and trained[glyph] == arm.second[j])
    candidate = inverse(arm.first + arm.second, left + right)
    other = tuple(j for j, glyph in enumerate(late) if glyph in early and arm.first[early.index(glyph)] == arm.second[j])
    assert matches == other
    assert (candidate is not None) == inverse_oracle(arm.first + arm.second, early + late)
    if candidate is None:
        return matches, False
    # The observed glyph at each cell is a legal member of its decoded token's alias set.
    inverse_banks = defaultdict(set)
    for glyph, token in candidate.items():
        inverse_banks[token].add(glyph)
    assert all(glyph in inverse_banks[token] for token, glyph in zip(arm.first + arm.second, early + late))
    return matches, True


def meets(matches, exact, arm, terminal):
    return exact and len(matches) >= arm.threshold and bool(set(matches) & terminal)


def qualifies(arm, atlas, rng):
    sites = menu(arm, atlas)
    terminal = set(stage_opportunities(arm)["all_knowledge_cells"])
    rows = []
    for i in range(24):
        index = 9 + 2 * (i // 2) + (i // 2) % 2 if i % 2 else i % 9
        place = sites[index]
        chart = drawn_chart(arm.first + arm.second, rng)
        while place.first.start == 1 and chart[arm.first[0]] == 66:
            chart = drawn_chart(arm.first + arm.second, rng)
        left = tuple(chart[token] for token in arm.first)
        shared = tuple(dict.fromkeys(token for token in arm.second if token in arm.first))
        replacements = rng.sample([g for g in LABELS if g not in chart.values()], 1 + i % 2)
        shadow = dict(chart)
        shadow.update(zip(rng.sample(shared, len(replacements)), replacements))
        right = tuple(shadow[token] for token in arm.second)
        assert len({*zip(arm.first + arm.second, left + right)}) > len(set(arm.first + arm.second))
        reading, replay = carrier(place, left, right, rng)
        good = meets(*checked(arm, reading, replay, terminal), arm, terminal)
        if i < 12:
            unique = tuple(dict.fromkeys(arm.second))
            disjoint_names = dict(zip(unique, rng.sample([g for g in LABELS if g not in left], len(unique))))
            changed = tuple(disjoint_names[token] for token in arm.second)
        else:
            a_only = tuple(dict.fromkeys(token for token in arm.first if token not in arm.second))
            target = rng.choice([j for j, token in enumerate(arm.second) if token not in arm.first])
            bad_glyph = chart[rng.choice(a_only)]
            changed = right[:target] + (bad_glyph,) + right[target + 1:]
        assert inverse_oracle(arm.second, changed)
        bad_raw, bad_replay = carrier(place, left, changed, rng)
        bad = meets(*checked(arm, bad_raw, bad_replay, terminal), arm, terminal)
        rows.append([place.name, good, bad])
    positive, negative = sum(row[1] for row in rows), sum(row[2] for row in rows)
    assert positive >= 18 and negative <= 2
    return {"positive_calls": positive, "negative_calls": negative, "rows": rows}


def local_starts(tokens, eyes, replay):
    places = []
    for panel, body in enumerate(eyes):
        for start in range(1, len(body) - len(tokens) + 1):
            place = Slice(panel, start, start + len(tokens))
            seen = inverse(tokens, place.take(eyes))
            assert (seen is not None) == inverse_oracle(tokens, place.take(replay))
            if seen is not None:
                places.append((place, seen))
    return places


def compatible_bindings(obligations, kinds):
    forward, reverse = {}, {}
    for b_token, a_token in obligations:
        if kinds.get(a_token) != kinds[b_token]:
            return None
        if (b_token in forward and forward[b_token] != a_token) or (a_token in reverse and reverse[a_token] != b_token):
            return None
        forward[b_token] = a_token
        reverse[a_token] = b_token
    return tuple(sorted(forward.items()))


def event_library(arm, eyes, replay, terminal):
    _, _, kinds, _, _ = grouping(arm)
    left = local_starts(arm.first, eyes, replay)
    right = local_starts(arm.second, eyes, replay)
    left_slab = [(place, view, place.take(replay)) for place, view in left]
    right_slab = [(place, view, place.take(replay)) for place, view in right]
    eligible = 0
    before_name_checks = 0
    buckets = defaultdict(list)
    for a, first, oracle_a in left_slab:
        for b, second, oracle_b in right_slab:
            if not interval_disjoint(a, b):
                continue
            eligible += 1
            shared = first.keys() & second.keys()
            held_out = tuple(i for i, glyph in enumerate(oracle_b) if glyph in shared)
            enough = len(held_out) >= arm.threshold and bool(set(held_out) & terminal)
            potential = None
            if enough:
                before_name_checks += 1
                potential = compatible_bindings(((second[glyph], first[glyph]) for glyph in shared), kinds)
                if potential is not None:
                    buckets[potential].append((a, b))
            # Independently infer the obligations by scanning the physical right span row by row.
            relations = [(arm.second[j], arm.first[oracle_a.index(glyph)]) for j, glyph in enumerate(oracle_b)
                         if glyph in oracle_a]
            replay_held = [j for j, glyph in enumerate(oracle_b) if glyph in oracle_a]
            assert replay_held == list(held_out)
            expected = None
            if len(relations) >= arm.threshold and set(replay_held) & terminal:
                proposed = set(relations)
                if (len(proposed) == len({x for x, _ in proposed}) == len({y for _, y in proposed})
                        and all(kinds.get(y) == kinds[x] for x, y in proposed)):
                    expected = tuple(sorted(proposed))
            assert expected == potential
    return buckets, [len(left), len(right)], eligible, before_name_checks


def candidates(arm, alternative, library, eyes, replay, terminal):
    fake = dict(zip(arm.second, alternative.second))
    found = []
    for obligations, places in library.items():
        if all(fake[token] == expected for token, expected in obligations):
            for a, b in places:
                readings = (a.take(eyes), b.take(eyes))
                rechecked = (a.take(replay), b.take(replay))
                assert meets(*checked(alternative, readings, rechecked, terminal), alternative, terminal)
                found.append((a, b))
    return found


def main(start_utc):
    clock = perf_counter()
    arms = source_arms()[:2]
    atlas = atlas_rows()
    rng = random.Random("W347:homophone-plants:v1")
    plants = {arm.name: qualifies(arm, atlas, rng) for arm in arms}
    eyes, replay = read_eyes()
    eye, libraries, terminals = {}, {}, {}
    for arm in arms:
        terminal = set(stage_opportunities(arm)["all_knowledge_cells"])
        library, local, eligible, prefilter = event_library(arm, eyes, replay, terminal)
        libraries[arm.name], terminals[arm.name] = library, terminal
        actual = candidates(arm, arm, library, eyes, replay, terminal)
        registered = []
        for place in menu(arm, atlas):
            readings = (place.first.take(eyes), place.second.take(eyes))
            rechecked = (place.first.take(replay), place.second.take(replay))
            matches, consistent = checked(arm, readings, rechecked, terminal)
            call = meets(matches, consistent, arm, terminal)
            assert call == ((place.first, place.second) in actual)
            registered.append([place.name, matches, consistent, call])
        eye[arm.name] = {"local_inverse_compatible_starts": local, "nonoverlapping_locally_compatible_pairs": eligible,
                        "transfer_opportunities": prefilter, "null_eligible_bindings": len(library),
                        "null_eligible_pairs": sum(map(len, library.values())), "registered": registered,
                        "eye_hits": coordinates(actual), "score": disjoint_score(actual)}
    maximum = max(row["score"] for row in eye.values())
    rng = random.Random("W347:homophone-null:v1")
    nulls = []
    for _ in range(399):
        record = []
        for arm in arms:
            alternate = renamed(arm, rng)
            found = candidates(arm, alternate, libraries[arm.name], eyes, replay, terminals[arm.name])
            record.append([disjoint_score(found), len(found)])
        nulls.append(record)
    null_scores = Counter(max(pair[0] for pair in row) for row in nulls)
    tail = (1 + sum(n for k, n in null_scores.items() if k >= maximum)) / 400
    result = {"started_utc": start_utc, "wall_seconds": perf_counter() - clock, "plants": plants,
              "eye": eye, "nulls": nulls, "null_score_histogram": null_scores, "inclusive_tail": tail}
    OUT.joinpath("homophones.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in ("null_score_histogram", "inclusive_tail", "wall_seconds")}))


if __name__ == "__main__":
    main(sys.argv[1])
