"""Audit the fixed comparison and test the separately read orientation lanes."""

import argparse
from collections import Counter
from functools import lru_cache
from itertools import groupby, product
import json
import math
import random
from time import perf_counter
import unicodedata

import followups
import replay
import trial


TITLE = "### Follow-up — Read the two voices separately and test shared cursor constraints\n"


def receipt(name):
    return json.loads((trial.RESULT / (name + ".json")).read_text(encoding="utf-8"))


def frozen_state():
    section = trial.NOTE.read_text(encoding="utf-8").split(TITLE, 1)[1]
    rules = section.split("\n## ", 1)[0].strip()
    return {
        "rules_sha256": trial.digest(rules.encode()),
        "pins": [
            trial.pin(path) for path in [
                trial.ROOT / "scripts/work/W389/supplement.py",
                trial.RESULT / "followups_freeze.json", trial.RESULT / "intact_null.json",
            ]
        ],
    }


def lanes_from_values(values, rows, chart, source, offsets, mode):
    minus = replay.reverse_by_lane(values, rows, chart, source, offsets)
    if mode == "beaufort":
        minus = [(-x) % 83 for x in minus]
    slots = replay.slots_from_rows(rows)
    positions = replay.groups(slots[1:])
    return {
        lane: "".join(replay.PALETTE[minus[i]] for i in indices) for lane, indices in positions.items()
    }


def weave(voices, slots):
    indexed = sorted(
        (i, char)
        for lane, positions in replay.groups(slots[1:]).items()
        for i, char in zip(positions, voices[lane])
    )
    assert [i for i, _ in indexed] == list(range(len(slots) - 1))
    return "".join(char for _, char in indexed)


def qualify_voices(books):
    chart = list(range(83))
    rows = replay.rows_from_strips([11, 10, 9, 13, 16, 16, 16, 8])
    slots = replay.slots_from_rows(rows)
    sizes = {lane: len(indices) for lane, indices in replay.groups(slots[1:]).items()}
    checked = 0
    for edition, offsets, mode in trial.MENU:
        for panel, languages in enumerate((("EN", "FI"), ("FI", "EN"))):
            voices = {
                lane: trial.PROSE[language][42 * panel:42 * panel + length]
                for (lane, length), language in zip(sizes.items(), languages)
            }
            woven = weave(voices, slots)
            encrypted, raw, _ = replay.encode(woven, rows, 102, chart, books[edition], offsets, mode)
            assert lanes_from_values(raw, encrypted, chart, books[edition], offsets, mode) == voices
            actual_rows, actual_raw, _ = replay.encode(
                weave(voices, replay.slots_from_rows(encrypted)), encrypted,
                102, chart, books[edition], offsets, mode,
            )
            assert actual_rows == encrypted and actual_raw == raw
            checked += len(woven)
    return checked


def split_real(packets, chart, books):
    saved = followups.read_main_transcripts()
    out = trial.RESULT / "orientation_lane_outputs.txt"
    checked, longest = 0, []
    with out.open("w", encoding="utf-8") as file:
        for number, (edition, offsets, mode) in enumerate(trial.MENU, start=1):
            print(f"Declaration {number}", file=file)
            for name, packet, canonical in zip(trial.NAMES, packets, saved[number]):
                values, orientations, rows = packet
                direct_lanes = {
                    lane: "".join(ch for direction, ch in zip(orientations[1:], canonical) if direction == lane)
                    for lane in ("up", "down")
                }
                voices = lanes_from_values(values, rows, chart, books[edition], offsets, mode)
                reconstructed = weave(voices, replay.slots_from_rows(rows))
                assert direct_lanes == voices and reconstructed == canonical
                rebuilt, reranks, _ = replay.encode(reconstructed, rows, values[0], chart, books[edition], offsets, mode)
                assert rebuilt == rows and reranks == values
                checked += len(reconstructed)
                print(name, file=file)
                for lane, voice in voices.items():
                    print(f"{lane.ljust(4)} {voice}", file=file)
                    longest.append(followups.span(char in trial.ORDINARY for char in voice))
            print(file=file)
    return {
        "body_cells": checked, "synthetic_cells": qualify_voices(books), "transcripts": trial.pin(out),
        "max_letter_or_space_stretch": max(longest), "lane_count": len(longest),
    }


