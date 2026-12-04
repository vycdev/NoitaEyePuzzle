"""Certify minimum glyph disagreement with the fixed W299 excerpts."""

from collections import Counter
from itertools import combinations, permutations, product
import json
from random import Random
from time import perf_counter

import replay
import screen

MOD = 83
SEED = 2990004


def gain_certificate(weights, columns):
    n_glyphs = len(weights[0])
    available = sorted(set(range(n_glyphs)) - set(columns))
    edges = [(source, target, weights[i][target] - weights[i][source])
             for i, source in enumerate(columns) for target in range(n_glyphs)]
    edges.extend((source, target, 0) for source in available for target in columns)
    potential = [0] * n_glyphs
    for _ in range(n_glyphs):
        changed = False
        for i, j, gain in edges:
            if potential[i] + gain > potential[j]:
                potential[j] = potential[i] + gain
                changed = True
        if not changed:
            break
    else:
        raise AssertionError("positive exchange cycle or improving path to a fresh rank")
    assert all(potential[j] - potential[i] >= gain for i, j, gain in edges)
    return potential


def maximum_retained(weights):
    # Rectangular Hungarian shortest augmenting paths. Index zero is the
    # unmatched endpoint while a new row is being inserted.
    n_letters, n_glyphs = len(weights), len(weights[0])
    row_price = [0] * (n_letters + 1)
    column_price = [0] * (n_glyphs + 1)
    matched_row = [0] * (n_glyphs + 1)
    for row in range(1, n_letters + 1):
        matched_row[0] = row
        previous = [0] * (n_glyphs + 1)
        slack = [float("inf")] * (n_glyphs + 1)
        visited = [False] * (n_glyphs + 1)
        column = 0
        while True:
            visited[column] = True
            current = matched_row[column]
            distance, destination = float("inf"), 0
            for other in range(1, n_glyphs + 1):
                if visited[other]:
                    continue
                reduced = -weights[current - 1][other - 1] - row_price[current] - column_price[other]
                if reduced < slack[other]:
                    slack[other], previous[other] = reduced, column
                if slack[other] < distance:
                    distance, destination = slack[other], other
            for other in range(n_glyphs + 1):
                if visited[other]:
                    row_price[matched_row[other]] += distance
                    column_price[other] -= distance
                else:
                    slack[other] -= distance
            column = destination
            if not matched_row[column]:
                break
        while column:
            parent = previous[column]
            matched_row[column] = matched_row[parent]
            column = parent
    columns = [-1] * n_letters
    for column, row in enumerate(matched_row[1:]):
        if row:
            columns[row - 1] = column
    assert min(columns) >= 0
    assert len(set(columns)) == len(columns)
    gain_certificate(weights, columns)
    return sum(weights[i][g] for i, g in enumerate(columns)), columns


def small_audit():
    for flat in product(range(3), repeat=6):
        matrix = (flat[:3], flat[3:])
        fitted, names = maximum_retained(matrix)
        truth = max(matrix[0][i] + matrix[1][j] for i, j in permutations(range(3), 2))
        assert fitted == truth and len(names) == 2
    return 3 ** 6


