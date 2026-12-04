"""Finite conditional edit-letter ceiling under the full-source oracle."""

import random
import time
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations

from setup_w266 import (BOUNDARY, RESULTS, WORK, chart_table, load, no_doubles,
                        record, save, tagged, utc)
from source_oracle import legal_variant_rows, literal_source_search, script_of

SEED = 2661240
STAGES = ("AB", "ABC", "ABC_swap")


def label_pattern(seq):
    labels = {}
    return bytes(labels.setdefault(item, len(labels)) for item in seq)


def jointly_canonical(seq, retained, names):
    pool = {}
    return bytes(x if x in retained else pool.setdefault(x, names + len(pool)) for x in seq)


def swap_tables(movable):
    for x, y in combinations(sorted(movable), 2):
        preparation = bytearray(range(256))
        preparation[x], preparation[y] = y, x
        yield x, y, bytes(preparation)


def index_source(packet, source, full_chart, assigned, deadline):
    _, b, c = packet["registered"]
    width = len(b)
    word = packet["word"]
    a_at, b_at, c_at = [x - y for x, y in zip(packet["crib_cells"], packet["offsets"])]
    assert a_at == b_at == c_at
    known = {tag: full_chart[tag] for tag in tagged(source)}
    retained = set(known.values())
    n = len(full_chart)
    n_protected = set(c[:BOUNDARY] + c[c_at:c_at + len(word)])
    charts = tuple(swap_tables(set(range(n)) - n_protected))
    stand_alone, shared, legal = defaultdict(set), defaultdict(set), {}
    variants = 0
    for edits, variant in legal_variant_rows(source, packet["alphabet"]):
        if time.process_time() >= deadline:
            return None
        variants += 1
        if len(variant) < width or variant[b_at:b_at + len(word)] != word:
            continue
        tags = tagged(variant)
        if not no_doubles(tags):
            continue
        keys = tags[:width]
        path = script_of(edits)
        stand_alone[label_pattern(keys)].add(path)
        # Present known C tags keep their admissible glyph numbers. Fresh tags
        # are anonymous and their first-occurrence order is sufficient.
        unseen = {}
        signature = bytes(known[tag] if tag in known else unseen.setdefault(tag, n + len(unseen))
                          for tag in keys)
        shared[signature].add(path)
        if path == assigned:
            legal[edits[0][2]] = bytes(full_chart[tag] for tag in keys)
    return stand_alone, shared, legal, retained, n, charts, variants


def query(observed, tables, retained, n, index_ab, index_c, deadline):
    initial = index_ab[label_pattern(observed)]
    exact_shared = index_c[jointly_canonical(observed, retained, n)]
    compatible = set(exact_shared)
    if compatible != initial:
        symbols = set(observed)
        for x, y, transform in tables:
            if time.process_time() >= deadline:
                return None
            if x not in symbols and y not in symbols:
                continue
            changed = jointly_canonical(observed.translate(transform), retained, n)
            compatible.update(index_c.get(changed, ()))
            # A transposition preserves B's within-leg partition, so this is
            # already the complete upper set and further scans add nothing.
            if compatible == initial:
                break
    assert exact_shared <= compatible <= initial
    return {"AB": initial, "ABC": exact_shared, "ABC_swap": compatible}


def probability_tail(probabilities, target):
    masses = [Fraction(1, 1)]
    for p in probabilities:
        following = [Fraction(0, 1)] * (len(masses) + 1)
        for k, mass in enumerate(masses):
            following[k] += mass * (1 - p)
            following[k + 1] += mass * p
        masses = following
    assert sum(masses) == 1
    return sum(masses[target:], Fraction(0, 1))


def fraction_row(value):
    return {"exact": str(value), "decimal": float(value)}


def main():
    start, clock = utc(), time.perf_counter()
    inputs = load(RESULTS / "inputs.json")
    assert inputs["observations"] == record(WORK / "packets.json")
    assert inputs["answers"] == record(WORK / "answers.json")
    packets, truth = (load(WORK / f"{name}.json") for name in ("packets", "answers"))
    original = load(RESULTS / "source_oracle.json")["cases"]
    rng = random.Random(SEED)
    by_stage, cases, counts = defaultdict(list), {}, Counter()
    for ident, packet in packets.items():
        answer = truth[ident]
        if answer["arm"] != "plant":
            continue
        deadline = time.process_time() + 35
        full = chart_table(answer["charts"][1])
        text = answer["source"]["text"]
        assigned = script_of(answer["edits"])
        chosen = answer["edits"][0][2]
        indexed = index_source(packet, text, full, assigned, deadline)
        if indexed is None:
            cases[ident] = {"capped": "index"}
            continue
        ab, shared, legal, retained, n, tables, variants = indexed
        counts["indexed_variants"] += variants
        assert bytes(packet["registered"][1]) == legal[chosen]
        assert legal
        letter_checks = [choice for choice in legal if choice != chosen]
        trial = rng.choice(letter_checks) if letter_checks else chosen
        outputs = {}
        bounded = False
        for char, record_b in legal.items():
            decision = query(record_b, tables, retained, n, ab, shared, deadline)
            if decision is None:
                bounded = True
                break
            assert all(assigned in decision[stage] for stage in STAGES)
            outputs[char] = decision
        if bounded:
            cases[ident] = {"capped": "query"}
            continue
        for stage in STAGES:
            expected = {tuple(tuple(op) for op in ss) for ss in original[ident][stage]}
            assert outputs[chosen][stage] == expected, (ident, stage)
        a, _, c = packet["registered"]
        test_packet = {**packet, "registered": [a, list(legal[trial]), c]}
        direct, replay = literal_source_search(test_packet, text, full, deadline)
        counts.update(replay)
        if direct is None:
            cases[ident] = {"capped": "literal_replay"}
            continue
        for stage in STAGES:
            assert outputs[trial][stage] == direct[stage], (ident, trial, stage)
        counts["original_source_oracle_replays"] += 1
        counts["independent_counterfactual_replays"] += trial != chosen
        counts["draws"] += len(legal)
        row = {"language": answer["language"], "kind_site": assigned, "draws": len(legal),
               "audit_letter": trial, "exact": {}}
        for stage in STAGES:
            good = sum(result[stage] == {assigned} for result in outputs.values())
            by_stage[answer["language"], stage].append(Fraction(good, len(legal)))
            row["exact"][stage] = good
        cases[ident] = row
    summary = {}
    for (lg, stage), probs in by_stage.items():
        summary[f"{lg}.{stage}"] = {"cases": len(probs), "best_possible_count": sum(p > 0 for p in probs),
                                     "conditional_expected_count": fraction_row(sum(probs, Fraction(0, 1))),
                                     "conditional_probability_at_least_18": (
                                         fraction_row(probability_tail(probs, 18)) if len(probs) == 24 else None)}
    receipt = {"cases": cases, "summary": summary, "checks": counts, "seed": SEED,
               "start_utc": start, "end_utc": utc(), "seconds": time.perf_counter() - clock}
    save(RESULTS / "edit_census.json", receipt)
    print({"summary": summary, "checks": counts, "seconds": receipt["seconds"],
           "capped": {key: value["capped"] for key, value in cases.items() if "capped" in value}})


if __name__ == "__main__":
    main()
