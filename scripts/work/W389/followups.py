"""Replay the three separately declared extensions of the orb-offset screen."""

import argparse
from bisect import bisect_left
from itertools import groupby, product
import json
import random
import re
from time import perf_counter
import unicodedata

import replay
import trial


ORIGINS = ("letter", "word", "verse_line")
PROFILES = {
    "uppercase_and_space": set(trial.LETTERS + " "),
    "prose_with_punctuation_and_available_lowercase": (
        set(trial.LETTERS + " .,;:'!?-\"()") | {char for char in trial.ALPHABET if char.islower()}
    ),
}


def frozen_state():
    text = trial.NOTE.read_text(encoding="utf-8")
    rules = re.findall(r"^## (Follow-up — [^\n]+)\n\n([^\n]+)", text, re.MULTILINE)
    assert len(rules) == 3
    return {
        "protocols": {title: trial.digest(rule.encode()) for title, rule in rules},
        "source": trial.pin(trial.ROOT / "scripts/work/W389/followups.py"),
        "primary_freeze": trial.pin(trial.RESULT / "freeze.json"),
        "primary_receipt": trial.pin(trial.RESULT / "primary.json"),
        "origins": list(ORIGINS),
        "profiles": {kind: "".join(sorted(chars)) for kind, chars in PROFILES.items()},
    }


def offset_menus(starts):
    return [
        (edition, pair if index == 0 else pair[::-1], mode)
        for edition, pair in starts.items()
        for index, mode in product(range(2), trial.MODES)
    ]


def decode_all(packets, chart, books, row, physical=False):
    edition, offsets, mode = row
    source = books[edition]
    inverse = {glyph: rank for rank, glyph in enumerate(chart)}
    decoded = []
    for values, sides, rows in packets:
        text, clock = trial.decode(values[1:], sides[1:], inverse, source, offsets, mode)
        if physical:
            replayed, reranked, addresses = replay.encode(text, rows, values[0], chart, source, offsets, mode)
            assert replayed == rows and reranked == values and addresses == clock
        decoded.append(text)
    return tuple(decoded)


def candidates_by_overlap(book):
    case = max(trial.LENGTHS)
    gap = trial.OFFSETS[1] - trial.OFFSETS[0]
    last_start = len(book) - gap - case
    eligible = [
        start
        for start in range(last_start + 1)
        if all(
            abs(candidate - tested) >= case
            for candidate in (start, start + gap)
            for tested in trial.OFFSETS
        )
    ]
    # A sampled start is forbidden whenever either half of its pair intersects
    # either pinned interval. Recompute the set via integer interval endpoints.
    forbidden = set()
    for pinned, shift in product(trial.OFFSETS, (0, gap)):
        forbidden.update(range(pinned - shift - case + 1, pinned - shift + case))
    assert eligible == sorted(set(range(last_start + 1)) - forbidden)
    return eligible


def intact_pairs(books, packets, chart, primary):
    eligible = {edition: candidates_by_overlap(book) for edition, book in books.items()}
    picked = {
        edition: random.Random(f"W389/intact-pair/{edition}").sample(starts, 99)
        for edition, starts in eligible.items()
    }
    tables = {
        edition: trial.likelihood_table([trial.CHAR_RANKS[char] for char in text])
        for edition, text in books.items()
    }
    gap = trial.OFFSETS[1] - trial.OFFSETS[0]
    observed = max(row["max"] for row in primary["menu"])
    best = None
    draws = []
    for number in range(99):
        anchors = {edition: (starts[number], starts[number] + gap) for edition, starts in picked.items()}
        slate = []
        for declaration, row in enumerate(offset_menus(anchors), start=1):
            output = decode_all(packets, chart, books, row, physical=True)
            score = trial.calc_scores(output, tables)
            slate.append(score)
            if best is None or score["max"] > best["score"]:
                best = {"score": score["max"], "draw": number + 1, "declaration": declaration, "setting": row}
        draws.append({
            "draw": number + 1, "anchors": anchors,
            "max": max(score["max"] for score in slate), "menu": slate,
        })
    best_text = decode_all(packets, chart, books, best["setting"], physical=True)
    review = trial.render_packets(
        trial.RESULT / "intact_null_review.txt",
        [(f"Intact passage draw {best['draw']}, declaration {best['declaration']}", best_text)],
    )
    return {
        "eligible_starts": {edition: len(starts) for edition, starts in eligible.items()},
        "observed_max": observed,
        "score_at_least_observed": sum(draw["max"] >= observed for draw in draws),
        "best": best, "review": review, "draws": draws,
        "verified_body_cells": 99 * 8 * sum(trial.LENGTHS),
    }


