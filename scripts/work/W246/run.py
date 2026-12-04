"""Run the preregistered W246 literal menu and its supplied-key/null controls."""

import argparse
import hashlib
import json
import math
import random
import re
import sys
import time
from collections import Counter
from pathlib import Path

from model import (
    ALPHABET, ATLAS, BODY_NAMES, COUNTS, CSV, FILE_NAMES, HEAD, LENGTHS, MENU,
    MESSAGES, MODULUS, OUT, ROOT, load_atlas, load_csv,
)
import replay

sys.path.insert(0, str(ROOT / "scripts/work/W214"))
from work.W214.source import EulerSampler, load_books, draw_window

PLANT_SEED = 20261204024611
CONDITIONED_SEED = 20261204024601
NULL_SEED = 20261204024602
NULLS = 39
LETTER_RUN = re.compile(r"[A-Za-zÅÄÖ ]+")
RUNES = range(26, 51)
PLANT_LENGTHS = tuple(range(165, 174))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def text_of(ranks):
    return "".join(ALPHABET[value] for value in ranks)


def no_doubles(body):
    return all(x != y for x, y in zip(body, body[1:]))


def exact_order(count):
    value = count
    order = 1
    while value != 1 and order < MODULUS:
        value = value * count % MODULUS
        order += 1
    assert value == 1
    first_return = next(i for i in range(1, MODULUS) if pow(count, i, MODULUS) == 1)
    assert first_return == order and (MODULUS - 1) % order == 0
    return order


def algebra_controls():
    assert ALPHABET == replay.ALPHABET and len(set(ALPHABET)) == MODULUS
    order = {count: exact_order(count) for count in COUNTS}
    rank_clock_checks = 0
    for clock, *_ in MENU:
        length = max(PLANT_LENGTHS)
        forward = [pow(clock.count, clock.sign * t, MODULUS) for t in range(length)]
        inverse = [pow(clock.count, -clock.sign * t, MODULUS) for t in range(length)]
        assert list(clock.powers(length)) == forward
        assert list(clock.powers(length, inverse=True)) == inverse
        assert set(clock.lookup) == set(range(MODULUS))
        for rank, letter in enumerate(ALPHABET):
            ciphertext = replay.encode(letter * length, clock.count, clock.title, clock.sign)
            assert clock.decode(ciphertext) == bytes([rank]) * length
            assert all((c == clock.zero) == (rank == 0) for c in ciphertext)
            rank_clock_checks += length
    return order, rank_clock_checks


def verified_books():
    manifest = json.loads((ROOT / "data/reference_texts/kalevala_manifest.json").read_bytes())
    for entry in manifest:
        path = ROOT / entry["path"]
        assert path.stat().st_size == entry["size_bytes"] and digest(path) == entry["sha256"]
    return load_books(), {Path(entry["path"]).name: entry["sha256"] for entry in manifest}


def encode_text(text, clock):
    return replay.encode(text, clock.count, clock.title, clock.sign)


def plant_controls(books, orders, conditioned=False):
    rng = random.Random(CONDITIONED_SEED if conditioned else PLANT_SEED)
    used = {language: [] for language in books}
    records = []
    for supplied, _, count_idx, title_idx, sign_idx in MENU:
        language = ("EN", "FI")[(count_idx + title_idx + sign_idx) % 2]
        bodies = []
        ciphertexts = []
        windows = []
        proposals = []
        for length in PLANT_LENGTHS:
            assert length > 2 * orders[supplied.count]
            for attempt in range(1, 257 if conditioned else 2):
                window, body = draw_window(books[language], RUNES, length, used[language], rng)
                ciphertext = encode_text(text_of(body), supplied)
                if not conditioned or no_doubles(ciphertext):
                    break
            else:
                return records, {
                    "setting": supplied.label, "language": language, "length": length,
                    "attempts": 256, "earlier_bodies": windows,
                }
            used[language].append(window)
            windows.append(window)
            proposals.append(attempt)
            bodies.append(body)
            ciphertexts.append(ciphertext)
        for setting, *_ in MENU:
            decoded = [setting.decode(cipher) for cipher in ciphertexts]
            assert (decoded == bodies) == (setting == supplied)
            assert [encode_text(text_of(body), setting) for body in decoded] == ciphertexts
        records.append({
            "key": supplied.label, "language": language, "windows": windows,
            "source_attempts": proposals,
            "cipher_adjacent_doubles": [
                sum(a == b for a, b in zip(row, row[1:])) for row in ciphertexts
            ],
            "cipher_sha256": hashlib.sha256(b"".join(ciphertexts)).hexdigest(),
        })
    return records, None