def minimum_exceptions(ranks, profile, mode):
    support_masks = [
        sum(1 << ((key + (rank if mode == "add" else -rank)) % 83) for rank in profile)
        for key in range(29)
    ]
    full_matches = [
        all(mask & (1 << rank) for rank in ranks)
        for mask in support_masks
    ]
    inverse_key_masks = [
        sum(
            1 << key for key in range(29)
            if ((glyph - key) % 83 if mode == "add" else (key - glyph) % 83) in profile
        )
        for glyph in set(ranks)
    ]
    common = (1 << 29) - 1
    for valid_keys in inverse_key_masks:
        common &= valid_keys
    assert bool(common) == any(full_matches)
    literal_bound = min(
        sum(1 for rank in ranks if not (1 << rank) & mask)
        for mask in support_masks
    )
    histogram = Counter(ranks)
    weights = [
        sum(
            count
            for glyph, count in histogram.items()
            if ((glyph - key) % 83 if mode == "add" else (key - glyph) % 83) in profile
        )
        for key in range(29)
    ]
    assert len(ranks) - max(weights) == literal_bound
    assert bool(literal_bound) == (not common)
    return literal_bound


def shared_certificate(packets, chart):
    inverse = {glyph: rank for rank, glyph in enumerate(chart)}
    by_address = {}
    independent = {}
    for values, sides, rows in packets:
        indexes = {"up": 0, "down": 0}
        for glyph, direction in zip(values[1:], sides[1:]):
            by_address.setdefault((direction, indexes[direction]), []).append(inverse[glyph])
            indexes[direction] += 1
        for direction, positions in replay.groups(replay.slots_from_rows(rows)[1:]).items():
            for ordinal, index in enumerate(positions):
                independent.setdefault((direction, ordinal), []).append(inverse[values[index + 1]])
    assert independent == by_address
    assert sum(map(len, by_address.values())) == sum(trial.LENGTHS)
    result, tiny_cases = [], 0
    for (profile_name, chars), mode in product(followups.PROFILES.items(), trial.MODES):
        profile = sorted(replay.PALETTE.index(char) for char in chars)
        by_orientation = {
            lane: [
                minimum_exceptions(ranks, profile, mode)
                for (orientation, _), ranks in by_address.items() if orientation == lane
            ]
            for lane in ("up", "down")
        }
        rng = random.Random(f"W389/shared-support/{profile_name}/{mode}")
        for _ in range(8):
            same_letter = rng.randrange(29)
            planted = [(same_letter + (r if mode == "add" else -r)) % 83 for r in rng.choices(profile, k=9)]
            assert minimum_exceptions(planted, profile, mode) == 0
            first = rng.choices(range(83), k=rng.randint(2, 5))
            second = rng.choices(range(83), k=rng.randint(2, 5))
            decomposed = minimum_exceptions(first, profile, mode) + minimum_exceptions(second, profile, mode)
            independent_minimum = min(
                sum(
                    1 for glyph, key in [(g, a) for g in first] + [(g, b) for g in second]
                    if ((glyph - key) % 83 if mode == "add" else (key - glyph) % 83) not in profile
                )
                for a, b in product(range(29), repeat=2)
            )
            assert decomposed == independent_minimum
            tiny_cases += 1
        result.append({
            "profile": profile_name, "mode": mode,
            "total_forced_exception_cells": sum(sum(row) for row in by_orientation.values()),
            "forced_exception_cells_by_orientation": {lane: sum(row) for lane, row in by_orientation.items()},
            "ordinals_with_forced_exception": {lane: sum(k > 0 for k in row) for lane, row in by_orientation.items()},
        })
    return {
        "domains": result,
        "groups": len(by_address),
        "group_sizes": dict(sorted(Counter(map(len, by_address.values())).items())),
        "synthetic_legal_controls": tiny_cases, "exhaustive_tiny_cases": tiny_cases,
    }


def independent_books():
    books, words = {}, {}
    for edition, path in trial.SOURCE.items():
        story, position = replay.source_with_locations(path, edition)
        lines = path.read_text(encoding="utf-8-sig").splitlines()
        unique_lines = dict.fromkeys(i for i, _ in position)
        words[edition] = [
            "".join(
                char for char in unicodedata.normalize("NFC", raw.upper())
                if char in replay.LETTERS
            )
            for i in unique_lines for _, raw in followups.scan_word_starts(lines[i - 1])
        ]
        assert "".join(words[edition]) == story
        books[edition] = story
    return books, words