def scan_word_starts(line):
    """Scan independent lexical starts without using the primary regex."""
    location = 0
    while location < len(line):
        if not line[location].isalpha():
            location += 1
            continue
        start = location
        location += 1
        while location < len(line):
            if line[location].isalpha():
                location += 1
            elif line[location] in "’'-" and location + 1 < len(line) and line[location + 1].isalpha():
                location += 2
            else:
                break
        yield start + 1, line[start:location]


def locate_alternatives(books):
    alternatives = {kind: {} for kind in ORIGINS}
    for edition, path in trial.SOURCE.items():
        verse, _ = trial.story(path, edition)
        letter_positions, line_positions, word_positions = {}, {}, {}
        _, positions = replay.source_with_locations(path, edition)
        raw_lines = path.read_text(encoding="utf-8-sig").splitlines()
        verse_lines = {i: raw_lines[i - 1] for i, _ in positions}
        nonblank = [line for line in verse.splitlines() if trial.normalize(line)]
        assert nonblank == list(verse_lines.values())
        lines_matched = 0
        for ordinal, (line, raw) in enumerate(verse_lines.items(), start=1):
            first = bisect_left(positions, (line, 1))
            assert first == lines_matched
            if ordinal in trial.OFFSETS:
                line_positions[ordinal] = first
            lines_matched += len(trial.normalize(raw))
        assert lines_matched == len(books[edition])

        primary_words = list(trial.WORD.finditer(unicodedata.normalize("NFC", verse)))
        lexical = []
        for line_num, line in verse_lines.items():
            assert unicodedata.is_normalized("NFC", line)
            lexical.extend((line_num, column, word) for column, word in scan_word_starts(line))
        assert len(lexical) == len(primary_words)
        word_address = 0
        for ordinal, ((line_num, column, word), reference) in enumerate(zip(lexical, primary_words), start=1):
            assert word == reference[0]
            assert word_address == bisect_left(positions, (line_num, column))
            if ordinal in trial.OFFSETS:
                assert trial.normalize(word)
                word_positions[ordinal] = word_address
            word_address += len(trial.normalize(word))
        assert word_address == len(books[edition])
        for ordinal in trial.OFFSETS:
            letter_positions[ordinal] = ordinal - 1
            assert trial.normalize(verse)[ordinal - 1] == books[edition][ordinal - 1]

        for kind, indices in zip(ORIGINS, (letter_positions, word_positions, line_positions)):
            alternatives[kind][edition] = [
                {"ordinal": ordinal, "index": indices[ordinal],
                 "location": positions[indices[ordinal]], "character": books[edition][indices[ordinal]]}
                for ordinal in trial.OFFSETS
            ]
    return alternatives


def alternative_origins(books, primary):
    offsets = locate_alternatives(books)
    menu = [
        (kind, row)
        for kind, editions in offsets.items()
        for row in offset_menus({
            edition: tuple(item["index"] for item in addresses)
            for edition, addresses in editions.items()
        })
    ]
    assert len({row for _, row in menu}) == 24
    synthetic_chart = list(range(83))
    plants = []
    for declaration, (kind, row) in enumerate(menu, start=1):
        edition, pair, mode = row
        for language in books:
            synthetic = [
                trial.plant_panel(books[edition], pair, mode, 100 + declaration, language, panel, size)
                for panel, size in zip(trial.NAMES, trial.LENGTHS)
            ]
            expected, packets, _ = zip(*synthetic)
            matching = [
                index for index, (_, candidate) in enumerate(menu, start=1)
                if decode_all(packets, synthetic_chart, books, candidate, physical=index == declaration) == expected
            ]
            assert matching == [declaration]
            plants.append({"index": declaration, "language": language, "matching": matching})

    # No Eye reader runs in this extension until the 48 full plants have passed.
    registered, packets, chart = trial.read_eye()
    assert list(map(trial.pin, (trial.CSV_PATH, trial.JSON_PATH))) == primary["inputs"]
    assert replay.verify_carriers(trial.CSV_PATH, registered) == (1036, 3108)
    tables = {
        edition: trial.likelihood_table([trial.CHAR_RANKS[char] for char in text])
        for edition, text in books.items()
    }
    metadata, distinct = [], {}
    for declaration, (unit, row) in enumerate(menu, start=1):
        texts = decode_all(packets, chart, books, row, physical=True)
        distinct.setdefault(texts, []).append(declaration)
        metadata.append({
            "declaration": declaration, "unit": unit, **trial.setting(row),
            **trial.metrics(texts, tables), "leading_character": texts[0][0],
        })
    for kind in ORIGINS:
        slate = [
            (f"Alternate declarations {indices}", texts)
            for texts, indices in distinct.items() if menu[indices[0] - 1][0] == kind
        ]
        assert slate
        trial.render_packets(trial.RESULT / f"origin_{kind}_outputs.txt", slate)
    return {
        "anchor_locations": offsets, "plants": plants, "eye": metadata,
        "distinct_actual": len(distinct),
        "transcripts": [trial.pin(trial.RESULT / f"origin_{kind}_outputs.txt") for kind in ORIGINS],
        "verified_body_cells": len(menu) * sum(trial.LENGTHS),
    }


