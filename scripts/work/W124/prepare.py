"""Prepare W124 public inputs and separate synthetic answer records."""

import hashlib
import importlib.util
import json
import random
import subprocess
import sys
import time
from bisect import bisect_left
from collections import Counter
from dataclasses import dataclass
from itertools import accumulate
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
GENERATED = ROOT / "generated/work_W124"
RESULTS = ROOT / "results/work/W124"
NOTE = ROOT / "notes/work/WORK_W124.md"
HOMOPHONE = HERE.parent / "W072"
SEEDS = {"source": 124001, "chart": 124002, "wrong_chart": 124003}
MIN_PAIRS = 96
CHART_SIZE = 83
REVEALED = 32
TRAIN_BODIES = 6
HOLDOUT_BODIES = 3
PACKETS = 8


@dataclass(frozen=True)
class Passage:
    rune: int
    first: int
    last: int
    pairs: tuple

    @property
    def location(self):
        return [self.rune, self.first, self.last]


def load_w072():
    spec = importlib.util.spec_from_file_location("w072", HOMOPHONE / "screen.py")
    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(HOMOPHONE))
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path.pop(0)
    return module


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def protocol_hash():
    note = NOTE.read_text(encoding="utf-8")
    fixed = note.split("## Test as fixed before running\n", 1)[1]
    primary = fixed.split("\n## What was run", 1)[0].split("\n### Follow-up", 1)[0]
    return hashlib.sha256(primary.strip().encode()).hexdigest()


def write_json(path, value):
    path.write_text(
        json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n",
        encoding="utf-8",
    )


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def verse_lines(w072, language, path, inputs):
    text = w072.W012.read_input(path, inputs)
    book, markers = w072.W012.book_body(text)
    lines = book.splitlines()
    letters = ["".join(w072.W012.WORDS.findall(line)) for line in lines]
    starts = [i for i, line in enumerate(lines) if w072.HEADING[language].fullmatch(line.rstrip())]
    stop = lines.index("EPILOGUE") if language == "EN" else len(lines)
    assert len(starts) == 50 and starts[-1] < stop
    runes = {}
    for rune, (heading, end) in enumerate(zip(starts, starts[1:] + [stop]), 1):
        first = heading + 1
        if language == "EN":
            first = next(i for i in range(first, end) if letters[i]) + 1
        runes[rune] = [(markers[0] + i + 1, letters[i]) for i in range(first, end)]
    return runes


def line_pairs(letters):
    return tuple(letters[i:i + 2] for i in range(0, len(letters) - 1, 2))


def inventory(runes):
    counts = Counter(pair for rune in range(1, 26) for _, s in runes[rune] for pair in line_pairs(s))
    return sorted(counts, key=lambda pair: (-counts[pair], pair))[:CHART_SIZE], counts


def passages(runes):
    for rune in range(26, 51):
        lines, texts = zip(*runes[rune])
        blocks = [line_pairs(letters) for letters in texts]
        offsets = list(accumulate((len(pairs) for pairs in blocks), initial=0))
        flat = tuple(pair for block in blocks for pair in block)
        for i, letters in enumerate(texts):
            if not letters:
                continue
            start = offsets[i]
            finish = bisect_left(offsets, start + MIN_PAIRS)
            if finish < len(offsets):
                yield Passage(rune, lines[i], lines[finish - 1], flat[start:offsets[finish]])


def choose_passage(rng, candidates, reserved):
    eligible = [
        item for item in candidates
        if all(line not in reserved for line in range(item.first, item.last + 1))
    ]
    passage = rng.choice(eligible)
    reserved.update(range(passage.first, passage.last + 1))
    return passage


def chart(rng, pairs):
    labels = list(range(CHART_SIZE))
    rng.shuffle(labels)
    return dict(zip(pairs, labels))


def prepare_packet(source_rng, chart_rng, wrong_rng, candidates, pairs, reserved):
    mapping = chart(chart_rng, pairs)
    bodies = [
        choose_passage(source_rng, candidates, reserved)
        for _ in range(TRAIN_BODIES + HOLDOUT_BODIES)
    ]
    encoded = [[mapping.get(pair) for pair in body.pairs] for body in bodies]
    revealed = [
        [[label, pair] if label is not None else None
         for label, pair in zip(glyphs[:REVEALED], body.pairs[:REVEALED])]
        for glyphs, body in zip(encoded[:TRAIN_BODIES], bodies[:TRAIN_BODIES])
    ]
    given = {"labelled": revealed, "holdouts": encoded[TRAIN_BODIES:]}
    answers = {
        "locations": [body.location for body in bodies],
        "pairs": [body.pairs for body in bodies],
        "chart": [mapping[pair] for pair in pairs],
        "wrong_charts": [list(chart(wrong_rng, pairs).values()) for _ in range(HOLDOUT_BODIES)],
    }
    return given, answers


def main():
    started, tick = utc(), time.monotonic()
    w072 = load_w072()
    inputs = {}
    rngs = [random.Random(seed) for seed in SEEDS.values()]
    packet_inputs, secrets, books = {}, {}, {}
    for language, path in w072.W012.CORPORA.items():
        runes = verse_lines(w072, language, path, inputs)
        pairs, counts = inventory(runes)
        candidates = list(passages(runes))
        reserved = set()
        books[language] = {
            "inventory": [[pair, counts[pair]] for pair in pairs],
            "training_pair_units": sum(counts.values()),
            "training_pair_types": len(counts),
            "candidate_starts": len(candidates),
        }
        inputs_for_book, answers_for_book = [], []
        for _ in range(PACKETS):
            given, answers = prepare_packet(*rngs, candidates, pairs, reserved)
            inputs_for_book.append(given)
            answers_for_book.append(answers)
        packet_inputs[language] = inputs_for_book
        secrets[language] = answers_for_book
    write_json(GENERATED / "primary_inputs.json", packet_inputs)
    write_json(GENERATED / "primary_answers.json", {"books": books, "packets": secrets})
    write_json(GENERATED / "primary_preparation.json", {
        "started_utc": started,
        "finished_utc": utc(),
        "elapsed_seconds": round(time.monotonic() - tick, 6),
        "input_files": inputs,
        "protocol_sha256": protocol_hash(),
        "seeds": SEEDS,
        "inputs_sha256": digest(GENERATED / "primary_inputs.json"),
        "answers_sha256": digest(GENERATED / "primary_answers.json"),
    })
    print("Prepared 16 nine-body packets and separated their answers")


if __name__ == "__main__":
    main()
