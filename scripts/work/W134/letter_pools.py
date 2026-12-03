"""Necessary disjoint-letter condition and the no-double source-shuffle control."""

import json
import random
import time
from collections import Counter, defaultdict
from itertools import combinations, product

from framing import atlas_windows, eye_bodies, passages
from paired_crib import (ASSIGNMENTS, HEAD, WORDS, no_double, run_menu, source_pair,
                        tag_oracle, tagged, write_receipt)

PLANT_SEED = 1340772
NULL_SEED = 1340992
VOWELS = frozenset("AEIOUYÅÄÖ")
HEAD_END = 21


def repair_distance(source, glyphs, stop=None):
    stop = len(glyphs) if stop is None else stop
    groups = defaultdict(list)
    for i in range(2, stop):
        groups[glyphs[i]].append(i)
    repairs = 0
    repaired = list(source)
    conflicts = []
    subsets_examined = 0
    for g, group in groups.items():
        counts = Counter(source[i] for i in group)
        best, repeated = counts.most_common(1)[0]
        repairs += len(group) - repeated
        if len(counts) > 1:
            i = group[0]
            j = next(j for j in group[1:] if source[j] != source[i])
            conflicts.append([i, j, g, source[i], source[j]])
        for i in group:
            repaired[i] = best
        # A brute subset cannot keep two positions with a different required letter.
        found = False
        for size in range(len(group), 0, -1):
            for subset in combinations(group, size):
                subsets_examined += 1
                if all(source[i] == source[subset[0]] for i in subset):
                    assert size == repeated
                    found = True
                    break
            if found:
                break
        assert found
    oracle = {glyphs[i]: repaired[i] for i in range(2, stop)}
    assert tuple(oracle[g] for g in glyphs[2:stop]) == tuple(repaired[2:stop])
    assert sum(a != b for a, b in zip(source, repaired)) == repairs
    return {"minimum_substitutions": repairs, "cross_letter_witnesses": conflicts,
            "compatible_subsets_examined": subsets_examined}


def relaxed_menu(sources, rows, windows):
    results = []
    exact_pairs = set()
    audits = 0
    for row in rows:
        probes = [{v: repair_distance(source, leg) for v, source in sources.items()}
                  for leg in windows[row.identifier]]
        heads = [repair_distance(sources["A"], leg, HEAD_END) for leg in windows[row.identifier]]
        assignments = {}
        for a, b in ASSIGNMENTS:
            counts = [probes[0][a]["minimum_substitutions"], probes[1][b]["minimum_substitutions"]]
            assignments[a + b] = counts
            if counts == [0, 0]:
                exact_pairs.add(row.body_pair)
        audits += sum(p["compatible_subsets_examined"] for leg in probes for p in leg.values())
        audits += sum(p["compatible_subsets_examined"] for p in heads)
        results.append({"passage": row.identifier, "legs": row.legs,
                        "probes": probes, "head_probes": heads, "assignment_distances": assignments})
    return {"exact_body_pairs": sorted(exact_pairs), "rows": results, "subset_checks": audits}


def no_double_plant(source, rng):
    alphabet = sorted(set(source))
    slots = list(product(alphabet, range(3)))
    code = dict(zip(slots, rng.sample(range(83), len(slots))))
    seen = Counter()
    output = []
    for letter in source:
        output.append(code[letter, seen[letter] % 3])
        seen[letter] += 1
    inverse = {g: t for t, g in code.items()}
    assert no_double(output)
    assert "".join(inverse[g][0] for g in output) == source
    assert tuple(output) == tuple(code[letter, source[:i].count(letter) % 3]
                                   for i, letter in enumerate(source))
    return tuple(output)


