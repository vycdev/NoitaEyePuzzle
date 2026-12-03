"""Exact same-schedule ambiguity census for verse pairs differing at cell 17."""

import argparse
import hashlib
import itertools
from collections import defaultdict
from pathlib import Path

from census import ARMS, make_contexts, primary_trace
from common import (
    BULK, LENGTHS, NOTE, RESULTS, SIZE, WIDTH, Budget, checked_load, codes, file_pin,
    load, oracle, rng, save, slots, verified_menu,
)
from packets import context_pool, index_book
from replay import complete_deck
import model


SEEDS = range(163700, 163704)
CALIBRATION = (24, 40)
HORIZONS = (17, 25, 32, 48, 64, 96, 113)


def note_pin():
    note = NOTE.read_text(encoding="utf-8")
    fixed = note.split("### Follow-up 3 — Exhaust the close verse pairs with the schedule supplied\n", 1)[1]
    fixed = fixed.split("\n## Results\n", 1)[0]
    return hashlib.sha256(fixed.split("\n### Follow-up", 1)[0].encode()).hexdigest()


def freeze(utc):
    save(BULK / "supplied-freeze.json", {
        "utc": utc, "protocol": note_pin(), "code": file_pin(Path(__file__)),
        "prior": {name: file_pin(RESULTS / name) for name in ("primary.json", "census.json", "menu_size.json", "forecast_probe.json")},
        "seeds": list(SEEDS), "calibration_depths": CALIBRATION, "target_horizons": HORIZONS,
    })


def sources(verse, locations):
    roots = defaultdict(lambda: defaultdict(list))
    for runo, _, line, offset in locations:
        if runo < 9 or offset + LENGTHS[-1] > len(verse):
            continue
        head = verse[offset:offset + WIDTH]
        roots[head[:-1]][head[-1]].append((runo, line, offset))
    catalog = []
    for prefix, branches in sorted(roots.items()):
        if len(branches) > 1:
            pairs = []
            for (p, left), (q, right) in itertools.combinations(sorted(branches.items()), 2):
                ordered = [(a, b) for a in left for b in right]
                pairs.append((codes(p + q), ordered))
            unique = sorted({site for _, arm in pairs for pair in arm for site in pair})
            tails = {site: codes(verse[site[2] + WIDTH - 1:site[2] + LENGTHS[-1]]) for site in unique}
            catalog.append((codes(prefix), pairs, tails))
    return catalog


def trace_and_state(tokens, schedule, start=None):
    a, b, depth = schedule
    tape = list(range(SIZE)) if start is None else start.copy()
    sequence = []
    for p in tokens:
        rank = (a * p + b) % SIZE
        sequence.append(tape[rank])
        slots.move(tape, rank, depth)
    return sequence, tape


def slot_mask(sequence):
    mask = 0
    for slot in sequence:
        mask |= 1 << slot
    return mask


def calibration_sets(contexts, schedule):
    profiles = {}
    for label, cribs in contexts.items():
        used = {width: 0 for width in CALIBRATION}
        known = {width: set() for width in CALIBRATION}
        for crib in cribs:
            main = primary_trace(crib, schedule)
            literal, _ = oracle.trace(crib, range(SIZE), schedule)
            for width in CALIBRATION:
                used[width] |= slot_mask(main[:width])
                known[width].update(literal[:width])
        for width in CALIBRATION:
            assert used[width] == slot_mask(known[width])
            profiles[(label, width)] = used[width], known[width]
    return profiles


def analytical_horizons(root, actual, alternate):
    to_actual = [-1] * SIZE
    to_alternate = [-1] * SIZE
    for slot in root:
        to_actual[slot] = to_alternate[slot] = slot
    moved = 0
    result = []
    for pos, (x, y) in enumerate(zip(actual, alternate), WIDTH):
        if to_actual[y] not in (-1, x) or to_alternate[x] not in (-1, y):
            break
        to_actual[y], to_alternate[x] = x, y
        if x != y:
            moved |= (1 << x) | (1 << y)
        if pos in HORIZONS:
            result.append(moved)
    return result


def literal_horizons(actual, alternate, fixed):
    to_actual = {slot: slot for slot in fixed}
    to_alternate = to_actual.copy()
    limit = WIDTH - 1
    for x, y in zip(actual, alternate):
        if to_actual.setdefault(y, x) != x or to_alternate.setdefault(x, y) != y:
            break
        limit += 1
    return sum(width <= limit for width in HORIZONS)


def shuffled_probability(universe, free):
    return free * (free - 1) / (universe * (universe - 1))


