"""Infer a synthetic marker that can also be emitted as an ordinary glyph."""

from collections import Counter
import random
from time import perf_counter

import screen


SEEDS = range(827001, 827129)
LAWS = {"none": 0, "one": 1, "four": 4, "persistent": 40}


def key(seed):
    rng = random.Random(seed ^ 0x82744)
    marker = rng.randrange(83)
    bank = [g for g in range(83) if g != marker]
    without_e = screen.LETTERS.replace("E", "")
    ordinary = [dict(zip(screen.LETTERS, rng.sample(bank, 26))), dict(zip(without_e, rng.sample(bank, 25)))]
    ordinary[1]["E"] = marker
    switched = dict(zip(screen.LETTERS, rng.sample(bank, 26)))
    return marker, ordinary + [switched]


def encode(text, charts, marker, boundary, duration):
    data = [charts[2 if boundary <= pos < boundary + duration else pos % 2][letter] for pos, letter in enumerate(text)]
    return data[:boundary] + [marker] + data[boundary:]


def parse(printed, marker, duration):
    data = []
    boundary = None
    for glyph in printed:
        pos = len(data)
        active = boundary is not None and boundary <= pos < boundary + duration
        if glyph == marker and pos % 2 == 0 and not active:
            if boundary is not None or pos not in screen.BOUNDARIES:
                return None
            boundary = pos
        else:
            data.append(glyph)
    if len(data) != 40 or boundary is None:
        return None
    return data, boundary


def independent_parse(printed, marker, duration):
    positions = [pos for pos, symbol in enumerate(printed) if symbol == marker]
    candidates = []
    for boundary in positions:
        if boundary not in screen.BOUNDARIES:
            continue
        later = [pos - int(pos > boundary) for pos in positions if pos != boundary]
        if any(pos % 2 == 0 and not 0 <= pos - boundary < duration for pos in later):
            continue
        candidates.append(boundary)
    assert len(candidates) <= 1
    if not candidates or len(printed) != 41:
        return None
    boundary = candidates[0]
    return printed[:boundary] + printed[boundary + 1:], boundary


def fit(records, marker, duration, work):
    charts, inverses, relations = [{} for _ in range(3)], [{} for _ in range(3)], [set() for _ in range(3)]
    okay = True
    for text, printed in records:
        parsed = parse(printed, marker, duration)
        assert parsed == independent_parse(printed, marker, duration)
        work["candidate_parse_checks"] += 1
        if parsed is None:
            return None
        data, boundary = parsed
        for pos, (letter, glyph) in enumerate(zip(text, data)):
            chart = 2 if boundary <= pos < boundary + duration else pos % 2
            if charts[chart].get(letter, glyph) != glyph or inverses[chart].get(glyph, letter) != letter:
                okay = False
            charts[chart][letter] = glyph
            inverses[chart][glyph] = letter
        pairs = list(zip(text, data))
        stop = min(40, boundary + duration)
        change = pairs[boundary:stop]
        relations[2].update(change)
        for parity in (0, 1):
            before = pairs[parity:boundary:2]
            first = stop + ((parity - stop) % 2)
            relations[parity].update(before + pairs[first::2])
        consistent = all(len(x) == len({a for a, _ in x}) == len({b for _, b in x}) for x in relations)
        assert consistent == okay
        if not okay:
            return None
    assert [dict(pairs) for pairs in relations] == charts
    return charts


def checked_plant(text, charts, marker, boundary, duration, work):
    printed = encode(text, charts, marker, boundary, duration)
    normal = [charts[parity][letter] for pos, letter in enumerate(text) for parity in (pos % 2,)]
    stop = min(40, boundary + duration)
    replayed = normal[:boundary] + [marker] + [charts[2][letter] for letter in text[boundary:stop]] + normal[stop:]
    assert printed == replayed
    physical_markers = [pos for pos, value in enumerate(printed) if value == marker]
    model_markers = [boundary] + [
        pos + int(pos >= boundary) for pos, letter in enumerate(text)
        if pos % 2 and letter == "E" and not boundary <= pos < stop
    ]
    assert sorted(model_markers) == physical_markers
    assert parse(printed, marker, duration) == independent_parse(printed, marker, duration)
    work.update({"physical_glyphs": len(printed), "natural_literal_markers": len(physical_markers) - 1})
    return printed


