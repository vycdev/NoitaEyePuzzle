"""One fixed-registration insertion/deletion with up to two substitutions."""

import json
import random
import time
from collections import Counter, defaultdict
from itertools import product

from edit_bound import bind_replay, scan
from framing import atlas_windows, eye_bodies, passages
from paired_crib import ALPHABET, no_double, source_pair, tag_oracle, tagged, write_receipt
from source_power import pattern

PLANT_SEED = 1340557
OPERATIONS = ("insert", "delete")


def shifted(source, operation, position, letter=""):
    if operation == "insert":
        return source[:position] + letter + source[position:]
    return source[:position] + source[position + 1:]


def indel_roster(source, width, alphabet):
    roster = defaultdict(set)
    for i in range(width):
        roster[shifted(source, "delete", i)[:width]].add("delete")
        for letter in alphabet:
            roster[shifted(source, "insert", i, letter)[:width]].add("insert")

    # Independent direct coordinate mapping, without constructing the full shifted source.
    independent = defaultdict(set)
    for i in range(width):
        independent["".join(source[j + (j >= i)] for j in range(width))].add("delete")
        for letter in alphabet:
            indices = (source[j - (j > i)] if j != i else letter for j in range(width))
            independent["".join(indices)].add("insert")
    assert dict(roster) == dict(independent)
    return roster


def lower_bound(source, glyphs, classes):
    joint = Counter(zip(glyphs[2:], source[2:]))
    bound = sum(len(indices) - max(joint[g, source[i]] for i in indices) for g, indices in classes.items())
    alternative = 0
    for indices in classes.values():
        letters = [source[i] for i in indices]
        alternative += min(sum(other != letter for other in letters) for letter in set(letters))
    assert bound == alternative
    return bound


def evaluate(roster, glyphs, alphabet=ALPHABET, limit=2, deadline=None, expected=None,
             keep_all=False):
    classes = defaultdict(list)
    for index, glyph in enumerate(glyphs[2:], 2):
        classes[glyph].append(index)
    counts = Counter()
    matches = {op: [set() for _ in range(limit + 1)] for op in OPERATIONS}
    found = False
    capped = False
    for baseline, operations in roster.items():
        if deadline is not None and time.process_time() >= deadline:
            capped = True
            break
        counts["prefixes_inspected"] += 1
        bound = lower_bound(baseline, glyphs, classes)
        if bound > limit:
            counts["prefixes_pruned_by_letter_pools"] += 1
            continue
        report, words = scan(baseline, glyphs, alphabet=alphabet, limit=limit, deadline=deadline,
                             expected=expected, keep_all=True)
        capped |= report["capped"]
        found |= report["expected_found"]
        for stats in report["distances"]:
            counts["edit_sets_tested"] += stats["sets_tested"]
            counts["full_tagged_candidates_tested"] += stats["strings_tested"]
        if words:
            counts["baseline_prefixes_with_matches"] += 1
        for word in words:
            distance = sum(a != b for a, b in zip(baseline, word))
            assert bind_replay(tag_oracle(word), glyphs)
            for operation in operations:
                matches[operation][distance].add(word)
        if capped:
            break
    summary = {"roster_prefixes": len(roster), "counts": dict(counts), "capped": capped,
               "expected_found": found,
               "matched_distinct_prefixes": len(set().union(*(s for group in matches.values() for s in group))),
               "matches_by_type_and_substitutions": {op: [len(items) for items in group]
                                                      for op, group in matches.items()},
               "witnesses_by_type_and_substitutions": {op: [min(items) if items else None for items in group]
                                                       for op, group in matches.items()}}
    return summary, matches if keep_all else None


def finite_audit():
    alphabet = "ABC"
    comparisons = reached_prefixes = 0
    for width in (3, 4):
        targets = ["".join(t) for t in product(alphabet, repeat=width)]
        for letters in product(alphabet, repeat=width + 1):
            source = "".join(letters)
            roster = indel_roster(source, width, alphabet)
            independent = {op: set() for op in OPERATIONS}
            for i in range(width):
                deletion = list(source)
                deletion.pop(i)
                independent["delete"].add("".join(deletion[:width]))
                for letter in alphabet:
                    insertion = list(source)
                    insertion.insert(i, letter)
                    independent["insert"].add("".join(insertion[:width]))
            for op, prefixes in independent.items():
                assert {prefix for prefix, ops in roster.items() if op in ops} == prefixes
            reached_prefixes += len(roster)
            observations = [(0, 1, 2)] if width == 3 else [(0, 1, 2, 2), (0, 1, 2, 3)]
            for glyphs in observations:
                _, actual = evaluate(roster, glyphs, alphabet, limit=1, keep_all=True)
                for op, prefixes in independent.items():
                    expected = [set(), set()]
                    for target in targets:
                        if bind_replay(tag_oracle(target), glyphs):
                            for baseline in prefixes:
                                distance = sum(a != b for a, b in zip(baseline, target))
                                if distance < len(expected):
                                    expected[distance].add(target)
                    assert expected == actual[op]
                comparisons += 1
    return {"word_partition_cases": comparisons, "distinct_prefixes_across_rosters": reached_prefixes}


