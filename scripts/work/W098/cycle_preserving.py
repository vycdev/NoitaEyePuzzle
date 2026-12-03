"""Audit training-matched counterkeys that preserve a letter map's cycle structure."""

from collections import Counter
from itertools import combinations
import json
from pathlib import Path
import signal
from time import perf_counter

from experiment import FIELD, GENERATED, RESULTS, digest, read, write
from replay import AFFINE_TABLES, trace

TAIL = 32


def cycle_signature(table):
    unseen = set(range(len(table)))
    lengths = []
    while unseen:
        u = next(iter(unseen))
        size = 0
        while u in unseen:
            unseen.remove(u)
            size += 1
            u = table[u]
        lengths.append(size)
    return tuple(sorted(lengths))


def planted_tables(chart, key):
    coordinates = {glyph: x for x, glyph in enumerate(chart)}
    return {letter: [chart[AFFINE_TABLES[tuple(move)][coordinates[glyph]]] for glyph in range(FIELD)]
            for letter, move in key.items()}


def sparse_conjugation(table, inverse, u, v):
    changes = []
    for source in sorted({u, v, inverse[u], inverse[v]}):
        renamed_source = v if source == u else u if source == v else source
        target = table[renamed_source]
        renamed_target = v if target == u else u if target == v else target
        if renamed_target != table[source]:
            changes.append((source, renamed_target))
    return tuple(changes)


def independent_replay(tables, letter, sites, changes, quote, planted_path, first):
    original = tables[letter]
    relabel = list(range(FIELD))
    u, v = sites
    relabel[u], relabel[v] = v, u
    altered = [relabel[original[relabel[x]]] for x in range(FIELD)]
    assert sorted(altered) == list(range(FIELD))
    assert tuple((x, y) for x, y in enumerate(altered) if y != original[x]) == changes
    assert cycle_signature(altered) == cycle_signature(original)
    path = trace(quote, {**tables, letter: altered}, planted_path[0])
    assert path[:-TAIL] == planted_path[:-TAIL]
    actual = next((i for i in range(1, TAIL + 1) if path[-TAIL + i - 1] != planted_path[-TAIL + i - 1]), TAIL + 1)
    assert first == actual
    return altered


def score_frame(answer, training_length, selection, audit_all, affine_signatures):
    quote, chart, path = answer["quote"], answer["chart"], answer["path"]
    split = len(quote) - TAIL
    start = split - training_length
    frame_quote, frame_path = quote[start:], path[start:]
    tables = planted_tables(chart, answer["key"])
    fixed_source = {letter: set() for letter in tables}
    fixed_target = {letter: set() for letter in tables}
    for letter, u, v in zip(quote[start:split], path[start:split], path[start + 1:split + 1]):
        fixed_source[letter].add(u)
        fixed_target[letter].add(v)
    first_use = {}
    for step, (letter, glyph) in enumerate(zip(quote[split:], path[split:-1]), 1):
        first_use.setdefault((letter, glyph), step)
    movements = {dose: set(row["moves"]) for dose, row in selection.items()}
    for row in selection.values():
        assert row["prefix"] == path[split + 1:split + 1 + len(row["prefix"])]
    common_menu = sorted(set().union(*movements.values()))
    scores = {dose: Counter() for dose in selection}
    totals = Counter()
    witnesses = {dose: {} for dose in selection}
    for letter in common_menu:
        doses = [dose for dose in selection if letter in movements[dose]]
        table = tables[letter]
        ref_letter = next((other for other in common_menu if other != letter), None)
        inverse = [0] * FIELD
        for source, target in enumerate(table):
            inverse[target] = source
        available = sorted(set(range(FIELD)) - fixed_source[letter] - fixed_target[letter])
        seen = set()
        for u, v in combinations(available, 2):
            for dose in doses:
                scores[dose]["settings"] += 1
            changes = sparse_conjugation(table, inverse, u, v)
            if not changes:
                for dose in doses:
                    scores[dose]["unchanged"] += 1
                continue
            if changes in seen:
                for dose in doses:
                    scores[dose]["duplicate"] += 1
                continue
            seen.add(changes)
            assert len(changes) <= 4 and all(x not in fixed_source[letter] for x, _ in changes)
            first = min(first_use.get((letter, x), TAIL + 1) for x, _ in changes)
            for dose in doses:
                prefix = selection[dose]["prefix"]
                counts = scores[dose]
                counts["rivals"] += 1
                counts["active"] += first <= TAIL
                counts["dormant"] += first > TAIL
                counts["detected"] += first <= len(prefix)
                kind = "dormant" if first > TAIL else "detected" if first <= len(prefix) else "missed_active"
                witnesses[dose].setdefault(kind, (letter, u, v, changes, first))
            if audit_all:
                altered = independent_replay(tables, letter, (u, v), changes, frame_quote, frame_path, first)
                totals["full_replays"] += 1
                if ref_letter is not None:
                    product = [altered[target] for target in tables[ref_letter]]
                    rejected = cycle_signature(product) not in affine_signatures
                    totals["composition_checked"] += 1
                    totals["composition_invalid"] += rejected
                    totals["composition_invalid_and_active"] += rejected and first <= TAIL

    if not audit_all:
        chosen = set(witness for dose in witnesses.values() for witness in dose.values())
        for letter, u, v, changes, first in sorted(chosen):
            independent_replay(tables, letter, (u, v), changes, frame_quote, frame_path, first)
            totals["full_replays"] += 1
    for counts in scores.values():
        assert counts["settings"] == counts["unchanged"] + counts["duplicate"] + counts["rivals"]
        assert counts["rivals"] == counts["active"] + counts["dormant"]
    return {
        "doses": {dose: dict(score) for dose, score in scores.items()},
        "witnesses": witnesses,
        "audit": dict(totals),
    }