def tiny_controls():
    size, alphabet_size = 5, 3
    keys = list(itertools.permutations(range(size)))
    schedules = oracle.menu(size, alphabet_size)
    tested, completions, permitted = 0, 0, [0, 0]
    for seed in range(163730, 163778):
        draw = rng(seed, "supplied-tiny")
        schedule = draw.choice(schedules)
        prefix = [draw.randrange(alphabet_size) for _ in range(2)]
        p, q = draw.sample(range(alphabet_size), 2)
        actual = prefix + [p] + [draw.randrange(alphabet_size) for _ in range(8)]
        alternate = prefix + [q] + [draw.randrange(alphabet_size) for _ in range(8)]
        actual_slots, _ = oracle.trace(actual, range(size), schedule)
        alt_slots, _ = oracle.trace(alternate, range(size), schedule)
        moved = analytical_horizons(actual_slots[:2], actual_slots[2:], alt_slots[2:])
        for count in range(size + 1):
            for fixed in itertools.combinations(range(size), count):
                certified = sum(slot_mask(fixed) & mask == 0 for mask in moved)
                direct = literal_horizons(actual_slots[2:], alt_slots[2:], set(fixed) | set(actual_slots[:2]))
                traces = []
                for deck in keys:
                    if all(deck[x] == x for x in fixed):
                        traces.append(oracle.trace(alternate, deck, schedule)[0])
                brute = [any(wire[:width] == actual_slots[:width] for wire in traces) for width in (3, 11)]
                assert certified == direct == sum(brute)
                tested += 2
                completions += len(traces)
                for i, survives in enumerate(brute):
                    permitted[i] += survives
    checked_masks = 0
    for universe in range(2, 6):
        for free in range(universe + 1):
            subsets = list(itertools.combinations(range(universe), free))
            observed = sum(0 in group and 1 in group for group in subsets) / len(subsets)
            assert abs(shuffled_probability(universe, free) - observed) < 1e-14
            checked_masks += len(subsets)
    return {"decisions": tested, "complete_deck_evaluations": completions,
            "compatible": permitted, "uniform_mask_subsets": checked_masks}


def evaluate(catalog, contexts, schedule, budget):
    profiles = calibration_sets(contexts, schedule)
    counts = {label: [0] * len(HORIZONS) for label in profiles}
    longest = {label: None for label in profiles}
    expected = dict.fromkeys(profiles, 0.0)
    a, b, _ = schedule
    literal_checks = 0
    for root, groups, tails in catalog:
        first, state = trace_and_state(root, schedule)
        replay, literal_state = oracle.trace(root, range(SIZE), schedule)
        assert first == replay and state == literal_state
        root_mask = slot_mask(first)
        root_known = set(replay)
        cached = {}
        intrinsic_pairs = 0
        for (p, q), origin_pairs in groups:
            slot_p, slot_q = (state[(a * letter + b) % SIZE] for letter in (p, q))
            assert slot_p != slot_q
            # Distinct output slots at the first differing cell can be renamed
            # only if neither had a fixed name before that cell.
            required = (1 << slot_p) | (1 << slot_q)
            if required & root_mask == 0:
                intrinsic_pairs += len(origin_pairs)
            active = []
            for label, (used, known) in profiles.items():
                possible = (used | root_mask) & required == 0
                fixed = known | root_known
                assert possible == (slot_p not in fixed and slot_q not in fixed)
                if possible:
                    active.append((label, used, fixed))
            if not active:
                continue
            for left, right in origin_pairs:
                for site in (left, right):
                    if site not in cached:
                        main, _ = trace_and_state(tails[site], schedule, state)
                        literal, _ = oracle.trace(tails[site], literal_state, schedule)
                        cached[site] = main, literal
                actual, actual_literal = cached[left]
                alter, alter_literal = cached[right]
                suffixes = analytical_horizons(first, actual, alter)
                for label, used, fixed in active:
                    accepted = sum((used & moved) == 0 for moved in suffixes)
                    independent = literal_horizons(actual_literal, alter_literal, fixed)
                    assert accepted == independent and accepted > 0
                    literal_checks += 1
                    for i in range(accepted):
                        counts[label][i] += 1
                    old = longest[label]
                    if old is None or accepted > old[0]:
                        longest[label] = (accepted, left, right)
        if intrinsic_pairs:
            n = SIZE - len(root_known)
            for label, (used, _) in profiles.items():
                free = SIZE - bin(used | root_mask).count("1")
                expected[label] += intrinsic_pairs * shuffled_probability(n, free)
    budget.check()
    return counts, longest, literal_checks, expected


