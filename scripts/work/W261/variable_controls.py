"""Extend the no-double controls to variable lengths and a letter-only shuffle."""

from collections import Counter
import json
from pathlib import Path
from random import Random
import signal
from time import perf_counter

from no_double_prose import (
    FIRST_EN, FIRST_FI, SECOND_EN, SECOND_FI, SETTINGS, SHUFFLE_ATTEMPTS, WORD,
    encode, no_doubles, sentences, sentences_by_length, shuffled_text, verify_pair, word_layout,
)
from trial import (
    BULK, PANELS, PROSE, RESULT, RUN_CAP, SEED, allowed_count, count_doubles,
    decode, decode_alphabet, pin, protocol_digest, route, utc, write,
)

SIZES = range(88, 141)
PLANT_CAP = 16_384
MASTER_SEED = SEED + 200_000
LETTERS = set(PROSE) - {" "}


def grammar_by_length(first_parts, second_parts):
    first = sentences(first_parts)
    second = sentences_by_length(second_parts)
    return {
        size: ([sentence for sentence in first if size - len(sentence) - 1 in second], second)
        for size in SIZES
    }


def find_pair(grammar, setting, rng):
    compliant_positives = 0
    for proposal in range(1, PLANT_CAP + 1):
        size = rng.randrange(SIZES.start, SIZES.stop)
        first, second = grammar[size]
        prefix = rng.choice(first)
        positive = prefix + " " + rng.choice(second[size - len(prefix) - 1])
        assert len(positive) == size
        order = route(size, setting.passes, setting.arm)
        edges = list(zip(order, order[1:]))
        if not no_doubles(positive, edges):
            continue
        compliant_positives += 1
        spans, words, buckets = word_layout(positive)
        for shuffle in range(1, SHUFFLE_ATTEMPTS + 1):
            scrambled, moved = shuffled_text(positive, spans, words, buckets, rng)
            if scrambled is not None and no_doubles(scrambled, edges):
                counts = {
                    "status": "paired", "length": size, "plant_proposals": proposal,
                    "no_double_positives": compliant_positives, "word_attempts": shuffle,
                    "moved_words": moved, "word_count": len(words),
                }
                return positive, scrambled, edges, counts
    return None, None, None, {"status": "plant_cap", "plant_proposals": PLANT_CAP,
                              "no_double_positives": compliant_positives}


def find_letter_shuffle(positive, edges, rng):
    positions = [i for i, character in enumerate(positive) if character in LETTERS]
    original = [positive[i] for i in positions]
    for attempt in range(1, SHUFFLE_ATTEMPTS + 1):
        draw = list(original)
        rng.shuffle(draw)
        changed = sum(a != b for a, b in zip(original, draw))
        if 2 * changed < len(positions):
            continue
        tape = list(positive)
        for i, value in zip(positions, draw):
            tape[i] = value
        if no_doubles(tape, edges):
            return "".join(tape), attempt, changed
    return None, SHUFFLE_ATTEMPTS, None


def readback(positive, scrambled, scrambled_letters, setting, chart, frame):
    _, plant, word_null = verify_pair(positive, scrambled, setting, chart, frame)
    letter_null = encode(scrambled_letters, setting, chart, frame)
    assert decode(letter_null, setting, chart) == scrambled_letters
    assert count_doubles(letter_null[1:]) == 0
    assert Counter(letter_null) == Counter(plant) == Counter(word_null)
    assert allowed_count([positive]) == allowed_count([scrambled]) == allowed_count([scrambled_letters])
    assert WORD.sub("", positive) == WORD.sub("", scrambled_letters)
    alphabet = decode_alphabet(setting.key, setting.mixed)
    alphabetic_glyphs = {glyph for glyph, letter in zip(chart, alphabet) if letter in LETTERS}
    for i, glyph in enumerate(plant[1:], 1):
        assert (glyph in alphabetic_glyphs) == (word_null[i] in alphabetic_glyphs)
        assert (glyph in alphabetic_glyphs) == (letter_null[i] in alphabetic_glyphs)
    return {"positive": plant, "word_shuffle": word_null, "letter_shuffle": letter_null}


def main():
    signal.alarm(RUN_CAP)
    started_utc, started = utc(), perf_counter()
    rng = Random(MASTER_SEED)
    sets = (grammar_by_length(FIRST_EN, SECOND_EN), grammar_by_length(FIRST_FI, SECOND_FI))
    payloads, packets = [], []
    chart = tuple(range(83))
    for number, setting in enumerate(SETTINGS):
        seed = rng.getrandbits(64)
        packet_rng = Random(seed)
        bodies, outputs = [], []
        for index, panel in enumerate(PANELS):
            language = (number + index) % 2
            positive, scrambled, edges, evidence = find_pair(sets[language], setting, packet_rng)
            evidence.update(panel=panel, language=("EN", "FI")[language])
            bodies.append(evidence)
            if positive is None:
                continue
            letters, tries, moved = find_letter_shuffle(positive, edges, packet_rng)
            evidence.update(letter_attempts=tries, moved_letters=moved)
            if letters is None:
                evidence["status"] = "letter_cap"
                continue
            frame = 100 + (number * len(PANELS) + index) % 25
            checked = readback(positive, scrambled, letters, setting, chart, frame)
            evidence.update(status="complete", prose_cells=allowed_count([positive]))
            outputs.append({"panel": panel, "positive": positive, "word_shuffle": scrambled,
                            "letter_shuffle": letters, "framed": checked})
        packets.append({"setting": setting.label, "seed": seed, "bodies": bodies})
        payloads.append({"setting": setting.label, "bodies": outputs})
    receipt = write(RESULT / "variable_controls.json", {
        "start_utc": started_utc, "end_utc": utc(), "wall_seconds": perf_counter() - started,
        "script": pin(Path(__file__)), "command": "python3 -B scripts/work/W261/variable_controls.py",
        "protocol_sha256": protocol_digest(
            "### Follow-up 5 — Complete no-double controls at variable ragged lengths", "## Limits",
        ),
        "master_seed": MASTER_SEED, "packets": packets,
        "output": write(BULK / "variable_control_outputs.json", payloads),
    })
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