def summarize(rows, doses):
    totals = {dose: Counter() for dose in doses}
    audit = Counter()
    for row in rows.values():
        for dose, counts in row["doses"].items():
            totals[dose].update(counts)
        audit.update(row["audit"])
    return {"doses": {dose: dict(counts) for dose, counts in totals.items()}, "audit": dict(audit)}


def main():
    signal.alarm(300)
    start = perf_counter()
    orig = read(RESULTS / "whole_suffix.json")
    fresh = read(RESULTS / "training_length.json")
    orig_path = GENERATED / "evaluator.json"
    fresh_path = GENERATED / "fresh_evaluator.json"
    fresh_predictions = GENERATED / "fresh_predictions.json"
    orig_predictions = GENERATED / "predictions.json"
    assert digest(orig_path) == orig["evaluator_sha256"]
    assert digest(orig_predictions) == orig["sealed_predictions_sha256"]
    assert digest(fresh_path) == fresh["evaluator_sha256"]
    assert digest(fresh_predictions) == fresh["predictions_sha256"]
    affine_signatures = {cycle_signature(table) for table in AFFINE_TABLES.values()}
    assert affine_signatures == {
        (1,) * FIELD, (FIELD,), (1,) + (2,) * 41, (1, 41, 41), (1, 82)
    }
    original = {}
    for case, answer in zip(read(orig_predictions)["cases"], read(orig_path)):
        assert case["rune"] == answer["rune"]
        original[case["rune"]] = score_frame(answer, 96, {"32": case["predictions"]["32"]}, True, affine_signatures)
    assert len(original) == 8
    longer = {}
    selected = read(fresh_predictions)["cases"]
    for answer in read(fresh_path):
        key = answer["id"]
        forecast = {dose: selected[key]["384"][dose] for dose in ("32", "48")}
        longer[key] = score_frame(answer, 384, forecast, False, affine_signatures)
    assert len(longer) == len(fresh["cases"]) == 64
    summary = {"original": summarize(original, ("32",)), "longer": summarize(longer, ("32", "48"))}
    receipt = {"summary": summary, "original": original, "longer": longer,
               "whole_suffix_sha256": digest(RESULTS / "whole_suffix.json"),
               "training_length_sha256": digest(RESULTS / "training_length.json"),
               "script_sha256": digest(Path(__file__))}
    write(RESULTS / "cycle_preserving.json", receipt)
    print(json.dumps({**summary, "seconds": round(perf_counter() - start, 3)}))


if __name__ == "__main__":
    main()