def witness(verse, cribs, schedule, calib_width, best):
    accepted, left, right = best
    known = [row[:calib_width] for row in cribs]
    actual = verse[left[2]:left[2] + LENGTHS[-1]]
    alternative = verse[right[2]:right[2] + LENGTHS[-1]]
    deck = list(range(SIZE))
    same = HORIZONS[accepted - 1]
    actual_wire, _ = oracle.trace(codes(actual), deck, schedule)
    wire = [oracle.trace(crib, deck, schedule)[0] for crib in known]
    opening = codes(alternative[:same])
    failure, bindings = oracle.scan([*known, opening], [*wire, actual_wire[:same]], schedule, SIZE)
    assert failure is None
    alt_deck = complete_deck(bindings)
    assert all(oracle.trace(row, alt_deck, schedule)[0] == glyphs for row, glyphs in zip(known, wire))
    alt_wire, _ = oracle.trace(codes(alternative), alt_deck, schedule)
    assert actual_wire[:same] == alt_wire[:same]
    return {"width": same, "actual_site": left, "alternative_site": right,
            "actual_text": actual, "alternative_text": alternative, "schedule": schedule,
            "same_wire": actual_wire[:same], "alternative_deck": alt_deck,
            "literal_first_different_cell_of_this_completion": next(
                (i for i, (x, y) in enumerate(zip(actual_wire, alt_wire), 1) if x != y), None),
            "calibration_text_codes": known, "calibration_wire": wire}


def main(utc):
    fixed = load(BULK / "supplied-freeze.json")
    assert fixed["protocol"] == note_pin() and fixed["code"] == file_pin(Path(__file__))
    receipts = {name: checked_load(RESULTS / name, pin) for name, pin in fixed["prior"].items()}
    first = receipts["primary.json"]
    spent = sum(first[s]["cpu_seconds"] for s in ("scan", "replay")) + first["score_cpu_seconds"]
    spent += sum(receipts[name]["cpu_seconds"] for name in ("census.json", "menu_size.json", "forecast_probe.json"))
    budget = Budget(limit=2400 - spent - 5)
    tiny = tiny_controls()
    verse, locations, _ = index_book()
    catalog = sources(verse, locations)
    pairs = sum(len(rows) for _, groups, _ in catalog for _, rows in groups)
    choices = list(context_pool(locations, len(verse)))
    tree = model.Verse("FI30")
    tree.text = verse[:next(offset for runo, _, _, offset in locations if runo == 9) - 1]
    contexts = {f"{seed}:{arm}": [codes(text[:max(CALIBRATION)]) for text in paragraphs]
                for seed in SEEDS for arm, paragraphs in make_contexts(verse, tree, choices, seed).items()}
    menu = verified_menu("FI30")
    counts = {f"{label}:{width}": [0] * len(HORIZONS) for label in contexts for width in CALIBRATION}
    schedules_with_survivor = {label: [0] * len(HORIZONS) for label in counts}
    shuffled_counts = dict.fromkeys(counts, 0.0)
    best = {}
    literal_checks = 0
    completed = 0
    for schedule in menu:
        try:
            budget.check()
            row, longest, checked, expected = evaluate(catalog, contexts, schedule, budget)
            updates = {}
            for (label, width), example in longest.items():
                key = f"{label}:{width}"
                if example and (key not in best or HORIZONS[example[0] - 1] > best[key]["width"]):
                    updates[key] = witness(verse, contexts[label], schedule, width, example)
            budget.check()
        except TimeoutError:
            break
        for (label, width), accepted in row.items():
            key = f"{label}:{width}"
            for i, n in enumerate(accepted):
                counts[key][i] += n
                schedules_with_survivor[key][i] += n > 0
            shuffled_counts[key] += expected[(label, width)]
        best.update(updates)
        literal_checks += checked
        completed += 1
        if completed % 1024 == 0:
            print(f"Supplied-schedule replay checked {completed} settings in {budget.elapsed:.1f} CPU seconds", flush=True)
    assert completed <= len(menu)
    assert sum(row[0] for row in counts.values()) == literal_checks
    assert all(row == sorted(row, reverse=True) for row in counts.values())
    save(RESULTS / "supplied_schedule.json", {
        "utc": utc, "freeze": fixed, "cpu_seconds": budget.elapsed, "wall_seconds": budget.wall,
        "all_legal_schedules": len(menu), "completed_schedules": completed, "unknown_schedules": len(menu) - completed,
        "common16_groups": len(catalog), "unordered_source_pairs": pairs, "checked_layout_pairs_at_17": completed * pairs,
        "literal_replays_of_initial_survivors": literal_checks, "tiny_controls": tiny, "counts_by_layout": counts,
        "schedules_with_survivor": schedules_with_survivor, "witnesses": best,
        "uniform_matched_mask_expected_at_17": shuffled_counts,
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "study"))
    parser.add_argument("--utc", required=True)
    args = parser.parse_args()
    {"freeze": freeze, "study": main}[args.stage](args.utc)
