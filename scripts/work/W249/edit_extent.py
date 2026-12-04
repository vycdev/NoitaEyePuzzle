"""Exhaust the two-edit neighbourhood of a complete supplied prayer clause."""

from __future__ import annotations

import json
import random
from collections import Counter
from itertools import combinations, permutations
from time import perf_counter

from scripts.tier1_numeric_isomorphs import pattern_and_order
from scripts.work.W249.clipped import with_boundary_collapse
from scripts.work.W249.replay import physical_corpus
from scripts.work.W249.screen import OUT, PANELS, csv_corpus, source_templates


def deleted(seq, count):
    for drops in combinations(range(len(seq)), count):
        endpoints = (-1,) + drops + (len(seq),)
        yield b"".join(seq[a + 1:b] for a, b in zip(endpoints, endpoints[1:]))


def first_conflict(source, target, exclude):
    forward = {}
    reverse = {}
    for i, (a, b) in enumerate(zip(source, target)):
        if i in exclude:
            continue
        if a in forward and forward[a][0] != b:
            return forward[a][1], i
        if b in reverse and reverse[b][0] != a:
            return reverse[b][1], i
        forward[a] = (b, i)
        reverse[b] = (a, i)
    return None


def can_cover(source, target, budget, exclude=frozenset()):
    conflict = first_conflict(source, target, exclude)
    if conflict is None:
        return True
    return budget > 0 and any(can_cover(source, target, budget - 1, exclude | {i}) for i in conflict)


def counts(seq):
    return sorted(Counter(seq).values(), reverse=True)


class EditMenu:
    def __init__(self, source):
        self.source = source
        self.counts = counts(source)
        self.one_deletion = tuple(sorted(set(deleted(source, 1))))
        self.signatures = {n: {pattern_and_order(s)[0] for s in deleted(source, n)} for n in (0, 1, 2)}

    def distance(self, target):
        source = self.source
        difference = len(target) - len(source)
        histogram_overlap = sum(min(a, b) for a, b in zip(self.counts, counts(target)))
        if max(len(target), len(source)) - histogram_overlap > 2:
            return None
        if difference == 0:
            for substitutions in (0, 1, 2):
                if can_cover(source, target, substitutions):
                    return substitutions
            if any(pattern_and_order(s)[0] in self.signatures[1] for s in deleted(target, 1)):
                return 2
        elif difference == -1:
            if pattern_and_order(target)[0] in self.signatures[1]:
                return 1
            if any(can_cover(s, target, 1) for s in self.one_deletion):
                return 2
        elif difference == 1:
            variants = tuple(deleted(target, 1))
            if any(pattern_and_order(s)[0] in self.signatures[0] for s in variants):
                return 1
            if any(can_cover(source, s, 1) for s in variants):
                return 2
        elif difference == -2:
            if pattern_and_order(target)[0] in self.signatures[2]:
                return 2
        elif difference == 2:
            if any(pattern_and_order(s)[0] in self.signatures[0] for s in deleted(target, 2)):
                return 2
        return None


def alignment_distance(source, target):
    """Independent monotone alignment with equality comparisons on retained cells."""
    m, n = len(source), len(target)
    if abs(len(set(source)) - len(set(target))) > 2:
        return None

    def possible(i, j, budget, paired):
        if abs((m - i) - (n - j)) > budget:
            return False
        if i == m or j == n:
            return True
        a, b = source[i], target[j]
        if all((a == c) == (b == d) for c, d in paired):
            if possible(i + 1, j + 1, budget, paired + ((a, b),)):
                return True
        if budget == 0:
            return False
        return (possible(i + 1, j + 1, budget - 1, paired)
                or possible(i + 1, j, budget - 1, paired)
                or possible(i, j + 1, budget - 1, paired))

    return next((d for d in range(abs(m - n), 3) if possible(0, 0, d, ())), None)


def levenshtein(a, b):
    scores = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        current = [i]
        for j, y in enumerate(b, 1):
            current.append(min(scores[j] + 1, current[-1] + 1, scores[j - 1] + (x != y)))
        scores = current
    return scores[-1]


def brute_tiny(source, target):
    symbols = sorted(set(source))
    observed = sorted(set(target))
    inventory = observed + list(range(100, 100 + len(symbols)))
    best = 3
    for glyphs in permutations(inventory, len(symbols)):
        names = dict(zip(symbols, glyphs))
        score = levenshtein(tuple(names[s] for s in source), target)
        best = min(best, score)
        if best == abs(len(source) - len(target)):
            break
    return best if best <= 2 else None


