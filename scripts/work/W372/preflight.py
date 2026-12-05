"""Known-answer preflight and independent synthetic reachability witnesses."""

from collections import Counter, defaultdict
from itertools import product
from time import process_time

import replay
import samples
import selector
from model import (
    BULK, DEVELOPMENT, HEAD, KEYS, LENGTHS, OUT, PALETTES, RADIX, TAPS,
    decode, decode_terms, digest, dumps, encrypt, hamming, packet_shape,
    rng_for, utc, write,
)


def tiny_controls():
    totals = []
    for radix, head in ((4, 3), (6, 5)):
        size = 3
        legal_keys = [(k, a, b, h) for k, (a, b), h in product(
            range(radix), TAPS, range(size))]
        forward = defaultdict(dict)
        for key in legal_keys:
            for tail in product(range(size), repeat=2):
                plain = [key[-1], *tail]
                emitted = encrypt(plain, key, radix, head)
                oracle = replay.emit(plain, key, radix, head)
                assert emitted == oracle and len(set(emitted)) > 1
                assert decode(decode_terms(emitted, radix), key, size, radix) == plain
                forward[tuple(oracle)][key] = plain
        wires = [(head, first, last) for first, last in product(range(radix + 1), repeat=2)
                 if head != first and first != last]
        for left, right in product(wires, repeat=2):
            expected = {key: [forward[left][key], forward[right][key]]
                        for key in forward[left].keys() & forward[right].keys()}
            independently = replay.independent_census((left, right), radix, size)
            assert independently == expected
            actual = {}
            for key in legal_keys:
                text = [decode(decode_terms(tape, radix), key, size, radix)
                        for tape in (left, right)]
                if None not in text:
                    actual[key] = text
            assert actual == expected
        totals.append({"alphabet": radix + 1, "forward": len(legal_keys) * size**2,
                       "two_body_tapes": len(wires)**2})
    empty_models = {language: ({}, 0.0) for language in PALETTES}
    first = [[0] * length for length in LENGTHS]
    second = [[1] * length for length in LENGTHS]
    keys = sorted(KEYS)[:3]
    rows = selector.rank_census({keys[1]: first, keys[0]: first, keys[2]: second}, empty_models)
    assert len(rows) == 2 and rows[0]["key"] == keys[0] and rows[0]["language"] == "EN"
    assert selector.decide(rows) == ("tie", None)
    return totals


def constructive_wire(key, charts, random):
    k, a, b, h = key
    text, cipher = [h], [HEAD]
    remaining = set(range(RADIX + 1)) - {HEAD}
    older, last = 0, HEAD
    for _ in range(1, min(LENGTHS)):
        shift = k + a * text[-1] + b * older + last * last
        options = [charts[last][(rank + shift) % RADIX] for rank in range(PALETTES["EN"])]
        available = [rank for rank, label in enumerate(options) if label in remaining]
        letter = random.choice(available) if available else random.randrange(len(options))
        chosen = options[letter]
        text.append(letter)
        cipher.append(chosen)
        remaining.discard(chosen)
        if not remaining:
            return text, cipher
        older, last = last, chosen
    return None


def reachability():
    charts = replay.charts_for(RADIX)
    witnesses, lengths, attempts, missing = [], Counter(), Counter(), []
    for key in KEYS:
        for attempt in range(1, 17):
            witness = constructive_wire(key, charts, rng_for("reachability", key, attempt))
            if witness is not None:
                text, wire = witness
                independent = replay.emit(text, key, charts=charts)
                assert independent == encrypt(text, key) == wire
                assert set(independent) == set(range(RADIX + 1))
                assert all(a != b for a, b in zip(independent, independent[1:]))
                lengths[len(wire)] += 1
                attempts[attempt] += 1
                witnesses.append([key, text, wire])
                break
        else:
            missing.append(key)
    write(BULK / "reachable_witnesses.json", witnesses)
    receipt = {"attempts": sorted(attempts.items()), "lengths": sorted(lengths.items()),
               "missing": missing, "total": len(witnesses), "witness_sha256": digest(dumps(witnesses))}
    return receipt


