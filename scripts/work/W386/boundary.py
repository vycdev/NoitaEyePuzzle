#!/usr/bin/env python3
"""Replay the one-cell edge ambiguity and exercise two interior receiver faults."""

from collections import Counter
import gzip
import json
import time

from framing import pools, reference_catalogue
from replay import masks, word_locations
from screen import GEN, HINT, RESULTS, TITLE, utc, write
from unframed import (
    MAX_TITLE, check_witness, controls, prefixes, projected_catalogue, reference_hint_pool, score_case,
)


def windows(bodies, truth):
    p, at = truth["train"]
    a, left = truth["left"]
    b, right = truth["right"]
    tc, hc = truth["title"], truth["hint"]
    return (bodies[p][at:at + len(tc)], bodies[a][left:left + len(hc)],
            bodies[b][right:right + len(hc)])


def edge_witness(positive, split, truth, projection):
    t, l, r = windows(positive, truth)
    _, _, changed = windows(split, truth)
    tc, hc = truth["title"], truth["hint"]
    chart = dict(zip(tc + hc, t + l))
    assert hc[:2] == ("T", "H") and hc.count("H") == 1 and "H" not in tc
    assert l == r and changed[0] != l[0] and changed[1:] == l[1:]
    chart["TH"] = chart.pop("H")
    suffix = ("TH",) + hc[2:]
    assert [chart[unit] for unit in tc + suffix + suffix] == t + l[1:] + changed[1:]
    p, at = truth["train"]
    title_window = positive[p][at:at + MAX_TITLE]
    forced = dict(next(bound for model, _, bound in projection(title_window) if model == "bounded"))
    calls = [(u, word) for u, g, word in zip(suffix, l[1:], word_locations(HINT, suffix))
             if forced.get(u) == g]
    assert len(calls) >= 4 and len(set(calls)) > len({u for u, _ in calls})
    return len(calls)


def run():
    began, before = utc(), time.process_time()
    with gzip.open(GEN / "frame_catalogue.json.gz", "rt", encoding="utf-8") as handle:
        title = {tuple(key): list(map(tuple, values)) for key, values in map(json.loads, handle)}
    hint = pools()
    reference_title, reference_hint = reference_catalogue(TITLE), reference_hint_pool()
    project = projected_catalogue(title)
    alternate = projected_catalogue(reference_title, independent=True)
    source = list(controls())
    results = []
    for pair in range(0, len(source), 2):
        tag, bodies, truth = source[pair]
        _, split, _ = source[pair + 1]
        fixed_calls = edge_witness(bodies, split, truth, project)
        p, start = truth["right"]
        row = dict(id=tag, edge_forecasts=fixed_calls)
        for fault in ("interior_split", "interior_swap"):
            altered = [body.copy() for body in bodies]
            sequence = altered[p]
            if fault == "interior_split":
                used = set(sum(windows(bodies, truth), []))
                j = start + 10
                sequence[j] = min(set(range(83)) - used - set(sequence[j - 1:j + 2]))
            else:
                one, two = start + 7, start + 13
                sequence[one], sequence[two] = sequence[two], sequence[one]
                assert Counter(bodies[p]) == Counter(sequence)
            assert all(a != b for a, b in zip(sequence, sequence[1:]))
            t, local, target = windows(altered, truth)
            tc, hc = truth["title"], truth["hint"]
            assert masks(tc + hc + hc) != masks(t + local + target)
            prefix = prefixes(altered)
            outcome, witness = score_case(altered, prefix, title, hint, project)
            reference = score_case(altered, prefix, reference_title, reference_hint, alternate, True)
            assert (outcome, witness) == reference
            if witness is not None:
                check_witness(altered, witness)
            row[fault] = dict(totals=outcome, best=witness)
            if time.process_time() - before > 120:
                raise TimeoutError("interior control CPU cap")
        results.append(row)
    write(RESULTS / "boundary.json", dict(started=began, finished=utc(),
                                          cpu=time.process_time() - before, rows=results))


if __name__ == "__main__":
    run()
