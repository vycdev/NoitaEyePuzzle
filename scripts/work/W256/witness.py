#!/usr/bin/env python3
"""Verify the full-ciphertext, two-slot affine insertion witness independently."""

import argparse
import itertools
import sys
import time
from collections import Counter
from pathlib import Path

import audit
from longer_horizons import WORK
from prose import ALPHABET, WIDTH, model
from study_prose import BULK, READERS, RESULT, SIZE, bounded, engine, menu, protocol_pin

import oracle
import slots
from run import file_pin, load, save
from study import CpuCap


SEED = 256145
ARTIFACT = RESULT / "full_witness.json"


def by_positions(wire, initial, schedule):
    """Update each glyph's rank directly, without removing or inserting cards."""
    a, b, depth = schedule
    readers = {(a * p + b) % SIZE: p for p in range(READERS)}
    initial_positions = [0] * SIZE
    for rank, glyph in enumerate(initial):
        initial_positions[glyph] = rank
    text = []
    for panel, row in enumerate(wire):
        positions = initial_positions.copy()
        decoded = []
        for cell, glyph in enumerate(row):
            rank = positions[glyph]
            letter = readers.get(rank)
            if letter is None:
                return text + [decoded], (panel, cell, glyph, rank)
            decoded.append(letter)
            if rank < depth:
                for other, position in enumerate(positions):
                    if rank < position <= depth:
                        positions[other] -= 1
            else:
                for other, position in enumerate(positions):
                    if depth <= position < rank:
                        positions[other] += 1
            positions[glyph] = depth
        text.append(decoded)
    return text, None


def reencrypt_all(text, deck, schedule, ciphertext):
    assert sorted(deck) == list(range(SIZE))
    a, b, depth = schedule
    ranks = {letter: (a * i + b) % SIZE for i, letter in enumerate(ALPHABET)}
    model.check_tree(text)
    assert tuple(map(len, text)) == model.LENGTHS
    mirror = SIZE - a, SIZE - 1 - b, SIZE - 1 - depth
    for row, encoded, shown in zip(text, engine.encode(text, ALPHABET), ciphertext):
        assert model.encrypt(row, deck, depth, ranks)[0] == shown
        assert audit.reencrypt(encoded, deck, schedule) == shown
        assert oracle.trace(encoded, deck[::-1], mirror)[0] == shown
    checked, rejection = by_positions(ciphertext, deck, schedule)
    assert not rejection
    assert checked == [list(row) for row in engine.encode(text, ALPHABET)]


def isolated_results(plant, alternate, glyphs):
    source = [row[:WIDTH] for row in plant]
    rival = [row[:WIDTH] for row in alternate]
    edits = [i for i, (a, b) in enumerate(zip(source, rival)) if a != b]
    assert len(edits) == 2
    wire = [row[:WIDTH] for row in glyphs]
    result = []
    for i in edits:
        isolated = source.copy()
        isolated[i] = rival[i]
        cribs = engine.encode(isolated, ALPHABET)
        counts = Counter()
        for setting in menu():
            direct = oracle.scan(cribs, wire, setting, SIZE)
            assert direct == slots.scan(cribs, wire, setting, SIZE, READERS)
            if direct[0] is not None:
                counts[direct[0][-1]] += 1
            else:
                counts["fits"] += 1
        assert not counts["fits"]
        result.append({"panel": model.NAMES[i], "rejections": counts})
    return result