def likelihoods(books):
    models = {}
    for language, runes in books.items():
        counts = Counter()
        for number in range(1, 26):
            seq = runes[number]
            counts.update(zip(seq, seq[1:], seq[2:]))
        totals = Counter()
        for (x, y, _), n in counts.items():
            totals[x, y] += n
        probability = {
            triple: math.log(count + 1) - math.log(totals[triple[:2]] + MODULUS)
            for triple, count in counts.items()
        }
        absent = {pair: -math.log(count + MODULUS) for pair, count in totals.items()}
        models[language] = probability, absent
    return models


def scores(body, models):
    triples = list(zip(body, body[1:], body[2:]))
    return {
        label: math.fsum(p.get(t, absent.get(t[:2], -math.log(MODULUS))) for t in triples) / len(triples)
        for label, (p, absent) in models.items()
    }


def canonical_eyes():
    csv = load_csv()
    triangles = replay.physical_triangles(MESSAGES, FILE_NAMES)
    assert csv == triangles
    physical = [[row[3] for row in records[1:]] for records in triangles]
    assert tuple(map(len, physical)) == LENGTHS
    assert all(body[0] == 66 and no_doubles(body) for body in physical)
    chart = sorted({value for row in physical for value in row})
    assert len(chart) == MODULUS
    ranks = {value: index for index, value in enumerate(chart)}
    return [bytes(ranks[value] for value in body) for body in physical], chart, physical


def adjacency(row):
    return Counter(zip(row, row[1:]))


def ratio_counts(cipher, decoded, clock, windows):
    pairs = {}
    by_window = {}
    for label, i, a, j, b, length in windows:
        factor = pow(clock.count, clock.sign * (b - a), MODULUS)
        matches = []
        for u, v in zip(range(a, a + length), range(b, b + length)):
            left = (clock.inverse[cipher[i][u]] - clock.count) % MODULUS
            right = (clock.inverse[cipher[j][v]] - clock.count) % MODULUS
            same = right == factor * left % MODULUS
            assert same == (decoded[i][u] == decoded[j][v])
            pair = tuple(sorted(((i, u), (j, v))))
            category = "both_zero" if left == right == 0 else "one_zero" if 0 in (left, right) else "nonzero"
            pairs[pair] = same, category
            if same:
                matches.append(u - a)
        by_window[label] = matches
    categories = Counter(category for _, category in pairs.values())
    return {
        "raw_pairs": sum(window[-1] for window in windows),
        "raw_matches": sum(map(len, by_window.values())),
        "unique_pairs": len(pairs),
        "unique_matches": sum(same for same, _ in pairs.values()),
        "zero_pairs": categories["both_zero"],
        "asymmetric_zero_pairs": categories["one_zero"],
        "matches_by_window": by_window,
    }


def describe(cipher, clock, models, windows, physical=None, chart=None):
    decoded = [clock.decode(body) for body in cipher]
    texts = [text_of(row) for row in decoded]
    body_stats = []
    for i, plain in enumerate(texts):
        encoded = encode_text(plain, clock)
        assert encoded == cipher[i]
        if physical is not None:
            assert [chart[rank] for rank in encoded] == physical[i]
        runs = [len(match[0]) for match in LETTER_RUN.finditer(plain)]
        body_stats.append({
            "head_exterior": sum(letter not in HEAD for letter in plain),
            "longest_letter_space_run": max(runs, default=0),
            "language_scores": scores(decoded[i], models),
            "rank_zero_positions": [t for t, rank in enumerate(decoded[i]) if rank == 0],
        })
    return {
        "body_stats": body_stats,
        "ratio": ratio_counts(cipher, decoded, clock, windows),
    }, texts


def summary_row(record):
    stats = record["body_stats"]
    return {
        "outside_head": sum(row["head_exterior"] for row in stats),
        "longest_run": max(row["longest_letter_space_run"] for row in stats),
        "best_body_score": max(max(row["language_scores"].values()) for row in stats),
        "unique_ratio_matches": record["ratio"]["unique_matches"],
        "raw_ratio_matches": record["ratio"]["raw_matches"],
    }