def full_plants(sources, widths):
    rng = random.Random(PLANT_SEED)
    plants = []
    for width, v, op, replicate in product(widths, sources, OPERATIONS, range(2)):
        source = sources[v]
        for draw in range(1, 10_001):
            index = rng.randrange(width)
            letter = rng.choice(ALPHABET) if op == "insert" else ""
            base = shifted(source, op, index, letter)[:width]
            slots = sorted(rng.sample(range(width), 2))
            final = list(base)
            for i in slots:
                final[i] = rng.choice(ALPHABET.replace(base[i], ""))
            final = "".join(final)
            types = tagged(final)
            if no_double(types[2:]):
                break
        else:
            plants.append({"width": width, "variant": v, "operation": op, "replicate": replicate,
                           "generation_capped": True})
            continue
        direct = list(source)
        if op == "insert":
            direct.insert(index, letter)
        else:
            direct.pop(index)
        for i in slots:
            direct[i] = final[i]
        assert "".join(direct[:width]) == final
        slots_in_chart = sorted(set(types))
        chart = dict(zip(slots_in_chart, rng.sample(range(83), len(slots_in_chart))))
        glyphs = tuple(chart[t] for t in types)
        assert glyphs == tuple(chart[t] for t in tag_oracle(final))
        assert op in indel_roster(source, width, ALPHABET)[base]
        found, _ = evaluate({base: {op}}, glyphs, expected=final)
        assert found["expected_found"]
        plants.append({"width": width, "variant": v, "operation": op, "replicate": replicate,
                       "generation_capped": False, "draws": draw, "indel_index": index,
                       "inserted_letter": letter, "substituted_positions": slots, "baseline": base,
                       "edited": final, "result": found})
    return plants


def eye_eval(sources, rows, windows):
    start = time.process_time()
    deadline = start + 300
    runs = {}
    rosters = {(v, row.width): indel_roster(s, row.width, ALPHABET)
               for v, s in sources.items() for row in rows}
    records = []
    for row in rows:
        for v in sources:
            glyphs = windows[row.identifier][0]
            key = row.width, v, pattern(glyphs[2:])
            if key not in runs:
                runs[key], _ = evaluate(rosters[v, row.width], glyphs, deadline=deadline)
            fit = runs[key]
            for witnesses in fit["witnesses_by_type_and_substitutions"].values():
                for word in witnesses:
                    if word:
                        assert all(bind_replay(tag_oracle(word), leg) for leg in windows[row.identifier])
            records.append({"passage": row.identifier, "variant": v, "body_pair": row.body_pair,
                            "width": row.width, **fit})
    pairs = sorted({row["body_pair"] for row in records if row["matched_distinct_prefixes"]})
    total = Counter()
    for fit in runs.values():
        total.update(fit["counts"])
    return {"distinct_width_variant_partition_problems": len(runs), "rows": records,
            "compatible_pairs_with_some_edited_prefix": pairs, "unique_problem_totals": dict(total),
            "cpu_seconds": round(time.process_time() - start, 6)}


def main():
    start = time.monotonic()
    hashes = {}
    rows = [row for row in passages(hashes) if row.width >= 27]
    sources = source_pair()
    finite = finite_audit()
    controls = full_plants(sources, sorted({row.width for row in rows}))
    windows = atlas_windows(eye_bodies(hashes), rows)
    eye = eye_eval(sources, rows, windows)
    receipt = {"input_sha256": hashes, "finite_audit": finite, "plants": controls, "eye": eye,
               "runtime_seconds": round(time.monotonic() - start, 6)}
    write_receipt("indel_bound.json", receipt)
    print(json.dumps({"finite": finite, "plants": len(controls),
                      "plants_capped": sum(row["generation_capped"] for row in controls),
                      "eye_capped": sum(row["capped"] for row in eye["rows"]),
                      "eye_totals": eye["unique_problem_totals"],
                      "eye_pairs": eye["compatible_pairs_with_some_edited_prefix"],
                      "runtime_seconds": receipt["runtime_seconds"]}))


if __name__ == "__main__":
    main()
