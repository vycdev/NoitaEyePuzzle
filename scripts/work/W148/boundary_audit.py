"""Replay all overlap certificates, corpus signatures and alternative encodings."""

from collections import Counter, defaultdict
import json
import time

from boundary import ARM_NAMES, BASE, EXPERIMENT, PREDICTIONS, REFERENCE, RUNES, TRAINING, load_panel
from common import CASES, LABELS, LETTERS, OUTPUT, case_directory, dump, load, sha
from offset_audit import audit_scramble, audit_training, independent_matches, predecessor_distances
from replay import RUN, mask_parser, normalized_runes, replay_encoding


def independent_reference(runes):
    table = defaultdict(list)
    for number, text in enumerate(runes, 1):
        earliest = 0
        for end, letter in enumerate(text, 1):
            if end > 1 and letter == text[end - 2]:
                earliest = end - 1
            if end - earliest >= 34:
                pattern = predecessor_distances(text[end - 34:end])
                table[pattern].append([number, end - 34])
    return table


def reference_audit(index, reference):
    converted = {}
    for key, places in reference.items():
        labels = bytes.fromhex(key)
        signature = predecessor_distances(labels)
        assert signature not in converted
        converted[signature] = places
    assert converted == index


def search_witness(panel, pool, expected, alias_letters):
    alternatives = sorted(independent_matches(panel, pool, "linked"))
    for pair in alternatives:
        if pair == expected:
            continue
        left_glyphs = [panel[0]["glyphs"][i] for i in pair[0]]
        new_letters = dict(zip(dict.fromkeys(left_glyphs), LETTERS))
        if len(set(left_glyphs)) > len(LETTERS):
            continue
        source = "".join(new_letters[glyph] for glyph in left_glyphs)
        if any(a == b for a, b in zip(source, source[1:])):
            continue
        charts = []
        for body, positions in zip(panel, pair):
            chart = witness_body(body, positions, pool, source, alias_letters)
            if chart is None:
                break
            charts.append(chart)
        if len(charts) == 2:
            return {"positions": pair, "source": source, "bodies": charts}
    return None


def witness_body(body, positions, pool, source, alias_letters):
    original = body["glyphs"]
    burned = mask_parser(original, set(pool), "linked", None)
    clean_positions = [i for i in range(len(original)) if i not in burned]
    offset = clean_positions.index(positions[0])
    right_margin = len(original) - offset - len(source)
    if offset < 12 or right_margin < max(12, len(burned)):
        return None
    assert positions == clean_positions[offset:offset + len(source)]
    chart = {letter: original[pos] for letter, pos in zip(source, positions)}
    assert len(set(chart.values())) == len(chart)
    extras = iter(sorted(set(LABELS) - set(pool) - set(chart.values())))
    for letter in LETTERS:
        if letter not in chart:
            chart[letter] = next(extras)
    aliases = {letter: [chart[letter], next(extras)] for letter in LETTERS}
    for letter in alias_letters:
        aliases[letter].append(next(extras))
    inverse = {glyph: (letter, i) for letter, glyphs in aliases.items() for i, glyph in enumerate(glyphs)}
    clean_code = [inverse[original[pos]] for pos in clean_positions]
    assert clean_code[offset:offset + len(source)] == [(letter, 0) for letter in source]
    clean_source = "".join(letter for letter, _ in clean_code)
    picks = [index for _, index in clean_code]
    encoded_clean = [aliases[letter][index] for letter, index in zip(clean_source, picks)]
    mask = bytes(glyph in set(pool) for glyph in original)
    bursts = []
    for match in RUN.finditer(mask):
        start, stop = match.span()
        end = stop + stop - start
        insertion = sum(pos < start for pos in clean_positions)
        assert offset < insertion < offset + len(source)
        bursts.append([insertion, original[start:stop], original[stop:end]])
    for insertion, markers, filler in reversed(bursts):
        encoded_clean[insertion:insertion] = markers + filler
    assert encoded_clean == original
    return {"left": offset, "alias_chart": aliases, "retained_source": clean_source,
            "alias_indices": picks, "bursts": bursts, "trimmed_width": len(burned)}


def checked_row(panel, report, pool, expected, index, excluded_rune):
    matches = sorted(independent_matches(panel, pool, "linked"))
    assert report["pool"] == pool
    assert report["matches"] == matches
    tally = Counter(link for pair in matches for link in zip(*pair))
    overlap = sorted([a, b] for (a, b), n in tally.items() if n == len(matches))
    assert report["consensus"] == overlap
    truth_pairs = set(zip(*expected))
    wrong = sum(tuple(item) not in truth_pairs for item in overlap)
    lookup = {"with_reference": [], "rune_excluded": []}
    for pair in matches:
        text = [panel[0]["glyphs"][i] for i in pair[0]]
        available = index.get(predecessor_distances(text), [])
        if available:
            lookup["with_reference"].append(pair)
        if any(rune != excluded_rune for rune, _ in available):
            lookup["rune_excluded"].append(pair)
    result = {"anonymous_matches": len(matches), "consensus": len(overlap), "incorrect": wrong}
    for kind, choices in lookup.items():
        assert report[kind] == choices
        result[kind] = {"matches": len(choices), "exact_positions": choices == [expected]}
    return result