def swap_census(ciphertext, plant, initial, schedule):
    truth = engine.encode(plant, ALPHABET)
    stats, hist, alternatives = Counter(), Counter(), []
    for i, j in itertools.combinations(range(SIZE), 2):
        deck = initial.copy()
        deck[i], deck[j] = deck[j], deck[i]
        primary, rejected = by_positions(ciphertext, deck, schedule)
        literal = []
        for row in ciphertext:
            clear = oracle.decode_toy((), row, schedule, deck, READERS)
            literal.append(clear)
            if len(clear) != len(row):
                break
        assert primary == literal
        assert (rejected is None) == (tuple(map(len, literal)) == model.LENGTHS)
        stats["keys"] += 1
        if rejected is not None:
            stats["rejected"] += 1
            continue
        alternate = ["".join(ALPHABET[p] for p in row) for row in primary]
        mismatches = sum(a != b for row, expected in zip(primary, truth) for a, b in zip(row, expected))
        hist[mismatches] += 1
        stats["full_keys"] += 1
        stats["different_text_keys"] += bool(mismatches)
        stats["keys_at_least_98pct"] += 100 * (sum(model.LENGTHS) - mismatches) >= 98 * sum(model.LENGTHS)
        reencrypt_all(alternate, deck, schedule, ciphertext)
        if mismatches:
            alternatives.append({"slots": [i, j], "distance": mismatches})
    return {"counts": stats, "changed_text_keys": alternatives, "distance_histogram": dict(hist)}


def certificate_checks(record):
    schedule = tuple(record["schedule"])
    assert schedule in menu()
    planted, alternate, wire = record["plant"], record["alternate"], record["wire"]
    deck, changed = record["planted_deck"], record["alternative_deck"]
    for rows, key in ((planted, deck), (alternate, changed)):
        reencrypt_all(rows, key, schedule, wire)
    swap = [i for i, (a, b) in enumerate(zip(deck, changed)) if a != b]
    assert len(swap) == 2 and [deck[i] for i in swap[::-1]] == [changed[i] for i in swap]
    diff = [
        {"panel": label, "cell": i, "from": a, "to": b}
        for label, x, y in zip(model.NAMES, planted, alternate)
        for i, (a, b) in enumerate(zip(x, y), 1) if a != b
    ]
    assert len(diff) == 16
    return {
        "swap_slots_zero_based": swap, "swapped_glyphs": [deck[i] for i in swap],
        "differences": diff, "isolated_edits": isolated_results(planted, alternate, wire),
        "single_swap_census": swap_census(wire, planted, deck, schedule),
    }


def build():
    path = WORK / str(SEED)
    input_path, details_path = path / "cipher.json.gz", path / "score.details.json.gz"
    data, truth, details = load(input_path), load(path / "evaluation.json.gz"), load(details_path)
    found = []
    for candidate, outcomes in zip(data["targets"], details):
        for i, trials in outcomes["assisted"].items():
            for record in trials:
                if record["full"]:
                    found.append((candidate, menu()[int(i)], record))
    [(candidate, schedule, full)] = found
    assert schedule == tuple(truth["schedule"]) and candidate["compensated"]
    witness = full["witness"]
    alternate = [crib + "".join(ALPHABET[p] for p in continuation)
                 for crib, continuation in zip(candidate["rows"], witness["plaintext"])]
    record = {
        "synthetic_seed": SEED, "schedule": schedule, "planted_deck": truth["deck"],
        "alternative_deck": witness["deck"], "plant": truth["bodies"],
        "alternate": alternate, "wire": data["wire"],
        "cipher_input": file_pin(input_path), "prior_diagnostic": file_pin(details_path),
    }
    start = time.process_time()
    record.update(certificate_checks(record))
    record["cpu_seconds"] = time.process_time() - start
    record["script"] = file_pin(Path(__file__))
    record["protocol"] = protocol_pin(
        "### Follow-up 13 — Preserve and independently check the full synthetic witness\n", "\n## Results\n"
    )
    save(ARTIFACT, record)
    print("full witness", record["swap_slots_zero_based"], record["single_swap_census"]["counts"], flush=True)


def verify():
    receipt = load(ARTIFACT)
    current = certificate_checks(receipt)
    for name, result in current.items():
        expected = receipt[name]
        if name == "single_swap_census":
            # JSON stores integer distance keys as strings.
            result["distance_histogram"] = {str(k): v for k, v in result["distance_histogram"].items()}
        assert result == expected, name
    print("standalone synthetic certificate replayed", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("build", "verify"))
    args = parser.parse_args()
    action = build if args.stage == "build" else verify
    BULK.mkdir(parents=True, exist_ok=True)
    try:
        bounded(BULK, f"witness-{args.stage}", 360, action)
    except CpuCap:
        sys.exit(124)


if __name__ == "__main__":
    main()
