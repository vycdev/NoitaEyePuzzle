"""Check the commuting count law with separate east and west reset namings."""

import argparse
import json
import math
import resource
from itertools import combinations
from time import process_time

from commute_controls import trace
from commute_linear import (
    BudgetReached, checkpoint, independent_collisions, independent_prefix_replay, prefix_system,
)
from run_commute import (
    CATALOGUE_CPU, PRIME, RECIPES, RESULTS, TARGET, catalogue_inputs, eye_inputs, replay_decks, save,
)
from graph import action_words, build_graph, replay_incidence


def certify(words, rows, other_words, other_rows, groups, prime, deadline=float("inf")):
    tagged = tuple(tuple((group, glyph) for glyph in row) for row, group in zip(rows, groups))
    other_tagged = tuple(tuple((group, glyph) for glyph in row) for row, group in zip(other_rows, groups))
    assert all(len(set().union(*(row for group, row in zip(groups, rows) if group == side))) == prime
               for side in set(groups))
    system, cards, operations = prefix_system(words, tagged, prime, deadline)
    inverse = {card: col for col, card in enumerate(cards, 1)}
    forms = {card: system.reduce({col: 1})[0] for card, col in inverse.items()}
    field_pairs, rank = independent_collisions(other_words, other_tagged, cards, prime)
    assert rank + len(operations) == len(system.pivots)
    result = {"observations": sum(map(len, rows)), "difference_rank": rank,
              "prefix_rank": len(system.pivots), "sides": {}}
    for group in sorted(set(groups)):
        names = [card for card in cards if card[0] == group]
        pairs = {(a, b) for a, b in combinations(names, 2) if forms[a] == forms[b]}
        assert pairs == {(a, b) for a, b in field_pairs if a[0] == b[0] == group}
        record = {"same_side_pairs_tested": len(names) * (len(names) - 1) // 2,
                  "forced_glyph_pairs": len(pairs)}
        if pairs:
            a, b = min(pairs)
            residual, proof = system.reduce({inverse[a]: 1, inverse[b]: prime - 1})
            assert not residual
            certificate = {"cards": [a, b], "terms": [[p, t, c] for (p, t), c in sorted(proof.items())]}
            record.update({"certificate": certificate,
                           "replayed_terms": independent_prefix_replay(
                               [certificate], other_words, other_tagged, prime,
                           )})
        result["sides"][group] = record
    result["status"] = ("COLLISION" if any(r["forced_glyph_pairs"] for r in result["sides"].values())
                        else "UNKNOWN")
    return result


def controls():
    cards = tuple(range(5))
    translation = (1, 2, 3, 4, 0)
    resets = (cards, (2, 3, 4, 0, 1))
    groups = (0, 1, 0)
    words = ((0,) * 5,) * 3
    rows = tuple(trace(word, (translation,), resets[g]) for word, g in zip(words, groups))
    assert replay_decks(words, rows, groups, {0: translation, 1: resets[0], 2: resets[1]},
                        dict(enumerate(cards)), 0, 1) == 15
    separate = certify(words, rows, words, rows, groups, 5)
    common = certify(words, rows, words, rows, (0, 0, 0), 5)
    bad_rows = (rows[0], rows[1], rows[1])
    negative = certify(words, bad_rows, words, bad_rows, groups, 5)
    assert all(not side["forced_glyph_pairs"] for side in separate["sides"].values())
    assert common["status"] == negative["status"] == "COLLISION"
    # The east contradiction makes the shared translation zero, so it also
    # forces the five distinct west readings of that repeated action to coincide.
    assert all(side["forced_glyph_pairs"] == 10 for side in negative["sides"].values())
    return {"different_reset_physical_replay": 15, "common_reset_collisions": common,
            "side_reset_collisions": separate, "within_side_conflict": negative}


def run_catalogue(catalogue):
    start = process_time()
    suffixes = ["", "_short", "_intervals", "_patterns", "_integer", "_packing", "_connectivity"]
    if catalogue == "january_50_5":
        extra = ["january_link_minimum"]
    else:
        suffixes.extend(("_cover", "_lower_bound", "_border", "_vector"))
        extra = []
    receipts = [f"{catalogue}{suffix}" for suffix in suffixes] + extra
    audit = json.loads((RESULTS / "receipt_replay.json").read_text())[catalogue]["cpu_seconds"]
    previous_cpu = sum(json.loads((RESULTS / f"{name}.json").read_text())["cpu_seconds"]
                       for name in receipts) + audit
    remaining = math.floor(CATALOGUE_CPU - previous_cpu)
    if remaining < 5:
        save(f"{catalogue}_side_reset", {"catalogue": catalogue, "capped": True, "cpu_seconds": process_time() - start})
        return
    resource.setrlimit(resource.RLIMIT_CPU, (remaining, remaining))
    deadline = start + remaining - 3
    data = {"catalogue": catalogue, "scopes": {}, "capped": False}
    try:
        framed, csv = eye_inputs()
        _, _, _, patterns, _ = catalogue_inputs(framed, csv, catalogue)
        rows = tuple(row[1:] for row in framed)
        other_rows = tuple(row[1:] for row in csv)
        groups = tuple(panel % 2 for panel in range(len(rows)))
        for scope in ("all", "anchor"):
            primary = build_graph(framed, patterns, scope, TARGET, False)
            incidence = replay_incidence(csv, patterns, scope, TARGET, False)
            assert primary.labels == incidence.labels and primary.components[TARGET] == (TARGET,)
            words = action_words(framed, primary.labels)
            other_words = action_words(csv, incidence.labels)
            data["scopes"][scope] = certify(words, rows, other_words, other_rows, groups, PRIME, deadline)
    except BudgetReached:
        data["capped"] = True
    data["cpu_seconds"] = process_time() - start
    save(f"{catalogue}_side_reset", data)
    print(catalogue, {key: [side["forced_glyph_pairs"] for side in val["sides"].values()]
                      for key, val in data["scopes"].items()}, data["cpu_seconds"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", *RECIPES))
    stage = parser.parse_args().stage
    if stage == "controls":
        save("side_reset_controls", controls())
    else:
        run_catalogue(stage)
