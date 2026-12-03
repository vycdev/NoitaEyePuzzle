"""Census the additional 17-cell aliases when the schedule is also unknown."""

import argparse
import hashlib
from collections import defaultdict
from pathlib import Path

from census import ARMS, labeled_signature, make_contexts, separate_signature
from common import (
    BULK, NOTE, RESULTS, SIZE, WIDTH, Budget, checked_load, codes, digest, file_pin, load,
    model, oracle, save, verified_menu,
)
from packets import context_pool, index_book
from replay import complete_deck
from supplied_schedule import sources, trace_and_state


SEED, CRIB = 163700, 24
LIMIT = 320


def note_pin():
    note = NOTE.read_text(encoding="utf-8")
    fixed = note.split("### Follow-up 6 — Isolate alternative-schedule ambiguity at the first differing cell\n", 1)[1]
    return hashlib.sha256(fixed.split("\n## Limits\n", 1)[0].encode()).hexdigest()


def freeze(utc):
    needed = ("primary", "census", "menu_size", "forecast_probe", "supplied_schedule", "late_witness")
    save(BULK / "alternative-freeze.json", {"utc": utc, "protocol": note_pin(), "code": file_pin(Path(__file__)),
                                          "inputs": {name: file_pin(RESULTS / f"{name}.json") for name in needed}})


def first_classes(slots):
    labels = {}
    pattern = bytes(labels.setdefault(p, len(labels)) for p in slots)
    names = [labels.get(p, -1) for p in range(SIZE)]
    return pattern, names


def calibration_groups(known, menu, budget):
    groups = defaultdict(list)
    for i, schedule in enumerate(menu):
        if i % 64 == 0:
            budget.check()
        base, replay = [], []
        for crib in known:
            base.extend(trace_and_state(crib, schedule)[0])
            replay.extend(oracle.trace(crib, range(SIZE), schedule)[0])
        assert base == replay
        pattern, names = first_classes(base)
        groups[pattern].append((schedule, names))
    return list(groups.values())


def source_signatures(root, letters, group):
    primary, literal = {}, {}
    index, replay_index = {p: {} for p in letters}, {p: {} for p in letters}
    for schedule, names in group:
        a, b, _ = schedule
        trace, state = trace_and_state(root, schedule)
        alt_trace, alt_state = oracle.trace(root, range(SIZE), schedule)
        assert trace == alt_trace and state == alt_state
        for p in letters:
            rank = (a * p + b) % SIZE
            first = labeled_signature([*trace, state[rank]], names)
            second = separate_signature([*alt_trace, alt_state[rank]], names)
            primary[schedule, p] = first
            literal[schedule, p] = second
            index[p].setdefault(first, schedule)
            replay_index[p].setdefault(second, schedule)
    return primary, literal, index, replay_index


def verify_example(verse, known, plant, alternate, left, right):
    actual = verse[left[2]:left[2] + WIDTH]
    guess = verse[right[2]:right[2] + WIDTH]
    assert actual[:-1] == guess[:-1] and actual[-1] != guess[-1]
    identity = list(range(SIZE))
    wire = [oracle.trace(crib, identity, plant)[0] for crib in known]
    cipher, _ = oracle.trace(codes(actual), identity, plant)
    problem = [*known, codes(guess)], [*wire, cipher]
    assert oracle.scan(*problem, plant, SIZE)[0] is not None
    conflict, bindings = oracle.scan(*problem, alternate, SIZE)
    assert conflict is None
    alternative_deck = complete_deck(bindings)
    assert all(oracle.trace(text, alternative_deck, alternate)[0] == expected
               for text, expected in zip(*problem))
    return {"plant_schedule": plant, "alternative_schedule": alternate, "alternative_deck": alternative_deck,
            "plant_site": left, "alternative_site": right, "plant_opening": actual, "alternative_opening": guess,
            "calibration_text_codes": known, "calibration_wire": wire, "target_wire": cipher}


def group_counts(group, catalog, known, verse, example, budget):
    same, extra = 0, 0
    for root, leaf_pairs, _ in catalog:
        budget.check()
        letters = sorted({p for pair, _ in leaf_pairs for p in pair})
        main, literal, index, replay = source_signatures(root, letters, group)
        for (p, q), sites in leaf_pairs:
            for schedule, _ in group:
                group_same = main[schedule, p] == main[schedule, q]
                assert group_same == (literal[schedule, p] == literal[schedule, q])
                if group_same:
                    same += 2 * len(sites)
                    continue
                for ltr, other, pair in ((p, q, sites[0]), (q, p, sites[0][::-1])):
                    found = index[other].get(main[schedule, ltr])
                    checked = replay[other].get(literal[schedule, ltr])
                    assert found == checked
                    if found is not None:
                        assert found != schedule
                        extra += len(sites)
                        if example is None:
                            example = verify_example(verse, known, schedule, found, *pair)
    return same, extra, example


def per_arm(known, menu, catalog, verse, budget):
    groups = calibration_groups(known, menu, budget)
    processed, sizes, add, same, example = 0, [], 0, 0, None
    for group in groups:
        try:
            budget.check()
            if len(group) > 1:
                by_same, by_other, candidate = group_counts(group, catalog, known, verse, example, budget)
                same += by_same
                add += by_other
                example = candidate
        except TimeoutError:
            break
        processed += 1
        sizes.append(len(group))
    return {"total_classes": len(groups), "max_class_size": max(map(len, groups)),
            "singleton_classes": sum(len(group) == 1 for group in groups),
            "classes_processed": processed, "schedules_processed": sum(sizes),
            "same_schedule_pairs_in_processed_nontrivial_groups": same, "additional_pairs": add,
            "unknown_classes": len(groups) - processed, "calibration_source_sha256": digest(known),
            "example": example}


def study(utc):
    config = load(BULK / "alternative-freeze.json")
    assert config["code"] == file_pin(Path(__file__)) and config["protocol"] == note_pin()
    previous = {name: checked_load(RESULTS / f"{name}.json", pin) for name, pin in config["inputs"].items()}
    p = previous.pop("primary")
    used = sum(p[stage]["cpu_seconds"] for stage in ("scan", "replay")) + p["score_cpu_seconds"]
    used += sum(row["cpu_seconds"] for row in previous.values())
    budget = Budget(limit=min(LIMIT, 2400 - used - 5))
    verse, locations, _ = index_book()
    choices = list(context_pool(locations, len(verse)))
    tree = model.Verse("FI30")
    tree.text = verse[:next(offset for runo, _, _, offset in locations if runo == 9) - 1]
    contexts = make_contexts(verse, tree, choices, SEED)
    catalog = sources(verse, locations)
    n_pairs = sum(2 * len(sites) for _, groups, _ in catalog for _, sites in groups)
    menu = verified_menu("FI30")
    records = {}
    for arm in ARMS:
        try:
            budget.check()
            cribs = [codes(body[:CRIB]) for body in contexts[arm]]
            records[arm] = per_arm(cribs, menu, catalog, verse, budget)
        except TimeoutError:
            break
    save(RESULTS / "alternative_schedule.json", {"utc": utc, "config": config, "cpu_seconds": budget.elapsed,
                                                 "directed_pairs": n_pairs, "legal_schedules": len(menu),
                                                 "arms": records, "not_run_arms": [arm for arm in ARMS if arm not in records]})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "study"))
    parser.add_argument("--utc", required=True)
    args = parser.parse_args()
    {"freeze": freeze, "study": study}[args.stage](args.utc)
