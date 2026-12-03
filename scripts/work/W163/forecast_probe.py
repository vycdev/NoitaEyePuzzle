"""Re-seal and score the original forecasts on the census's false uniques."""

import argparse
import hashlib
from pathlib import Path

from census import ARMS, calibration, calibration_frontier, make_contexts
from common import (
    BULK, HOLD, RESULTS, NOTE, SIZE, WIDTH, Budget, checked_load, codes, file_pin,
    load, model, oracle, rng, save, verified_menu,
)
from packets import context_pool, index_book
from replay import replay_forecasts
from solve import predictions, scan_trie, trie_for, unanimous


LIMIT = 120


def note_pin():
    note = NOTE.read_text(encoding="utf-8")
    fixed = note.split("### Follow-up 4 — Forecast on the actual false-unique controls\n", 1)[1]
    return hashlib.sha256(fixed.split("\n## Results\n", 1)[0].encode()).hexdigest()


def prepare(utc):
    budget = Budget(limit=LIMIT)
    primary = load(RESULTS / "primary.json")
    census = load(RESULTS / "census.json")
    selected = [(r["seed"], arm, r["arms"][arm]["widths"]["17"]["outside"].get("unique", 0))
                for r in census["records"] for arm in ARMS
                if r["arms"][arm]["widths"]["17"]["outside"].get("unique", 0)]
    assert all(r["arms"][arm]["widths"]["17"]["close"].get("unique", 0) ==
               r["arms"][arm]["widths"]["17"]["outside"].get("unique", 0)
               for r in census["records"] for arm in ARMS)
    outside = checked_load(BULK / "outside.json.gz", primary["freeze"]["outside"])
    close = [(head, origin) for head in census["near_prefixes"] for origin in outside[head]]
    assert len(close) == 7
    verse, locations, _ = index_book()
    choices = list(context_pool(locations, len(verse)))
    tree = model.Verse("FI30")
    tree.text = verse[:next(offset for runo, _, _, offset in locations if runo == 9) - 1]
    menu = verified_menu("FI30")
    sheets, hidden = [], []
    for i, (seed, arm, n_unique) in enumerate(selected):
        budget.check()
        planted = rng(seed, "schedule").choice(menu)
        deck = list(range(SIZE))
        rng(seed, "deck").shuffle(deck)
        context = make_contexts(verse, tree, choices, seed)[arm]
        known, wires = calibration(context, deck, planted)
        targets, answers = [], []
        for head, origin in close:
            wire, _ = oracle.trace(codes(head + origin[3]), deck, planted)
            targets.append(wire[:WIDTH])
            answers.append({"prefix": head, "origin": origin[:2], "next_glyphs": wire[WIDTH:]})
        sheets.append({"id": i, "known": known, "wire": wires, "targets": targets})
        hidden.append({"id": i, "seed": seed, "arm": arm, "expected_unique": n_unique, "answers": answers})
    save(BULK / "forecast-probe-input.json.gz", sheets)
    save(BULK / "forecast-probe-answers.json.gz", hidden)
    save(BULK / "forecast-probe-prepared.json", {
        "utc": utc, "protocol": note_pin(), "code": file_pin(Path(__file__)),
        "primary": file_pin(RESULTS / "primary.json"), "census": file_pin(RESULTS / "census.json"),
        "sheets": file_pin(BULK / "forecast-probe-input.json.gz"),
        "answers": file_pin(BULK / "forecast-probe-answers.json.gz"), "cpu_seconds": budget.elapsed,
    })


