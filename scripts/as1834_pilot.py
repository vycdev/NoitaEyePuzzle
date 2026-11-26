"""One-worker, pre-frozen calibration and practice power checks."""

from collections import defaultdict
from hashlib import sha256
from itertools import product
from random import Random
from statistics import mean, median
import csv
import json

from as1834_clock import OUT, checkpoint
from as1834_estimator import SizeLikelihood, VARIANTS, vectors
from as1834_model import (KEY_DRAW_CAP, LANGUAGES, LAWS, SIZES, adjacent_letters, corpora,
                           doubles, emit, frame, make_key, measure, prefix_lengths,
                           sample_text, seed, zero_allowed)
from as1834_sources import books, read_books

TRAIN = 80
CALIBRATION = 64
PILOT = 10
SOURCE_PAIRS = 10
POOL = {"train": 0, "calibration": 1, "pilot-all": 2, "pilot-returns": 2, "paired": 3}
RECEIPT_FIELDS = ("partition", "used_target", "language", "law", "book", "index", "used",
                  "nominal_sites", "entropy_bits", "zero_proposals", "source_attempts",
                  "source_seed", "offset_sha256")
SCORE_FIELDS = ("variant", "partition", "used_target", "language", "law", "book",
                "index", "estimate", "compatible", *(f"p{size}" for size in SIZES))


def summarize_receipt(path):
    payload = path.read_bytes()
    return dict(file=path.name, bytes=len(payload), sha256=sha256(payload).hexdigest())


def draw(partition, size, language, law, book_ids, index, corpora_by_book, check):
    label = (partition, size, language, law, *book_ids, index)
    source_attempts = {book: 0 for book in book_ids}
    for proposal in range(KEY_DRAW_CAP):
        check()
        nuisance = Random(seed(*label, "nominal", proposal))
        nominal = nuisance.randrange(size, min(41, size + 8) + 1)
        key = make_key(nominal, law, (*label, "key", proposal))
        texts, records = {}, {}
        for book in book_ids:
            corpus = corpora_by_book[language, book, size][POOL[partition]]
            text, record = sample_text(corpus, size, (*label, book, proposal), check)
            source_attempts[book] += record["source_attempts"]
            texts[book], records[book] = text, record
        used_pairs = set().union(*(adjacent_letters(text) for text in texts.values()))
        if not zero_allowed(key, used_pairs):
            continue

        for book in book_ids:
            cipher = emit(texts[book], key)
            assert doubles(cipher) == 0 and prefix_lengths(cipher) == frame()[1]
            row = dict(partition=partition, used_target=size, language=language, law=law,
                       book=book, index=index, nominal_sites=nominal, zero_proposals=proposal + 1,
                       **records[book])
            row["source_attempts"] = source_attempts[book]
            yield row, measure(cipher)
        return
    raise RuntimeError(f"Natural-zero rejection cap for {label}")


def powers(scored):
    rows = {}
    for size, language, law in product(SIZES, LANGUAGES, LAWS):
        cell = (size, language, law)
        subset = [result for key, result in scored if key == cell]
        errors = [abs(row["estimate"] - size) for row in subset]
        assert len(subset) == PILOT
        rows["/".join(map(str, cell))] = dict(
            within3=sum(error <= 3 for error in errors),
            mean_abs_error=mean(errors), coverage=sum(size in row["compatible"] for row in subset),
            exclude20=sum(20 not in row["compatible"] for row in subset),
            exclude36=sum(36 not in row["compatible"] for row in subset),
            estimates=[row["estimate"] for row in subset],
            compatible_sets=[row["compatible"] for row in subset])
    passing_point = sum(row["within3"] >= 8 for row in rows.values())
    true27 = [row for key, row in rows.items() if key.startswith("27/")]
    passing_endpoints = sum(row["exclude20"] >= 8 and row["exclude36"] >= 8 for row in true27)
    return dict(cells=rows, point_pass_cells=passing_point, endpoint_pass_cells=passing_endpoints,
                total_within3=sum(row["within3"] for row in rows.values()),
                total_covered=sum(row["coverage"] for row in rows.values()),
                passed=passing_point == len(rows) and passing_endpoints == len(true27))


def score_line(writer, variant, row, outcome):
    writer.writerow(dict(variant=variant, **{key: row[key] for key in SCORE_FIELDS
                 if key in row}, estimate=outcome["estimate"],
                 compatible=" ".join(map(str, outcome["compatible"])),
                 **{f"p{key}": value for key, value in outcome["pvalues"].items()}))


