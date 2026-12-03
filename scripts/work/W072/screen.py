"""Run W072's frozen three-homophone crib screen on local public verse."""

import hashlib
import importlib.util
import itertools
import json
import platform
import random
import re
import sys
import time
from collections import Counter
from pathlib import Path

from replay import audit_book, direct_matches, legal_witness, replay_plant, replay_shuffle

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
W012_SPEC = importlib.util.spec_from_file_location("w012", HERE.parent / "W012/screen.py")
W012 = importlib.util.module_from_spec(W012_SPEC)
W012_SPEC.loader.exec_module(W012)

WIDTHS = (25, 26)
NULL_DRAWS = 199
CAP = 512
SEEDS = {"source": 720012, "tags": 720013, "null": 720014}
HEADING = {
    "EN": re.compile(r"RUNE [IVXL]+\."),
    "FI": re.compile(f"(?:  |    )[{W012.ALPHABET}]+ RUNO"),
}
POP_COUNT = getattr(int, "bit_count", lambda bits: bin(bits).count("1"))


def windows_by_width(letters, starts, ends):
    return {
        width: Counter(
            letters[start:start + width]
            for start in starts
            if start + width in ends
        )
        for width in WIDTHS
    }


def book(language, path, inputs):
    body, markers = W012.book_body(W012.read_input(path, inputs))
    lines = body.splitlines()
    words_by_line = [W012.WORDS.findall(line) for line in lines]
    headings = [
        index for index, line in enumerate(lines)
        if HEADING[language].fullmatch(line.rstrip())
    ]
    assert len(headings) == 50, (language, len(headings))
    end = lines.index("EPILOGUE") if language == "EN" else len(lines)
    assert end > headings[-1]

    words = []
    position = 0
    starts = []
    ends = set()
    line_positions = []
    for line_words in words_by_line:
        line_positions.append(position)
        for word in line_words:
            starts.append(position)
            position += len(word)
            ends.add(position)
        words.extend(line_words)
    letters = "".join(words)
    assert words == W012.WORDS.findall(body)

    sources = {width: [] for width in WIDTHS}
    for rune, (heading, stop) in enumerate(zip(headings, headings[1:] + [end]), 1):
        if rune < 26:
            continue
        first = heading + 1
        if language == "EN":
            title = next(index for index in range(first, stop) if words_by_line[index])
            first = title + 1
        stop_position = line_positions[stop] if stop < len(lines) else len(letters)
        for index in range(first, stop):
            if not words_by_line[index]:
                continue
            start = line_positions[index]
            for width in WIDTHS:
                finish = start + width
                if finish <= stop_position and finish in ends:
                    line = markers[0] + index + 1
                    sources[width].append((rune, line, letters[start:finish]))
    return windows_by_width(letters, starts, ends), sources, markers


def edges(sequence):
    first = {}
    repeats = []
    for position, symbol in enumerate(sequence):
        before = first.setdefault(symbol, position)
        if before != position:
            repeats.append((before, position))
    return repeats


def no_doubles(sequence):
    return all(left != right for left, right in zip(sequence, sequence[1:]))


class RichIndex:
    """Bitsets of distinct corpus strings for patterns with two excess glyphs."""

    def __init__(self, windows, width):
        self.texts = list(windows)
        self.width = width
        array_size = (len(self.texts) + 7) // 8
        self.all_bits = (1 << len(self.texts)) - 1
        position_letters = [
            {letter: bytearray(array_size) for letter in W012.ALPHABET}
            for _ in range(width)
        ]
        simple = bytearray(array_size)
        one_four, one_five, two_four_a, two_four_b = (
            [bytearray(array_size) for _ in range(width)] for _ in range(4)
        )
        self.over_capacity_deficit = Counter()
        for row, word in enumerate(self.texts):
            assert len(word) == width
            byte_number, bit = row // 8, 1 << (row % 8)
            overfull = [
                (letter, count - 3) for letter, count in Counter(word).items()
                if count > 3
            ]
            deficit = sum(excess for _, excess in overfull)
            self.over_capacity_deficit[deficit] += 1
            if not overfull:
                simple[byte_number] |= bit
            elif deficit <= 2:
                letter, excess = overfull[0]
                if len(overfull) == 2:
                    other_letter = overfull[1][0]
                    for i, char in enumerate(word):
                        if char == letter:
                            two_four_a[i][byte_number] |= bit
                        if char == other_letter:
                            two_four_b[i][byte_number] |= bit
                else:
                    masks = one_four if excess == 1 else one_five
                    for i, char in enumerate(word):
                        if char == letter:
                            masks[i][byte_number] |= bit
            for i, letter in enumerate(word):
                position_letters[i][letter][byte_number] |= bit

        def bits(array):
            return int.from_bytes(array, "little")

        by_letter = [
            {letter: bits(array) for letter, array in row.items()}
            for row in position_letters
        ]
        self.equal = {}
        for i, j in itertools.combinations(range(width), 2):
            equal = 0
            for letter in W012.ALPHABET:
                equal |= by_letter[i][letter] & by_letter[j][letter]
            self.equal[i, j] = equal

        base = bits(simple)
        four = list(map(bits, one_four))
        five = list(map(bits, one_five))
        group_a = list(map(bits, two_four_a))
        group_b = list(map(bits, two_four_b))
        self.capacity = {}
        for i, j in itertools.combinations(range(width), 2):
            self.capacity[i, j] = (
                base | four[i] | four[j] | (five[i] & five[j])
                | (group_a[i] & group_b[j]) | (group_b[i] & group_a[j])
            )

    def allowed(self, pair_a, pair_b):
        removals = tuple(sorted((pair_a[1], pair_b[1])))
        return self.equal[pair_a] & self.equal[pair_b] & self.capacity[removals]

    def words(self, mask):
        while mask:
            low = mask & -mask
            yield self.texts[low.bit_length() - 1]
            mask ^= low


