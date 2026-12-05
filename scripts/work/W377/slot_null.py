"""Reorder each ciphertext suffix within physical slots, preserving all slot counts."""

import json
import math
import random
from collections import Counter
from pathlib import Path
from time import perf_counter, process_time

from . import replay, run


SEED = 377176
PREFIX = 24
COUNT = 99
ATTEMPT_CAP = 10_000


def no_doubles(values):
    return all(a != b for a, b in zip(values, values[1:]))


def slot_histogram(values, columns):
    return Counter((col % 9, value) for col, value in zip(columns, values))


def shuffle_panel(panel, rng):
    columns, values, _, wire = panel
    swappable = [[] for _ in run.CANONICAL]
    for i, col in enumerate(columns[1 + PREFIX:], 1 + PREFIX):
        swappable[col % 9].append(i)
    for attempt in range(1, ATTEMPT_CAP + 1):
        proposed = list(values)
        for indices in swappable:
            ranks = [values[i] for i in indices]
            rng.shuffle(ranks)
            for i, rank in zip(indices, ranks):
                proposed[i] = rank
        if no_doubles(proposed[1:]):
            break
    else:
        raise ValueError("slot-control cap")

    widths = list(Counter(pair for pair, _, _ in wire).values())
    csv_panel = replay.pack(proposed, widths)
    rows, csv_columns, csv_values = replay.unpack(csv_panel)
    assert proposed == csv_values and columns == csv_columns
    assert proposed[:1 + PREFIX] == values[:1 + PREFIX]
    assert slot_histogram(csv_values[1:], csv_columns[1:]) == slot_histogram(values[1:], columns[1:])
    moved = sum(a != b for a, b in zip(values, proposed))
    return (columns, proposed, rows, csv_panel), attempt, moved


def string_model(ranks):
    text = "".join(run.ALPHABET[rank] for rank in ranks)
    grams = Counter(zip(text, text[1:], text[2:]))
    contexts = Counter(zip(text, text[1:-1]))
    assert sum(grams.values()) == sum(contexts.values())
    return grams, contexts


def reference_scores(texts, models):
    observed = Counter(
        (a, b, c)
        for body in texts.values()
        for a, b, c in zip(body, body[1:], body[2:])
    )
    return {
        language: math.fsum(
            n * math.log((grams[(a, b, c)] + 1) / (contexts[(a, b)] + run.MODULUS))
            for (a, b, c), n in observed.items()
        )
        for language, (grams, contexts) in models.items()
    }


def audit_scores(path, models, actual_scores=None):
    masks = [name for name, _, _ in run.MASKS]
    best = {}
    menu = {}
    scores = []
    max_error = 0.0
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            check = reference_scores(row["text"], models)
            for language, value in check.items():
                error = abs(value - row["log_likelihoods"][language])
                max_error = max(max_error, error)
                assert error < 1e-10
            draw, mask = row["draw"], row["mask"]
            top = max(check.values())
            if mask in best:
                incumbent_top, incumbent_draw = best[mask]
                if top > incumbent_top:
                    best[mask] = (top, draw)
                assert incumbent_draw < draw
            else:
                best[mask] = (top, draw)
            menu.setdefault(draw, {})[mask] = top
            scores.append(check)
    assert len(scores) == len(menu) * len(masks)
    assert all(list(packet) == masks for packet in menu.values())
    if actual_scores is None:
        actual_scores = menu.pop(0)
        # Select control packets separately from the four actual outputs.
        best = {
            mask: max(((result[mask], draw) for draw, result in menu.items()),
                      key=lambda pair: pair[0])
            for mask in masks
        }
    observed = max(actual_scores.values())
    tail = sum(max(result.values()) >= observed for result in menu.values())
    return {"actual_scores": actual_scores, "max_independent_score_error": max_error,
            "scores_checked": len(scores) * len(models), "at_least_actual": tail,
            "selections": {mask: draw for mask, (_, draw) in best.items()}}


def main():
    utc, t0, c0 = run.utc(), perf_counter(), process_time()
    receipt = json.loads((run.RESULTS / "trial.json").read_text(encoding="utf-8"))
    assert run.pin(run.BULK / "all_outputs.jsonl") == receipt["bulk"]
    geometry, chart = run.supplied_eye()
    assert all(no_doubles(values[1:]) for _, values, _, _ in geometry.values())
    wheels, source = run.wheel_bank(), replay.source(run.SOURCE)
    ranks = {language: run.halves(language)[0] for language in ("EN", "FI")}
    tables = {language: run.likelihood_table(text) for language, text in ranks.items()}
    models = {language: string_model(text) for language, text in ranks.items()}
    main_audit = audit_scores(run.BULK / "all_outputs.jsonl", models)
    assert main_audit["at_least_actual"] == receipt["paired_menu_tail"]["at_least_actual"]
    assert main_audit["selections"] == {
        mask: row["draw"] for mask, row in receipt["selected_shuffles"].items()
    }
    target_histograms = {row["mask"]: {name: Counter(text) for name, text in row["text"].items()}
                         for row in receipt["actual"]}
    rng = random.Random(SEED)
    top = {}
    draws = []
    bulk_path = run.BULK / "slot_null_outputs.jsonl"
    with bulk_path.open("w", encoding="utf-8") as bulk:
        for draw in range(1, COUNT + 1):
            shuffled = {}
            attempts = {}
            moves = {}
            for name, panel in geometry.items():
                shuffled[name], attempts[name], moves[name] = shuffle_panel(panel, rng)
            assert sum(moves.values()) > 0
            packet = run.trial(shuffled, chart, wheels, source, tables, run.CANONICAL, draw, bulk)
            for report, texts in packet:
                mask = report["mask"]
                assert {name: Counter(text) for name, text in texts.items()} == target_histograms[mask]
                if mask not in top or report["best_score"] > top[mask]["best_score"]:
                    top[mask] = {**report, "text": texts}
            draws.append({"draw": draw, "attempts": attempts, "moves": moves,
                          "best_score": max(report["best_score"] for report, _ in packet)})
    null_audit = audit_scores(bulk_path, models, main_audit["actual_scores"])
    original_best = max(row["best_score"] for row in receipt["actual"])
    assert null_audit["at_least_actual"] == sum(row["best_score"] >= original_best for row in draws)
    assert null_audit["selections"] == {mask: row["draw"] for mask, row in top.items()}
    result = {
        "start_utc": utc, "end_utc": run.utc(),
        "wall_seconds": perf_counter() - t0, "cpu_seconds": process_time() - c0,
        "seed": SEED, "count": COUNT, "prefix": PREFIX, "cap_per_panel": ATTEMPT_CAP,
        "bulk": run.pin(bulk_path), "code": run.pin(Path(__file__).resolve()),
        "main_score_audit": main_audit, "slot_null_score_audit": null_audit,
        "replayed_bodies": COUNT * len(run.MASKS) * len(geometry),
        "replayed_raw_trigrams": COUNT * len(run.MASKS) * (sum(run.LENGTHS) + len(geometry)),
        "draws": draws, "selected": top,
    }
    run.write_json(run.RESULTS / "slot_null.json", result)
    print(json.dumps({key: result[key] for key in ("start_utc", "end_utc", "wall_seconds",
                                                   "replayed_bodies", "slot_null_score_audit")}))


if __name__ == "__main__":
    main()
