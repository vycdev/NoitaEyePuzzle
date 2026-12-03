"""Certify short question trees and test continued synthetic confirmation."""

import argparse
import time
from collections import Counter

from anchors import (
    OUTPUT, ROOT, W012, Carriers, Catalogue, audit_menu, extend_bindings,
    verse_menu, write_receipt,
)
from ask_bindings import LegState, OracleAudit, analyze
from price import profiles, read


def expand(record, carriers, slots):
    profile, charts = profiles(record, carriers, slots)
    labels = frozenset(range(len(slots)))
    laws = [(text, tuple(LegState(leg.history, leg.stream, leg.observed, leg.forwards,
                                 labels - set(leg.forwards.values())) for leg in pair))
            for text, pairs in profile.items() for pair in pairs]
    return laws, charts


def replies(state, side, item):
    allowed = {}
    for text, pair in state:
        allowed[text] = allowed.get(text, 0) | sum(1 << value for value in pair[side].replies(item))
    return allowed


def separates(yields):
    seen = 0
    for flags in yields.values():
        if flags & seen:
            return False
        seen |= flags
    return True


def guaranteed(state, order, sides):
    if len({text for text, _ in state}) <= 1:
        return None
    return next(((side, item) for item in order for side in sides
                 if separates(replies(state, side, item))), None)


def possible_reply(state, side, item, glyph):
    return [(text, (a.bind(item, glyph), b) if side == 0 else (a, b.bind(item, glyph)))
            for text, (a, b) in state if glyph in (a, b)[side].replies(item)]


def get_representatives(state, side, labels):
    observed = frozenset(state[0][1][side].glyphs)
    free = labels - observed
    delegate = min(free) if free else None
    show = (*sorted(observed), *((delegate,) if delegate is not None else ()))
    return show, delegate, observed


def minimize(state, order, labels):
    one = guaranteed(state, order, (0, 1))
    if one:
        return {"depth": 1, "first": one, "second": {}}
    for item in order:
        for side in (0, 1):
            reps, delegate, observed = get_representatives(state, side, labels)
            branches = {}
            for glyph in reps:
                survivors = possible_reply(state, side, item, glyph)
                second = guaranteed(survivors, order, (1 - side,))
                if second is None and len({text for text, _ in survivors}) > 1:
                    break
                branches[glyph] = second
            else:
                return {"depth": 2, "first": (side, item), "second": branches,
                        "representative": delegate, "observed": observed}
    return {"depth": None}


def certify(audit, state, rule, names, truth):
    side, item = rule["first"]
    prep = [[], []]
    _, delegate, observed = get_representatives(state, side, audit.labels)

    def checked_reply(states, leg, binding, value):
        survivors = possible_reply(states, leg, binding, value)
        independent = [text for text, pair in states if extend_bindings(
            pair[leg].stream, pair[leg].glyphs, ((binding, value),)
        ) is not None]
        assert independent == [text for text, _ in survivors]
        audit.audit["literal_tree_branches"] += 1
        return survivors

    for glyph in audit.labels:
        result = checked_reply(state, side, item, glyph)
        if rule["depth"] == 1:
            assert len({text for text, _ in result}) <= 1
            continue
        canonical = glyph if glyph in observed else delegate
        next_question = rule["second"][canonical]
        if next_question is None:
            assert len({text for text, _ in result}) <= 1
        else:
            second_side, second_type = next_question
            assert second_side != side
            for follow in audit.labels:
                continuation = checked_reply(result, second_side, second_type, follow)
                assert len({text for text, _ in continuation}) <= 1
    actual = names[side][item]
    left = audit.apply(state, side, item, actual, prep)
    prep[side].append((item, actual))
    if rule["depth"] == 2:
        next_question = rule["second"][actual if actual in observed else delegate]
        if next_question:
            second_side, second_type = next_question
            answer = names[second_side][second_type]
            left = audit.apply(left, second_side, second_type, answer, prep)
            prep[second_side].append((second_type, answer))
    assert audit.replay(left, prep) == (truth,)


def depth_analysis(historical, fresh, catalogue, carriers, slots, order):
    lookup = {text: rows[0] for text, rows in catalogue.locations.items()}
    audit = OracleAudit(carriers, lookup, slots, order)
    data = {
        "historical": [row for row in historical["cases"] if len(row["answers"]["zero"]) > 1],
        "fresh": [row["copy"] for row in fresh["roster"] if row["truth"]
                  and len(row["copy"]["answers"]["zero"]) > 1],
    }
    all_tests = {}
    for name, packets in data.items():
        outcomes = []
        for record in packets:
            state, charts = expand(record, carriers, slots)
            rule = minimize(state, order, audit.labels)
            truth = record["sources"][0]["text"]
            n = len(slots)
            shifts = (7, 11)
            renaming = {
                "answers": {"zero": record["answers"]["zero"]},
                "observed": tuple(tuple((g + k) % n for g in leg)
                                  for leg, k in zip(record["observed"], shifts)),
                "generating_charts": tuple(tuple((g + k) % n for g in leg)
                                           for leg, k in zip(record["generating_charts"], shifts)),
            }
            second, changed = expand(renaming, carriers, slots)
            also = minimize(second, order, audit.labels)
            assert rule["depth"] == also["depth"] and rule.get("first") == also.get("first")
            for possibilities, names, proof in ((state, charts, rule), (second, changed, also)):
                if proof["depth"] is not None:
                    certify(audit, possibilities, proof, names, truth)
            if rule["depth"] == 2:
                del rule["observed"]
            outcomes.append({"source": truth, **rule})
        all_tests[name] = outcomes
    return {"cases": all_tests,
            "depths": {name: Counter(row["depth"] for row in rows) for name, rows in all_tests.items()},
            "audit": audit.audit, "witness_sha256": audit.digest.hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=("EN", "FI"))
    args = parser.parse_args()
    language = args.language
    start, clock = W012.utc(), time.monotonic()
    inputs = {}
    history, fresh, cohort = (read(OUTPUT / f"{language}_{kind}.json", inputs)
                              for kind in ("historical", "fresh", "population"))
    path = W012.CORPORA[language]
    placements, alphabet = verse_menu(language, path, inputs)
    replay, audit = audit_menu(language, ROOT / path)
    assert replay == placements and audit == set(alphabet)
    slots = tuple(map(tuple, fresh["chart_inventory"]))
    order = tuple(tuple(item) for item, _ in fresh["frequency_ranks"])
    order += tuple(item for item in slots if item not in order)
    catalogue = Catalogue(placements, replay)
    carriers = Carriers(row for row in placements if row.rune <= 25)
    proof = depth_analysis(history, fresh, catalogue, carriers, slots, order)
    print(language, "depth certificate", proof["depths"], proof["audit"], flush=True)
    full = analyze(history, fresh, cohort, catalogue, carriers, slots, order, fill_budget=True)
    result = {"start": start, "finish": W012.utc(), "seconds": time.monotonic() - clock,
              "inputs": inputs, "query_depth": proof, "confirmation": full}
    write_receipt(language, "confirmation", result)
    print(language, full["summary"], full["audit"], result["seconds"], flush=True)


if __name__ == "__main__":
    main()