def plant(rng, text, width):
    pools = [3 * W012.ALPHABET.index(letter) for letter in text]
    outcomes = Counter()
    for attempt in range(1, CAP + 1):
        cipher = tuple(base + rng.randrange(3) for base in pools)
        if not no_doubles(cipher):
            outcomes["adjacent_double"] += 1
        elif len(set(cipher)) != width - 2:
            outcomes["wrong_richness"] += 1
        else:
            outcomes["accepted"] += 1
            return cipher, attempt, outcomes
    return None, CAP, outcomes


def shuffled(rng, cipher):
    for attempt in range(1, CAP + 1):
        draw = list(cipher)
        rng.shuffle(draw)
        if no_doubles(draw):
            return tuple(draw), attempt
    raise RuntimeError("Frozen null rejection cap reached")


def count_match_sets(index, windows, cipher):
    repeat_edges = edges(cipher)
    assert len(repeat_edges) == 2
    mask = index.allowed(*repeat_edges)
    return {text: windows[text] for text in index.words(mask)}


def histogram(items):
    return dict(sorted(Counter(items).items()))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def eligible(count):
    return 1 <= count <= 10


def protocol_hash():
    note = (ROOT / "notes/work/WORK_W072.md").read_text(encoding="utf-8")
    section = note.split("## Test as fixed before running\n", 1)[1]
    return hashlib.sha256(section.split("\n## What was run", 1)[0].strip().encode()).hexdigest()


def audit_tiny():
    """Exhaust an alphabet with all four occupancy-deficit types at width eight."""
    width = 8
    texts = dict.fromkeys(map("".join, itertools.product("ABC", repeat=width)), 1)
    index = RichIndex(texts, width)
    checked = 0
    for first, second in itertools.combinations(index.equal, 2):
        a, b = first
        c, d = second
        if b == d or b == c or d == a:
            continue
        if b - a == 1 or d - c == 1:
            continue
        labels = list(range(width))
        labels[b] = a
        labels[d] = c
        if not no_doubles(labels):
            continue
        expected = direct_matches(texts, labels)
        assert set(index.words(index.allowed(first, second))) == set(expected)
        checked += 1
    assert checked > 0
    return checked


def summarize_matches(matches):
    return {
        "distinct": len(matches),
        "placements": sum(matches.values()),
    }


