"""Rebuild boundaries, draws, label permutations, and scores before reveal."""

from collections import Counter
import math
import re
import sys
import time
import unicodedata

from corpus import CELLS, MODES, SECTIONS, SOURCES, book_bytes, digest, read_json, rng
from run import BULK, N_SHUFFLES, cell_name, pin, save, unpack, utc, verify_freeze


HEADS = ("ENSIMMÄINEN TOINEN KOLMAS NELJÄS VIIDES KUUDES SEITSEMÄS KAHDEKSAS "
         "YHDEKSÄS KYMMENES YHDESTOISTA KAHDESTOISTA KOLMASTOISTA NELJÄSTOISTA").split()
LAGS = (1, 2, 4, 8)
TYPES = ("000", "001", "010", "011", "012")
SIZES = (6, 2, 5)


def replay_normalize(lines):
    pieces = []
    for line in lines:
        current = []
        for character in unicodedata.normalize("NFC", line).upper():
            if character.isalpha():
                current.append(character)
            elif current:
                pieces.append("".join(current))
                current.clear()
        if current:
            pieces.append("".join(current))
    return " ".join(pieces)


def replay_book(source, book):
    bodies = {}
    number = 0
    skip_title = False
    for line in book.decode("utf-8-sig").splitlines():
        if line.startswith("*** END OF THE PROJECT GUTENBERG") or line == "EPILOGUE":
            break
        words = line.split()
        if source == "EN":
            header = (line.startswith("RUNE ") and len(words) == 2 and
                      words[-1].endswith(".") and set(words[-1][:-1]) <= set("IVXLCDM"))
        elif source == "FI":
            header = len(words) == 2 and words[1] == "runo" and words[0].isalpha()
        else:
            header = len(words) == 2 and words[1] == "LUKU" and words[0] in HEADS
        if header:
            number += 1
            if source == "KIVI":
                assert words[0] == HEADS[number - 1]
            bodies[number] = []
            skip_title = source == "EN"
        elif skip_title:
            skip_title = False
        elif number:
            bodies[number].append(line)
    assert number == (14 if source == "KIVI" else 50)
    return {i: replay_normalize(lines) for i, lines in bodies.items()}


def alternate_starts(section, text):
    cursor = 0
    for word in text.split(" "):
        limit = cursor
        found = 0
        while found < 50 and limit < len(text):
            found += text[limit].isalpha()
            limit += 1
        if found == 50:
            yield section, cursor, limit
        cursor += len(word) + 1


def reserve(candidates, occupancy, budget=None):
    roots = []
    for section, begin, end in candidates:
        mask = occupancy[section]
        if not any(mask[begin:end]):
            mask[begin:end] = bytes([1]) * (end - begin)
            roots.append([section, begin, end])
            if len(roots) == budget:
                return roots
    assert budget is None
    return roots


