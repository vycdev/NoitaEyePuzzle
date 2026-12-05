"""Replay W425's loose literal fits and test a repeat-preserving relabel null."""

import json
import random
from collections import Counter, defaultdict
from fractions import Fraction
from math import factorial
from time import perf_counter

from replay import check_physical, independent_sources, same_equalities
from screen import GLYPHS, JSON, OUT, PANELS, body_and_rows, read_csv, sources, write_receipt
from separator import end, replay_span
from separator_membership import census, judge_frame


def strata(body):
    fixed = set(body[:25])
    counts = Counter(body)
    buckets = defaultdict(list)
    for glyph in GLYPHS:
        if glyph not in fixed:
            buckets[counts[glyph]].append(glyph)
    return tuple(tuple(group) for group in buckets.values())


def draw(bodies, seed):
    rng = random.Random(seed)
    shuffled = []
    for body in bodies:
        rename = {}
        for group in strata(body):
            reordered = list(group)
            rng.shuffle(reordered)
            rename.update(zip(group, reordered))
        revised = tuple(rename.get(glyph, glyph) for glyph in body)
        assert revised[:25] == body[:25]
        assert Counter(revised) == Counter(body)
        assert len(revised) == len(body) and same_equalities(body, revised)
        assert all(a != b for a, b in zip(revised, revised[1:]))
        shuffled.append(revised)
    return tuple(shuffled)


def replay_one(bodies, words, sites):
    fields = []
    occupied = defaultdict(set)
    meanings = {}
    chart = defaultdict(set)
    named = defaultdict(set)
    raw_signature = []
    literal_signature = []
    widths = tuple(map(len, words))
    for panel, t, h in sorted(sites, key=lambda row: row[1][0] > row[2][0]):
        for field, where, width, word in zip(("title", "companion"), (t, h), widths, words):
            at, skipped = where
            span, extra = replay_span(bodies[panel], at, skipped, width)
            physical = bodies[panel][at:end(at, skipped, width)]
            assert span == tuple(physical[i] for i in range(len(physical)) if i != skipped)
            occupied[panel].update(physical)
            raw_signature.append((at, skipped, physical))
            literal_signature.append(span)
            for token, glyph in zip(word, span):
                assert meanings.setdefault(glyph, token) == token
                chart[token].add(glyph)
                if field == "title":
                    named[token].add(glyph)
            fields.append({"panel": PANELS[panel], "field": field, "start": at, "skipped": skipped,
                           "extra": extra, "physical": physical, "retained": span})
    for row in fields:
        word = words[row["field"] == "companion"]
        align = row["retained"]
        assert tuple(meanings[glyph] for glyph in align) == word
        aliases = {token: sorted(values) for token, values in chart.items()}
        encoded = tuple(aliases[token][aliases[token].index(glyph)] for token, glyph in zip(word, align))
        assert encoded == align
        if row["field"] == "companion":
            forecast = [(i, sorted(named[token]), glyph) for i, (token, glyph) in
                        enumerate(zip(word, align)) if token in named]
            assert len(forecast) == 4 and all(glyph in choices for _, choices, glyph in forecast)
            row["forecast"] = forecast
        if row["extra"] is not None:
            skip = row["skipped"]
            encoded = encoded[:skip] + (row["extra"],) + encoded[skip:]
        assert encoded == row["physical"]
    cap = max(map(len, chart.values()))
    assert cap == judge_frame(bodies, words, sites, independent=True)[1]
    return ({"fields": fields, "cap": cap,
             "chart": [[token, sorted(values)] for token, values in sorted(chart.items())]},
            tuple(literal_signature), tuple(raw_signature), occupied)


def exact_unchanged(bodies, labels):
    probability = Fraction(1)
    factors = []
    for panel, used in sorted(labels.items()):
        for group in strata(bodies[panel]):
            n = len(group)
            fixed = tuple(sorted(set(group) & used))
            k = len(fixed)
            if not k:
                continue
            probability *= Fraction(factorial(n - k), factorial(n))
            factors.append((PANELS[panel], n, fixed))
    return {"chance": str(probability), "factors": factors}


def main():
    started = perf_counter()
    normalized = sources()
    assert normalized == independent_sources()
    raw = read_csv()
    check_physical(JSON, raw, PANELS)
    bodies = tuple(body_and_rows(raw[panel])[0] for panel in PANELS)
    words = normalized["stripped"]
    parent = json.loads((OUT / "separator_membership.json").read_text())
    target_score = tuple(parent["eye"]["score"])
    sites = [tuple((panel, tuple(t), tuple(h)) for panel, t, h in witness[0])
             for witness in parent["eye"]["witnesses"]]
    field_receipts = []
    literal_keys = set()
    physical_keys = set()
    joint_labels = defaultdict(set)
    for layout in sites:
        info, literal, physical, labels = replay_one(bodies, words, layout)
        other, literal_other, physical_other, _ = replay_one(bodies, normalized["accent"], layout)
        assert (literal, physical) == (literal_other, physical_other)
        assert info["cap"] == other["cap"]
        info["unchanged_probability"] = exact_unchanged(bodies, labels)
        field_receipts.append(info)
        literal_keys.add(literal)
        physical_keys.add(physical)
        for panel, values in labels.items():
            joint_labels[panel].update(values)
    whole_unchanged = exact_unchanged(bodies, joint_labels)

    scores = []
    stopped = None
    for k in range(199):
        if perf_counter() - started > 900:
            stopped = "900-second elapsed budget exhausted"
            break
        packet = draw(bodies, 42590000 + k)
        null = census(packet, words, replay=k in (0, 198))
        if k not in (0, 198) and null["score"] >= target_score:
            assert null == census(packet, words, replay=True)
        on_sites = [judge_frame(packet, words, layout, independent=True) for layout in sites]
        scores.append({"score": null["score"], "counts": null["counts"], "on_sites": on_sites})

    fraction = [1 + sum(row["score"] >= target_score for row in scores), 200] if not stopped else None
    survival = [sum(row["on_sites"][i][1] is not None for row in scores) for i in range(len(sites))]
    both = sum(all(item[1] is not None for item in row["on_sites"]) for row in scores)
    receipt = {"literal_groups": len(literal_keys), "physical_groups": len(physical_keys),
               "witnesses": field_receipts, "joint_unchanged_probability": whole_unchanged,
               "null_scores": scores, "survival": survival, "all_survive": both,
               "inclusive_tail": fraction, "cap": stopped, "elapsed_seconds": perf_counter() - started}
    write_receipt("witness_replay.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key != "null_scores"}, indent=2))


if __name__ == "__main__":
    main()