def main():
    start_utc, start = W012.utc(), time.monotonic()
    inputs = {}
    primary = {}
    rngs = {kind: random.Random(seed) for kind, seed in SEEDS.items()}
    audits = {kind: random.Random(seed) for kind, seed in SEEDS.items()}

    tiny = audit_tiny()
    audit_queries = 0
    null_outcomes = []
    for language, path in W012.CORPORA.items():
        windows, sources, markers = book(language, path, inputs)
        independent = audit_book(language, ROOT / path, WIDTHS)
        assert windows == independent["windows"]
        assert sources == independent["sources"]
        used_lines = set()
        per_width = {}
        for width in WIDTHS:
            index = RichIndex(windows[width], width)
            max_letters = max(len(set(text)) for text in windows[width])
            assert max_letters == max(len(Counter(text)) for text in independent["windows"][width])
            assert max_letters < width - 2
            per_width[width] = {
                "eligible_source_lines": len(sources[width]),
                "corpus_placements": sum(windows[width].values()),
                "corpus_distinct": len(index.texts),
                "max_source_distinct_letters": max_letters,
                "capacity_deficit_histogram": dict(sorted(index.over_capacity_deficit.items())),
                "samples": [],
            }
            cache = {}
            for ordinal in range(1, 5):
                draw_pool = [record for record in sources[width] if record[1] not in used_lines]
                rune, line, text = rngs["source"].choice(draw_pool)
                audit_pool = [
                    record for record in independent["sources"][width]
                    if record[1] not in used_lines
                ]
                assert (rune, line, text) == audits["source"].choice(audit_pool)
                used_lines.add(line)
                cipher, attempts, outcomes = plant(rngs["tags"], text, width)
                assert (cipher, attempts, outcomes) == replay_plant(
                    audits["tags"], text, width, W012.ALPHABET, CAP
                )
                cell = {
                    "sample": ordinal, "rune": rune, "line": line, "source": text,
                    "source_capacity_deficit": sum(
                        max(amount - 3, 0) for amount in Counter(text).values()
                    ),
                    "source_max_distinct_glyphs": sum(
                        min(amount, 3) for amount in Counter(text).values()
                    ),
                    "attempts": attempts,
                    "proposal_outcomes": outcomes,
                    "cipher": cipher,
                }
                per_width[width]["samples"].append(cell)
                if cipher is None:
                    continue
                assert legal_witness(text, cipher, W012.ALPHABET) and no_doubles(cipher)

                def checked_matches(query):
                    nonlocal audit_queries
                    pattern = tuple(edges(query))
                    if pattern not in cache:
                        matches = count_match_sets(index, windows[width], query)
                        oracle = direct_matches(independent["windows"][width], query)
                        assert matches == oracle, (language, width, pattern)
                        cache[pattern] = matches
                    audit_queries += 1
                    return cache[pattern]

                matches = checked_matches(cipher)
                cell.update(
                    pattern=edges(cipher), source_retained=text in matches,
                    candidate_counts=summarize_matches(matches),
                    bijection_distinct=0,
                    first_alternatives=[item for item in sorted(matches) if item != text][:2],
                )
                nulls = []
                for _ in range(NULL_DRAWS):
                    draw, shuffle_attempts = shuffled(rngs["null"], cipher)
                    expected_draw, expected_attempts = replay_shuffle(audits["null"], cipher, CAP)
                    assert (draw, shuffle_attempts) == (expected_draw, expected_attempts)
                    assert Counter(draw) == Counter(cipher) and no_doubles(draw)
                    null_matches = checked_matches(draw)
                    nulls.append([edges(draw), len(null_matches), sum(null_matches.values()), shuffle_attempts])
                    null_outcomes.append(len(null_matches))
                cell["nulls"] = nulls
                cell["null_distinct_histogram"] = histogram(row[1] for row in nulls)
                cell["null_bijection_distinct"] = 0
            per_width[width]["unique_patterns_replayed"] = len(cache)
        primary[language] = {"marker_lines": markers, "widths": per_width}

    counts = {}
    for language, fields in primary.items():
        samples = [s for row in fields["widths"].values() for s in row["samples"]]
        available = [s for s in samples if s["cipher"] is not None]
        counts[language] = {
            "available": len(available),
            "retained": sum(s["source_retained"] for s in available),
            "eligible": sum(eligible(s["candidate_counts"]["distinct"]) for s in available),
            "null_eligible": sum(eligible(null[1]) for s in available for null in s["nulls"]),
        }
    null_fail = sum(not eligible(n) for n in null_outcomes)
    passed = (
        bool(null_outcomes) and 20 * null_fail >= 19 * len(null_outcomes)
        and all(row["retained"] == row["available"] and row["eligible"] >= 6 for row in counts.values())
    )
    receipt = {
        "work_item": "W072", "stage": "primary",
        "started_utc": start_utc, "finished_utc": W012.utc(),
        "elapsed_seconds": round(time.monotonic() - start, 6),
        "python": platform.python_version(),
        "command": "python3 -B scripts/work/W072/screen.py",
        "inputs": inputs, "protocol_sha256": protocol_hash(),
        "scripts": {path.name: digest(path) for path in (Path(__file__), HERE / "replay.py", Path(W012.__file__))},
        "seeds": SEEDS, "null_draws_per_available_plant": NULL_DRAWS,
        "proposal_cap": CAP, "tiny_exhaustive_pattern_checks": tiny,
        "distinct_words_in_tiny_fixture": 3 ** 8,
        "audited_queries_including_repeated_patterns": audit_queries,
        "counts": counts, "null_windows": len(null_outcomes), "null_fail": null_fail,
        "selectivity_passed": passed, "books": primary,
    }
    output = ROOT / "results/work/W072/primary.json"
    output.write_text(json.dumps(receipt, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({key: receipt[key] for key in (
        "elapsed_seconds", "counts", "null_windows", "null_fail", "selectivity_passed",
    )}, indent=2))


if __name__ == "__main__":
    main()