def span(mask):
    return max((sum(1 for _ in run) for ok, run in groupby(mask) if ok), default=0)


def exact_support(profile, mode):
    ranks = {trial.CHAR_RANKS[char] for char in profile}
    allowed = {
        (key + (plain if mode == "add" else -plain)) % 83
        for key in range(29) for plain in ranks
    }
    by_inverse = {
        glyph for glyph in range(83)
        if any(
            trial.ALPHABET[((glyph - key) if mode == "add" else (key - glyph)) % 83] in profile
            for key in range(29)
        )
    }
    assert allowed == by_inverse
    return allowed


def read_main_transcripts():
    contents = (trial.RESULT / "eye_outputs.txt").read_text(encoding="utf-8").splitlines()
    copies = {}
    for pos, line in enumerate(contents):
        if not line.startswith("Declarations"):
            continue
        declaration_ids = json.loads(line.removeprefix("Declarations "))
        packet = contents[pos + 3:pos + 20:2]
        assert tuple(map(len, packet)) == trial.LENGTHS
        for number in declaration_ids:
            copies[number] = packet
    assert len(copies) == 8
    return copies


def alphabet_certificate(books, packets, chart, primary):
    copies = read_main_transcripts()
    assert trial.pin(trial.RESULT / "eye_outputs.txt") == primary["actual_transcripts"]
    inverse = {glyph: rank for rank, glyph in enumerate(chart)}
    ranks = [[inverse[glyph] for glyph in values[1:]] for values, _, _ in packets]
    profile_results = []
    for (profile_name, profile), mode in product(PROFILES.items(), trial.MODES):
        support = exact_support(profile, mode)
        failures = [sum(rank not in support for rank in body) for body in ranks]
        direct_leads = exact_support(profile - {" "}, mode)
        profile_results.append({
            "profile": profile_name, "mode": mode, "reachable_ranks": sorted(support),
            "forced_out_by_panel": failures, "forced_out_total": sum(failures),
            "longest_possible_span_by_panel": [span(rank in support for rank in body) for body in ranks],
            "lead_glyph_in_profile_without_space": [row[0] in direct_leads for row in ranks],
        })
    leads, negated = [], 0
    for pair, row in enumerate(trial.MENU[::2]):
        assert row[2] == "add"
        edition, offsets, _ = row
        text_a = copies[2 * pair + 1]
        text_b = copies[2 * pair + 2]
        leads.append([text_a[0][0], text_b[0][0]])
        for packet, plain_a, plain_b in zip(packets, text_a, text_b):
            values, _, rows = packet
            numbers = replay.reverse_by_lane(values, rows, chart, books[edition], offsets)
            assert all(
                (trial.CHAR_RANKS[a], trial.CHAR_RANKS[b]) == (rank, (-rank) % 83)
                for a, b, rank in zip(plain_a, plain_b, numbers)
            )
            negated += len(numbers)
    return {"profiles": profile_results, "rank_negation_cells": negated, "fixed_leading_characters": leads}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "intact-null", "origins", "alphabet"))
    stage = parser.parse_args().stage
    begin = perf_counter()
    trial.verify_freeze()
    frozen_path = trial.RESULT / "followups_freeze.json"
    if stage == "freeze":
        print(trial.write_json(frozen_path.name, frozen_state()))
        return
    assert json.loads(frozen_path.read_text(encoding="utf-8")) == frozen_state()
    primary = json.loads((trial.RESULT / "primary.json").read_text(encoding="utf-8"))
    books, _, _ = trial.load_sources()
    if stage == "origins":
        output = alternative_origins(books, primary)
    else:
        _, packets, chart = trial.read_eye()
        assert list(map(trial.pin, (trial.CSV_PATH, trial.JSON_PATH))) == primary["inputs"]
        if stage == "intact-null":
            output = intact_pairs(books, packets, chart, primary)
        else:
            output = alphabet_certificate(books, packets, chart, primary)
    output["wall_seconds"] = perf_counter() - begin
    print(trial.write_json(stage.replace("-", "_") + ".json", output))


if __name__ == "__main__":
    main()
