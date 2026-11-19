"""Compare arm A's entire distinct-text stream with a seven-card brute force."""
from random import Random

from pf1474_common import (ASSETS, OUT, ROOT, WORK, checkpoint, children, clean,
                           job, load, verify_pin)
import fs1467_toys as tests
import rv1454_toys as physical
from lb1394_common import rows

SEED = 147720261119
COUNT = 24


def run_toys():
    checkpoint("TOYS_START", status="RUNNING")
    binary = ROOT / verify_pin(load(OUT / "PINS.json")["frontier"])["path"]
    rng = Random(SEED)
    physical.ASSETS = ASSETS
    results = []
    for start in range(0, COUNT, 2):
        batch = []
        for i in range(start, start + 2):
            fixture, readers, plaintext = tests.toy(i, rng)
            text = tuple(row[:8] for row in plaintext)
            ciphertext = tuple(row[:8] for row in fixture[-2])
            crib = tuple(row[:3] + (-1,)*5 for row in text)
            fixture = (*fixture[:4], ciphertext, crib)
            keys, expected = tests.oracle(fixture, readers)
            assert text in expected
            base = WORK / "toys" / str(i)
            base.mkdir(parents=True, exist_ok=True)
            packet, sites = base / "input.txt", base / "readers.txt"
            physical.packet(packet, fixture, readers=readers, budget=30, keep=0)
            sites.write_text(" ".join(map(str, readers)) + "\n")
            native = base / "arm_A/native.json"
            task = job(native.parent, 33, [binary, packet, native, "--reader-layout", sites, "--entry"])
            batch.append((i, task, native, readers, fixture, keys, expected))
        receipts = children(*(row[1] for row in batch))
        for (i, _, native, readers, fixture, keys, expected), receipt in zip(batch, receipts, strict=True):
            clean(receipt)
            raw = load(native)
            assert raw["status"] == "ALL" and raw["beam_pruned"] == 0
            actual = set()
            for row in rows(native.with_suffix(".json.alltexts.jsonl")):
                witness = row["witness"]
                deck = tuple(witness["q"])
                moves = tuple(map(tuple, witness["T"]))
                plain = tuple(map(tuple, witness["plaintext"]))
                assert sorted(deck) == list(physical.IDENTITY) and physical.agree(deck, fixture[2])
                assert moves[0] == physical.IDENTITY
                assert all(move in physical.ACTIONS and physical.legal(move, site, readers)
                           for move, site in zip(moves, readers, strict=True))
                assert physical.decode(*fixture[-2:], deck, moves, readers) == plain
                assert physical.encode(plain, deck, moves, readers) == fixture[-2]
                actual.add(plain)
            assert actual == expected and raw["distinct_texts"] == len(actual), i
            results.append(dict(toy=i, readers=readers, legal_keys=keys,
                                distinct_texts=len(actual), expanded=raw["expanded"],
                                entry_certificates=sum(1 for _ in rows(native.with_suffix(".json.entry.jsonl"))),
                                child=receipt))
    checkpoint("TOYS", status="PASS", seed=SEED, known_per_message=3, length_per_message=8,
               cases=results, legal_keys=sum(r["legal_keys"] for r in results),
               distinct_texts=sum(r["distinct_texts"] for r in results))
