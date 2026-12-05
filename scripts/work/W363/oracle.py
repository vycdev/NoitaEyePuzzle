"""Finite equal-prior Bayes ceilings for different anonymous observations."""

from collections import Counter
import math
import time
from fractions import Fraction

from corpus import MODES, SECTIONS, SOURCES, load_books, starts, crop
from model import shape_counts
from run import RESULTS, dense, pin, save, utc


FULL_WIDTHS = tuple(range(5, 26)) + (30, 40, 50)
CORE_WIDTHS = (10, 20, 50)
ARMS = ("FI", "KIVI")
AUXILIARY = ("distinct", "multiplicity", "pooled_features")


def encode(body):
    names = {}
    return bytes(names.setdefault(ch, len(names)) for ch in body)


def starts_by_section(source, book):
    if source != "KIVI":
        return {i: starts(book[i]) for i in SECTIONS}
    cut = 2 * sum(map(len, book.values())) // 3
    cursor = 0
    selected = {}
    for chapter, text in book.items():
        anchors = [(lo, hi) for lo, hi in starts(text) if cursor + lo >= cut]
        if anchors:
            selected[chapter] = anchors
        cursor += len(text)
    return selected


def weight_book(source, spans):
    total = sum(len(rows) for rows in spans.values())
    if source == "KIVI":
        return {i: 1 for i in spans}, total, total
    normalizer = math.lcm(*(96 * len(rows) for rows in spans.values()))
    weights = {i: normalizer * (4 if i <= 46 else 3) // (96 * len(rows))
               for i, rows in spans.items()}
    assert sum(weights[i] * len(rows) for i, rows in spans.items()) == normalizer
    return weights, normalizer, total


def weighted_table(shapes, width, field):
    quota, uniform = Counter(), Counter()
    for shape, weight in shapes:
        pattern = shape[:width]
        if field == "full":
            key = pattern
        elif field == "distinct":
            key = len(set(pattern))
        elif field == "multiplicity":
            key = tuple(sorted(Counter(pattern).values()))
        else:
            assert field == "pooled_features"
            key = bytes(n for bins in dense(shape_counts(pattern)) for n in bins)
        quota[key] += weight
        uniform[key] += 1
    return quota, uniform


def ceiling(en, neg, den_en, den_neg):
    assert sum(en.values()) == den_en and sum(neg.values()) == den_neg
    both = en.keys() & neg.keys()
    correctness = sum(max(en[key] * den_neg, neg[key] * den_en) for key in both)
    correctness += sum(en[key] * den_neg for key in en.keys() - both)
    correctness += sum(neg[key] * den_en for key in neg.keys() - both)
    divisor = 2 * den_en * den_neg
    return {
        "optimal_accuracy": correctness / divisor,
        "accuracy_num": str(correctness), "accuracy_den": str(divisor),
        "support": [len(en), len(neg)], "shared": len(both),
        "shared_mass": [sum(en[key] for key in both) / den_en,
                        sum(neg[key] for key in both) / den_neg],
    }


def raw_id_ceiling(en, neg, den_en, den_neg, size_en, size_neg):
    def max_mass(counts, denominator, size):
        return {
            (k, m): Fraction(count, denominator) * Fraction(math.comb(m - 1, k - 1), math.comb(size, k))
            for k, count in counts.items() for m in range(k, size + 1)
        }
    english = max_mass(en, den_en, size_en)
    negative = max_mass(neg, den_neg, size_neg)
    assert sum(english.values()) == sum(negative.values()) == 1
    best = sum(max(english.get(key, 0), negative.get(key, 0))
               for key in english.keys() | negative.keys()) / 2
    return {"optimal_accuracy": float(best), "ratio": str(best), "sizes": [size_en, size_neg]}


def census():
    began = time.monotonic()
    books, sources = load_books()
    spans = {source: starts_by_section(source, books[source]) for source in SOURCES}
    parameters = {source: weight_book(source, spans[source]) for source in SOURCES}
    full_results, name_leak = {}, {}
    for mode in MODES:
        prepared = {
            source: [(encode(crop(books[source][section], lo, hi, mode, 50)), parameters[source][0][section])
                     for section, rows in spans[source].items() for lo, hi in rows]
            for source in SOURCES
        }
        sizes = {source: len(set("".join(books[source].values()))) - (mode == "unspaced")
                 for source in SOURCES}
        full_results[mode] = {}
        name_leak[mode] = {}
        for width in FULL_WIDTHS:
            result = {}
            fields = ("full",) + (AUXILIARY if width in CORE_WIDTHS else ())
            for field in fields:
                tables = {source: weighted_table(prepared[source], width, field) for source in SOURCES}
                rows = {}
                for index, condition in enumerate(("quota", "uniform")):
                    if index and width not in CORE_WIDTHS:
                        continue
                    rows[condition] = {
                        source: ceiling(tables["EN"][index], tables[source][index],
                                        parameters["EN"][index + 1], parameters[source][index + 1])
                        for source in ARMS
                    }
                result[field] = rows
                if width in CORE_WIDTHS and field == "distinct":
                    name_leak[mode][width] = {
                        source: raw_id_ceiling(
                            tables["EN"][0], tables[source][0], parameters["EN"][1],
                            parameters[source][1], sizes["EN"], sizes[source],
                        ) for source in ARMS
                    }
            full_results[mode][width] = result
        for source in ARMS:
            monotone = [full_results[mode][width]["full"]["quota"][source]["optimal_accuracy"]
                        for width in FULL_WIDTHS]
            assert monotone == sorted(monotone)
    first = {
        mode: {source: next((width for width in FULL_WIDTHS
                            if full_results[mode][width]["full"]["quota"][source]["optimal_accuracy"] >= .85), None)
               for source in ARMS} for mode in MODES
    }
    save(RESULTS / "oracle.json", {
        "utc": utc(), "seconds": time.monotonic() - began, "sources": sources,
        "preceding_primary": pin(RESULTS / "primary.json"),
        "roots_by_section": {source: {i: len(rows) for i, rows in book.items()}
                             for source, book in spans.items()},
        "roots_total": {source: value[2] for source, value in parameters.items()},
        "first_full_shape_at_85": first,
        "shape_ceilings": full_results, "raw_id_max_plus_count": name_leak,
    })


if __name__ == "__main__":
    census()
