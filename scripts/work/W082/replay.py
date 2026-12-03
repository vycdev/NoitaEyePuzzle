"""Independently verify W082 seeds' geometry, charts, predictions and decision."""

from collections import Counter
import hashlib
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[3]
BULK = ROOT / "generated/work_W082"
RESULTS = ROOT / "results/work/W082"
DURATIONS = {"one": 1, "four": 4, "persistent": 40}


def load(path):
    return json.loads(path.read_bytes())


def read_source():
    book = (ROOT / "data/reference_texts/kalevala_english_pg5186.txt").read_bytes()
    section = re.search(rb"\r?\nRUNE IV\.\r?\nTHE FATE OF AINO\.([\s\S]+?)\r?\nRUNE V\.\r?\n", book)
    assert section is not None
    return re.sub(rb"[^a-zA-Z]", b"", section.group(1)).upper().decode(), hashlib.sha256(book).hexdigest()


def geometry(record):
    glyphs = record["printed"]
    marker_positions = [index for index, value in enumerate(glyphs) if value == 82]
    assert len(glyphs) == 41 and len(marker_positions) == 2
    interior, boundary = marker_positions
    assert interior % 2 == 1 and 8 <= boundary <= 30 and boundary % 2 == 0
    assert len(record["plain"]) == 40 and record["plain"].count("?") == 1
    assert record["plain"].index("?") == interior
    return interior, boundary


def alignment(record):
    interior, boundary = geometry(record)
    glyphs = record["printed"]
    return glyphs[:boundary] + glyphs[boundary + 1:], interior, boundary


def lengths(record, duration):
    _, boundary = geometry(record)
    return boundary, min(40, boundary + duration)


def relation_fit(records, duration):
    observations = [set(), set()]
    for record in records:
        aligned, interior, _ = alignment(record)
        first, stop = lengths(record, duration)
        pair = list(zip(record["plain"], aligned))
        observations[0].update(pair[:interior] + pair[interior + 1:first] + pair[stop:])
        observations[1].update(pair[first:stop])
    for relation in observations:
        if len(relation) != len({letter for letter, _ in relation}):
            return None
        if len(relation) != len({glyph for _, glyph in relation}):
            return None
    return [dict(relation) for relation in observations]


def replay_prediction(record, duration, charts):
    if charts is None:
        return [None for _ in record["plain"]]
    first, end = lengths(record, duration)
    text = record["plain"]
    return [charts[0].get(x) for x in text[:first]] + [
        charts[1].get(x) for x in text[first:end]
    ] + [charts[0].get(x) for x in text[end:]]


def replay_cipher(text, charts, interior, boundary, duration):
    start = [charts[0][letter] for letter in text[:boundary]]
    start[interior] = 82
    suffix = text[boundary:]
    changed = [charts[1][letter] for letter in suffix[:duration]]
    ordinary = [charts[0][letter] for letter in suffix[duration:]]
    return start + [82] + changed + ordinary


def status(prediction, observed):
    if prediction == observed:
        return "correct"
    return "missing" if prediction is None else "wrong"


def window_grading(rows, predicted, actual_rows, charts):
    if charts is None:
        return {"fit": False, "hits": 0, "boundary_outcomes": {"inconsistent": 6}}
    boundary_cells, windows, interior_cells = Counter(), Counter(), Counter()
    for record, predictions, actual in zip(rows, predicted, actual_rows):
        interior, boundary = geometry(record)
        window = [status(predictions[x], actual[x + 1]) for x in range(boundary, boundary + 5)]
        boundary_cells.update(window)
        if set(window) == {"correct"}:
            windows["hit"] += 1
        elif "wrong" in window:
            windows["wrong"] += 1
        else:
            windows["coverage_only"] += 1
        interior_cells.update(
            status(predictions[x], actual[x]) for x in range(interior + 1, min(boundary, interior + 5))
        )
    return {
        "fit": True, "hits": windows["hit"], "boundary_cells": dict(boundary_cells),
        "boundary_outcomes": dict(windows), "interior_cells": dict(interior_cells),
    }