def audit():
    t0 = time.monotonic()
    raw = load(BASE / "manifest.json")
    projection = load(BASE / "projection_manifest.json")
    for item in (raw["files_sha256"], projection):
        for path, digest in item.items():
            assert sha(BASE / path) == digest
    fits, prediction, reference = load(TRAINING), load(PREDICTIONS), load(REFERENCE)
    assert prediction["training_sha256"] == sha(TRAINING)
    assert prediction["reference_sha256"] == sha(REFERENCE)
    runes = normalized_runes()
    index = independent_reference(runes)
    reference_audit(index, reference)
    results, witnesses = [], []
    for case in range(CASES):
        truth = load(case_directory(EXPERIMENT, "truth", case) / "key.json")
        scramble_log = load(case_directory(EXPERIMENT, "truth", case) / "scramble.json")
        planted_pool = truth["pool"]
        row = {}
        for arm in ARM_NAMES:
            training = load_panel("training", case, arm)
            withheld = load_panel("withheld", case, arm)
            raw_arm = arm if arm != "scrambled" else "linked"
            full = [body for split in ("training", "withheld") for body in
                    load(case_directory(EXPERIMENT, split, case) / f"{raw_arm}.json")]
            expected = []
            for i, (body, observed, key) in enumerate(zip(full, training + withheld, truth["bodies"])):
                assert observed.keys() == {"glyphs", "width"}
                assert observed["width"] == body["width"]
                if arm == "scrambled" and str(i) in scramble_log:
                    audit_scramble(body, observed, key, scramble_log[str(i)])
                else:
                    assert observed["glyphs"] == body["glyphs"]
                if i >= 7:
                    expected.append(key[raw_arm]["copy_positions"])
                if arm != "scrambled":
                    replay_encoding(body, key, arm, {"body": i, "pool": planted_pool}, runes, raw)
            fit = fits[case][arm]
            audit_training(training, fit)
            guessed = fit["copy_winner"]
            result = checked_row(withheld, prediction["cases"][case][arm], guessed, expected, index, RUNES[-1])
            row[arm] = {"right_pool": guessed == planted_pool, **result}
            if arm == "linked":
                witness = search_witness(withheld, planted_pool, expected, raw["alias_letters"])
                if witness:
                    witnesses.append({"case": case, **witness})
        results.append(row)
    summary = {}
    for arm in ARM_NAMES:
        arm_results = [row[arm] for row in results]
        summary[arm] = {
            "right_pool": sum(row["right_pool"] for row in arm_results),
            "unique_source_free": sum(row["anonymous_matches"] == 1 for row in arm_results),
            "ambiguous": sum(row["anonymous_matches"] > 1 for row in arm_results),
            "large_consensus": sum(row["consensus"] >= 32 for row in arm_results),
            "large_correct_consensus": sum(row["consensus"] >= 32 and row["incorrect"] == 0
                                           for row in arm_results),
            "incorrect_consensus_cells": sum(row["incorrect"] for row in arm_results),
            "consensus_lengths": Counter(row["consensus"] for row in arm_results),
        }
        for kind in ("with_reference", "rune_excluded"):
            summary[arm][kind] = {"anonymous": sum(row[kind]["matches"] == 1 for row in arm_results),
                                  "exact": sum(row["right_pool"] and row[kind]["exact_positions"]
                                               for row in arm_results)}
    summary["linked_alternative_witnesses"] = len(witnesses)
    summary["consensus_qualifies"] = (summary["linked"]["large_correct_consensus"] >= 18
                                     and summary["linked"]["incorrect_consensus_cells"] == 0
                                     and all(summary[arm]["large_consensus"] <= 2 for arm in ARM_NAMES[1:]))
    summary["reference_qualifies"] = (summary["linked"]["with_reference"]["exact"] >= 18
                                     and all(summary[arm]["with_reference"]["anonymous"] <= 2
                                             for arm in ARM_NAMES[1:]))
    result = {"summary": summary, "rows": results, "witnesses": witnesses, "fragments": raw["fragments"],
              "reference_distinct_patterns": len(index), "reference_window_count": sum(map(len, index.values())),
              "reference_sha256": sha(REFERENCE), "train_sha256": sha(TRAINING),
              "predicted_sha256": sha(PREDICTIONS), "seconds": time.monotonic() - t0}
    dump(OUTPUT / "boundary.json", result)
    print(json.dumps({**summary, "seconds": result["seconds"]}, sort_keys=True))


if __name__ == "__main__":
    audit()
