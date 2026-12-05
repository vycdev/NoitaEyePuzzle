"""Reproduce the packet placements, renamings, features, and summed decisions."""

from collections import Counter
import json
import math
import time

from corpus import MODES, SECTIONS, SOURCES, book_bytes, digest, read_json
from packet import DATA, N_CASES, REGIMES, SIZES, check_frozen, stream
from replay import SIZES as FEATURES, alternate_starts, alt_crop, replay_book, replay_shape, scalar_margin
from run import BULK, pin, save, unpack, utc


def alternate_starts_by_source(books):
    booked = {s: {k: bytearray(len(v)) for k, v in book.items()} for s, book in books.items()}
    for answer in unpack(BULK / "evaluator.json.gz").values():
        s, a, b = answer["position"]
        booked[answer["source"]][s][a:b] = bytes([1]) * (b-a)
    regions = {}
    for source, book in books.items():
        cuts = 2 * sum(map(len, book.values())) // 3
        cursor, regions[source] = 0, {}
        for section, text in book.items():
            if source == "KIVI" or section in SECTIONS:
                intervals = []
                for number, lo, hi in alternate_starts(section, text):
                    if source == "KIVI" and cursor + lo < cuts:
                        continue
                    if not any(booked[source][section][lo:hi]):
                        intervals.append([number, lo, hi])
                if intervals:
                    regions[source][section] = intervals
            cursor += len(text)
    return regions


def reproduce_packet(source, index, available, kivi_pool):
    randomizer = stream("draw", source, index)
    roots = []
    for _ in range(4096):
        if source == "KIVI":
            candidate = kivi_pool[randomizer.randrange(len(kivi_pool))]
        else:
            slot = randomizer.randrange(96)
            number = 26 + slot // 4 if slot < 84 else 47 + (slot - 84) // 3
            table = available[source][number]
            candidate = table[randomizer.randrange(len(table))]
        s, lo, hi = candidate
        if not any(s == k and max(lo, a) < min(hi, b) for k, a, b in roots):
            roots.append(candidate)
            if len(roots) == 9:
                return roots
    raise AssertionError((source, index))


def classify_totals(rows):
    totals = [sum(series) for series in zip(*rows)]
    return [int(value > 1e-12) - int(value < -1e-12) for value in totals]


def verify_all():
    began = time.monotonic()
    check_frozen()
    pre = read_json(DATA / "prepare.json")
    seal = read_json(DATA / "seal.json")
    assert pin(DATA / "predictions.json.gz") == seal["prediction"]
    assert pin(DATA / "margins.json.gz") == seal["margins"]
    assert pin(DATA / "anonymous.json.gz") == pre["files"]["anonymous"] == seal["inputs"]["anonymous"]
    assert pin(BULK / "train.json.gz") == seal["inputs"]["train"]
    assert pin(BULK / "evaluator.json.gz") == pre["prior_truth"]
    books = {s: replay_book(s, book_bytes(s)) for s in SOURCES}
    available = alternate_starts_by_source(books)
    assert pre["eligible_by_section"] == {
        source: {str(section): len(rows) for section, rows in groups.items()}
        for source, groups in available.items()
    }
    pool_kivi = [row for group in available["KIVI"].values() for row in group]
    alphabets = {
        source: {mode: sorted({ch for text in book.values() for ch in text
                              if mode == "spaced" or ch.isalpha()})
                 for mode in MODES}
        for source, book in books.items()
    }
    frames, predictions, margins = [unpack(DATA / f"{name}.json.gz")
                                    for name in ("anonymous", "predictions", "margins")]
    trained = unpack(BULK / "counts.json.gz")
    order = [(s, i) for s in SOURCES for i in range(N_CASES)]
    stream("tickets").shuffle(order)
    truth, compared = {}, 0
    worst_margin = 0.0
    distinct_loss_due_to_dedup = {}
    checked = {mode: set() for mode in MODES}
    coefficients = {
        mode: {method: [tuple(map(dict, series)) for series in trained[f"{mode}-10"][method]]
               for method in ("repeat", "distinct")}
        for mode in MODES
    }
    for ticket, (source, index) in enumerate(order):
        tag = str(ticket)
        roots = reproduce_packet(source, index, available, pool_kivi)
        truth[tag] = dict(source=source, index=index, positions=roots)
        for mode in MODES:
            bodies = [alt_crop(books[source][section], lo, hi, mode, 10) for section, lo, hi in roots]
            assert len(bodies) == 9 and all(len(body) == 10 for body in bodies)
            alphabet = alphabets[source][mode]
            aggregate_by_regime = {}
            for regime, distinct in REGIMES.items():
                observations, patterns = [], []
                for i, frame in enumerate(frames[tag][mode][regime]):
                    ids = stream("names", source, index, mode, regime, i).sample(range(1, 65), len(alphabet))
                    inverse = dict(zip(ids, alphabet))
                    marker, *suffix = frame
                    body = bodies[i % distinct]
                    assert marker == 0 and "".join(inverse[ch] for ch in suffix) == body
                    starts = [body.index(ch) for ch in body]
                    ref = {offset: code for code, offset in enumerate(sorted(set(starts)))}
                    pattern = bytes(ref[pos] for pos in starts).hex()
                    patterns.append(pattern)
                    models = coefficients[mode]
                    bins = replay_shape(body)
                    count = len(set(starts))
                    assert sum(bins[0].values()) == 10 and bins[0][5] == count
                    values = [
                        scalar_margin(bins, models["repeat"], FEATURES),
                        scalar_margin((Counter({count: 1}),), models["distinct"], (10,)),
                    ]
                    sealed = margins[mode][pattern]
                    worst_margin = max(worst_margin, *(abs(a-b) for a,b in zip(values,sealed)))
                    assert all(abs(a-b) < 1e-10 for a,b in zip(values,sealed))
                    checked[mode].add(pattern)
                    observations.append(values)
                    compared += 1
                aggregate_by_regime[regime] = [classify_totals(observations[:size]) for size in SIZES]
                if regime == "three_roots":
                    signatures = set(patterns[:3])
                    key = f"{source}/{mode}"
                    distinct_loss_due_to_dedup[key] = distinct_loss_due_to_dedup.get(key, 0) + (len(signatures) < 3)
                    aggregate_by_regime["three_oracle"] = [
                        classify_totals(observations[:min(size, 3)]) for size in SIZES
                    ]
                    aggregate_by_regime["three_dedup_shape"] = [
                        classify_totals([observations[j] for j in sorted({
                            pattern: i for i, pattern in enumerate(patterns[:size])
                        }.values())]) for size in SIZES
                    ]
            assert aggregate_by_regime == predictions[tag][mode], (source, index, mode)
    assert all(checked[mode] == set(margins[mode]) for mode in MODES)
    answer = json.dumps(truth, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    save(DATA / "replay.json", dict(
        utc=utc(), seconds=time.monotonic()-began, evaluator_payload_sha256=digest(answer.encode()),
        named_windows=compared, max_absolute_margin_error=worst_margin,
        three_different_roots_with_shared_shape=distinct_loss_due_to_dedup,
        seal=pin(DATA / "seal.json"),
    ))


if __name__ == "__main__":
    verify_all()
