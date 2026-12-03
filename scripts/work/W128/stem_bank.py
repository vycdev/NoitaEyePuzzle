"""Hide one exact stem in a fixed source bank and compare unlinked ending roles."""

from collections import Counter, defaultdict
from itertools import product
import random
import time

from hidden_roles import alternative_fit, check_completion, constrain, grade_sites, references
from replay import EXPANSIONS, physical_tokens, split
from screen import (ENDINGS, PAIRS, RESULTS, anchor_pools, corpus_slots, draw_recipes,
                    source, utc, write)
from seams import CUTS, charts, fit, samples, verify


RUNGS = (8, 24, 64)
DISCLOSURES = ("exact", "edge-letters", "length-only")


def build_pool(slots, independently_read):
    observed = anchor_pools(slots)
    buckets = defaultdict(set)
    for (half, side), anchors in observed.items():
        if half == 1:
            for row, token in anchors:
                strong, weak, _, left, heavy, light, right = row
                assert strong == left + heavy + right
                assert weak == left + light + right and EXPANSIONS[light] == heavy
                assert (token.rune, token.line, token.start, token.stop, token.word) in independently_read
                assert split(token.word) == (strong, side, 1)
                buckets[side, len(strong)].add(strong)
    return {shape: sorted(names) for shape, names in buckets.items()}


def piece(grade_variants, role, side):
    return grade_variants[int(role != 1)], ENDINGS[side][role]


def agree(parts, glyphs, shift, learned, counts):
    complete = constrain(parts, glyphs, shift, learned)
    assert complete == alternative_fit(parts, glyphs, shift, learned)
    counts["partial_relation_checks"] += 1
    return complete


def all_interpretations(left, bank, side, visible, calibration, counts, linked):
    candidates = []
    sizes = [len(tokens) for tokens in visible]
    for weak_a, site_a in grade_sites(left):
        stems_a = left, weak_a
        for pair in PAIRS:
            for early, late in (pair, pair[::-1]):
                row_a = (piece(stems_a, early, side), piece(stems_a, late, side))
                if list(map(lambda x: len(x[0]) + len(x[1]), row_a)) != sizes[:2]:
                    continue
                for shift, tables in calibration.items():
                    if tables is None:
                        continue
                    partial = agree(row_a, visible[:2], shift, tables, counts)
                    if partial is None:
                        continue
                    roles_b_known = (early,) if linked else range(4)
                    for base_b, known in product(bank, roles_b_known):
                        for weak_b, site_b in grade_sites(base_b):
                            stems_b = base_b, weak_b
                            known_parts = piece(stems_b, known, side)
                            if len(known_parts[0]) + len(known_parts[1]) != sizes[2]:
                                continue
                            fit_b = agree([known_parts], visible[2:], shift, partial, counts)
                            if fit_b is None:
                                continue
                            target_roles = (late,) if linked else tuple(role for role in range(4) if role != known)
                            for role in target_roles:
                                target_parts = piece(stems_b, role, side)
                                prediction = check_completion(fit_b, [*row_a, known_parts], visible,
                                                              shift, target_parts, counts)
                                candidates.append((base_b, (*site_a, *site_b), (early, late, known, role),
                                                   shift, "".join(target_parts), prediction))
    return candidates


def pick(results):
    if not results:
        return "inconsistent", None
    if any(None in result[-1] for result in results):
        return "uncovered", None
    candidates = {entry[-2:] for entry in results}
    if len(candidates) != 1:
        return "ambiguous", None
    return "forecast", next(iter(candidates))


def limit(bank, exact, disclosure):
    if disclosure == "exact":
        return [entry for entry in bank if entry[0] == exact]
    if disclosure == "edge-letters":
        return [entry for entry in bank if entry[0][0] == exact[0] and entry[0][-1] == exact[-1]]
    return bank


