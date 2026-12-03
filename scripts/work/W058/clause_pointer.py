"""Screen the literal three-message clause-pointer signature fixed in W058."""

import csv
import hashlib
import io
import json
import random
import subprocess
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES, load


CUTOFF = 24
FLANK_WIDTH = 4
SHORT_GAPS = (1, 2, 3)
LONG_GAPS = (8, 9, 10, 11, 12)
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
NULL_COUNT = 399
SEED = 5802266
SHUFFLE_CAP = 10_000
SOURCE = ROOT / "data/derived/trigrams.csv"
NOTE = ROOT / "notes/work/WORK_W058.md"
OUTPUT = ROOT / "results/work/W058/screen.json"


def utc():
    return subprocess.check_output(
        ["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True
    ).strip()


def no_doubles(row):
    return all(a != b for a, b in zip(row, row[1:]))


def eye_rows():
    data = SOURCE.read_bytes()
    parsed = {name: bytearray() for name in NAMES}
    for cell in csv.DictReader(io.StringIO(data.decode("utf-8"))):
        body = parsed[cell["message"]]
        value = int(cell["value"])
        assert int(cell["index"]) == len(body)
        assert 0 <= value < 83
        body.append(value)
    rows = tuple(bytes(parsed[name]) for name in NAMES)
    reference = load()
    assert all(row == bytes(reference[name]["values"]) for name, row in zip(NAMES, rows))
    assert tuple(map(len, rows)) == LENGTHS
    assert all(map(no_doubles, rows))
    return rows, hashlib.sha256(data).hexdigest()


def scan(rows):
    short_hits = defaultdict(dict)
    long_hits = defaultdict(dict)
    excludes = Counter()
    placements = Counter()
    for body, row in enumerate(rows):
        for gap in SHORT_GAPS + LONG_GAPS:
            width = 2 * FLANK_WIDTH + gap
            for start in range(CUTOFF, len(row) - width + 1):
                placements[gap] += 1
                word = row[start:start + width]
                flanks = (word[:FLANK_WIDTH], word[-FLANK_WIDTH:])
                if flanks[0] == flanks[1]:
                    excludes[gap] += 1
                elif gap in SHORT_GAPS:
                    short_hits[word].setdefault(body, start)
                else:
                    long_hits[flanks].setdefault(body, (gap, start))

    recurrent = {word: positions for word, positions in short_hits.items() if len(positions) >= 2}
    witnesses = {}
    for word, short in recurrent.items():
        long = long_hits.get((word[:FLANK_WIDTH], word[-FLANK_WIDTH:]), {})
        candidates = (
            (gap, first, left_start, second, other_start, third, long_start)
            for (first, left_start), (second, other_start) in combinations(sorted(short.items()), 2)
            for third, (gap, long_start) in long.items()
            if third != first and third != second
        )
        witness = min(candidates, default=None)
        if witness is not None:
            witnesses[word] = witness
    return witnesses, recurrent, dict(placements), dict(excludes)


def replay(rows):
    """Intersect short-word sets, then directly find long-window starts."""
    word_sets = []
    for row in rows:
        words = set()
        for width in (9, 10, 11):
            for end in range(CUTOFF + width, len(row) + 1):
                word = row[end - width:end]
                if word[:4] != word[-4:]:
                    words.add(word)
        word_sets.append(words)

    recurrent = set()
    witnesses = {}
    for first, second in combinations(range(len(rows)), 2):
        for word in word_sets[first] & word_sets[second]:
            recurrent.add(word)
            start_first = rows[first].find(word, CUTOFF)
            start_second = rows[second].find(word, CUTOFF)
            left, right = word[:4], word[-4:]
            for third, row in enumerate(rows):
                if third in (first, second):
                    continue
                start = row.find(left, CUTOFF)
                while start >= 0:
                    for gap in range(8, 13):
                        right_start = start + 4 + gap
                        if row.startswith(right, right_start):
                            candidate = (gap, first, start_first, second, start_second, third, start)
                            witnesses[word] = min(witnesses.get(word, candidate), candidate)
                    start = row.find(left, start + 1)

    for word, (gap, first, a, second, b, third, c) in witnesses.items():
        assert len({first, second, third}) == 3 and min(a, b, c) >= CUTOFF
        assert rows[first][a:a + len(word)] == rows[second][b:b + len(word)] == word
        long_window = rows[third][c:c + 8 + gap]
        assert len(long_window) == 8 + gap
        assert (long_window[:4], long_window[-4:]) == (word[:4], word[-4:])
    return witnesses, recurrent


def checked_scan(rows):
    witnesses, recurrent, placements, excludes = scan(rows)
    replay_witnesses, replay_recurrent = replay(rows)
    assert replay_witnesses == witnesses
    assert replay_recurrent == recurrent.keys()
    assert sum(placements[gap] for gap in SHORT_GAPS) == 2217
    assert sum(placements[gap] for gap in LONG_GAPS) == 3335
    return {
        "score": len(witnesses),
        "placements_by_gap": placements,
        "equal_flank_exclusions_by_gap": excludes,
        "recurrent_short_count": len(recurrent),
        "witnesses": [
            {
                "left": list(word[:4]),
                "pointer": list(word[4:-4]),
                "right": list(word[-4:]),
                "short": [[NAMES[first], a], [NAMES[second], b]],
                "long": [NAMES[third], c, gap],
            }
            for word, (gap, first, a, second, b, third, c) in sorted(witnesses.items())
        ],
    }


def controls():
    rows = [bytearray(2 * body + pos % 2 for pos in range(length))
            for body, length in enumerate(LENGTHS)]
    left = bytes(range(30, 34))
    right = bytes(range(34, 38))
    pointer = bytes((38, 39))
    short = left + pointer + right
    long = left + bytes(range(40, 50)) + right
    rows[0][24:34] = rows[1][41:51] = short
    rows[2][-len(long):] = long
    assert all(map(no_doubles, rows))
    plant = checked_scan(tuple(map(bytes, rows)))
    assert plant["witnesses"] == [{
        "left": list(left),
        "pointer": list(pointer),
        "right": list(right),
        "short": [[NAMES[0], 24], [NAMES[1], 41]],
        "long": [NAMES[2], LENGTHS[2] - len(long), 10],
    }]
    rows[2][-1] = 50
    assert all(map(no_doubles, rows))
    wrong = checked_scan(tuple(map(bytes, rows)))
    assert rows[0][24:34] == rows[1][41:51] == short
    assert wrong["score"] == 0
    assert wrong["recurrent_short_count"] == plant["recurrent_short_count"]
    return {"contraction": plant, "wrong_flank": wrong}


def shuffled_packet(rows, rng):
    shuffled = []
    attempts = []
    for row in rows:
        prefix, suffix = row[:CUTOFF], list(row[CUTOFF:])
        for attempt in range(1, SHUFFLE_CAP + 1):
            rng.shuffle(suffix)
            if prefix[-1] != suffix[0] and no_doubles(suffix):
                candidate = prefix + bytes(suffix)
                assert candidate[:CUTOFF] == prefix and len(candidate) == len(row)
                assert Counter(candidate) == Counter(row) and no_doubles(candidate)
                shuffled.append(candidate)
                attempts.append(attempt)
                break
        else:
            raise RuntimeError(f"UNKNOWN: suffix shuffle capped in {NAMES[len(shuffled)]}")
    return tuple(shuffled), attempts


def shared_four_words(rows):
    present = Counter()
    for row in rows:
        present.update({row[start:start + 4] for start in range(CUTOFF, len(row) - 3)})
    return sum(count >= 2 for count in present.values())


def main():
    start_utc, start = utc(), perf_counter()
    protocol = NOTE.read_text(encoding="utf-8").split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("\n## What was run\n", 1)[0].strip()
    control_results = controls()
    eye_open_utc = utc()
    rows, input_hash = eye_rows()
    observed = checked_scan(rows)
    observed["shared_four_glyph_words"] = shared_four_words(rows)
    rng = random.Random(SEED)
    null_scores = []
    null_attempts = []
    for _ in range(NULL_COUNT):
        shuffled, attempts = shuffled_packet(rows, rng)
        null_scores.append(checked_scan(shuffled)["score"])
        null_attempts.append(attempts)
    inclusive_hits = sum(score >= observed["score"] for score in null_scores)
    receipt = {
        "start_utc": start_utc,
        "eye_open_utc": eye_open_utc,
        "end_utc": utc(),
        "elapsed_seconds": perf_counter() - start,
        "protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "trigrams_csv_sha256": input_hash,
        "csv_json_value_crosscheck": True,
        "suffix_lengths": {name: len(row) - CUTOFF for name, row in zip(NAMES, rows)},
        "matched_replays": 2 + 1 + NULL_COUNT,
        "controls": control_results,
        "eyes": observed,
        "null_seed": SEED,
        "null_histogram": dict(sorted(Counter(null_scores).items())),
        "null_scores": null_scores,
        "null_attempts_by_packet_and_body": null_attempts,
        "null_inclusive_hits": inclusive_hits,
        "p_numerator": 1 + inclusive_hits,
        "p_denominator": 1 + NULL_COUNT,
    }
    OUTPUT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(f"Eye score {observed['score']}, inclusive tail {1 + inclusive_hits}/{1 + NULL_COUNT}")


if __name__ == "__main__":
    main()
