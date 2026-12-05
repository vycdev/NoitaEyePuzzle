"""Fit supplied-order corpus-window charts on six panels and predict three."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from random import Random
from time import perf_counter, process_time

import dual395


DRIVER = dual395.DRIVER
BULK, RESULTS, NOTE = dual395.BULK, dual395.RESULTS, dual395.NOTE
CAP = 10.0
PREFIX = 24


class Capped(RuntimeError):
    pass


def remaining(deadline):
    if process_time() >= deadline:
        raise Capped("CPU limit")


def differences(ranks, period, alphabet):
    return bytes((tail - head) % alphabet for head, tail in zip(ranks, ranks[period:]))


def positions(data, pattern):
    offset = data.find(pattern)
    while offset >= 0:
        yield offset
        offset = data.find(pattern, offset + 1)


class Book:
    def __init__(self, normalized, period, width):
        self.runes = [bytes(row) for row in normalized]
        self.derived = {"ranks": self.runes,
                        "deltas": [differences(rune, period, width) for rune in self.runes]}
        self.indices = {kind: [self.index(row) for row in rows] for kind, rows in self.derived.items()}

    @staticmethod
    def index(row):
        by_symbol = defaultdict(list)
        for i, rank in enumerate(row):
            by_symbol[rank].append(i)
        return by_symbol

    def matches(self, kind, pattern, body_length, first, deadline):
        """Return full-window coordinates from two complete occurrence searches."""
        assert pattern
        candidates = []
        for r, (data, index, full) in enumerate(zip(self.derived[kind], self.indices[kind], self.runes)):
            remaining(deadline)
            high = len(full) - body_length
            fast = [p for p in positions(data, pattern) if 0 <= p - first <= high]
            rare = min(range(len(pattern)), key=lambda j: len(index.get(pattern[j], ())))
            audit = []
            for hit in index.get(pattern[rare], ()):
                p = hit - rare
                if 0 <= p - first <= high and p + len(pattern) <= len(data):
                    if all(data[p + j] == symbol for j, symbol in enumerate(pattern)):
                        audit.append(p)
            assert fast == audit
            candidates.extend((r, p - first) for p in fast)
        return candidates


def chart_type(shifts):
    counts = set(Counter(shifts).values())
    return "paired" if counts == {2} else "distinct" if counts == {1} else None


def emit(deck, chart, source, start):
    return [66, *(deck[(rank + chart[(j + start) % len(chart)]) % len(deck)] for j, rank in enumerate(source))]


def legal(wire):
    return all(x != y for x, y in zip(wire, wire[1:]))


def train_panel(book, deck, suffix, first, full, start_menu, period, deadline):
    inv = {glyph: rank for rank, glyph in enumerate(deck)}
    ranks = [inv[g] for g in suffix]
    query = differences(ranks, period, len(deck))
    found = defaultdict(list)
    for r, lo in book.matches("deltas", query, full - 1, first - 1, deadline):
        source = book.runes[r][lo:lo + full - 1]
        for start in start_menu:
            shifts = [None] * period
            for j in range(period):
                position = first - 1 + j
                shifts[(position + start) % period] = (ranks[j] - source[position]) % len(deck)
            if chart_type(shifts):
                wire = emit(deck, shifts, source, start)
                assert wire[first:] == suffix
                if legal(wire):
                    found[tuple(shifts)].append([r + 1, lo, start])
    return found


def train_packet(book, deck, panels, lengths, period, offset, deadline):
    candidates = {}
    seen = []
    for i, (row, full) in enumerate(zip(panels, lengths)):
        menu = (0,) if i == 0 else (0, offset)
        panel = train_panel(book, deck, row, PREFIX, full, menu, period, deadline)
        seen.append(len(panel))
        if i == 0:
            candidates = {key: [windows] for key, windows in panel.items()}
        else:
            candidates = {key: (*prior, panel[key]) for key, prior in candidates.items() if key in panel}
    return [{"shifts": key, "type": chart_type(key), "train": candidates[key]} for key in sorted(candidates)], seen


def register_panel(book, deck, chart, prefix, full, start_menu, deadline):
    inverse = {glyph: i for i, glyph in enumerate(deck)}
    certified = []
    cut = PREFIX + (full - PREFIX) // 2
    for start in start_menu:
        ranks = bytes((inverse[glyph] - chart[(PREFIX - 1 + start + j) % len(chart)]) % len(deck)
                      for j, glyph in enumerate(prefix))
        for r, lo in book.matches("ranks", ranks, full - 1, PREFIX - 1, deadline):
            source = book.runes[r][lo:lo + full - 1]
            wire = emit(deck, chart, source, start)
            assert wire[PREFIX:PREFIX + len(prefix)] == prefix
            if legal(wire):
                certified.append({"start": start, "window": [r + 1, lo], "suffix": wire[cut:]})
    return certified


def books(drivers):
    rules, replay = drivers["protocol"], drivers["replay"]
    output = {}
    for lang, read in (("EN", rules.english_runes), ("FI", rules.finnish_runes)):
        source = read()
        assert source == replay.independent_books(lang)
        output[lang] = Book(source, rules.PHASES, rules.LABELS)
    return output


def tiny():
    stream = Random("W395|source|tiny")
    deck = [2, 3, 6, 0, 1, 5, 4]
    paired, distinct, increments = [0, 0, 3, 3], [0, 1, 3, 4], [0, 1, 0, 1]
    source, edited = [], []
    for i in range(58):
        phase = i % 4
        options = [rank for rank in range(4) if not source or (
            rank != source[-1] and rank + increments[phase] != edited[-1]
            and (rank + distinct[phase]) % len(deck) != (source[-1] + distinct[(i - 1) % 4]) % len(deck))]
        plain = stream.choice(options)
        source.append(plain)
        edited.append(plain + increments[phase])
    genuine = emit(deck, distinct, source, 0)
    assert genuine == emit(deck, paired, edited, 0)
    windows = train_panel(Book([source, edited], 4, 7), deck, genuine[PREFIX:], PREFIX, len(genuine), (0,), 4, process_time() + CAP)
    assert set(windows) == {tuple(paired), tuple(distinct)}
    assert set(train_panel(Book([source], 4, 7), deck, genuine[PREFIX:], PREFIX, len(genuine), (0,), 4,
                           process_time() + CAP)) == {tuple(distinct)}
    return {"genuine_dual_source_windows": 2, "wrong_chart_excluded_when_source_omitted": True}


def prepare(drivers):
    rules = drivers["protocol"]
    content = NOTE.read_text(encoding="utf-8").split("### Follow-up G", 1)[1].split("\n### ", 1)[0].split("\n## ", 1)[0]
    audit_path = RESULTS / "audit.json"
    rules.store(RESULTS / "source_freeze.json", {"utc": DRIVER["stamp"](), "protocol": "### Follow-up G" + content,
                "code_sha256": rules.sha(Path(__file__)), "dual_audit_sha256": rules.sha(audit_path),
                "cpu_cap": CAP, "source_runes_per_edition": 50})
    generation = rules.read(RESULTS / "generation.json")["sha256"]
    wire_input = BULK / "filter_inputs.json"
    assert rules.sha(wire_input) == generation[wire_input.name]
    inputs = []
    for row in rules.read(wire_input):
        language = {26: "EN", 28: "FI"}[row["alphabet"]]
        inputs.append({"id": row["id"], "edition": language, "deck": row["deck"]})
    path = BULK / "source_supplied.json"
    rules.store(path, inputs)
    rules.store(RESULTS / "source_input_seal.json", {"supplied_sha256": rules.sha(path),
               "training_sha256": generation["transfer_training.json"],
               "registration_sha256": generation["transfer_registration.json"],
               "holdout_sha256": generation["transfer_holdout.json"], "tickets": len(inputs)})


def verify_freeze(rules):
    frozen = rules.read(RESULTS / "source_freeze.json")
    assert rules.sha(Path(__file__)) == frozen["code_sha256"]
    assert rules.sha(RESULTS / "audit.json") == frozen["dual_audit_sha256"]
    main = dual395.ROOT_RESULTS / "freeze.json"
    for path, digest in rules.read(main)["inputs"].items():
        assert rules.sha(DRIVER["ROOT"] / path) == digest


def load_supplied(rules):
    path = BULK / "source_supplied.json"
    expected = rules.read(RESULTS / "source_input_seal.json")
    assert rules.sha(path) == expected["supplied_sha256"]
    rows = {row["id"]: row for row in rules.read(path)}
    assert len(rows) == expected["tickets"]
    return rows


def stage_input(rules, kind):
    path = BULK / f"transfer_{kind}.json"
    seal = rules.read(RESULTS / "source_input_seal.json")
    assert rules.sha(path) == seal[f"{kind}_sha256"]
    return {row["id"]: row["panels"] for row in rules.read(path)}


def fit_stage(drivers):
    began = perf_counter()
    rules = drivers["protocol"]
    verify_freeze(rules)
    library = books(drivers)
    preflight = tiny()
    provided = load_supplied(rules)
    training = stage_input(rules, "training")
    assert provided.keys() == training.keys()
    choices = {}
    for token, inputs in provided.items():
        started = process_time()
        try:
            found, counts = train_packet(library[inputs["edition"]], inputs["deck"], training[token], rules.LENGTHS[:6],
                                         rules.PHASES, rules.OFFSET, started + CAP)
            choice = {"status": "complete", "charts": found, "chart_candidates_by_panel": counts}
        except Capped:
            choice = {"status": "cap"}
        choice["cpu_seconds"] = process_time() - started
        choices[token] = choice
    data = BULK / "source_fit.json"
    rules.store(data, choices)
    rules.store(RESULTS / "source_fit_seal.json", {"sha256": rules.sha(data), "tiny": preflight,
                "wall_seconds": perf_counter() - began})


def register_stage(drivers):
    began = perf_counter()
    rules = drivers["protocol"]
    verify_freeze(rules)
    library = books(drivers)
    provided = load_supplied(rules)
    registration = stage_input(rules, "registration")
    assert registration.keys() == provided.keys()
    fit = BULK / "source_fit.json"
    assert rules.sha(fit) == rules.read(RESULTS / "source_fit_seal.json")["sha256"]
    choices = rules.read(fit)
    outcomes = {}
    for token, state in choices.items():
        if state["status"] != "complete":
            outcomes[token] = {"status": state["status"]}
            continue
        started = process_time()
        deadline = started + CAP - state["cpu_seconds"]
        rows = []
        try:
            for candidate in state["charts"]:
                offers = [register_panel(library[provided[token]["edition"]], provided[token]["deck"], candidate["shifts"],
                                         guide[:24], length, (0, rules.OFFSET), deadline)
                          for guide, length in zip(registration[token], rules.LENGTHS[6:])]
                rows.append({"chart": candidate["shifts"], "type": candidate["type"], "candidates": offers})
            state = {"status": "complete", "charts": rows}
        except Capped:
            state = {"status": "cap"}
        state["cpu_seconds"] = process_time() - started
        outcomes[token] = state
    data = BULK / "source_predictions.json"
    rules.store(data, outcomes)
    rules.store(RESULTS / "source_prediction_seal.json", {"sha256": rules.sha(data), "fit_sha256": rules.sha(fit),
                "wall_seconds": perf_counter() - began})


def independent_emit(replay, deck, chart, source, start):
    rows = replay.deck_rows(chart, deck)
    wire = [66]
    for i, plain in enumerate(source):
        read = rows[(i + start) % len(chart)]
        glyph = read[plain]
        assert read.index(glyph) == plain
        wire.append(glyph)
    assert legal(wire)
    return wire


def audit(drivers):
    began = perf_counter()
    rules, replay = drivers["protocol"], drivers["replay"]
    verify_freeze(rules)
    library = books(drivers)
    known = load_supplied(rules)
    training = stage_input(rules, "training")
    register = stage_input(rules, "registration")
    test = stage_input(rules, "holdout")
    fit = BULK / "source_fit.json"
    predictions = BULK / "source_predictions.json"
    hashes = rules.read(RESULTS / "source_prediction_seal.json")
    assert rules.sha(fit) == hashes["fit_sha256"] and rules.sha(predictions) == hashes["sha256"]
    fitted, chosen = rules.read(fit), rules.read(predictions)
    metadata = BULK / "evaluation.json"
    assert rules.sha(metadata) == rules.read(RESULTS / "generation.json")["sha256"][metadata.name]
    reports = []
    for case in rules.read(metadata):
        lang, index = case["language"], case["index"]
        row = {"language": lang, "index": index, "status": case["status"]}
        reports.append(row)
        if case["status"] != "complete":
            continue
        for arm in dual395.ARMS:
            token = rules.ticket(dual395.NAMESPACE, lang, index, arm)
            state, prediction = fitted[token], chosen[token]
            row[arm] = {"status": prediction["status"]}
            if prediction["status"] != "complete":
                continue
            assert state["status"] == "complete"
            original = case["shifts"]["paired" if arm == "paired" else "neighbor"]
            deck = known[token]["deck"]
            for candidate in state["charts"]:
                for i, (windows, full) in enumerate(zip(candidate["train"], rules.LENGTHS)):
                    for r, lo, start in windows:
                        section = library[lang].runes[r - 1][lo:lo + full - 1]
                        assert len(section) == full - 1
                        wire = independent_emit(replay, deck, candidate["shifts"], section, start)
                        assert wire[PREFIX:] == training[token][i]
            choices = [set() for _ in rules.LENGTHS[6:]]
            registered = 0
            for candidate in prediction["charts"]:
                ways = candidate["candidates"]
                if all(ways):
                    registered += 1
                for i, (options, full) in enumerate(zip(ways, rules.LENGTHS[6:])):
                    for option in options:
                        r, lo = option["window"]
                        source = library[lang].runes[r - 1][lo:lo + full - 1]
                        assert len(source) == full - 1
                        wire = independent_emit(replay, deck, candidate["chart"], source, option["start"])
                        assert wire[PREFIX:PREFIX + 24] == register[token][i][:24]
                        assert wire[rules.cut(full):] == option["suffix"]
                        if all(ways):
                            choices[i].add(tuple(option["suffix"]))
            types = sorted({candidate["type"] for candidate in state["charts"]})
            correct_full = [candidates == {tuple(actual)} for candidates, actual in zip(choices, test[token])]
            row[arm].update(types=types, fitted_charts=len(state["charts"]), registered_charts=registered,
                            exact_key=len(state["charts"]) == 1 and state["charts"][0]["shifts"] == original,
                            distinct_holdout_choices=list(map(len, choices)), exact_unique_predictions=correct_full,
                            qualifies=types == ["paired" if arm == "paired" else "distinct"] and all(correct_full))
    summary = {}
    for lang in ("EN", "FI"):
        arms = {}
        batch = [row for row in reports if row["language"] == lang]
        assert len(batch) == dual395.NUMBER
        for arm in dual395.ARMS:
            results = [r[arm] for r in batch if r.get(arm, {}).get("status") == "complete"]
            good = sum(r["qualifies"] for r in results)
            arms[arm] = {"complete": len(results), "qualified": good, "both_chart_types": sum(len(r["types"]) == 2 for r in results),
                         "unique_planted_charts": sum(r["exact_key"] for r in results),
                         "exact_unique_predictions": sum(sum(r["exact_unique_predictions"]) for r in results),
                         "maximum_test_predictions_multiplicity": max((max(r["distinct_holdout_choices"]) for r in results), default=0),
                         "passes": good >= 10}
        summary[lang] = arms
    rules.store(RESULTS / "source_audit.json", {"summary": summary, "cases": reports, "wall_seconds": perf_counter() - began})
    print(summary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "fit", "register", "audit"))
    stage = parser.parse_args().stage
    drivers = DRIVER["load_modules"](BULK, RESULTS)
    {"prepare": prepare, "fit": fit_stage, "register": register_stage, "audit": audit}[stage](drivers)


if __name__ == "__main__":
    main()
