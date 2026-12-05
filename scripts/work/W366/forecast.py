"""Leave one formula out of East training and score its sealed counterpart forecast."""

import argparse
import hashlib
import json
from collections import Counter
from itertools import product
from time import perf_counter
from typing import NamedTuple

import formulas as f
import replay
from conditional import MARKER
from damage import PAIR
from repair import active_columns, column_shuffle, verify_columns
from run import NULL_COUNT, plant, shuffle_suffix

ENDPOINTS = ("omitted_only", "cross_panel", "omitted_complete")


class Plan(NamedTuple):
    layout: f.Plan
    omit: int
    training: tuple
    predicted: tuple


def plan_menu(layouts):
    for layout in layouts:
        for omit in range(3):
            training = tuple(i for i, span in enumerate(layout.spans[:3]) if span.formula != omit)
            withheld = next(i for i, span in enumerate(layout.spans[:3]) if span.formula == omit)
            predicted = []
            for i, span in enumerate(layout.spans):
                if i in training:
                    continue
                anchor_cells = f.anchor_cells(layout.mode, span.formula)
                for name in sorted({anchor for _, anchor in anchor_cells}):
                    counterpart = PAIR[name, span.formula]
                    if counterpart == omit:
                        continue
                    donor = next(t for t in training if layout.spans[t].formula == counterpart)
                    indexes = tuple(j for j, anchor in anchor_cells if anchor == name)
                    predicted.append((i, name, donor, indexes))
            yield Plan(layout, withheld, training, tuple(predicted))


def endpoints(predictions, omitted, mode, can_extend):
    entire = [(target, anchor, all(p == q for _, p, q in cells))
              for target, anchor, _, cells in predictions]
    local = [ok for i, _, ok in entire if i == omitted]
    right = sum(p == q for _, _, _, cells in predictions for _, p, q in cells)
    early = bool(local) and all(local)
    cross = (early and all(ok for _, _, ok in entire) and
             {anchor for _, anchor, ok in entire if ok} == {"BI", "SHMAKH"} and right >= (8, 4)[mode])
    return early, cross, cross and can_extend


def main_outcome(eyes, plan):
    layout = plan.layout
    training = tuple(f.cells(eyes, layout, layout.spans[i]) for i in plan.training)
    left, right = tuple(f.join(x) for x in zip(*training))
    bind, conflict = f.chart(left, right)
    if conflict is not None:
        return None
    # Generate all forecast glyphs before reading the omitted and held spans.
    construction = [(i, name, donor, tuple((j, bind[f.TOKENS[layout.mode][layout.spans[i].formula][j]])
                                            for j in indexes))
                    for i, name, donor, indexes in plan.predicted]
    checked = [(i, name, donor, tuple((j, predicted, eyes[layout.spans[i].panel][layout.spans[i].start + j])
                                    for j, predicted in cells)) for i, name, donor, cells in construction]
    omitted, actual = f.cells(eyes, layout, layout.spans[plan.omit])
    can_extend = f.chart(left + omitted, right + actual)[1] is None
    return {"chart": bind, "predictions": checked, "can_extend": can_extend,
            "endpoints": endpoints(checked, plan.omit, layout.mode, can_extend)}


def audited_outcome(eyes, plan):
    layout = plan.layout
    sources = f.CHUNKS if layout.mode else f.LITERALS
    words = [sources[span.formula] for span in layout.spans]
    left = tuple(token for i in plan.training for token in words[i])
    right = tuple(eyes[layout.spans[i].panel][layout.spans[i].start + j]
                  for i in plan.training for j in range(len(words[i])))
    if replay.signature(left) != replay.signature(right):
        return None
    prediction = []
    for i, anchor, donor in product(range(len(words)), ("BI", "SHMAKH"), plan.training):
        if i in plan.training or layout.spans[i].formula == layout.spans[donor].formula:
            continue
        if anchor not in words[i] or anchor not in words[donor]:
            continue
        width = 1 if layout.mode else len(anchor)
        q = words[i].index(anchor)
        t = words[donor].index(anchor)
        held, source = layout.spans[i], layout.spans[donor]
        cells = tuple((q + j, eyes[source.panel][source.start + t + j],
                       eyes[held.panel][held.start + q + j]) for j in range(width))
        prediction.append((i, anchor, donor, cells))
    omitted = layout.spans[plan.omit]
    actual = eyes[omitted.panel][omitted.start:omitted.start + len(words[plan.omit])]
    can_extend = replay.signature(left + tuple(words[plan.omit])) == replay.signature(right + tuple(actual))
    names = {token: right[left.index(token)] for token in left}
    matched_local = [all(expected == actual for _, expected, actual in cells)
                     for i, _, _, cells in prediction if i == plan.omit]
    exact_omitted = bool(matched_local) and all(matched_local)
    total = sum(len(cells) for _, _, _, cells in prediction)
    cross = (exact_omitted and len({anchor for _, anchor, _, _ in prediction}) == 2 and
             total >= (8, 4)[layout.mode] and
             not any(a != b for _, _, _, cells in prediction for _, a, b in cells))
    return {"chart": names, "predictions": prediction, "can_extend": can_extend,
            "endpoints": (exact_omitted, cross, cross and can_extend)}


