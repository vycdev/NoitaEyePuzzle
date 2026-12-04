"""Verify exact anchor masks, deck completions, and forecasts on all small worlds."""

import argparse
import itertools
from collections import Counter

from anchors import extend, hit_counts, rejection_slots, stream
from common import ROOT, Budget, oracle, save
from physical import literal_map


SIZE = 5
REPRESENTATIVES = oracle.menu(SIZE, 3)
DECKS = list(itertools.permutations(range(SIZE)))
SUBSETS = [slots for n in range(SIZE + 1) for slots in itertools.combinations(range(SIZE), n)]
CANDIDATES = list(itertools.product(range(3), repeat=4))


def emit(tokens, schedule, deck):
    return oracle.trace(tokens, deck, schedule)[0]


def collapse(options):
    return tuple(next(iter(values)) if len(values) == 1 else None for values in options)


def test(seed, budget, counts):
    random = stream(f"tiny:{seed}")
    planted, true_deck = random.choice(REPRESENTATIVES), random.choice(DECKS)
    cribs = [tuple(random.randrange(3) for _ in range(2)) for _ in range(2)]
    cipher = [emit(text, planted, true_deck) for text in cribs]
    target_text = random.choice(CANDIDATES)
    target = emit(target_text, planted, true_deck)
    profiles = {}
    worlds = []
    for schedule in REPRESENTATIVES:
        traces = [emit(text, schedule, range(SIZE)) for text in cribs]
        bound = literal_map(sum(traces, []), sum(cipher, []))
        for deck in DECKS:
            counts["calibration_worlds"] += 1
            physical = all(emit(text, schedule, deck) == wire for text, wire in zip(cribs, cipher))
            expected = bound is not None and all(deck[s] == g for s, g in bound.items())
            assert physical == expected
            if physical:
                worlds.append((schedule, deck))
        if bound is not None:
            profiles[schedule] = bound
    for slot in range(SIZE):
        fixed_choices = set()
        for bound in profiles.values():
            fixed_choices.update({bound[slot]} if slot in bound else set(range(SIZE)) - set(bound.values()))
        assert fixed_choices == {deck[slot] for _, deck in worlds}
        counts["forced_slot_checks"] += 1
    for candidate in CANDIDATES:
        budget.check()
        tokens = candidate + tuple(random.randrange(3) for _ in range(2))
        true_wire = emit(tokens, planted, true_deck)
        exact_worlds = []
        for s, deck in worlds:
            wire = emit(tokens, s, deck)
            if wire[:4] == target:
                exact_worlds.append((s, deck, wire[4:]))
        partial = {}
        for schedule, base in profiles.items():
            ids = emit(tokens, schedule, range(SIZE))
            bound = extend(base, zip(ids[:4], target))
            if bound is not None:
                partial[schedule] = (bound, ids[4:])
        masks = {s: rejection_slots(bound, true_deck) for s, (bound, _) in partial.items()}
        exact_count = Counter()
        base_forecast = None
        for select in SUBSETS:
            kept = [(s, wire) for s, deck, wire in exact_worlds if all(deck[x] == true_deck[x] for x in select)]
            schedules = {s for s, _ in kept}
            pair_forecast = collapse([{wire[i] for _, wire in kept} for i in range(2)])
            hypothetical = set()
            options = [set(), set()]
            for schedule, (bound, ids) in partial.items():
                after = extend(bound, ((x, true_deck[x]) for x in select))
                assert (after is None) == bool(set(select) & masks[schedule])
                if after is None:
                    continue
                hypothetical.add(schedule)
                unused = set(range(SIZE)) - set(after.values())
                for values, slot in zip(options, ids):
                    values.update({after[slot]} if slot in after else unused)
            assert schedules == hypothetical and pair_forecast == collapse(options)
            if not kept:
                exact_count[len(select)] += 1
            if not select:
                base_forecast = pair_forecast
            if select and planted in partial and planted not in schedules and schedules:
                counts["alternative_schedule_rescues"] += 1
            counts["new_concrete_forecasts"] += sum(a is None and b is not None for a, b in zip(base_forecast, pair_forecast))
            if candidate == target_text:
                assert all(a is None or a == b for a, b in zip(pair_forecast, true_wire[4:]))
            counts["candidate_subset_checks"] += 1
        assert hit_counts(masks.values(), range(SIZE), SIZE) == [exact_count[d] for d in range(SIZE + 1)]
        counts["uniform_probability_checks"] += SIZE + 1
    counts["controls"] += 1


def run(utc):
    budget = Budget(limit=97)
    counts = Counter()
    try:
        for seed in range(205800, 205832):
            test(seed, budget, counts)
    except TimeoutError:
        pass
    save(ROOT / "results/work/W205/finite_audit.json", {
        "utc": utc, "counts": dict(counts), "expected_controls": 32, "menu_size": len(REPRESENTATIVES),
        "cpu_seconds": budget.elapsed, "wall_seconds": budget.wall, "capped": counts["controls"] != 32,
    })
    print(dict(counts))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True)
    run(parser.parse_args().utc)