def corruption_case(dev, tables, models):
    original = dev[0]["wire"]
    double = [body[:] for body in original]
    double[0][1] = double[0][0]
    try:
        selector.solve(double, tables)
    except ValueError as exc:
        assert str(exc) == "Adjacent ciphertext double"
    else:
        raise AssertionError("Corruption creating a double was not rejected")
    chart = replay.charts_for(RADIX)[HEAD]
    differences = {(a - b) % RADIX for a, b in product(range(PALETTES["FI"]), repeat=2)}
    assert RADIX // 2 not in differences
    for ordinal, sample in enumerate(dev, 1):
        wire = sample["wire"]
        for left, right in product(range(len(wire)), repeat=2):
            if left == right:
                continue
            original_rank = chart.index(wire[left][1])
            target_rank = (chart.index(wire[right][1]) + RADIX // 2) % RADIX
            if target_rank == original_rank or chart[target_rank] == wire[left][2]:
                continue
            changed = [body[:] for body in wire]
            changed[left][1] = chart[target_rank]
            if not samples.full(changed):
                continue
            assert hamming(changed, wire) == 1
            result = selector.solve(changed, tables)
            assert not replay.check(changed, result, models) and result["decision"] == "empty"
            assert replay.emit(sample["plain"][left], sample["key"]) != changed[left]
            return {"development_ordinal": ordinal, "body_pair": [left, right], "cell": 1,
                    "before_label": wire[left][1], "after_label": changed[left][1],
                    "other_label": wire[right][1], "after_rank": target_rank,
                    "other_rank": chart.index(wire[right][1]), "differences": len(differences),
                    "legal_keys": len(result["keys"]), "double_rejected": True}
    raise AssertionError("No compatible corruption found")


def main():
    start = process_time()
    books = samples.load_books()
    assert books == samples.audit_books()
    counts = samples.counts_for(books)
    assert counts == replay.recount(books)
    tables, models = selector.tables_for(counts), replay.model_for(counts)
    tiny = tiny_controls()
    reach = reachability()
    if reach["missing"]:
        write(OUT / "preflight.json", {"status": "reachability-incomplete", "reachability": reach})
        return
    dev, rows = [], []
    for language in PALETTES:
        for band in DEVELOPMENT:
            starts = samples.Starts(books[language], band)
            sample = samples.plant(starts, ("development", language, band.start))
            samples.check_source(sample, books[language], language)
            key = tuple(sample["key"])
            assert [replay.emit(body, key) for body in sample["plain"]] == sample["wire"]
            output = selector.solve(sample["wire"], tables)
            census = replay.check(sample["wire"], output, models)
            assert census[key] == sample["plain"]
            offer = output["offer"]
            dev.append(sample)
            rows.append({"language": language, "band": list(band), "key": key,
                         "proposal": sample["proposal"], "windows": sample["windows"],
                         "palette": len(set().union(*map(set, sample["wire"]))),
                         "legal_keys": len(census), "legal_texts": output["classes"],
                         "exact": offer is not None and offer["text"] == sample["plain"],
                         "later_66": sum(body[1:].count(HEAD) for body in sample["wire"])})
    corruption = corruption_case(dev, tables, models)
    write(BULK / "development.json", dev)
    write(OUT / "preflight.json", {
        "status": "pass", "utc": utc(), "cpu_seconds": process_time() - start,
        "tiny": tiny, "reachability": reach, "development": rows, "corruption": corruption,
        "training": {language: {"types": len(rows), "terms": sum(row[-1] for row in rows)}
                     for language, rows in counts.items()},
        "tetragrams_sha256": digest(dumps(counts)),
    })


if __name__ == "__main__":
    main()
