#!/usr/bin/env python3
"""Use matched reversal plants, incompatible half maps and column damage controls."""

import json
import random
import time
from collections import Counter, defaultdict
from itertools import combinations

from damaged import validated_solve
from opportunity import arrangements, evaluate_centers
from replay import check_edges, edges, equality_blocks, local_view, reference_score
from screen import RESULTS, geometry, load_inputs, no_double, summarize

SEED = 147413
CAP = 4096
REPLICATES = 16
DAMAGE_REPLICATES = 32


def verify_inputs(expected, generated, forward, seen):
    assert generated not in seen
    seen.add(generated)
    assert list(map(Counter, expected)) == list(map(Counter, generated))
    assert all(no_double(word) for word in generated)
    if forward is not None:
        assert tuple(forward[a] for a in generated[0]) == generated[1]


def center(seq):
    return seq[len(seq) // 2] if len(seq) % 2 else None


def from_columns(columns, middle):
    return tuple(a for a, _ in columns) + (middle,) * (middle is not None) + tuple(
        b for _, b in reversed(columns)
    )


def order_columns(seed_windows, forward, rng):
    left, right = seed_windows
    columns = [list(zip(*local_view(seq, "half"))) for seq in seed_windows]
    rng.shuffle(columns[0])
    left_out = from_columns(columns[0], center(left))
    if forward:
        return left_out, tuple(forward[a] for a in left_out)
    rng.shuffle(columns[1])
    return left_out, from_columns(columns[1], center(right))


def sample_layouts(propose, accept, repeats=REPLICATES):
    results = []
    seen = set()
    attempts = 0
    for _ in range(repeats):
        for _ in range(CAP):
            proposal = propose()
            attempts += 1
            if proposal is not None and proposal not in seen and accept(proposal):
                results.append(proposal)
                seen.add(proposal)
                break
        else:
            break
    return results, attempts


def classes(counts):
    groups = defaultdict(list)
    for a, n in sorted(counts.items()):
        groups[n].append(a)
    return groups


def rich_half_decoy(original, forward, rng):
    values = list(original)
    rng.shuffle(values)
    left, right = local_view(values, "half")
    left_classes = classes(Counter(left))
    right_classes = classes(Counter(right))
    if sum(len(group) for n, group in left_classes.items() if n >= 2) < 2:
        return None
    if {n: len(group) for n, group in left_classes.items()} != {
        n: len(group) for n, group in right_classes.items()
    }:
        return None

    columns = []
    for multiplicity, first in left_classes.items():
        last = right_classes[multiplicity]
        rng.shuffle(last)
        columns.extend([(a, b) for a, b in zip(first, last) for _ in range(multiplicity)])
    if check_edges({tuple(sorted(link)) for link in columns}) is not None:
        return None
    left_out = arrangements(columns, center(values))
    if left_out is None:
        return None
    return left_out, tuple(forward[a] for a in left_out)


def accept_legal(windows):
    return all(no_double(word) for word in windows)


def mutate_placement(windows, forward, rng):
    original = order_columns(windows, forward, rng)
    if not accept_legal(original):
        return None
    mutable = list(original)
    sites = [(leg, i) for leg, word in enumerate(original) if leg == 0 or forward is None
             for i in range(len(word)) if i != len(word) - 1 - i]
    valid_pairs = [(i, j, leg) for (leg, i), (other_leg, j) in combinations(sites, 2)
                   if leg == other_leg and original[leg][i] != original[leg][j]]
    i, j, leg = rng.choice(valid_pairs)
    word = list(original[leg])
    word[i], word[j] = word[j], word[i]
    mutable[leg] = tuple(word)
    if forward is not None:
        mutable[1] = tuple(forward[a] for a in word)
    return tuple(mutable)


def renaming_conflict(plant, forward, rng):
    word = plant[0]
    naming = {}
    for labels in classes(Counter(word)).values():
        permuted = labels[:]
        rng.shuffle(permuted)
        naming.update(zip(labels, permuted))
    renamed = tuple(naming[a] for a in word)
    return renamed, tuple(forward[a] for a in renamed)


def main():
    start = time.monotonic()
    atlas, bodies, _ = load_inputs()
    items, _ = geometry(atlas, bodies)
    parts = {ident: (windows, forward) for ident, _, _, windows, forward in items}
    support = json.loads((RESULTS / "opportunity.json").read_bytes())["rows"]
    rng = random.Random(SEED)
    positives = []
    damages = []
    negatives = []
    p04 = None
    for row in support:
        if row["primary_support"]["status"] != "possible":
            continue
        ident, mode = row["comparison"], row["mode"]
        expected, forward = parts[ident]
        plant = tuple(map(tuple, row["primary_support"]["witness"]["windows"]))
        layouts, attempts = sample_layouts(lambda: order_columns(plant, forward, rng), accept_legal)
        assert len(layouts) == REPLICATES
        seen = set()
        for generated in layouts:
            verify_inputs(expected, generated, forward, seen)
            assert reference_score(generated, mode) == (True, True)
            assert summarize(generated, mode)
            if mode == "whole":
                assert validated_solve(generated, forward is not None)[0] == 3
        positives.append({"comparison": ident, "mode": mode, "count": len(layouts),
                          "proposals": attempts, "example": layouts[0]})
        if mode == "whole":
            mutated, proposals = sample_layouts(
                lambda: mutate_placement(plant, forward, rng), accept_legal, repeats=DAMAGE_REPLICATES
            )
            assert len(mutated) == DAMAGE_REPLICATES
            scores = Counter()
            seen = set()
            for generated in mutated:
                verify_inputs(expected, generated, forward, seen)
                score, _ = validated_solve(generated, forward is not None)
                scores[score] += 1
            damages.append({"comparison": ident, "scores": dict(scores), "proposals": proposals})
        if ident == "P04" and mode == "whole":
            p04 = plant

    for ident, _, _, windows, forward in items:
        if forward is None or len(windows[0]) - len(set(windows[0])) < 4:
            continue
        layouts, attempts = sample_layouts(
            lambda: rich_half_decoy(windows[0], forward, rng), accept_legal
        )
        assert len(layouts) == REPLICATES
        seen = set()
        for generated in layouts:
            verify_inputs(windows, generated, forward, seen)
            views = [local_view(word, "half") for word in generated]
            assert all(equality_blocks(a) == equality_blocks(b) for a, b in views)
            assert all(check_edges(edges([view])) is None for view in views)
            assert reference_score(generated, "half") == (True, False)
            assert not summarize(generated, "half")
            assert not summarize(generated, "whole")
        negatives.append({"comparison": ident, "count": len(layouts), "proposals": attempts,
                          "example": layouts[0]})

    expected, forward = parts["P04"]
    histograms = [Counter(window) for window in expected]
    odd_center_plant = None
    for a in sorted(histograms[0]):
        outcome, windows = evaluate_centers(histograms, (a, forward[a]), forward, "half", 2, 2, None)
        if outcome == "witness" and not summarize(windows, "whole"):
            odd_center_plant = windows
            break
    assert odd_center_plant is not None
    center_layouts, center_proposals = sample_layouts(
        lambda: order_columns(odd_center_plant, forward, rng), accept_legal
    )
    assert len(center_layouts) == REPLICATES
    seen = set()
    for generated in center_layouts:
        verify_inputs(expected, generated, forward, seen)
        assert reference_score(generated, "half") == (True, True)
        assert reference_score(generated, "whole") == (True, False)
        assert summarize(generated, "half") and not summarize(generated, "whole")

    def chart_conflict(windows):
        return check_edges(edges(local_view(word, "whole") for word in windows)) is None

    assert p04 is not None
    conflict_layouts, conflict_proposals = sample_layouts(
        lambda: renaming_conflict(p04, forward, rng), chart_conflict
    )
    assert len(conflict_layouts) == REPLICATES
    seen = set()
    for generated in conflict_layouts:
        verify_inputs(expected, generated, forward, seen)
        assert all(check_edges(edges([local_view(word, "whole")])) for word in generated)
        assert reference_score(generated, "whole") == (True, False)
        assert not summarize(generated, "whole")

    output = {"seed": SEED, "positive_layouts": positives, "half_only_negative_layouts": negatives,
              "damaged_layouts": damages,
              "odd_center_layouts": {"count": len(center_layouts), "proposals": center_proposals,
                                     "example": center_layouts[0]},
              "chart_conflict_layouts": {"count": len(conflict_layouts), "proposals": conflict_proposals,
                                         "example": conflict_layouts[0]},
              "seconds": time.monotonic() - start}
    (RESULTS / "controls.json").write_text(json.dumps(output, indent=2) + "\n")
    print({"positive": len(positives) * REPLICATES, "half_only": len(negatives) * REPLICATES,
           "odd_center": len(center_layouts), "chart_conflict": len(conflict_layouts),
           "damage": [row["scores"] for row in damages], "seconds": output["seconds"]})


if __name__ == "__main__":
    main()
