#!/usr/bin/env python3
"""Replay chart-direction and pupil-frame results with sets of literal flank events."""

import json
import random
from collections import Counter
from itertools import product
from time import perf_counter

import replay as literal
from replay_followups import directions, translation, write

FRAMES = ("physical", "half_turn")
TURNS = {0: 0, 1: 3, 2: 4, 3: 1, 4: 2}


def reference_geometry(panels, all_rows):
    events = {}
    split_ids = sorted(all_rows)
    splits = (("original", literal.TRAIN, literal.HOLD), ("components", split_ids[:5], split_ids[5:]))
    menu, dedup, full_catalog = [], {}, []
    for split, training, holdout in splits:
        for train_reverse, hold_reverse in product((False, True), repeat=2):
            rows = {}
            for row in list(training) + list(holdout):
                backward = train_reverse if row in training else hold_reverse
                rows[row] = all_rows[row][::-1] if backward else all_rows[row]
            base = literal.observations(literal.cores(rows, panels), literal.raw_pairs(rows, panels, 24), panels)
            for row, batch in base.items():
                for observation in batch:
                    if observation[5] is not None:
                        events[(row, observation[2], observation[3])] = observation
            permitted = literal.get_disjoint(rows, holdout)
            train_core = {(p, i) for row in training for p, lo, hi in rows[row] for i in range(lo, hi)}
            slices = {w: {
                row: [item for item in batch if -w <= item[1] < w] for row, batch in base.items()
            } for w in range(1, 25)}

            def sites(width, subset, prohibited):
                claimed = set()
                selected = {}
                for row in subset:
                    selected[row] = set()
                    for observation in slices[width][row]:
                        endpoints = frozenset(observation[2:4])
                        if endpoints & prohibited or endpoints in claimed:
                            continue
                        claimed.add(endpoints)
                        if observation[5] is not None:
                            selected[row].add((row, observation[2], observation[3]))
                return selected

            for t in range(1, 25):
                excluded = train_core | {endpoint for row in training for x in slices[t][row] for endpoint in x[2:4]}
                training_set = frozenset.union(frozenset(), *sites(t, training, set()).values())
                for h in range(1, 25):
                    held = sites(h, holdout, excluded)
                    union = frozenset.union(frozenset(), *held.values())
                    pairs = tuple((frozenset(held[a]), frozenset(held[b]))
                                  for a, b in permitted if held[a] and held[b])
                    support = len(union) >= 8 and bool(pairs)
                    key = (split, train_reverse, hold_reverse, t, h)
                    full_catalog.append((*key, support))
                    if support:
                        compact_key = training_set, union, pairs
                        if compact_key not in dedup:
                            dedup[compact_key] = len(menu)
                            menu.append((training_set, union, pairs, []))
                        menu[dedup[compact_key]][-1].append(key)
    return events, menu, full_catalog


def classify(events, panels, changed, face, move_reading):
    translations = translation(panels, changed) if move_reading else {}
    per_frame = [{}, {}]
    for key, event in events.items():
        target, position = event[3]
        predicted = event[5]
        if move_reading:
            predicted = translations[target][predicted]
        start, stop = literal.triple(predicted), changed[target][position]
        rule = literal.difference(start, stop)
        if rule is not None:
            pivot, a, b = rule
            co_rotated = (pivot, TURNS[a], TURNS[b]) if face[target][position] else rule
            for menu, name in zip(per_frame, (rule, co_rotated)):
                menu.setdefault(name, set()).add(key)
    return per_frame


def predict(menu, per_frame, details=False):
    results = []
    for partition in per_frame:
        winning = {}
        highest = 0
        rules = sorted(partition)
        positive = {}
        for training, held, pairs, settings in menu:
            if training not in winning:
                best = (0, None)
                for rule in rules:
                    count = len(training.intersection(partition[rule]))
                    if count > best[0]:
                        best = count, rule
                winning[training] = best
            count, inferred = winning[training]
            if count == 0:
                continue
            hits = held.intersection(partition[inferred])
            if len(hits) < 2:
                continue
            if not any((not left.isdisjoint(hits)) and (not right.isdisjoint(hits)) for left, right in pairs):
                continue
            strength = len(hits)
            highest = max(highest, strength)
            if details:
                positive.update({setting: (inferred, count, strength, hits) for setting in settings})
        results.append((highest, positive))
    return results