def verify_withheld(rows, candidate, work):
    marker, law, charts = candidate
    duration = LAWS[law]
    full_windows, literal_marks = 0, 0
    for text, printed in rows:
        skeleton = [marker if glyph == marker else None for glyph in printed]
        visible = parse(skeleton, marker, duration)
        assert visible == independent_parse(skeleton, marker, duration)
        if visible is None:
            continue
        _, boundary = visible
        full = parse(printed, marker, duration)
        assert full == independent_parse(printed, marker, duration)
        data, _ = full
        prediction = [charts[2 if boundary <= pos < boundary + duration else pos % 2].get(c) for pos, c in enumerate(text)]
        stop = min(40, boundary + duration)
        reference = [charts[pos % 2].get(letter) for pos, letter in enumerate(text)]
        reference[boundary:stop] = [charts[2].get(c) for c in text[boundary:stop]]
        assert prediction == reference
        hit = prediction[boundary:boundary + 5] == data[boundary:boundary + 5]
        assert hit == (reference[boundary:boundary + 5] == printed[boundary + 1:boundary + 6])
        full_windows += hit
        seen_literal = sum(
            pos % 2 and not boundary <= pos < stop and prediction[pos] == actual == marker
            for pos, actual in enumerate(data)
        )
        assert seen_literal == sum(
            value == marker and pos != boundary and (pos - (pos > boundary)) % 2 == 1
            and not boundary <= pos - (pos > boundary) < stop
            and reference[pos - (pos > boundary)] == marker for pos, value in enumerate(printed)
        )
        literal_marks += seen_literal
        work["replayed_prediction_positions"] += 40
    return full_windows, literal_marks


def run():
    started = perf_counter()
    source = screen.verse()
    totals = {law: Counter() for law in LAWS}
    work = Counter()
    for seed in SEEDS:
        _, recipes = screen.draw(source, seed, 30)
        marker, charts = key(seed)
        texts = [source[r["start"]:r["start"] + 40] for r in recipes]
        for planted, duration in LAWS.items():
            rows = [(text, checked_plant(text, charts, marker, recipe["boundary"], duration, work))
                    for text, recipe in zip(texts, recipes)]
            consistent = []
            for guess in range(83):
                for law, trial_duration in LAWS.items():
                    train = fit(rows[6:], guess, trial_duration, work)
                    work["fitted_settings"] += 1
                    if train is not None:
                        consistent.append((guess, law, train))
            truth = [trial for trial in consistent if trial[:2] == (marker, planted)]
            assert len(truth) == 1
            counts = totals[planted]
            counts["training_unique"] += len(consistent) == 1
            counts["alternative_training_fits"] += len(consistent) - 1
            counts["training_unique_marker"] += {row[0] for row in consistent} == {marker}
            if len(consistent) != 1:
                continue
            hits, internal = verify_withheld(rows[:6], consistent[0], work)
            counts.update({"exact_windows_unique_model": hits, "literal_marker_predictions": internal})
            counts["four_cell_qualification"] += consistent[0][:2] == (marker, "four") and hits >= 4 and internal > 0

    outcome = {law: counts["four_cell_qualification"] for law, counts in totals.items()}
    qualified = outcome["four"] >= 96 and all(outcome[law] <= 16 for law in LAWS if law != "four")
    screen.write(screen.RESULTS / "literal_marker.json", {
        "qualifying": outcome, "qualified": qualified, "totals": totals, "work_replayed": work,
        "seeds": [SEEDS.start, SEEDS.stop - 1], "runtime_seconds": round(perf_counter() - started, 6),
        "recipe": "python3 -B scripts/work/W082/literal_marker.py",
    })
    print({"qualifying": outcome, "qualified": qualified, "work_replayed": dict(work)})


if __name__ == "__main__":
    run()
