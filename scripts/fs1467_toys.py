"""Exhaustive text-certificate parity on seven-card synthetic puzzles."""
from itertools import product
from random import Random

import fs1467_run as run
import rv1454_toys as physical
from lf1458_family import family
from lb1394_common import rows

SEED = 1467007
COUNT = 24


def row_options(readers):
    return [(physical.IDENTITY,)] + [
        tuple(row for row in physical.ACTIONS if physical.legal(row, site, readers))
        for site in readers[1:]
    ]


def oracle(fixture, readers):
    _, _, names, _, ciphertext, crib = fixture
    texts = set()
    keys = 0
    for moves in product(*row_options(readers)):
        for deck in physical.matching_names(names, ciphertext, crib, readers, moves):
            text = physical.decode(ciphertext, crib, deck, moves, readers)
            if text is not None:
                assert physical.encode(text, deck, moves, readers) == ciphertext
                texts.add(text)
                keys += 1
    return keys, texts


def toy(trial, rng):
    n = physical.N
    alphabet = 2 if trial % 4 < 2 else 3
    layouts = family(n, alphabet)
    floor = next(row for row in layouts if "floor-00" in row["aliases"])
    stride = [row for row in layouts if row["id"].startswith("stride-")
              and row["row_zero_legal"] and row != floor]
    layout = rng.choice(stride) if trial % 2 else floor
    readers = tuple(layout["readers"])
    deck = tuple(rng.sample(range(n), n))
    moves = tuple(rng.choice(choices) for choices in row_options(readers))
    plaintext = tuple(tuple([i % alphabet] + [rng.randrange(alphabet) for _ in range(7 + i)])
                      for i in range(2))
    ciphertext = physical.encode(plaintext, deck, moves, readers)
    crib = tuple(tuple(x if t < 2 + (trial + i) % 3 else -1 for t, x in enumerate(text))
                 for i, text in enumerate(plaintext))
    names = tuple(x if i < trial % 5 else -1 for i, x in enumerate(deck))
    values = (n, alphabet, names, ((-1,) * n,) * alphabet, ciphertext, crib)
    return values, readers, plaintext


def check(binary):
    rng = Random(SEED)
    physical.ASSETS = run.ASSETS
    output = run.WORK / "toys"
    results = []
    for trial in range(COUNT):
        fixture, readers, planted = toy(trial, rng)
        ciphertext, crib = fixture[-2:]
        expected_keys, expected = oracle(fixture, readers)
        assert planted in expected
        directory = output / str(trial)
        directory.mkdir(parents=True, exist_ok=True)
        packet, sites = directory / "input.txt", directory / "readers.txt"
        physical.packet(packet, fixture, readers=readers, budget=30, keep=0)
        sites.write_text(" ".join(map(str, readers)) + "\n")
        native = directory / "native.json"
        child = run.guard.child([binary, packet, native, "--reader-layout", sites], directory, 33)
        run.check_child(child)
        raw = run.load(native)
        assert raw["status"] == "ALL" and raw["beam_pruned"] == 0
        actual = set()
        for record in rows(native.with_suffix(".json.alltexts.jsonl")):
            witness = record["witness"]
            text = tuple(map(tuple, witness["plaintext"]))
            deck = tuple(witness["q"])
            moves = tuple(map(tuple, witness["T"]))
            assert sorted(deck) == list(physical.IDENTITY)
            assert physical.agree(deck, fixture[2])
            assert moves[0] == physical.IDENTITY
            assert all(row in physical.ACTIONS and physical.legal(row, site, readers)
                       for row, site in zip(moves, readers, strict=True))
            assert physical.decode(ciphertext, crib, deck, moves, readers) == text
            assert physical.encode(text, deck, moves, readers) == ciphertext
            actual.add(text)
        assert actual == expected and raw["distinct_texts"] == len(actual), (trial, len(expected), len(actual))
        results.append(dict(trial=trial, readers=readers, keys=expected_keys,
                            distinct_certificates=len(expected), expansions=raw["expanded"],
                            composition_table_hits=raw.get("composition_table_hits", 0),
                            child=child))
    assert sum(row["composition_table_hits"] for row in results[1::2]) > 0
    assert all(row["composition_table_hits"] == 0 for row in results[::2])
    return results
