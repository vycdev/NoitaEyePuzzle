"""Two salutation heads predict two exact transitions under a homophonic decoder."""

import json
import random
import time
from collections import Counter, defaultdict
from itertools import combinations, product

from prescript import (
    ALPHABET, CSV_PATH, JSON_PATH, MENU, NAMES, OUTPUT, SALUTATION, TRANSITION,
    csv_bodies, make_plants, utc_now,
)
from replay import physical_bodies


HOMOPHONE_OUTPUT = OUTPUT.with_name("homophones.json")
HEAD_WIDTH = len(SALUTATION)
TAIL_WIDTH = len(TRANSITION)


def chart_for(letters, glyphs):
    decoder = dict(zip(glyphs, letters))
    if any(decoder[g] != c for c, g in zip(letters, glyphs)):
        return None
    return decoder


def predict(decoder, tail, transition):
    """Count only cells already named by the locked head decoder."""
    known = [(decoder[g], c) for c, g in zip(transition, tail) if g in decoder]
    if any(observed != expected for observed, expected in known):
        return None
    return len(known)


def allowed_pair(heads, tails, salutation, transition):
    decoder = chart_for(salutation * 2, heads[0] + heads[1])
    if decoder is None:
        return None
    predictions = tuple(predict(decoder, tail, transition) for tail in tails)
    if any(count is None or count < 2 for count in predictions):
        return None
    full = chart_for(transition * 2, tails[0] + tails[1])
    if full is None:
        return None
    # The locked-head prediction check already rejects all overlaps that disagree.
    classes = Counter((decoder | full).values())
    return max(classes.values()), predictions


def scan(bodies, salutation, transition):
    sites = [
        ((index, s, t), body[s:s + HEAD_WIDTH], body[t:t + TAIL_WIDTH])
        for index, body in enumerate(bodies) for s, t in MENU
    ]
    accepted = {}
    for (a, head_a, tail_a), (b, head_b, tail_b) in combinations(sites, 2):
        if a[0] == b[0]:
            continue
        compatible = allowed_pair((head_a, head_b), (tail_a, tail_b), salutation, transition)
        if compatible is not None:
            accepted[(a, b)] = compatible
    return accepted


def check_glyph_classes(letters, glyphs):
    """Check all equality implications using sets of positions per glyph."""
    classes = defaultdict(list)
    for index, glyph in enumerate(glyphs):
        classes[glyph].append(index)
    return all(
        letters[i] == letters[j]
        for positions in classes.values() for i, j in combinations(positions, 2)
    )


def replay_scan(physical, salutation, transition):
    result = {}
    for a, b in combinations(range(len(physical)), 2):
        for (s_a, t_a), (s_b, t_b) in product(MENU, repeat=2):
            head = tuple(physical[i][s + j]
                         for i, s in ((a, s_a), (b, s_b)) for j in range(HEAD_WIDTH))
            seen = set(head)
            tails = tuple(tuple(physical[i][t + j] for j in range(TAIL_WIDTH))
                          for i, t in ((a, t_a), (b, t_b)))
            counts = tuple(len([g for g in tail if g in seen]) for tail in tails)
            if min(counts) < 2:
                continue
            glyphs = head + tails[0] + tails[1]
            letters = salutation * 2 + transition * 2
            if not check_glyph_classes(letters, glyphs):
                continue
            cap = max(
                len({glyphs[i] for i, c in enumerate(letters) if c == letter})
                for letter in set(letters)
            )
            result[((a, s_a, t_a), (b, s_b, t_b))] = (cap, counts)
    return result