def base5(number):
    return (number // 25, number // 5 % 5, number % 5)


def minimum(word, raw, start, arm, frame):
    letters = sorted(set(word))
    corrected = [(g - arm * i) % MOD for i, g in enumerate(raw, start)]
    observations = Counter(zip(word, corrected))
    weights = [[observations[c, glyph] for glyph in range(MOD)] for c in letters]
    retained, glyphs = maximum_retained(weights)
    chart = dict(zip(letters, glyphs))
    simulated = [(chart[c] + arm * i) % MOD for i, c in enumerate(word, start)]
    inverse = {g: c for c, g in chart.items()}
    assert len(inverse) == len(chart)
    assert "".join(inverse[(g - arm * i) % MOD] for i, g in enumerate(simulated, start)) == word
    changed = []
    for i, (before, after) in enumerate(zip(raw, simulated), start):
        coords, digits, number = frame[i + 1]
        assert before == number == replay.read_observed(frame[i + 1])
        expected = base5(after)
        if digits != expected:
            changed.append(i)
            assert len(set(coords)) == len(expected) == 3
    assert len(changed) == len(word) - retained
    return len(changed), changed


def plants():
    rng = Random(SEED)
    total = 0
    detail = []
    for spelling, arm, variant, budget in product(screen.SPELLINGS, (0, 1), "AB", range(1, 4)):
        word = screen.HEADS[spelling][variant] + screen.HOLDS[variant]
        alphabet = sorted(set(word))
        chart = dict(zip(alphabet, rng.sample(range(MOD), len(alphabet))))
        start = rng.randrange(25, 82)
        glyphs = [(chart[c] + arm * t) % MOD for t, c in enumerate(word, start)]
        letter = max(alphabet, key=word.count)
        repeats = [i for i, c in enumerate(word) if c == letter]
        assert len(repeats) - budget > 1
        edits = rng.sample(repeats, budget)
        fresh = rng.sample(sorted(set(range(MOD)) - set(chart.values())), budget)
        for i, new in zip(edits, fresh):
            glyphs[i] = (new + arm * (i + start)) % MOD
        frames = replay.reverse_build({"x": [0] * start + glyphs})["x"]
        distance, changed = minimum(word, glyphs, start, arm, frames)
        assert distance == budget and changed == sorted(start + i for i in edits)
        total += len(word)
        detail.append((spelling, arm, variant, budget, distance, changed))
    return {"seed": SEED, "cases": detail, "physical_cells": total}


def target():
    atlas, bodies, frames = replay.physical.load_frames()
    cases = {}
    witness = {}
    scans = 0
    by_arm = Counter()
    stage_sizes = {"head": 0, "full": 0}
    for row, offset, spelling, arm, order in product(atlas, (0, 4), screen.SPELLINGS, (0, 1), screen.ORDERS):
        candidates = []
        for (panel, begin, _), v in zip(atlas[row], order):
            start = begin + offset
            head = screen.HEADS[spelling][v]
            word = head + screen.HOLDS[v]
            if start + len(word) > len(bodies[panel]):
                break
            candidates.append((panel, start, head, word))
        if len(candidates) != 2:
            continue
        for panel, start, head, word in candidates:
            for stage, text in (("head", head), ("full", word)):
                key = (panel, start, text, arm)
                if key not in witness:
                    glyphs = bodies[panel][start:start + len(text)]
                    witness[key] = minimum(text, glyphs, start, arm, frames[panel])
                    scans += len(text)
                    stage_sizes[stage] += 1
        bounds = tuple(panel for panel, _, _, _ in candidates)
        scores = tuple(sum(witness[panel, start, words[i], arm][0]
                           for panel, start, *words in candidates) for i in (0, 1))
        cases[row, offset, spelling, arm, order] = (bounds, scores)
        by_arm[arm, order in screen.MIXED] += 1
    mixed = {k: v for k, v in cases.items() if k[-1] in screen.MIXED}
    objective = {"mixed_pair": {}, "two_disjoint": {}, "same_source_pair": {}}
    best_counts = {"mixed_pair": {}, "two_disjoint": {}, "same_source_pair": {}}
    scans_pair = sum(len(set(a[0]) | set(b[0])) == 4 for a, b in combinations(mixed.values(), 2))
    for stage, i in (("head", 0), ("full", 1)):
        for scope in ("pooled", "0", "1"):
            mixed_keys = [k for k in mixed if scope == "pooled" or int(scope) == k[3]]
            same_keys = [k for k in cases if k not in mixed and (scope == "pooled" or int(scope) == k[3])]
            pool = {"mixed_pair": ((mixed[k][1][i], (k,)) for k in mixed_keys),
                    "same_source_pair": ((cases[k][1][i], (k,)) for k in same_keys),
                    "two_disjoint": ((mixed[a][1][i] + mixed[b][1][i], (a, b))
                                     for a, b in combinations(mixed_keys, 2)
                                     if len(set(mixed[a][0]) | set(mixed[b][0])) == 4)}
            for kind, choices in pool.items():
                scores = sorted(choices)
                objective[kind][stage, scope] = scores[0]
                best_counts[kind][stage, scope] = sum(score == scores[0][0] for score, _ in scores)
    return {"bounded_counts": [[arm, "mixed" if is_mixed else "same", count]
                               for (arm, is_mixed), count in by_arm.items()],
            "disjoint_mixed_choices": scans_pair, "unique_stage_legs": stage_sizes,
            "physical_cells": scans,
            "optima": {kind: {f"{stage}/{scope}": value for (stage, scope), value in terms.items()}
                       for kind, terms in objective.items()},
            "optimum_tie_counts": {kind: {f"{stage}/{scope}": value for (stage, scope), value in terms.items()}
                                  for kind, terms in best_counts.items()},
            "scores_by_assignment": [[key, value] for key, value in cases.items()],
            "witnesses": [[key, value] for key, value in witness.items()]}


def main():
    started = perf_counter()
    exhaustive = small_audit()
    supplied = plants()
    eyes = target()
    result = {"small_exhaustive": exhaustive, "controls": supplied, "eyes": eyes,
              "wall_seconds": perf_counter() - started}
    (replay.OUT / "edit_distance.json").write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n")
    print({"optima": eyes["optima"], "disjoint_mixed_choices": eyes["disjoint_mixed_choices"],
           "n_cells": eyes["physical_cells"], "seconds": result["wall_seconds"]})


if __name__ == "__main__":
    main()