def fit_reference(writer, corpora_by_book, ids, check):
    folds = {name: {variant: defaultdict(list) for variant in VARIANTS}
             for name in ("train", "calibration")}
    metadata = {}
    for partition, count in (("train", TRAIN), ("calibration", CALIBRATION)):
        features_hash = sha256()
        proposals = accepted = source_attempts = 0
        for size, language, law in product(SIZES, LANGUAGES, LAWS):
            for book in ids[language]:
                for index in range(count):
                    packet, = draw(partition, size, language, law, (book,), index, corpora_by_book, check)
                    row, features = packet
                    writer.writerow(row)
                    proposals += row["zero_proposals"]
                    source_attempts += row["source_attempts"]
                    accepted += 1
                    features_hash.update(json.dumps(features, separators=(",", ":")).encode() + b"\n")
                    for variant, vector in vectors(features).items():
                        folds[partition][variant][size, language, law, book].append(vector)
        metadata[partition] = dict(accepted=accepted, proposals=proposals,
                                   source_attempts=source_attempts, feature_sha256=features_hash.hexdigest())
        print(partition, metadata[partition], flush=True)
    estimators = {variant: SizeLikelihood(folds["train"][variant], folds["calibration"][variant])
                  for variant in VARIANTS}
    return estimators, metadata


def power_pilot(writer, scores, variant, estimator, corpora_by_book, ids, check):
    scored = []
    for size, language, law in product(SIZES, LANGUAGES, LAWS):
        for index in range(PILOT):
            book = ids[language][index % 2]
            packet, = draw(f"pilot-{variant}", size, language, law, (book,), index, corpora_by_book, check)
            row, features = packet
            writer.writerow(row)
            result = estimator.predict(vectors(features)[variant])
            score_line(scores, variant, row, result)
            scored.append(((size, language, law), result))
    return powers(scored)


def source_sensitivity(writer, scores, estimators, corpora_by_book, ids, check):
    rows = {variant: {} for variant in estimators}
    for size, language, law in product(SIZES, LANGUAGES, LAWS):
        shifts = {variant: [] for variant in rows}
        entropies = defaultdict(list)
        for index in range(SOURCE_PAIRS):
            paired = defaultdict(list)
            for row, features in draw("paired", size, language, law, ids[language],
                                      index, corpora_by_book, check):
                writer.writerow(row)
                entropies[row["book"]].append(row["entropy_bits"])
                vector = vectors(features)
                for variant, estimator in estimators.items():
                    outcome = estimator.predict(vector[variant])
                    score_line(scores, variant, row, outcome)
                    paired[variant].append(outcome["estimate"])
            for variant, (first, second) in paired.items():
                shifts[variant].append(second - first)
        cell = "/".join(map(str, (size, language, law)))
        for variant, differences in shifts.items():
            rows[variant][cell] = dict(book_order=ids[language], signed_shifts=differences,
                                       median_signed_shift=median(differences),
                                       median_abs_shift=median(map(abs, differences)),
                                       max_abs_shift=max(map(abs, differences)),
                                       above3=sum(abs(shift) > 3 for shift in differences),
                                       mean_entropy={book: mean(vals) for book, vals in entropies.items()})
    return {variant: dict(cells=cells, max_abs_shift=max(row["max_abs_shift"] for row in cells.values()),
                          above3=sum(row["above3"] for row in cells.values()),
                          signed_median_above3=sum(abs(row["median_signed_shift"]) > 3
                                                   for row in cells.values()))
            for variant, cells in rows.items()}


def stage2(check):
    ids = {language: tuple(spec["id"] for spec in specs) for language, specs in books().items()}
    corpora_by_book, _ = corpora(read_books())
    reference_path = OUT / "REFERENCE_PLANTS.csv"
    heldout_path = OUT / "HELDOUT_PLANTS.csv"
    scores_path = OUT / "HELDOUT_SCORES.csv"
    with reference_path.open("x", newline="") as ref:
        writer = csv.DictWriter(ref, RECEIPT_FIELDS, lineterminator="\n")
        writer.writeheader()
        estimators, metadata = fit_reference(writer, corpora_by_book, ids, check)
    check()
    reference = summarize_receipt(reference_path)
    checkpoint("REFERENCE", "COMPLETE", folds=metadata, receipt=reference)
    with heldout_path.open("x", newline="") as plants, scores_path.open("x", newline="") as heldout:
        writer = csv.DictWriter(plants, RECEIPT_FIELDS, lineterminator="\n")
        scores = csv.DictWriter(heldout, SCORE_FIELDS, lineterminator="\n")
        writer.writeheader()
        scores.writeheader()
        outcomes = {}
        winner = None
        for variant in VARIANTS:
            outcomes[variant] = power_pilot(writer, scores, variant, estimators[variant],
                                           corpora_by_book, ids, check)
            result = outcomes[variant]
            print(f"{variant}: {result['point_pass_cells']}/20 point and "
                  f"{result['endpoint_pass_cells']}/4 endpoint cells", flush=True)
            if result["passed"]:
                winner = variant
                break
        shifts = source_sensitivity(writer, scores, {v: estimators[v] for v in outcomes},
                                    corpora_by_book, ids, check)
    check()
    checkpoint("STAGE2", "PASS" if winner else "UNPOWERED", selected=winner,
               pilots=outcomes, source_sensitivity=shifts,
               receipts=[reference, summarize_receipt(heldout_path), summarize_receipt(scores_path)],
               raw_eye_reads=0)
    return estimators[winner] if winner else None