def compare(eyes, check_eyes, plan):
    result = main_outcome(eyes, plan)
    assert result == audited_outcome(check_eyes, plan)
    return result


def count(packet, check_packet, plans):
    found = [compare(packet, check_packet, plan) for plan in plans]
    return tuple(sum(row is not None and row["endpoints"][i] for row in found) for i in range(len(ENDPOINTS)))


def controls(lengths, plans):
    audit = Counter()
    for i, plan in enumerate(plans):
        positive, _, _, _ = plant(lengths, plan.layout, 300 + i)
        observed = compare(positive, positive, plan)
        assert observed["endpoints"] == (True, True, True)
        audit["positive"] += 1
        occupied = {g for span in plan.layout.spans for g in f.cells(positive, plan.layout, span)[1]} | {MARKER}
        span = plan.layout.spans[plan.omit]
        indexes = f.anchor_cells(plan.layout.mode, span.formula)
        j = next(index for index, anchor in indexes if anchor == ("SHMAKH" if span.formula == 1 else "BI"))
        packet = [list(body) for body in positive]
        packet[span.panel][span.start + j] = next(g for g in range(83) if g not in occupied)
        packet = tuple(map(tuple, packet))
        assert f.chart(*f.cells(packet, plan.layout, span))[1] is None
        negative = compare(packet, packet, plan)
        assert observed["chart"] == negative["chart"] and negative["endpoints"] == (False, False, False)
        audit["mismatch"] += 1
    return dict(audit)


def run(started_utc):
    started = perf_counter()
    protocol = f.NOTE.read_text().split("### Follow-up D —", 1)[1].split("\n### Follow-up", 1)[0]
    protocol = protocol.split("\n## What was run", 1)[0].split("\n#### Outcome", 1)[0]
    raw_csv, (raw_physical, _) = f.load_csv(), replay.load_physical()
    eyes, check_eyes = f.body_values(raw_csv), replay.body_values(raw_physical)
    layouts = tuple(f.plans(raw_csv))
    assert raw_csv == raw_physical and layouts == tuple(replay.plans(raw_physical))
    plans = tuple(plan_menu(layouts))
    fixtures = controls(tuple(map(len, eyes)), plans)
    observed = [compare(eyes, check_eyes, plan) for plan in plans]
    summary = tuple(sum(row is not None and row["endpoints"][i] for row in observed) for i in range(len(ENDPOINTS)))
    clocks = active_columns(layouts)
    column, suffix = [], []
    for i in range(NULL_COUNT):
        packet, _ = column_shuffle(eyes, clocks, i)
        verify_columns(check_eyes, packet, clocks)
        column.append(count(packet, packet, plans))
        packet, _ = shuffle_suffix(eyes, i)
        replay.verify_shuffle(check_eyes, packet)
        suffix.append(count(packet, packet, plans))
    tails = {null: [[1 + sum(bool(rep[i]) >= bool(summary[i]) for rep in samples), 1 + NULL_COUNT]
                    for i in range(len(ENDPOINTS))] for null, samples in (("column", column), ("suffix", suffix))}
    result = {"started_utc": started_utc, "protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
              "endpoints": ENDPOINTS, "fixtures": fixtures, "eye_calls": summary,
              "eye": observed, "column": column, "suffix": suffix, "tails": tails,
              "elapsed_seconds": perf_counter() - started}
    (f.RESULTS / "forecast.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")
    print({k: result[k] for k in ("eye_calls", "fixtures", "tails", "elapsed_seconds")})


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--started-utc", required=True)
    run(cli.parse_args().started_utc)
