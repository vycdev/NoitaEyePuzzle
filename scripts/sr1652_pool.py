"""Build and score a complete cached one-row pool for a practice puzzle."""

from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
import sys

import numpy as np

from fm1577_common import LENGTHS, ROOT, awake, decrypt, read, write
from ore1638_checks import legal_witness
import ore1638_search
from ore1638_search import native_records, native_sweep, restrict, witness
from ps1648_selector import load_model, profiles
import ps1648_worker as replay_worker
from sr1652_rule import absolute_summary

WORK = ROOT / "generated/singleton770_1652"
HIST = ROOT / "results/poolselect_1648_20261123"


def pin(path):
    from hashlib import file_digest
    with path.open("rb") as stream:
        return dict(path=str(path.relative_to(ROOT)), bytes=path.stat().st_size,
                    sha256=file_digest(stream, "sha256").hexdigest())


def score_profiles(model, bodies, packet, n, candidate_at, fixed):
    summaries = {}
    raw = profiles(model, bodies, packet["crib"], n)
    for order, profile in raw.items():
        best = candidate_at(profile.winner) if profile.winner is not None else None
        if best is not None:
            assert legal_witness(packet, best) == 9
        summaries[str(order)] = dict(
            evidence=profile.evidence(), best=best,
            sha256=sha256(b"".join(map(bytes, best["plaintext"]))).hexdigest() if best else None)
    return summaries, absolute_summary(model, bodies, packet, n, candidate_at, fixed, raw[5])


def opens_more_bodies(fixed, weak):
    return any(None in line for b, line in enumerate(fixed) if b != weak)


def inverse_row(row):
    push = bytearray(range(256))
    for new, old in enumerate(row):
        push[(old+1) % len(row)] = new
    return bytes(push)


def reopen_codec(packet, key):
    """Apply the position-state permutation in one byte translation per glyph."""
    positions = bytes(key["q"].index(glyph) for glyph in range(packet["n"]))
    inverse = [inverse_row(row) for row in key["T"]]
    readers = dict(zip(packet["sites"], range(packet["a"]), strict=True))
    ciphertext = tuple(map(bytes, packet["ciphertext"]))

    def decode(letter, replacement):
        tables = inverse.copy()
        if letter >= 0:
            tables[letter] = inverse_row(replacement)
        result = []
        for cipher in ciphertext:
            state = positions
            line = bytearray()
            for glyph in cipher:
                symbol = readers[state[glyph]]
                line.append(symbol)
                state = state.translate(tables[symbol])
            result.append(bytes(line))
        return tuple(result)

    return decode


