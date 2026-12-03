"""Generate and grade W082's supplied-letter boundary-switch packets."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import random
import re


ROOT = Path(__file__).resolve().parents[3]
BOOK = ROOT / "data/reference_texts/kalevala_english_pg5186.txt"
BULK = ROOT / "generated/work_W082"
RESULTS = ROOT / "results/work/W082"
BOOK_SHA = "e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017"
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
MARKER = 82
WIDTH = 40
BOUNDARIES = tuple(range(8, 31, 2))
SEEDS = range(82001, 82009)
LAWS = {"one": 1, "four": 4, "persistent": WIDTH}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, sort_keys=True, indent=2) + "\n", encoding="utf-8")


def verse():
    if sha(BOOK) != BOOK_SHA:
        raise ValueError("unexpected PG5186 bytes")
    lines = BOOK.read_text(encoding="utf-8-sig").splitlines()
    start = lines.index("RUNE IV.")
    if lines[start + 1] != "THE FATE OF AINO.":
        raise ValueError("unexpected Rune IV title")
    stop = lines.index("RUNE V.", start)
    return "".join(re.findall(r"[A-Za-z]", "\n".join(lines[start + 2:stop]))).upper()


def disjoint_starts(rng, length, count):
    compressed = sorted(rng.sample(range(length - (WIDTH - 1) * count), count))
    starts = [start + rank * (WIDTH - 1) for rank, start in enumerate(compressed)]
    rng.shuffle(starts)
    return starts


def draw(source, seed, count, chart_glyphs=tuple(range(MARKER))):
    rng = random.Random(seed)
    starts = disjoint_starts(rng, len(source), count)
    charts = [dict(zip(LETTERS, rng.sample(chart_glyphs, len(LETTERS)))) for _ in range(2)]
    examples = []
    for start in starts:
        boundary = rng.choice(BOUNDARIES)
        interior = rng.randrange(1, boundary, 2)
        examples.append({"start": start, "boundary": boundary, "interior": interior})
    return charts, examples


def encode(text, charts, boundary, interior, duration):
    data = [charts[boundary <= pos < boundary + duration][letter] for pos, letter in enumerate(text)]
    data[interior] = MARKER
    data.insert(boundary, MARKER)
    return data


def expose(text, recipe, printed, train):
    interior = recipe["interior"]
    return {
        "plain": text[:interior] + "?" + text[interior + 1:],
        "printed": printed if train else [glyph if glyph == MARKER else None for glyph in printed],
    }


def parse(record):
    """Consume two data cells per ordinary unit, skipping a standalone marker."""
    data = []
    boundary = None
    interior = None
    for glyph in record["printed"]:
        if glyph == MARKER:
            if len(data) % 2 == 0:
                if boundary is not None:
                    raise ValueError("more than one standalone marker")
                boundary = len(data)
                continue
            if interior is not None:
                raise ValueError("more than one interior marker")
            interior = len(data)
        data.append(glyph)
    if len(data) != WIDTH or boundary not in BOUNDARIES or interior is None or interior >= boundary:
        raise ValueError("bad boundary/interior placement")
    if len(record["plain"]) != WIDTH or record["plain"].count("?") != 1:
        raise ValueError("bad supplied plaintext")
    if record["plain"][interior] != "?":
        raise ValueError("interior letter was not masked")
    return data, boundary, interior


def fit(records, duration):
    charts = [{}, {}]
    inverse = [{}, {}]
    consistent = True
    for record in records:
        data, boundary, interior = parse(record)
        for pos, (letter, glyph) in enumerate(zip(record["plain"], data)):
            if pos == interior:
                continue
            state = boundary <= pos < boundary + duration
            if charts[state].get(letter, glyph) != glyph or inverse[state].get(glyph, letter) != letter:
                consistent = False
            charts[state][letter] = glyph
            inverse[state][glyph] = letter
    return charts if consistent else None


def predict(record, charts, duration):
    _, boundary, _ = parse(record)
    if charts is None:
        return [None] * WIDTH
    return [charts[boundary <= pos < boundary + duration].get(letter) for pos, letter in enumerate(record["plain"])]


def generate():
    source = verse()
    packets = []
    answers = []
    for seed in SEEDS:
        charts, examples = draw(source, seed, 12)
        for planted, duration in LAWS.items():
            packet_id = f"{seed}-{list(LAWS).index(planted)}"
            records = []
            encoded = []
            for idx, recipe in enumerate(examples):
                start = recipe["start"]
                excerpt = source[start:start + WIDTH]
                printed = encode(excerpt, charts, recipe["boundary"], recipe["interior"], duration)
                records.append(expose(excerpt, recipe, printed, idx < 6))
                encoded.append(printed)
            packets.append({"id": packet_id, "train": records[:6], "withheld": records[6:]})
            answers.append({
                "id": packet_id, "seed": seed, "law": planted, "charts": charts,
                "recipes": examples, "encoded": encoded,
            })
    write(BULK / "main_inputs.json", packets)
    write(BULK / "main_answers.json", answers)


def select():
    outputs = []
    for packet in read(BULK / "main_inputs.json"):
        models = {}
        for name, duration in LAWS.items():
            charts = fit(packet["train"], duration)
            models[name] = {
                "charts": charts,
                "predictions": [predict(record, charts, duration) for record in packet["withheld"]],
            }
        outputs.append({"id": packet["id"], "models": models})
    path = BULK / "main_predictions.json"
    write(path, outputs)
    print(sha(path), flush=True)


def grade_preds(printed, predictions):
    data, boundary, interior = parse(printed)
    statuses = []
    for given, actual in zip(predictions, data):
        if given is None:
            statuses.append("missing")
        elif given == actual:
            statuses.append("correct")
        else:
            statuses.append("wrong")
    return {
        "after_boundary": statuses[boundary:boundary + 5],
        "after_interior": statuses[interior + 1:min(boundary, interior + 5)],
    }


def tally(examples, consistent):
    if not consistent:
        return {"fit": False, "hits": 0, "boundary_outcomes": {"inconsistent": len(examples)}}
    boundary_counts = Counter()
    window_counts = Counter()
    interior_counts = Counter()
    for row in examples:
        window = row["after_boundary"]
        if "wrong" in window:
            window_counts["wrong"] += 1
        elif "missing" in window:
            window_counts["coverage_only"] += 1
        else:
            window_counts["hit"] += 1
        boundary_counts.update(window)
        interior_counts.update(row["after_interior"])
    return {
        "fit": True, "hits": window_counts["hit"], "boundary_outcomes": dict(window_counts),
        "boundary_cells": dict(boundary_counts), "interior_cells": dict(interior_counts),
    }


def score(seal):
    path = BULK / "main_predictions.json"
    if sha(path) != seal:
        raise ValueError("predictions differ from the sealed digest")
    scores = []
    for packet, predicted, answer in zip(
        read(BULK / "main_inputs.json"), read(path), read(BULK / "main_answers.json"),
    ):
        if not packet["id"] == predicted["id"] == answer["id"]:
            raise ValueError("packet IDs disagree")
        models = {}
        for model, result in predicted["models"].items():
            grades = [
                grade_preds({"plain": record["plain"], "printed": printed}, pred)
                for record, printed, pred in zip(packet["withheld"], answer["encoded"][6:], result["predictions"])
            ]
            models[model] = tally(grades, result["charts"] is not None)
        scores.append({"seed": answer["seed"], "planted": answer["law"], "models": models})

    matrix = {}
    for planted in LAWS:
        matrix[planted] = {}
        for model in LAWS:
            rows = [row["models"][model] for row in scores if row["planted"] == planted]
            counts = {key: Counter() for key in ("boundary_outcomes", "boundary_cells", "interior_cells")}
            for row in rows:
                for key in counts:
                    counts[key].update(row.get(key, {}))
            matrix[planted][model] = {
                "consistent_packets": sum(row["fit"] for row in rows),
                "qualifying_packets": sum(row["hits"] >= 4 for row in rows),
                "withheld_hits": sum(row["hits"] for row in rows),
                **{key: dict(total) for key, total in counts.items()},
            }
    qualifying = {law: matrix[law]["four"]["qualifying_packets"] for law in LAWS}
    qualified = qualifying["four"] >= 6 and qualifying["one"] <= 1 and qualifying["persistent"] <= 1
    files = [BULK / name for name in ("main_inputs.json", "main_answers.json", "main_predictions.json")]
    write(RESULTS / "main.json", {
        "book_sha256": BOOK_SHA, "normalized_verse_letters": len(verse()),
        "four_cell_qualified": qualified, "four_fit_qualifying_packets": qualifying,
        "matrix": matrix, "packets": scores,
        "bulk": {p.name: {"bytes": p.stat().st_size, "sha256": sha(p)} for p in files},
        "recipe": [
            "python3 -B scripts/work/W082/screen.py generate",
            "python3 -B scripts/work/W082/screen.py select",
            f"python3 -B scripts/work/W082/screen.py score --seal {seal}",
        ],
    })
    print({"four_fit_qualifying_packets": qualifying, "four_cell_qualified": qualified})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "select", "score"))
    parser.add_argument("--seal")
    args = parser.parse_args()
    if args.stage == "generate":
        generate()
    elif args.stage == "select":
        select()
    else:
        score(args.seal)
