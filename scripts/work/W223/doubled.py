"""Use the same finite sources to compare a strong and a weak 17/34 fold."""

import time
from collections import Counter
from fractions import Fraction

from comb import cross_counts, decide, packet_scores
from panel import COPY_LAG, GENERATED, LABELS, LENGTHS, RESULTS, WINDOW_CAP, design
from panel import encode, non_double, overwrite, seeded, sha256, source_runes
from robust import METHOD, seven_body_scores
from run import CALIBRATION, dump_row, write_json
from audit import read_json

BASE = 17
DOUBLED = 34
HELD_OUT = 96
NAMESPACE = "W223|fold|"
LAWS = ("tied", "inactive", "rare", "common", "eight", "independent")
ARM_NAMES = ("clean", "copy")


def chart_rows(index, law, namespace):
    rng = seeded(namespace, index, "first")
    first = [rng.sample(range(LABELS), LABELS) for _ in range(BASE)]
    if law == "tied":
        return first + first
    if law == "independent":
        rng = seeded(namespace, index, "second")
        return first + [rng.sample(range(LABELS), LABELS) for _ in range(BASE)]
    active_slots = {
        "inactive": (26, 27),
        "rare": tuple(ord(letter) - 97 for letter in "qz"),
        "common": tuple(ord(letter) - 97 for letter in "et"),
        "eight": tuple(ord(letter) - 97 for letter in "etaoinsh"),
    }
    positions = active_slots[law]
    second = []
    for chart in first:
        rotated = list(chart)
        for position, following in zip(positions, positions[1:] + positions[:1]):
            rotated[position] = chart[following]
        second.append(rotated)
    return first + second


def box(runes, index, law, namespace):
    chart = chart_rows(index, law, namespace)
    rune_ids, copies = design(index, namespace)
    clean, copied, openings = [], [], []
    raw_clean, raw_copied = [], []
    for body, (length, rune_id) in enumerate(zip(LENGTHS, rune_ids)):
        rune = runes[rune_id]
        rng = seeded(namespace, index, "windows", body)
        for attempt in range(1, WINDOW_CAP + 1):
            start = rng.randrange(len(rune) - length + 1)
            source = rune[start:start + length]
            source_copy = overwrite(source, copies[body], COPY_LAG) if body in copies else source
            clear, copy = encode(source, chart), encode(source_copy, chart)
            if non_double(clear) and non_double(copy):
                clean.append(clear)
                copied.append(copy)
                raw_clean.append(source)
                raw_copied.append(source_copy)
                openings.append((rune_id, start, attempt))
                break
        else:
            raise RuntimeError(f"UNKNOWN doubled-chart cap: {namespace=} {index=} {law=} {body=}")
    sample = {
        "index": index, "law": law, "charts": chart, "copies": sorted(copies.items()),
        "windows": openings, "clean": clean, "copy": copied,
    }
    return sample, (raw_clean, raw_copied)


def fold_contrast(packet):
    equal, opportunities = cross_counts(packet)
    even = Fraction(equal[33] + equal[67], opportunities[33] + opportunities[67])
    odd = Fraction(equal[16] + equal[50] + equal[84], opportunities[16] + opportunities[50] + opportunities[84])
    return even - odd


def known_source_fold(texts, packet):
    rows = [dict() for _ in range(BASE)]
    inverse = [dict() for _ in range(BASE)]
    for body, (source, cipher) in enumerate(zip(texts, packet)):
        for t, (symbol, label) in enumerate(zip(source, cipher)):
            loc = (body, t)
            phase = t % BASE
            earlier = rows[phase].get(symbol)
            opposite = inverse[phase].get(label)
            if earlier is not None and earlier[0] != label:
                return {"conflict": (earlier[1], loc)}
            if opposite is not None and opposite[0] != symbol:
                return {"conflict": (opposite[1], loc)}
            rows[phase][symbol] = (label, loc)
            inverse[phase][label] = (symbol, loc)
    witness = []
    for phase in range(BASE):
        labels = iter(sorted(set(range(LABELS)) - inverse[phase].keys()))
        witness.append([
            rows[phase][letter][0] if letter in rows[phase] else next(labels)
            for letter in range(LABELS)
        ])
    assert all(encode(source, witness) == cipher for source, cipher in zip(texts, packet))
    return {"period_17_chart": witness}