def run():
    source, source_sha = read_source()
    receipts = load(RESULTS / "main.json")
    assert receipts["book_sha256"] == source_sha
    assert receipts["normalized_verse_letters"] == len(source)
    for filename, manifest in receipts["bulk"].items():
        content = (BULK / filename).read_bytes()
        assert manifest == {"bytes": len(content), "sha256": hashlib.sha256(content).hexdigest()}
    inputs = load(BULK / "main_inputs.json")
    answers = load(BULK / "main_answers.json")
    predictions = load(BULK / "main_predictions.json")
    assert len(inputs) == len(answers) == len(predictions) == len(receipts["packets"]) == 24
    by_seed = {}
    counters = Counter()
    for packet, answer, forecast, score in zip(inputs, answers, predictions, receipts["packets"]):
        assert packet["id"] == answer["id"] == forecast["id"]
        assert len(packet["train"]) == len(packet["withheld"]) == 6
        seed, law = answer["seed"], answer["law"]
        assert seed == score["seed"] and law == score["planted"]
        recipe = answer["recipes"]
        chart_pair = answer["charts"]
        starts = sorted(r["start"] for r in recipe)
        assert len(starts) == 12 and len(chart_pair) == 2
        assert all(y - x >= 40 for x, y in zip(starts, starts[1:]))
        assert starts[0] >= 0 and starts[-1] + 40 <= len(source)
        assert by_seed.setdefault(seed, (recipe, chart_pair)) == (recipe, chart_pair)
        for chart in chart_pair:
            assert sorted(chart) == list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
            assert len(set(chart.values())) == 26 and all(0 <= v < 82 for v in chart.values())
        for index, record in enumerate(packet["train"] + packet["withheld"]):
            interior, boundary = geometry(record)
            selected = recipe[index]
            assert (boundary, interior) == (selected["boundary"], selected["interior"])
            text = source[selected["start"]:selected["start"] + 40]
            assert all(a == b for a, b in zip(text, record["plain"]) if b != "?")
            glyphs = replay_cipher(text, chart_pair, interior, boundary, DURATIONS[law])
            assert glyphs == answer["encoded"][index]
            if index < 6:
                assert glyphs == record["printed"]
            else:
                assert [82 if value == 82 else None for value in glyphs] == record["printed"]
            counters["physical_glyphs"] += len(glyphs)
            counters["marker_positions"] += 2
            counters["masked_letters"] += 1

        for model, duration in DURATIONS.items():
            independent = relation_fit(packet["train"], duration)
            selected = forecast["models"][model]
            assert independent == selected["charts"]
            assert len(selected["predictions"]) == 6
            for record, pred in zip(packet["withheld"], selected["predictions"]):
                assert replay_prediction(record, duration, independent) == pred
                counters["aligned_prediction_cells"] += len(pred)
            recount = window_grading(
                packet["withheld"], selected["predictions"], answer["encoded"][6:], independent,
            )
            assert recount == score["models"][model]
            counters["fits"] += 1
    assert set(by_seed) == set(range(82001, 82009))
    qualifying = {
        law: sum(row["models"]["four"]["hits"] >= 4 for row in receipts["packets"] if row["planted"] == law)
        for law in DURATIONS
    }
    assert receipts["four_fit_qualifying_packets"] == qualifying
    rule = qualifying["four"] >= 6 and qualifying["one"] <= 1 and qualifying["persistent"] <= 1
    assert receipts["four_cell_qualified"] == rule
    audit = {**counters, "qualifying": qualifying, "qualified": rule}
    (RESULTS / "main_replay.json").write_text(json.dumps(audit, indent=2, sort_keys=True) + "\n")
    print(audit)


if __name__ == "__main__":
    run()