def scoring_model(book):
    triples = Counter(zip(book, book[1:], book[2:]))
    contexts = Counter()
    for (x, y, _), count in triples.items():
        contexts[x, y] += count

    @lru_cache(maxsize=16384)
    def weight(trigram):
        return math.log((1 + triples[trigram]) / (83 + contexts[trigram[:2]]))

    return weight


def recount(packets, chart, sources, declaration, models, reference, expected_transcripts=None):
    edition, offsets, mode = declaration
    texts = []
    for values, _, rows in packets:
        voices = lanes_from_values(values, rows, chart, sources[edition], offsets, mode)
        texts.append(weave(voices, replay.slots_from_rows(rows)))
    if expected_transcripts is not None:
        assert texts == expected_transcripts
    histogram = Counter(gram for text in texts for gram in zip(text, text[1:], text[2:]))
    observed = {
        language: math.fsum(count * weights(gram) for gram, count in histogram.items())
        for language, weights in models.items()
    }
    error = max(abs(value - reference["log_likelihoods"][language]) for language, value in observed.items())
    assert error <= 1e-9
    if "ordinary" in reference:
        ordinary = set(replay.LETTERS + " ")
        counts = [sum(char in ordinary for char in text) for text in texts]
        assert counts == reference["ordinary_by_panel"] and sum(counts) == reference["ordinary"]
        longest = max(
            sum(1 for _ in span)
            for text in texts for letter, span in groupby(text, key=set(replay.LETTERS).__contains__) if letter
        )
        assert longest == reference["longest_letter_run"]
    return max(observed.values()), error


def audit_scores(packets, chart, primary, intact):
    books, words = independent_books()
    models = {edition: scoring_model(book) for edition, book in books.items()}
    actual = followups.read_main_transcripts()
    maxima, errors, count = {}, [], 0
    observed = []
    for index, (declaration, previous) in enumerate(zip(trial.MENU, primary["menu"]), start=1):
        score, error = recount(packets, chart, books, declaration, models, previous, actual[index])
        observed.append(score)
        errors.append(error)
        count += 1
    for kind in ("word", "intact"):
        samples = []
        expected = primary["control"] if kind == "word" else intact
        for number, draw in enumerate(expected["draws"], start=1):
            if kind == "word":
                sources = {}
                for edition, original in words.items():
                    permutation = list(range(len(original)))
                    random.Random(f"W389/word-shuffle/{edition}/{number}").shuffle(permutation)
                    sources[edition] = "".join(original[i] for i in permutation)
                settings = trial.MENU
            else:
                sources = books
                anchors = draw["anchors"]
                assert all(up - down == 16048 - 10479 for down, up in anchors.values())
                settings = followups.offset_menus({lang: tuple(row) for lang, row in anchors.items()})
            slate = []
            for declaration, ref in zip(settings, draw["menu"]):
                score, error = recount(packets, chart, sources, declaration, models, ref)
                slate.append(score)
                errors.append(error)
                count += 1
            samples.append(max(slate))
            assert abs(samples[-1] - draw["max"]) <= 1e-9
        tail = sum(v >= max(observed) for v in samples)
        assert tail == expected["score_at_least_observed"]
        maxima[kind] = {"tail": tail, "max": max(samples)}
    return {"declarations": count, "max_abs_error": max(errors), "language_diagnostics": maxima}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "lanes", "score"))
    stage = parser.parse_args().stage
    start = perf_counter()
    trial.verify_freeze()
    assert receipt("followups_freeze") == followups.frozen_state()
    if stage == "freeze":
        print(trial.write_json("supplement_freeze.json", frozen_state()))
        return
    assert receipt("supplement_freeze") == frozen_state()
    primary = receipt("primary")
    _, packets, chart = trial.read_eye()
    assert list(map(trial.pin, (trial.CSV_PATH, trial.JSON_PATH))) == primary["inputs"]
    if stage == "lanes":
        books, _, _ = trial.load_sources()
        output = {"voices": split_real(packets, chart, books), "bounds": shared_certificate(packets, chart)}
    else:
        output = audit_scores(packets, chart, primary, receipt("intact_null"))
    output["wall_seconds"] = perf_counter() - start
    print(trial.write_json("supplement_" + stage + ".json", output))


if __name__ == "__main__":
    main()