def generate(case):
    layout, plaintext, _, _ = make_plants(case)
    cap = 2 + case % 2
    crib_letters = set(SALUTATION + TRANSITION)
    widths = {c: cap if c in crib_letters else 1 for c in ALPHABET}

    def chart(rng):
        pool = iter(rng.sample(range(83), sum(widths.values())))
        return {c: tuple(next(pool) for _ in range(width)) for c, width in widths.items()}

    shared = chart(random.Random(127050000 + case))
    rng_split = random.Random(127060000 + case)
    split = [chart(rng_split) for _ in layout]
    rng = random.Random(127070000 + case)
    shared_packet = []
    split_packet = []
    for b, ((s, t), body) in enumerate(zip(layout, plaintext)):
        choices = [rng.randrange(widths[c]) for c in body]
        for i, j in enumerate((1, 3, 7)):
            choices[s + j] = i % cap
        choices[s + 5] = choices[s + 6] = b % 2
        if b < 2:
            choices[t + 1] = choices[t + 4] = 1 - b
            choices[t + 2] = choices[s]
        shared_packet.append(tuple(shared[c][j] for c, j in zip(body, choices)))
        split_packet.append(tuple(split[b][c][j] for c, j in zip(body, choices)))
    fresh = sorted(set(range(83)) - {g for group in shared.values() for g in group})
    return cap, layout, tuple(shared_packet), tuple(split_packet), fresh


def checked(bodies, physical, salutation, transition):
    accepted = scan(bodies, salutation, transition)
    assert replay_scan(physical, salutation, transition) == accepted
    return accepted


def run_controls():
    controls = []
    for case in range(200, 216):
        cap, layout, bodies, split, fresh = generate(case)
        s0, t0 = layout[0]
        first_pair = ((0, s0, t0), (1, *layout[1]))
        altered = list(bodies[0])
        altered[t0 + 1], altered[t0 + 4] = fresh[:2]
        foil = (tuple(altered), *bodies[1:])
        shared_result = checked(bodies, bodies, SALUTATION, TRANSITION)
        split_result = checked(split, split, SALUTATION, TRANSITION)
        foil_result = checked(foil, foil, SALUTATION, TRANSITION)
        correct = shared_result.get(first_pair) == (cap, (3, 3))
        foil_rejected = first_pair not in foil_result
        solo = []
        for b, s, t in first_pair:
            head, tail = bodies[b][s:s + HEAD_WIDTH], bodies[b][t:t + TAIL_WIDTH]
            solo.append(predict(chart_for(SALUTATION, head), tail, TRANSITION))
        assert solo == [1, 1]
        controls.append({
            "case": case,
            "designated_pair": first_pair,
            "expected_cap": cap,
            "correct": correct,
            "solo_predictions": solo,
            "foil_rejected": foil_rejected,
            "shared_pairs": len(shared_result),
            "independent_pairs": len(split_result),
            "independent_designated_hit": first_pair in split_result,
        })
    return controls


def summarize(results):
    return {
        "minimum_cap_counts": dict(sorted(Counter(cap for cap, _ in results.values()).items())),
        "paired_placements": [[a, b, cap, predictions]
                              for (a, b), (cap, predictions) in results.items()],
        "different_gap_pairs": sum(
            a[2] - a[1] != b[2] - b[1] for a, b in results
        ),
        "different_gap_and_transition_start_pairs": sum(
            a[2] != b[2] and a[2] - a[1] != b[2] - b[1] for a, b in results
        ),
    }


def main():
    started = utc_now()
    start_clock = time.monotonic()
    controls = run_controls()
    assert sum(case["correct"] for case in controls) >= 12
    assert all(case["foil_rejected"] for case in controls)
    bodies = csv_bodies(CSV_PATH)
    physical = physical_bodies(JSON_PATH, NAMES)
    assert bodies == physical
    observed = checked(bodies, physical, SALUTATION, TRANSITION)
    scores = []
    for replicate in range(399):
        rng = random.Random(127040000 + replicate)
        head, tail = list(SALUTATION), list(TRANSITION)
        rng.shuffle(head)
        rng.shuffle(tail)
        scores.append(len(checked(bodies, physical, tuple(head), tuple(tail))))
    output = {
        "started_utc": started,
        "finished_utc": utc_now(),
        "seconds": time.monotonic() - start_clock,
        "controls": controls,
        "eye": summarize(observed),
        "reorder_pair_counts": scores,
        "inclusive_tail": [1 + sum(n >= len(observed) for n in scores), 400],
    }
    HOMOPHONE_OUTPUT.write_text(json.dumps(output, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in output.items()
                      if key not in ("controls", "reorder_pair_counts")}))


if __name__ == "__main__":
    main()