def eye_and_nulls(models):
    target, chart, physical = canonical_eyes()
    windows = load_atlas()
    samplers = [EulerSampler(body) for body in target]
    expected_bigrams = [adjacency(body) for body in target]
    rng = random.Random(NULL_SEED)
    records = {}
    paragraphs = []
    for clock, rotation, *_ in MENU:
        record, texts = describe(target, clock, models, windows, physical, chart)
        paragraphs.append(f"=== {clock.label} [title rotation {rotation}] ===")
        paragraphs.extend(f"{label} {text}" for label, text in zip(BODY_NAMES, texts))
        paragraphs.append("")
        record.update(
            rotation=rotation, lookup=list(clock.lookup), zero_image=chart[clock.zero],
            null_summaries=[], selected_null=None,
        )
        records[clock.label] = record

    null_packets = []
    for draw in range(1, NULLS + 1):
        packet = [bytes(sampler.draw(rng)) for sampler in samplers]
        for body, reference, bigrams in zip(packet, target, expected_bigrams):
            assert (len(body), body[0], body[-1]) == (len(reference), reference[0], reference[-1])
            assert no_doubles(body) and adjacency(body) == bigrams and Counter(body) == Counter(reference)
        differences = [sum(x != y for x, y in zip(a, b)) for a, b in zip(packet, target)]
        null_packets.append({
            "draw": draw, "changed_cells_per_body": differences,
            "sha256": hashlib.sha256(b"".join(packet)).hexdigest(),
        })
        for clock, *_ in MENU:
            record, texts = describe(packet, clock, models, windows)
            current = records[clock.label]
            current["null_summaries"].append(summary_row(record))
            for i, stats in enumerate(record["body_stats"]):
                score = max(stats["language_scores"].values())
                selected = current["selected_null"]
                if selected is None or score > selected["score"]:
                    current["selected_null"] = {
                        "score": score, "draw": draw, "body": BODY_NAMES[i], "text": texts[i]
                    }

    (OUT / "eye_literals.txt").write_text("\n".join(paragraphs), encoding="utf-8")
    (OUT / "selected_null_literals.txt").write_text(
        "\n".join(
            f"{setting} | draw {x['draw']} {x['body']} | {x['text']}"
            for setting, record in records.items()
            for x in [record["selected_null"]]
        ) + "\n", encoding="utf-8"
    )
    return {
        "rank_to_physical_glyph": chart, "retained_body_lengths": LENGTHS,
        "wire_frames_outside_clock": [records[0][3] for records in load_csv()],
        "windows": windows, "null_packets": null_packets, "settings": records,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("plants", "main"))
    stage = parser.parse_args().stage
    start = time.perf_counter()
    orders, checks = algebra_controls()
    books, book_hashes = verified_books()
    plants, unconditioned_cap = plant_controls(books, orders)
    assert unconditioned_cap is None and len(plants) == len(MENU)
    original, cap = plant_controls(books, orders, conditioned=True)
    assert cap == {
        "setting": "13 / SAMPO / +1", "language": "FI", "length": 167,
        "attempts": 256, "earlier_bodies": cap["earlier_bodies"],
    }
    assert len(cap["earlier_bodies"]) == 2
    receipt = {
        "orders": orders, "all_rank_clock_checks": checks, "books": book_hashes,
        "plants": plants, "plant_seed": PLANT_SEED, "null_seed": NULL_SEED,
        "conditioned_plant_seed": CONDITIONED_SEED,
        "conditioned_completed_plant_keys": [record["key"] for record in original],
        "conditioned_cap": cap,
        "plant_lengths": PLANT_LENGTHS, "settings": len(MENU),
    }
    if stage == "main":
        receipt["inputs"] = {str(path.relative_to(ROOT)): digest(path) for path in (CSV, MESSAGES, ATLAS)}
        receipt["eye_run"] = eye_and_nulls(likelihoods(books))
    receipt["wall_seconds"] = time.perf_counter() - start
    path = OUT / (stage + ".json")
    path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{path.relative_to(ROOT)}  {path.stat().st_size} bytes  {receipt['wall_seconds']:.3f}s")


if __name__ == "__main__":
    main()
