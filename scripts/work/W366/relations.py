"""Measure the exact alias and extra-meaning costs at the registered cells."""

import argparse
import hashlib
import json
from collections import defaultdict
from time import perf_counter

import formulas as f
import replay
from repair import active_columns, column_shuffle, verify_columns
from run import NULL_COUNT, plant, shuffle_suffix

ENDPOINTS = ("deterministic_encoding", "deterministic_decoding", "one_each")


def summarize(training_defects, full_defects, predictions, mode):
    unique = sum(len(candidates) == 1 and actual in candidates for _, _, _, _, candidates, actual in predictions)
    any_alias = sum(actual in candidates for _, _, _, _, candidates, actual in predictions)
    aliases, merges = full_defects
    feasible = aliases == 0, merges == 0, aliases <= 1 and merges <= 1
    return {"training": training_defects, "whole": full_defects, "strong": unique, "weak": any_alias,
            "forecasts": predictions, "feasible": feasible,
            "calls": tuple(ok and unique >= (8, 4)[mode] for ok in feasible)}


def main_outcome(bodies, plan):
    groups = [f.cells(bodies, plan, span) for span in plan.spans[:3]]
    training = {pair for words, codes in groups for pair in zip(words, codes)}
    direct = defaultdict(list)
    for token, glyph in sorted(training):
        direct[token].append(glyph)
    predictions = [(i, j, anchor, tokens[j], tuple(direct[tokens[j]]))
                   for i, span in enumerate(plan.spans[3:], 3)
                   for tokens in (f.TOKENS[plan.mode][span.formula],)
                   for j, anchor in f.anchor_cells(plan.mode, span.formula)]
    forecasts = [prediction + (bodies[plan.spans[prediction[0]].panel]
                               [plan.spans[prediction[0]].start + prediction[1]],) for prediction in predictions]
    all_edges = set(training)
    for span in plan.spans[3:]:
        all_edges.update(zip(*f.cells(bodies, plan, span)))

    def defects(edges):
        return len(edges) - len({a for a, _ in edges}), len(edges) - len({b for _, b in edges})

    return summarize(defects(training), defects(all_edges), forecasts, plan.mode)


def independent_outcome(bodies, plan):
    sources = f.CHUNKS if plan.mode else f.LITERALS
    groups = [tuple((token, bodies[span.panel][span.start + j])
                    for j, token in enumerate(sources[span.formula])) for span in plan.spans]
    training, full = f.join(groups[:3]), f.join(groups)
    known = tuple(dict.fromkeys(training))
    forecasts = []
    for i, span in enumerate(plan.spans[3:], 3):
        source = sources[span.formula]
        for anchor in ("BI", "SHMAKH"):
            if anchor not in source:
                continue
            first = source.index(anchor)
            count = 1 if plan.mode else len(anchor)
            for j in range(first, first + count):
                token, observed = groups[i][j]
                allowed = tuple(sorted(g for word, g in known if word == token))
                forecasts.append((i, j, anchor, token, allowed, observed))

    def incidence(edges):
        by_token = defaultdict(set)
        by_glyph = defaultdict(set)
        for word, glyph in edges:
            by_token[word].add(glyph)
            by_glyph[glyph].add(word)
        return (sum(len(options) - 1 for options in by_token.values()),
                sum(len(options) - 1 for options in by_glyph.values()))

    return summarize(incidence(training), incidence(full), forecasts, plan.mode)


def compare(bodies, check_bodies, plan):
    result = main_outcome(bodies, plan)
    assert result == independent_outcome(check_bodies, plan)
    return result


def counts(bodies, plans):
    rows = [compare(bodies, bodies, plan) for plan in plans]
    return {field: [sum(result[field][i] for result in rows) for i in range(len(ENDPOINTS))]
            for field in ("feasible", "calls")}


def controls(lengths, plans):
    audit = []
    for i, plan in enumerate(plans):
        original, _, chart, _ = plant(lengths, plan, 400 + i)
        used = {value for span in plan.spans for value in f.cells(original, plan, span)[1]} | {66}
        spare = next(g for g in range(83) if g not in used)
        train_b = next(span for span in plan.spans[:3] if span.formula == 1)
        held_b = next(span for span in plan.spans[3:] if span.formula == 1)
        held_index = plan.spans.index(held_b)
        defects_to_test = ((0, 0), (1, 0), (1, 0), (0, 1), (1, 1))
        combinations = ((False, False, False), (True, True, False), (False, True, False),
                        (False, False, True), (True, True, True))
        qualifications = []
        for modifiers, expected in zip(combinations, defects_to_test):
            add_training, add_held, merge = modifiers
            bodies = [list(body) for body in original]
            tail = len(f.TOKENS[plan.mode][1]) - 1
            for add, span in ((add_training, train_b), (add_held, held_b)):
                if add:
                    bodies[span.panel][span.start + tail] = spare
            if merge:
                left, right = ("BI", "AL") if plan.mode else ("B", "A")
                for span in plan.spans:
                    for j, token in enumerate(f.TOKENS[plan.mode][span.formula]):
                        if token == left:
                            bodies[span.panel][span.start + j] = chart[right]
            result = compare(bodies, bodies, plan)
            assert result["whole"] == expected
            assert result["training"] == (int(add_training), int(merge))
            target = next(row for row in result["forecasts"] if row[:2] == (held_index, tail))
            assert (spare in target[-2]) == add_training
            if add_held and not add_training:
                assert target[-1] not in target[-2]
            qualifications.append({key: value for key, value in result.items() if key != "forecasts"})
        audit.append(qualifications)
    return audit


def run(started_utc):
    started = perf_counter()
    protocol = f.NOTE.read_text().split("### Follow-up F —", 1)[1].split("\n## What was run", 1)[0]
    csv, (physical, _) = f.load_csv(), replay.load_physical()
    assert csv == physical
    eyes, check_eyes = f.body_values(csv), replay.body_values(physical)
    plans = tuple(f.plans(csv))
    assert plans == tuple(replay.plans(physical))
    calibration = controls(tuple(map(len, eyes)), plans)
    observed = [compare(eyes, check_eyes, plan) for plan in plans]
    clocks = active_columns(plans)
    suffix, column = [], []
    for i in range(NULL_COUNT):
        packet, _ = shuffle_suffix(eyes, i)
        replay.verify_shuffle(eyes, packet)
        suffix.append(counts(packet, plans))
        packet, _ = column_shuffle(eyes, clocks, i)
        verify_columns(check_eyes, packet, clocks)
        column.append(counts(packet, plans))
    calls = [sum(row["calls"][i] for row in observed) for i in range(len(ENDPOINTS))]
    tails = {law: [[1 + sum(bool(rep["calls"][i]) >= bool(calls[i]) for rep in samples), 1 + NULL_COUNT]
                   for i in range(len(ENDPOINTS))] for law, samples in (("suffix", suffix), ("column", column))}
    result = {"started_utc": started_utc, "protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
              "endpoints": ENDPOINTS, "calibration": calibration, "eye": observed, "calls": calls,
              "suffix": suffix, "column": column, "tails": tails, "elapsed_seconds": perf_counter() - started}
    (f.RESULTS / "relations.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")
    print({k: result[k] for k in ("calls", "tails", "elapsed_seconds")})


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--started-utc", required=True)
    run(p.parse_args().started_utc)