def multiple_bodies(packet, key, fixed, weak, model, hits, counts, output, deadline):
    # The cached sweep checks partial constraints in every body. Its ordinary
    # stream deduplicates by the weak body alone. Request all legal row changes
    # and deduplicate their complete readings when more than one body can vary.
    validate = ore1638_search.validate

    def validate_partial(packet, key, constraints, weak):
        entry = [[0 if x is None and i != weak else x for x in line]
                 for i, line in enumerate(constraints)]
        for body, crib in zip(constraints, packet["crib"], strict=True):
            assert all(x is None or y == x for x, y in zip(crib, body, strict=True))
        validate(packet, key, entry, weak)

    with patch.object(ore1638_search, "validate", validate_partial):
        sweep = native_sweep(packet, key, fixed, weak, WORK / "tmp/sweep.dylib", hits, counts,
                             deadline, all_keys=True)
    sweep["distinct_weak_body_texts"] = sweep.pop("distinct_texts")
    write(output, dict(status="TIME_CAP", sweep=sweep))
    if not sweep["complete"]:
        return
    decode = reopen_codec(packet, key)
    replay_worker.WORK = WORK / "tmp"
    candidates = {}
    constraints = [(tuple(i for i, x in enumerate(body) if x is not None),
                    bytes(x for x in body if x is not None)) for body in fixed]
    visited = 0
    for letter, row, weak_text in native_records(hits, packet["n"]):
        if awake() >= deadline:
            return
        serial = decode(letter, row)
        assert serial[weak] == bytes(weak_text)
        assert all(bytes(line[i] for i in columns) == needed
                   for (columns, needed), line in zip(constraints, serial, strict=True))
        if serial not in candidates:
            # Retain the independent stock forward replay on all nine bodies.
            changed = np.array([letter if letter >= 0 else 255], dtype=np.uint8)
            replacement = np.array([row or [0]*packet["n"]], dtype=np.uint8)
            texts = np.frombuffer(serial[weak], dtype=np.uint8).reshape(1, -1)
            assert replay_worker.verify(packet, key, serial, weak, changed, replacement, texts) == 9
            if not candidates:
                candidate = witness(key, fixed, weak, letter, row, weak_text)
                assert tuple(map(bytes, decrypt(packet["ciphertext"], candidate["q"], candidate["T"],
                                                packet["sites"]))) == serial
            candidates[serial] = letter, row
        visited += 1
    assert visited == sweep["legal_keys"]
    distinct = list(candidates)
    n = len(distinct)
    sweep["distinct_texts"] = n
    bodies = [np.frombuffer(b"".join(text[b] for text in distinct), dtype=np.uint8).reshape(n, length)
              for b, length in enumerate(LENGTHS)]

    def candidate_at(i):
        text = distinct[i]
        letter, row = candidates[text]
        return witness(key, [list(line) for line in text], weak, letter, row, list(text[weak]))

    summaries, absolute = score_profiles(model, bodies, packet, n, candidate_at, fixed)
    streams = [pin(path) for path in (hits, counts)]
    if awake() < deadline:
        write(output, dict(status="COMPLETE", sweep=sweep, independent_body_replays=n*9,
                           profiles=summaries, streams=streams, absolute=absolute))


def run(request, output, deadline):
    case = read(request)
    packet, key, fixed, weak = (case[name] for name in ("packet", "key", "fixed", "weak"))
    hits, counts = output.with_suffix(".hits"), output.with_suffix(".counts")
    model = load_model(HIST / f"model_{case['language']}.ngram.gz")
    if opens_more_bodies(fixed, weak):
        return multiple_bodies(packet, key, fixed, weak, model, hits, counts, output, deadline)
    sweep = native_sweep(packet, key, fixed, weak, WORK / "tmp/sweep.dylib", hits, counts, deadline)
    write(output, dict(status="TIME_CAP", sweep=sweep))
    if not sweep["complete"]:
        return
    n = sweep["distinct_texts"]
    rows = np.zeros((n, packet["n"]), dtype=np.uint8)
    texts = np.zeros((n, LENGTHS[weak]), dtype=np.uint8)
    changed = np.full(n, 255, dtype=np.uint8)
    seen = set()
    count = 0
    for i, (letter, row, text) in enumerate(native_records(hits, packet["n"])):
        if awake() >= deadline:
            return
        serial = bytes(text)
        assert serial not in seen
        seen.add(serial)
        texts[i] = text
        if letter >= 0:
            changed[i] = letter
            rows[i] = row
        count += 1
    assert count == n
    del seen
    replay_worker.WORK = WORK / "tmp"
    replays = replay_worker.verify(packet, key, fixed, weak, changed, rows, texts)
    bodies = [texts if b == weak else np.array([line], dtype=np.uint8) for b, line in enumerate(fixed)]

    def candidate_at(i):
        letter = int(changed[i])
        return witness(key, fixed, weak, letter if letter != 255 else -1, rows[i].tolist(), texts[i].tolist())

    summaries, absolute = score_profiles(model, bodies, packet, n, candidate_at, fixed)
    streams = [pin(path) for path in (hits, counts)]
    if awake() < deadline:
        write(output, dict(status="COMPLETE", sweep=sweep, independent_body_replays=replays,
                           profiles=summaries, streams=streams, absolute=absolute))


if __name__ == "__main__":
    request, output = map(Path, sys.argv[1:3])
    restrict([request, output, output.with_suffix(".json.tmp"), output.with_suffix(".hits"),
              output.with_suffix(".counts"), *(WORK / "tmp" / name for name in ("sweep.dylib", "replay.dylib")),
              *(HIST / f"model_{lang}.ngram.gz" for lang in ("en", "fi"))])
    run(request, output, float(sys.argv[3]))
