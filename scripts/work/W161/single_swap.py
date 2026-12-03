"""Exhaust one-transposition alternatives to the third copy's chart."""

import time
from collections import Counter, defaultdict
from itertools import combinations

from chart_controls import classify, contradicts, partial, survives_by_partition
from design import ARMS, BOUNDARY, OBSERVED, RESULTS, TYPES, WORK, apply, load, no_doubles, record, save, tagged, utc
from unknown_replay import ENCRYPT


def cache_case(packet, answer, call, c_pairs):
    b = packet["observed"][1]
    variants = []
    for arm, source in call["calls"]["AB"]["survivors"]:
        pairs = set(zip(tagged(source), b))
        constraints = partial(pairs)
        bad = {name for name, glyph in c_pairs.items() if contradicts(constraints, (name, glyph))}
        variants.append((arm, source, pairs, constraints, bad))
    planted = apply(packet["intact"], answer["edits"])
    assert sum(arm == answer["arm"] and source == planted for arm, source, *_ in variants) == 1
    return variants, (answer["arm"], planted)


def evaluate(cached, changed, swaps, c_links):
    accepted = []
    for arm, source, _, chart, old in cached:
        if old - swaps or any(contradicts(chart, arrow) for arrow in changed):
            continue
        accepted.append((arm, source))
    direct = [(arm, source) for arm, source, pairs, _, _ in cached
              if survives_by_partition(pairs | c_links)]
    assert accepted == direct
    return accepted


def main():
    utc_begin, clock = utc(), time.perf_counter()
    assert load(RESULTS / "seal.json")["predictions"] == record(WORK / "calls.json")
    assert load(RESULTS / "inputs.json")["edit_manifest"] == record(WORK / "edits.json")
    packets, truth, calls = (load(WORK / f"{n}.json") for n in ("packets", "edits", "calls"))
    groups = defaultdict(list)
    for ident, row in truth.items():
        groups[row["language"], row["source"]["rune"], row["source"]["offset"]].append(ident)
    totals, examples = defaultdict(Counter), {}
    audit = Counter()
    for ids in groups.values():
        first = ids[0]
        text = packets[first]["intact"]
        alphabet = packets[first]["alphabet"]
        kinds = tagged(text)
        before = packets[first]["observed"][2]
        c_pairs = dict(zip(kinds, before))
        chart = {(x, phase): glyph for x, phase, glyph in truth[first]["charts"][1]}
        cases = {ident: cache_case(packets[ident], truth[ident], calls[ident], c_pairs) for ident in ids}
        base_links = set(c_pairs.items())
        unchanged = {ident: evaluate(cached, [], set(), base_links) for ident, (cached, _) in cases.items()}
        for label, cutoff in (("fix_core", BOUNDARY), ("fix_16", BOUNDARY + OBSERVED)):
            eligible = sorted(set(chart) - set(kinds[:cutoff]))
            for x, y in combinations(eligible, 2):
                swaps = {x, y}
                changed = [(key, chart[other]) for key, other in ((x, y), (y, x)) if key in c_pairs]
                c_links = set((c_pairs | dict(changed)).items())
                audit[label, "chart_swaps"] += 1
                audit[label, "visible_swaps"] += bool(changed)
                for ident, (cached, planted) in cases.items():
                    kept = evaluate(cached, changed, swaps, c_links) if changed else unchanged[ident]
                    audit[label, "source_checks"] += len(cached)
                    audit[label, "distinct_observation_checks"] += len(cached) if changed else 0
                    kind = planted[0]
                    counts = totals[label, kind]
                    counts["swaps"] += 1
                    if not changed:
                        continue
                    predicted = classify(kept)
                    wrong = predicted is not None and predicted != kind
                    counts["visible"] += 1
                    counts["empty"] += not kept
                    counts["lost_plant"] += planted not in kept
                    counts["wrong_singleton"] += wrong
                    counts["false_one_edit"] += wrong and predicted in TYPES
                    if wrong:
                        counterfactual = chart | {x: chart[y], y: chart[x]}
                        _, b, _ = packets[ident]["observed"]
                        new_c = ENCRYPT(text, counterfactual)
                        body = truth[ident]
                        front, tail = body["carriers"][2]
                        if new_c[-1] == tail[0]:
                            disallowed = {new_c[-1], tail[1], body["carriers"][0][1][0]}
                            replacement = next(label for label in sorted(chart.values()) if label not in disallowed)
                            tail = [replacement, *tail[1:]]
                        new_body = front + new_c + tail
                        assert len(new_body) == len(body["bodies"][2]) and no_doubles(new_body)
                        direct_after_encrypt = [
                            (arm, variant) for arm, variant, *_ in cached
                            if survives_by_partition(list(zip(tagged(variant), b)) + list(zip(kinds, new_c)))
                        ]
                        assert direct_after_encrypt == kept
                        for k, variant in kept:
                            partial_table, _ = partial(list(zip(tagged(variant), b)) + list(zip(kinds, new_c)))
                            rest = sorted(set(chart) - set(partial_table))
                            remaining = sorted(set(range(3 * len(alphabet))) - set(partial_table.values()))
                            fitted = partial_table | dict(zip(rest, remaining))
                            assert ENCRYPT(variant, fitted)[:len(b)] == b
                            assert ENCRYPT(text, fitted) == new_c
                        examples.setdefault((label, kind, predicted), {
                            "packet": ident, "type_a": x, "type_b": y, "survivor_count": len(kept),
                            "witness_source": kept[0][1]})
    out = {"tallies": {label: {arm: totals[label, arm] for arm in ARMS}
                       for label in ("fix_core", "fix_16")},
           "witness_examples": {" ".join(tags): row for tags, row in examples.items()},
           "audit": {" ".join(pair): n for pair, n in audit.items()},
           "start_utc": utc_begin, "end_utc": utc(), "seconds": time.perf_counter() - clock}
    save(RESULTS / "single_swap.json", out)
    print({"tallies": out["tallies"], "audit": out["audit"], "seconds": out["seconds"]})


if __name__ == "__main__":
    main()