def audit_roots(book, source):
    occupied = {i: bytearray(len(text)) for i, text in book.items()}
    if source == "KIVI":
        total = sum(len(text) for text in book.values())
        prior = 0
        positions = []
        for i, text in book.items():
            positions.extend(row for row in alternate_starts(i, text) if prior + row[1] >= 2 * total // 3)
            prior += len(text)
        rng("draw", source).shuffle(positions)
        return [], reserve(positions, occupied, 96)
    training = reserve((row for i in range(1, 17) for row in alternate_starts(i, book[i])), occupied)
    evaluation = []
    for i in SECTIONS:
        positions = list(alternate_starts(i, book[i]))
        rng("draw", source, i).shuffle(positions)
        evaluation.extend(reserve(positions, occupied, 3 if i >= 47 else 4))
    return training, evaluation


def alt_crop(text, lo, hi, mode, width):
    body = text[lo:hi]
    if mode == "unspaced":
        body = "".join(re.findall(r"[^ ]", body))
    return body[:width]


def first_occurrences(body):
    return tuple(body.index(value) for value in body)


def replay_shape(body):
    lags = []
    for i, token in enumerate(body):
        match = next((gap for gap in range(1, i + 1) if body[i - gap] == token), None)
        lags.append(5 if match is None else sum(bound < match for bound in LAGS))
    pairs, triples = (Counter() for _ in range(2))
    for i in range(len(body) - 1):
        pairs[body[i] == body[i + 1]] += 1
    for i in range(len(body) - 2):
        a, b, c = body[i:i + 3]
        # Third symbol joins the first or the second class, or opens a new class.
        if a == b:
            signature = "000" if c == a else "001"
        else:
            signature = "010" if c == a else "011" if c == b else "012"
        triples[TYPES.index(signature)] += 1
    return Counter(lags), pairs, triples


def replay_known(body, vocabulary):
    tokens = [x if x in vocabulary else "\0" for x in body]
    return tuple(Counter(tuple(tokens[i:i + k]) for i in range(1 + len(tokens) - k))
                 for k in (1, 2, 3))


def densify(features):
    return [[bank[i] for i in range(size)] for bank, size in zip(features, SIZES)]


def update(target, row):
    for total, counts in zip(target, row):
        for key, count in counts.items():
            total[key] += count


def merge_training(rows, vocabulary):
    repeat = tuple(Counter() for _ in range(3))
    known = tuple(Counter() for _ in range(3))
    distinct = Counter()
    for body in rows:
        update(repeat, replay_shape(body))
        update(known, replay_known(body, vocabulary))
        distinct[len(set(body))] += 1
    return {"repeat": repeat, "distinct": (distinct,), "known": known}


def dump_counts(table):
    def pairs(bank):
        return [[list(key) if isinstance(key, tuple) else key, n]
                for key, n in sorted(bank.items())]
    return [pairs(bank) for bank in table]


def scalar_margin(features, centroids, support):
    en, fi = centroids
    total = 0.0
    for seen, counts_en, counts_fi, size in zip(features, en, fi, support):
        n_en, n_fi = sum(counts_en.values()) + size, sum(counts_fi.values()) + size
        total += math.fsum(
            amount * math.log(((counts_fi[item] + 1) * n_en) /
                              ((counts_en[item] + 1) * n_fi))
            for item, amount in seen.items()
        )
    return total


def replay():
    began = time.monotonic()
    verify_freeze()
    data = read_json(BULK / "prepared.json")
    seal = read_json(BULK / "seal.json")
    for name, metadata in {**seal["inputs"], **seal["outputs"]}.items():
        assert metadata == pin(BULK / f"{name}.json.gz")
    books = {}
    for source in SOURCES:
        blob = book_bytes(source)
        assert data["sources"][source] == {"sha256": digest(blob), "bytes": len(blob)}
        books[source] = replay_book(source, blob)
    assert data["section_sizes"] == {s: [len(text) for text in book.values()] for s, book in books.items()}
    roots = {source: audit_roots(book, source) for source, book in books.items()}
    train = unpack(BULK / "train.json.gz")
    named = unpack(BULK / "named.json.gz")
    anonymous = unpack(BULK / "anonymous.json.gz")
    counts = unpack(BULK / "counts.json.gz")
    prediction = unpack(BULK / "predictions.json.gz")

    maximum = 0.0
    checked_natural, checked_shuffles, checked_frame_cells = 0, 0, 0
    exact_inverse_tickets = []
    canonical_cells = {}
    order = [(s, i) for s in SOURCES for i in range(96)]
    rng("tickets").shuffle(order)

    def verify_margin(actual, expected):
        nonlocal maximum
        delta = abs(actual - expected)
        maximum = max(maximum, delta)
        assert delta < 1e-10
        assert (actual < -1e-12, actual > 1e-12) == (expected < -1e-12, expected > 1e-12)

    for mode, width in CELLS:
        key = cell_name(mode, width)
        by_source = {}
        alphabets = {}
        for source in SOURCES:
            repertoire = {ch for text in books[source].values() for ch in text
                          if ch.isalpha() or mode == "spaced"}
            alphabet = sorted(repertoire)
            assert alphabet == data["alphabets"][source][mode]
            alphabets[source] = alphabet
            if source == "KIVI":
                continue
            assert roots[source][0] == data["training_roots"][source]
            by_source[source] = [alt_crop(books[source][section], lo, hi, mode, width)
                                 for section, lo, hi in roots[source][0]]
            assert by_source[source] == train[source][key]
        vocabulary = set().union(*(set("".join(bodies)) for bodies in by_source.values()))
        models = [merge_training(by_source[s], vocabulary) for s in ("EN", "FI")]
        supports = {"repeat": SIZES, "distinct": (width,),
                    "known": tuple((len(vocabulary) + 1) ** k for k in (1, 2, 3))}
        for method in supports:
            assert [dump_counts(model[method]) for model in models] == counts[key][method]
        shapes = []
        for ticket, (source, index) in enumerate(order):
            name = str(ticket)
            section, lo, hi = roots[source][1][index]
            body = alt_crop(books[source][section], lo, hi, mode, width)
            assert body == named[name][key]
            values = list(range(1, 1 + len(alphabets[source])))
            rng("naming", source, index, mode, width).shuffle(values)
            inverse = dict(zip(values, alphabets[source]))
            frame, *labels = anonymous[name][key]
            assert frame == 0 and frame not in inverse and len(labels) == width
            assert "".join(inverse[label] for label in labels) == body
            label_map = {char: value for value, char in inverse.items()}
            assert [label_map[char] for char in body] == labels
            assert len(inverse) == len(label_map) == len(alphabets[source])
            shape = first_occurrences(labels)
            assert shape == first_occurrences(body)
            shapes.append(shape)
            checked_frame_cells += width + 1
            # Save only a hash of the independently reconstructed evaluator rows.
            if key == cell_name(*CELLS[0]):
                exact_inverse_tickets.append({"source": source, "index": index,
                                              "position": [section, lo, hi], "namings": {}})
            exact_inverse_tickets[ticket]["namings"][key] = values
            row = prediction[name][key]
            features = {
                "repeat": replay_shape(body),
                "distinct": (Counter({len(set(body)): 1}),),
                "known": replay_known(body, vocabulary),
            }
            assert densify(features["repeat"]) == row["repeat_counts"]
            assert replay_shape(labels) == features["repeat"]
            assert row["distinct"] == len(set(body))
            for method, value in features.items():
                reference = scalar_margin(value, [model[method] for model in models], supports[method])
                actual = row["margin"][method]
                verify_margin(actual, reference)
                assert row["call"][method] == (int(reference > 1e-12) - int(reference < -1e-12))
            checked_natural += 1

            shuffle_rng = rng("histogram", name, key)
            assert len(row["histogram"]) == N_SHUFFLES
            for value, expected_counts, unchanged in row["histogram"]:
                indices = list(range(width))
                shuffle_rng.shuffle(indices)
                perturbed = [labels[i] for i in indices]
                assert Counter(perturbed) == Counter(labels)
                assert unchanged == (first_occurrences(perturbed) == shape)
                bins = replay_shape(perturbed)
                assert densify(bins) == expected_counts
                verify_margin(value, scalar_margin(bins, [model["repeat"] for model in models], SIZES))
                checked_shuffles += 1
        canonical_cells[key] = len(set(shapes))

    # Hash a canonical serialization without opening the evaluator artifact.
    import json
    answer_bytes = json.dumps({str(i): row for i, row in enumerate(exact_inverse_tickets)},
                              ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")
    save(BULK / "replay.json", {
        "utc": utc(), "seconds": time.monotonic() - began,
        "training_roots": {s: len(roots[s][0]) for s in ("EN", "FI")},
        "natural_scored_windows": checked_natural,
        "matched_histogram_controls": checked_shuffles,
        "frame_and_body_cells": checked_frame_cells,
        "max_absolute_margin_difference": maximum,
        "distinct_patterns_all_three_sources": canonical_cells,
        "evaluator_payload_sha256": digest(answer_bytes),
        "seal": pin(BULK / "seal.json"),
    })


if __name__ == "__main__":
    replay()