def check_target(wire, bank, keys, trie, calibration_cribs, calibration_wire, frontier):
    by_trie = set()
    by_literal = set()
    forecasts = []
    possible = [set() for _ in range(HOLD)]
    for schedule, bindings in frontier:
        found, _ = scan_trie(trie, wire, schedule, bindings)
        tried_candidates = set(found[str(WIDTH)])
        by_trie.update(tried_candidates)
        for i, entry in enumerate(keys):
            opening = codes(entry)
            failure, fitted = oracle.scan([*calibration_cribs, opening], [*calibration_wire, wire], schedule, SIZE)
            assert (failure is None) == (i in tried_candidates)
            if failure:
                continue
            by_literal.add(i)
            forecast_texts = sorted({origin[3] for origin in bank[entry]})
            forecasts.extend(predictions(entry, forecast_texts, wire, schedule, bindings))
            replay_forecasts(opening, bank[entry], schedule, fitted, possible)
    assert by_trie == by_literal
    consensus = unanimous(forecasts)
    assert consensus == [next(iter(options)) if len(options) == 1 else None for options in possible]
    return {"entries": [keys[i] for i in sorted(by_trie)], "forecast": consensus}


def scan(utc):
    prepared = load(BULK / "forecast-probe-prepared.json")
    assert prepared["protocol"] == note_pin() and prepared["code"] == file_pin(Path(__file__))
    budget = Budget(limit=LIMIT, used=prepared["cpu_seconds"])
    primary = checked_load(RESULTS / "primary.json", prepared["primary"])
    bank = checked_load(BULK / "bank.json.gz", primary["freeze"]["bank"])
    sheets = checked_load(BULK / "forecast-probe-input.json.gz", prepared["sheets"])
    keys = sorted(bank)
    trie = trie_for(keys)
    menu = verified_menu("FI30")
    rows = []
    for sheet in sheets:
        try:
            budget.check()
            known, wire = sheet["known"], sheet["wire"]
            calibrated = calibration_frontier(known, wire, menu, budget)
            results = [check_target(target, bank, keys, trie, known, wire, calibrated) for target in sheet["targets"]]
            budget.check()
        except TimeoutError:
            break
        rows.append({"id": sheet["id"], "targets": results})
    save(BULK / "forecast-probe-sealed.json.gz", rows)
    save(BULK / "forecast-probe-scan.json", {
        "utc": utc, "outputs": file_pin(BULK / "forecast-probe-sealed.json.gz"),
        "prepare": file_pin(BULK / "forecast-probe-prepared.json"), "scan_cpu_seconds": budget.elapsed,
        "unknown_sheets": len(sheets) - len(rows),
    })


def score(utc):
    scanned = load(BULK / "forecast-probe-scan.json")
    prepared = checked_load(BULK / "forecast-probe-prepared.json", scanned["prepare"])
    used = scanned["scan_cpu_seconds"] + prepared["cpu_seconds"]
    budget = Budget(limit=LIMIT, used=used)
    scored = checked_load(BULK / "forecast-probe-sealed.json.gz", scanned["outputs"])
    answers = checked_load(BULK / "forecast-probe-answers.json.gz", prepared["answers"])
    false_uniques = []
    for sheet, answer in zip(scored, answers):
        assert sheet["id"] == answer["id"]
        assert len(sheet["targets"]) == len(answer["answers"]) == 7
        assert sum(len(row["entries"]) == 1 for row in sheet["targets"]) == answer["expected_unique"]
        for revealed, hidden in zip(sheet["targets"], answer["answers"]):
            if len(revealed["entries"]) == 1:
                forecast = revealed["forecast"]
                actual = hidden["next_glyphs"]
                assert hidden["prefix"] not in revealed["entries"]
                false_uniques.append({"seed": answer["seed"], "arm": answer["arm"], **revealed, **hidden,
                                      "concrete": sum(x is not None for x in forecast),
                                      "errors": sum(x is not None and x != y for x, y in zip(forecast, actual))})
    save(RESULTS / "forecast_probe.json", {
        "utc": utc, "cpu_seconds": used + budget.elapsed, "scored_controls": len(scored) * 7,
        "false_unique_cases": false_uniques, "scanned": scanned, "prepared": prepared,
        "passes": {n: sum(row["concrete"] >= n and row["errors"] == 0 for row in false_uniques) for n in (1, 4, 8)},
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "scan", "score"))
    parser.add_argument("--utc", required=True)
    stage = parser.parse_args()
    {"prepare": prepare, "scan": scan, "score": score}[stage.stage](stage.utc)
