"""Recheck the sealed predictions against uninterrupted normalized source letters."""

import itertools
import re
import time
import unicodedata
from collections import Counter
from pathlib import Path

import fresh
from ceiling import section_hash
from dose import timing
from prepare import GENERATED, RESULTS, ROOT, digest, read_json, utc, write_json


HEADING = "### Follow-up 8 — Literal adjacency across verse lines"
LETTERS = re.compile("[A-ZÅÄÖ]")


def source_lines(path):
    rows = path.read_text(encoding="utf-8-sig").splitlines()
    return [None] + [
        "".join(LETTERS.findall(unicodedata.normalize("NFC", unicodedata.normalize("NFC", row).upper())))
        for row in rows
    ]


def physical_offsets(lines, location, ordinary_pairs):
    _, first, last = location
    verse = lines[first:last + 1]
    offset = 0
    starts = []
    for row in verse:
        starts.extend(range(offset, offset + len(row) - 1, 2))
        offset += len(row)
    text = "".join(verse)
    assert ordinary_pairs == [text[i:i + 2] for i in starts]
    contiguous = {
        i for i in range(len(starts) - 2)
        if starts[i + 1] == starts[i] + 2 and starts[i + 2] == starts[i] + 4
    }

    segments = []
    for row in verse:
        segments += [0] * (len(row) // 2)
        if len(row) % 2:
            segments.append(1)
    runs = [len(list(r)) for dropped, r in itertools.groupby(segments) if dropped == 0]
    assert len(contiguous) == sum(max(0, n - 2) for n in runs)
    initial = 0
    second = set()
    for n in runs:
        second.update(range(initial, initial + max(0, n - 2)))
        initial += n
    assert contiguous == second
    return text, starts, contiguous


def packet(lines, truth, guesses, cipher, inventory):
    total = Counter()
    for loc, plain, output, labels, rival_order in zip(
        truth["locations"][6:], truth["pairs"][6:], guesses["holdouts"], cipher, truth["wrong_charts"],
    ):
        text, indices, allowed = physical_offsets(lines, loc, plain)
        rival = dict(zip(rival_order, inventory))
        total["all_starts"] += len(plain) - 2
        total["physically_contiguous_source_starts"] += len(allowed)
        total["reset_pair_stream_covered"] += len(output)
        total["strict_full_chart_ceiling"] += sum(
            None not in labels[i:i + 3] for i in allowed
        )
        for start, predicted, first_only in output:
            if start not in allowed:
                continue
            ref = text[indices[start]:indices[start] + 6]
            assert ref == "".join(plain[start:start + 3])
            total["strict_covered"] += 1
            total["strict_exact"] += predicted == ref
            total["strict_position_exact"] += first_only == ref
            total["strict_wrong_chart_exact"] += "".join(rival[g] for g in labels[start:start + 3]) == ref
    return dict(total)


def combine(rows):
    pooled = Counter()
    for row in rows:
        pooled.update(row)
    return {
        "packets": rows, "metrics": dict(pooled),
        "at_least_20_percent_conservative_denominator": sum(
            5 * row.get("strict_covered", 0) >= row["all_starts"] for row in rows
        ),
        "at_least_20_percent_conditional_denominator": sum(
            5 * row.get("strict_covered", 0) >= row["physically_contiguous_source_starts"] for row in rows
        ),
        "exact_and_both_controls_qualify": (
            pooled["strict_exact"] == pooled["strict_covered"]
            and 20 * max(pooled["strict_position_exact"], pooled["strict_wrong_chart_exact"]) <= pooled["strict_covered"]
        ),
    }


def main():
    started, tick = utc(), time.monotonic()
    p_answer, p_input, p_fit = [
        read_json(GENERATED / f"primary_{name}.json") for name in ("answers", "inputs", "predictions")
    ]
    primary = read_json(RESULTS / "primary.json")
    anchor = read_json(fresh.RESULT)
    a_answer, a_hold, a_fit = map(read_json, (fresh.ANSWERS, fresh.HOLDOUTS, fresh.PREDICTIONS))
    assert primary["prediction_seal"]["predictions_sha256"] == digest(GENERATED / "primary_predictions.json")
    assert anchor["preparation"]["answers_sha256"] == digest(fresh.ANSWERS)
    assert anchor["prediction_seal"]["predictions_sha256"] == digest(fresh.PREDICTIONS)
    books = {}
    for language, path in zip(("EN", "FI"), primary["preparation"]["input_files"]):
        lines = source_lines(ROOT / path)
        words = [p for p, _ in p_answer["books"][language]["inventory"]]
        books[language] = {
            "primary32": combine([
                packet(lines, truth, forecast, given["holdouts"], words)
                for truth, forecast, given in zip(p_answer["packets"][language], p_fit[language], p_input[language])
            ]),
        }
        for arm in ("singleton64", "targeted32"):
            books[language][arm] = combine([
                packet(lines, truth, forecast[arm], held, words)
                for truth, forecast, held in zip(a_answer[language], a_fit[language], a_hold[language])
            ])
    receipt = {
        **timing(started, tick), "books": books, "protocol_sha256": section_hash(HEADING),
        "script_sha256": digest(Path(__file__)),
        "singleton_strict_sensitivity_passes": all(
            row["singleton64"]["at_least_20_percent_conservative_denominator"] >= 18
            and row["singleton64"]["exact_and_both_controls_qualify"] for row in books.values()
        ),
        "command": "python3 -B scripts/work/W124/strict_adjacency.py",
    }
    write_json(RESULTS / "strict_adjacency.json", receipt)
    print({"strict_singleton_passes": receipt["singleton_strict_sensitivity_passes"],
           "strict_packets_at_20_percent": {
               lang: {p: x["at_least_20_percent_conservative_denominator"] for p, x in data.items()}
               for lang, data in books.items()
           }})


if __name__ == "__main__":
    main()