def measure(sample, sources, fold_reference, comb_reference, robust_reference):
    receipts, witnesses = [], {}
    for arm, texts in zip(ARM_NAMES, sources):
        packet = sample[arm]
        cross = decide({"cross": packet_scores(packet)["cross"]}, comb_reference)["cross"]
        robust = decide({METHOD: list(map(min, zip(*seven_body_scores(packet))))}, robust_reference)[METHOD]
        fold = fold_contrast(packet)
        rank = 1 + sum(value >= fold for value in fold_reference[arm])
        known = known_source_fold(texts, packet)
        witnesses[arm] = known
        shifted = sum(
            chart_label != sample["charts"][position % BASE][letter]
            for ciphertext, source in zip(packet, texts)
            for position, (letter, chart_label) in enumerate(zip(source, ciphertext))
        )
        receipts.append({
            "index": sample["index"], "law": sample["law"], "arm": arm,
            "changed_cells": shifted, "known_source_fold_legal": "period_17_chart" in known,
            "fold_rate_diff": [fold.numerator, fold.denominator], "fold_rank": rank,
            "fold_call": DOUBLED if rank <= 20 else BASE,
            "cross": cross, "robust": robust,
        })
    return receipts, witnesses


def main():
    start = time.perf_counter()
    runes = source_runes()
    fold_reference = {arm: [] for arm in ARM_NAMES}
    cal_path = GENERATED / "fold_calibration.jsonl"
    with cal_path.open("x", encoding="utf-8") as handle:
        for index in range(CALIBRATION):
            sample, _ = box(runes, index, "tied", NAMESPACE + "cal")
            for arm in ARM_NAMES:
                fold_reference[arm].append(fold_contrast(sample[arm]))
            dump_row(handle, sample)
    write_json(RESULTS / "fold_calibration.json", {
        "bulk_sha256": sha256(cal_path),
        "references": {
            arm: [[value.numerator, value.denominator] for value in values]
            for arm, values in fold_reference.items()
        },
    })
    comb_reference = read_json(RESULTS / "comb_calibration.json")["references"]
    robust_reference = read_json(RESULTS / "robust_calibration.json")["references"]
    results = {}
    held_path = GENERATED / "fold_held_out.jsonl"
    cases_path = RESULTS / "fold_cases.jsonl"
    with held_path.open("x", encoding="utf-8") as held, cases_path.open("x", encoding="utf-8") as cases:
        for index in range(HELD_OUT):
            tied = None
            for law in LAWS:
                sample, sources = box(runes, index, law, NAMESPACE + "hold")
                if law == "tied":
                    tied = sample
                if law == "inactive":
                    assert all(sample[key] == tied[key] for key in ("windows", "clean", "copy"))
                rows, witnesses = measure(sample, sources, fold_reference, comb_reference, robust_reference)
                dump_row(held, {"sample": sample, "known_source_certificates": witnesses})
                for row in rows:
                    dump_row(cases, row)
                    result = results.setdefault(f"{law}/{row['arm']}", {
                        "cross": Counter(), "robust": Counter(), "fold": Counter(),
                        "known_source_fold_legal": 0, "change_min": 1027, "change_max": 0,
                    })
                    result["cross"][str(row["cross"]["call"])] += 1
                    result["robust"][str(row["robust"]["call"])] += 1
                    result["fold"][str(row["fold_call"])] += 1
                    result["known_source_fold_legal"] += row["known_source_fold_legal"]
                    result["change_min"] = min(result["change_min"], row["changed_cells"])
                    result["change_max"] = max(result["change_max"], row["changed_cells"])

    write_json(RESULTS / "fold.json", {
        "seconds": time.perf_counter() - start,
        "summary": results,
        "held_out_bulk_sha256": sha256(held_path),
        "cases_sha256": sha256(cases_path),
        "reference_sha256": {
            name: sha256(RESULTS / f"{name}_calibration.json") for name in ("fold", "comb", "robust")
        },
    })


if __name__ == "__main__":
    main()
