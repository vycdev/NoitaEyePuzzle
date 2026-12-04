"""Census the documented long pairs across affine schedules and anchor doses."""

import argparse
import math
from collections import Counter
from pathlib import Path

from anchors import extend, rejection_slots, select, stream, trace
from common import BOOK, KNOWN, LENGTHS, ROOT, SIZE, Budget, codes, file_pin, load, oracle, save, verified_menu
from datasets import ENDPOINTS, WITNESSES, conditional_choices, reference_cases
from physical import literal_map
from replay import complete_deck


SCHEDULE_SAMPLE = 128
CONDITIONAL_DRAWS = 16


def pair_catalog(cases):
    seen = set()
    for case in cases:
        pair = frozenset(tuple(site) for site in case["sites"])
        if pair not in seen:
            yield case
        seen.add(pair)


def population(case, menu, budget):
    end = case["horizon"]
    actual, wrong = [codes(case[key][:end]) for key in ("actual", "wrong")]
    widths = sorted({17, 25, end})
    totals = Counter()
    compatible = []
    for schedule in menu:
        budget.check()
        a = trace(actual, schedule)
        b = trace(wrong, schedule)
        c, _ = oracle.trace(actual, range(SIZE), schedule)
        d, _ = oracle.trace(wrong, range(SIZE), schedule)
        assert (a, b) == (c, d)
        for width in widths:
            main = extend({}, zip(b[:width], a[:width]))
            other = literal_map(d[:width], c[:width])
            reciprocal = literal_map(c[:width], d[:width])
            assert main == other
            assert (main is None) == (reciprocal is None)
            if main is not None:
                assert reciprocal == {glyph: slot for slot, glyph in main.items()}
                totals[str(width)] += 1
                if width == end:
                    compatible.append(schedule)
    return totals, compatible


def witness_draw(case, schedule, verse, pools, label):
    choose = stream(f"{label}:context")
    offsets = [choose.choice(eligible) for eligible in pools]
    contexts = [codes(verse[at:at + length]) for at, length in zip(offsets, LENGTHS)]
    deck = list(range(SIZE))
    stream(f"{label}:deck").shuffle(deck)
    horizon = case["horizon"]
    actual, wrong = [codes(case[role][:horizon]) for role in ("actual", "wrong")]
    calibration = [text[:KNOWN] for text in contexts]
    calibration_wire = [oracle.trace(text, deck, schedule)[0] for text in calibration]
    target, _ = oracle.trace(actual, deck, schedule)
    no_failure, linked = oracle.scan(calibration, calibration_wire, schedule, SIZE)
    assert no_failure is None
    named = {slot: glyph for slot, glyph, _ in linked}
    supply = select({0: named}, contexts, schedule, deck, f"{label}:uniform")
    source_slots = trace(wrong, schedule)
    bound = extend(named, zip(source_slots, target))
    assert bound is not None
    bad = rejection_slots(bound, deck)
    counts = Counter({"draws": 1})
    for arm in ("chron", "uniform"):
        anchors = supply[arm]
        if len(anchors) < 4:
            counts[f"{arm}_unavailable"] += 1
            continue
        failure = bool({slot for slot, _ in anchors} & bad)
        ids = oracle.trace(wrong, range(SIZE), schedule)[0]
        all_pairs = [*zip(ids, target), *((slot, glyph) for slot, glyph, _ in linked), *anchors]
        names = literal_map(*zip(*all_pairs))
        assert failure == (names is None)
        counts[f"{arm}_eliminated"] += failure
        counts[f"{arm}_completed"] += 1
        if names is not None:
            alternative = complete_deck((slot, glyph, None) for slot, glyph in names.items())
            for crib, wire in zip([*calibration, wrong], [*calibration_wire, target]):
                assert oracle.trace(crib, alternative, schedule)[0] == wire
                counts["physical_replay_cells"] += len(crib)
    other = set(supply["other"])
    if len(other) >= 4:
        counts["matched_uniform_expectation"] += 1 - math.comb(len(other - bad), 4) / math.comb(len(other), 4)
    return counts


def run(utc):
    budget = Budget(limit=281)
    menu = verified_menu("FI30")
    verse, choices, all_cases = reference_cases(load(WITNESSES), load(ENDPOINTS), menu)
    cases = list(pair_catalog(all_cases))
    records = []
    for case in cases:
        try:
            spans, compatible = population(case, menu, budget)
        except TimeoutError:
            break
        assert case["planted"] in compatible
        index = case["index"]
        sample = stream(f"atlas:{index}:sample").sample(compatible, min(len(compatible), SCHEDULE_SAMPLE))
        row = {"case": index, "horizon": case["horizon"], "population_n": len(menu),
               "compatible": dict(spans), "drawn": len(sample), "schedules": []}
        records.append(row)
        for j, schedule in enumerate(sample):
            try:
                enriched = {**case, "planted": schedule}
                pools, design = conditional_choices(enriched, verse, choices, budget)
                statistics = Counter()
                if all(pools):
                    for draw in range(CONDITIONAL_DRAWS):
                        budget.check()
                        statistics.update(witness_draw(enriched, schedule, verse, pools, f"atlas:{index}:{j}:{draw}"))
            except TimeoutError:
                break
            row["schedules"].append({"schedule": schedule,
                                     "probability_ratio": design["probability_ratio"],
                                     "probability": design["probability"], "support_size": len(design["support"]),
                                     "conditional": dict(statistics)})
    receipt = {"utc": utc, "records": records, "unknown_pairs": [case["index"] for case in cases[len(records):]],
               "conditional_draws_per_schedule": CONDITIONAL_DRAWS, "cpu_seconds": budget.elapsed,
               "dependencies": {path.name: file_pin(path) for path in (BOOK, WITNESSES, ENDPOINTS, Path(__file__))}}
    save(ROOT / "results/work/W205/atlas.json", receipt)
    print(f"Atlas finished {len(records)} populations and {sum(len(row['schedules']) for row in records)} schedule samples")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True)
    run(parser.parse_args().utc)