def validate_observations(panels, face, all_rows, observed, anchor):
    shapes = {}
    for frame, (_, groups) in zip(FRAMES, observed):
        fixed = {tuple(key): (tuple(item["rule"]), item["training_hits"], item["score"], item["witnesses"])
                 for item in anchor["frames"][frame]["nonzero"] for key in item["scope_ids"]}
        assert set(groups) == set(fixed)
        metrics = Counter()
        for key, (rule, count, strength, matches) in groups.items():
            a, b, c, main = fixed[key]
            assert (rule, count, strength) == (a, b, c)
            assert matches == {(w["row"], tuple(w["source"]), tuple(w["target"])) for w in main}
            metrics[strength] += 1
        shapes[frame] = metrics

    # Independent literal route for every nonzero scope, with physical coordinates
    # already decoded by read_native and an explicit per-cell half-turn.
    native = {}
    all_ids = sorted(all_rows)
    for frame, (_, scopes) in zip(FRAMES, observed):
        witness_routes = []
        for (split, train_rev, held_rev, t, h), choice in scopes.items():
            train = literal.TRAIN if split == "original" else tuple(all_ids[:5])
            held = literal.HOLD if split == "original" else tuple(all_ids[5:])
            rows = {r: all_rows[r][::-1] if (train_rev if r in train else held_rev) else all_rows[r]
                    for r in train + held}
            keep, _ = literal.mask(rows, panels, t, h, train, held)
            obs = literal.observations(literal.cores(rows, panels), keep, panels)
            if frame == "half_turn":
                for row, batch in obs.items():
                    for i, record in enumerate(batch):
                        rule = record[-1]
                        target, index = record[3]
                        if rule is not None and face[target][index] == 1:
                            batch[i] = (*record[:-1], (rule[0], TURNS[rule[1]], TURNS[rule[2]]))
            score, disjoint = literal.score(obs, literal.get_disjoint(rows, held), train, held)
            assert (score[0], score[1], score[-1]) == choice[:3]
            witness_routes.append((split, train_rev, held_rev, t, h, disjoint))
        native[frame] = witness_routes
    return shapes, native


def run():
    start, tick = literal.stamp(), perf_counter()
    anchor = json.loads((literal.RESULTS / "reverse.json").read_text())
    panels, face, _, _ = literal.read_native()
    all_rows = literal.atlas_rows(None)
    events, menu, first = reference_geometry(panels, all_rows)
    assert literal.digest(first) == anchor["support_digest"]
    assert len(menu) == anchor["distinct_active_signatures_per_frame"]
    assert len(events) == anchor["eligible_flank_references"]
    observed = predict(menu, classify(events, panels, panels, face, False), details=True)
    assert [score for score, _ in observed] == [anchor["frames"][frame]["maximum"] for frame in FRAMES]
    assert max(maximum for maximum, _ in observed) == anchor["observed_maximum"]
    counts, witness_routes = validate_observations(panels, face, all_rows, observed, anchor)
    block = literal.permutation_blocks(panels, face, all_rows)
    for kind, seed in (("occurrence", 3038001), ("direction", 3038002)):
        if kind == "occurrence":
            alternatives = literal.null_iterator(panels, block, seed, 999)
        else:
            rng = random.Random(seed)
            alternatives = (directions(panels, rng) for _ in range(999))
        scores = []
        for alternate in alternatives:
            classified = classify(events, panels, alternate, face, kind == "direction")
            scores.append(tuple(score for score, _ in predict(menu, classified)))
        assert literal.digest(scores) == anchor["nulls"][kind]["digest"]
    output = {"settings": anchor["menu_size"], "native_active_signatures_per_frame": len(menu),
              "joint_null_vectors": 1998, "observed_nonzero_counts": counts}
    for frame, entries in witness_routes.items():
        output[f"positive_pair_digest_{frame}"] = literal.digest(entries)
    write("replay_reverse.json", output, start, tick)


if __name__ == "__main__":
    run()