def run():
    _, tokens = source()
    _, replayable = physical_tokens()
    replayable = set(replayable)
    slots = corpus_slots(tokens)
    bank = build_pool(slots, replayable)
    counts = {rung: {level: Counter() for level in DISCLOSURES} for rung in RUNGS}
    verify_counts = Counter()
    examples = {}
    bank_sizes = {level: Counter() for level in DISCLOSURES}
    for seed in range(1286001, 1286065):
        rng = random.Random(seed)
        recipes = draw_recipes(tokens, slots, rng)
        key = charts(rng)
        atlas = samples(recipes, key)
        vocabulary = references(slots, recipes, rng, key, replayable)
        for rung in RUNGS:
            calibration = {}
            for shift in CUTS:
                tables, bad = fit(vocabulary[:rung], shift)
                verify(vocabulary[:rung], shift, tables, bad)
                calibration[shift] = tables
            packet = {level: Counter() for level in DISCLOSURES}
            for index in range(64, 128, 4):
                initial = recipes[index][5]
                other = recipes[index + 2][5]
                left, right, side = initial[0], other[0], initial[2]
                candidates = bank[side, len(right)]
                assert right in candidates
                if rung == RUNGS[0]:
                    bank_sizes["exact"][1] += 1
                    bank_sizes["edge-letters"][sum(name[0] == right[0] and name[-1] == right[-1]
                                                  for name in candidates)] += 1
                    bank_sizes["length-only"][len(candidates)] += 1
                grid = atlas[index:index + 4]
                visible = tuple(row[3] for row in grid[:3])
                crossed = (*visible[:2], grid[3][3])
                actual = (grid[3][1] + grid[3][2], grid[3][3])
                actual_crossed = (grid[2][1] + grid[2][2], grid[2][3])
                true_fit = all_interpretations(left, candidates, side, visible, calibration,
                                               verify_counts, linked=True)
                assert any(fit[0] == right and fit[3] == 0 and fit[-2] == actual[0]
                           and all(x is None or x == y for x, y in zip(fit[-1], actual[1])) for fit in true_fit)
                unlinked = all_interpretations(left, candidates, side, visible, calibration,
                                               verify_counts, linked=False)
                assert set(true_fit) <= set(unlinked)
                null = all_interpretations(left, candidates, side, crossed, calibration,
                                           verify_counts, linked=True)
                triples = (("linked", true_fit, actual), ("unlinked", unlinked, actual), ("crossed", null, actual_crossed))
                for level in DISCLOSURES:
                    summary = packet[level]
                    for mode, interpretations, answer in triples:
                        kept = limit(interpretations, right, level)
                        status, guessed = pick(kept)
                        if guessed:
                            status = "exact" if guessed == answer else "wrong"
                        elif mode == "linked" and kept and level != "exact":
                            other_words = sorted({entry[-2] for entry in kept})
                            if len(other_words) > 1:
                                examples.setdefault(f"{rung} {level}", {
                                    "seed": seed, "grid": index // 4 - 15, "left": left,
                                    "concealed_base": right, "compatible_bases": sorted({x[0] for x in kept}),
                                    "possible_words": other_words,
                                })
                        summary[f"{mode} {status}"] += 1
            for level, outcome in packet.items():
                outcome["linked qualifiers"] = int(outcome["linked exact"] >= 12 and not outcome["linked wrong"])
                for mode in ("crossed", "unlinked"):
                    outcome[f"{mode} qualifiers"] = int(outcome[f"{mode} exact"] + outcome[f"{mode} wrong"] >= 12)
                counts[rung][level].update(outcome)
    first = {level: next((rung for rung in RUNGS if counts[rung][level]["linked qualifiers"] >= 48
                          and max(counts[rung][level]["crossed qualifiers"],
                                  counts[rung][level]["unlinked qualifiers"]) <= 8), None)
             for level in DISCLOSURES}
    return {"rungs": RUNGS, "counts": counts, "bank_sizes": bank_sizes, "audit": verify_counts,
            "first_qualified_rungs": first, "examples": examples}


if __name__ == "__main__":
    started = utc()
    begin = time.monotonic()
    result = run()
    result.update(followup="I", started_utc=started, finished_utc=utc(), seconds=time.monotonic() - begin)
    write(RESULTS / "stem_bank.json", result)
    print(result["first_qualified_rungs"], result["audit"])
    for rung, levels in result["counts"].items():
        print(rung, {name: (scores["linked qualifiers"], scores["crossed qualifiers"], scores["unlinked qualifiers"])
                     for name, scores in levels.items()})