def controls(clauses):
    rng = random.Random(202612047249)
    for _ in range(256):
        source = bytes(rng.randrange(3) for _ in range(rng.randrange(3, 9)))
        target = bytes(rng.randrange(5) for _ in range(rng.randrange(max(1, len(source) - 2), len(source) + 3)))
        expected = brute_tiny(source, target)
        assert EditMenu(source).distance(target) == expected == alignment_distance(source, target)

    results = []
    for form, arm, source in clauses:
        check = EditMenu(source)
        for _ in range(4):
            labels = sorted(set(source))
            palette = rng.sample(range(83), 83)
            key = dict(zip(labels, palette))
            exact = bytes(key[s] for s in source)
            inverse = {v: c for c, v in key.items()}
            assert bytes(inverse[v] for v in exact) == source
            extra = bytes([palette[len(labels)]])
            repeated = rng.choice([i for i, c in enumerate(source) if source.count(c) > 1])
            ins, drop = rng.sample(range(1, len(source) - 1), 2)
            shortened = exact[:drop] + exact[drop + 1:]
            permuted = list(exact)
            rng.shuffle(permuted)
            trial = {
                "unchanged": (exact, {0}),
                "substitution": (exact[:repeated] + extra + exact[repeated + 1:], {1}),
                "insertion": (exact[:ins] + extra + exact[ins:], {1}),
                "deletion": (shortened, {1}),
                "one_insertion_one_deletion": (shortened[:ins] + extra + shortened[ins:], {1, 2}),
                "all_distinct": (bytes(palette[:len(source)]), {None}),
                "permuted": (bytes(permuted), {None, 0, 1, 2}),
            }
            outcome = {}
            for name, (target, correct) in trial.items():
                answer = check.distance(target)
                assert answer == alignment_distance(source, target) and answer in correct
                outcome[name] = answer
            results.append({"spacing": form, "arm": arm, "distance": outcome})
    return results


def exhaustive(bodies, clauses, implementation):
    begin = perf_counter()
    out = {}
    for spacing, arm, text in clauses:
        menu = EditMenu(text)
        key = (spacing, arm)
        out[key] = {}
        for panel, body in enumerate(bodies):
            for width in range(len(text) - 2, len(text) + 3):
                scores = []
                for start in range(len(body) - width + 1):
                    if perf_counter() - begin > 1200:
                        if scores:
                            out[key][panel, width] = scores
                        return out, False, perf_counter() - begin
                    observed = body[start:start + width]
                    distance = menu.distance(observed) if implementation == "masks" else alignment_distance(text, observed)
                    scores.append(distance)
                out[key][panel, width] = scores
    return out, True, perf_counter() - begin


def compact(out):
    return [{"spacing": spacing, "arm": arm, "windows": sum(map(len, positions.values())),
             "counts_by_width": {width: dict(Counter("over_budget" if v is None else str(v)
                                                      for (panel, w), batch in positions.items() if w == width
                                                      for v in batch)) for width in sorted({w for _, w in positions})},
             "hits": [{"panel": PANELS[panel], "start": start, "width": width, "distance": distance}
                      for (panel, width), scores in positions.items() for start, distance in enumerate(scores)
                      if distance is not None]}
            for (spacing, arm), positions in out.items()]


def main():
    variants = with_boundary_collapse(source_templates()[0])
    clauses = [(v.spacing, i, (v.prefix + arm).encode("ascii")) for v in variants for i, arm in enumerate(v.arms)]
    practice = controls(clauses)
    records = csv_corpus()
    bodies = tuple(bytes(int(r["value"]) for r in panel[1:]) for panel in records)
    physical = tuple(bytes(r["value"] for r in panel[1:]) for panel in physical_corpus(records))
    masks, complete, seconds = exhaustive(bodies, clauses, "masks")
    alignment, replay_complete, replay_seconds = exhaustive(physical, clauses, "alignments")
    for key in masks.keys() & alignment.keys():
        for window in masks[key].keys() & alignment[key].keys():
            for first, second in zip(masks[key][window], alignment[key][window]):
                assert first == second
    if complete and replay_complete:
        assert masks == alignment
    result = {"toy_controls": 256, "known_chart_controls": practice, "mask_scan": compact(masks),
              "independent_scan": compact(alignment) if not (complete and replay_complete) else "identical",
              "complete": [complete, replay_complete], "seconds": [seconds, replay_seconds]}
    OUT.with_name("edit_extent.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"windows": sum(r["windows"] for r in result["mask_scan"]),
                      "hits": sum(len(r["hits"]) for r in result["mask_scan"]),
                      "complete": result["complete"], "seconds": result["seconds"]}))


if __name__ == "__main__":
    main()