def plants(sources, widths):
    rng = random.Random(PLANT_SEED)
    audit = Counter()
    for width, assignment, _ in product(widths, ASSIGNMENTS, range(8)):
        audit["pairs"] += 1
        for v in assignment:
            source = sources[v]
            glyphs = no_double_plant(source, rng)[:width]
            original = repair_distance(source, glyphs)
            assert original["minimum_substitutions"] == 0
            position, donor = next((i, j) for i in range(2, width) for j in range(2, width)
                                   if source[i] != source[j] and glyphs[j] not in glyphs[max(0, i - 1):i + 2])
            mutant = glyphs[:position] + (glyphs[donor],) + glyphs[position + 1:]
            broken = repair_distance(source, mutant)
            assert no_double(mutant) and broken["minimum_substitutions"] == 1
            assert all(position in (i, j) for i, j, *_ in broken["cross_letter_witnesses"])
            audit["clean_legs"] += 1
            audit["clean_cross_letter_mutants"] += 1
            audit["subset_checks"] += original["compatible_subsets_examined"] + broken["compatible_subsets_examined"]
    return dict(audit)


def permute_within_classes(word, rng):
    result = list(word)
    for is_vowel in (True, False):
        positions = [i for i, letter in enumerate(word) if (letter in VOWELS) == is_vowel]
        shuffled = rng.sample([word[i] for i in positions], len(positions))
        for i, letter in zip(positions, shuffled):
            result[i] = letter
    assert Counter(result) == Counter(word)
    assert all((a in VOWELS) == (b in VOWELS) for a, b in zip(result, word))
    return "".join(result)


def second_null(rows, windows):
    rng = random.Random(NULL_SEED)
    accepted = []
    for draw in range(1, 100_001):
        words = [permute_within_classes(word, rng) for word in (*HEAD, *WORDS)]
        head = "".join(words[:3])
        sources = {v: head + verb + words[5] + words[6] for v, verb in zip("AB", words[3:5])}
        types = {v: tagged(source)[2:34] for v, source in sources.items()}
        assert types == {v: tag_oracle(source)[2:34] for v, source in sources.items()}
        if not all(no_double(t) for t in types.values()):
            continue
        w099 = run_menu(sources, rows, windows)
        relaxed = relaxed_menu(sources, rows, windows)
        accepted.append({"attempt": draw, "words": words, "w099_exact_body_pairs": w099["exact_pairs"],
                         "w099_qualified_body_pairs": w099["qualified_pairs"],
                         "relaxed_exact_body_pairs": relaxed["exact_body_pairs"],
                         "minimum_relaxed_pair_edit_cost": min(sum(counts) for row in relaxed["rows"]
                                                               for counts in row["assignment_distances"].values()),
                         "subset_checks": relaxed["subset_checks"]})
        if len(accepted) == 399:
            break
    return draw, accepted


def main():
    start = time.monotonic()
    hashes = {}
    rows = [row for row in passages(hashes) if row.width >= 27]
    sources = source_pair()
    control_plants = plants(sources, sorted({row.width for row in rows}))
    windows = atlas_windows(eye_bodies(hashes), rows)
    eye = relaxed_menu(sources, rows, windows)
    eye_w099 = run_menu(sources, rows, windows)
    attempts, null = second_null(rows, windows)
    tail = 1 + sum(len(control["w099_qualified_body_pairs"]) >= len(eye_w099["qualified_pairs"])
                   for control in null) if len(null) == 399 else None
    summary = {
        "inputs_sha256": hashes,
        "eye": eye,
        "control_plants": control_plants,
        "null_attempts": attempts,
        "null_retained": len(null),
        "null_distinct_source_pairs": len({tuple(row["words"]) for row in null}),
        "null_with_w099_exact": sum(bool(row["w099_exact_body_pairs"]) for row in null),
        "null_with_w099_qualified": sum(bool(row["w099_qualified_body_pairs"]) for row in null),
        "null_with_relaxed_exact": sum(bool(row["relaxed_exact_body_pairs"]) for row in null),
        "null_relaxed_minimum_edit_cost_histogram": Counter(row["minimum_relaxed_pair_edit_cost"] for row in null),
        "null_subset_checks": sum(row["subset_checks"] for row in null),
        "conditional_w099_tail": [tail, 400] if tail is not None else None,
        "runtime_seconds": round(time.monotonic() - start, 6),
    }
    write_receipt("letter_pools.json", summary)
    write_receipt("head_null.json", null)
    print(json.dumps({k: v for k, v in summary.items() if k not in ("eye", "inputs_sha256")}))


if __name__ == "__main__":
    main()
