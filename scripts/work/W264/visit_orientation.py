"""Exhaustive orientation-sensitive room partitions, with local incompatibility witnesses."""

import csv
import hashlib
import json
import random
from collections import Counter, defaultdict
from itertools import groupby
from math import comb
from time import perf_counter

from replay import load_literal
from screen import CSV_INPUT, RESULT, inputs
from visit_menu import (PROJECTIONS, TRAVERSALS, independently_measure, measure,
                        physical_layout, sampled_panel)

SEED = 2641904
NULL_COUNT = 39


def partitions(size):
    def extend(prefix, rooms):
        if len(prefix) == size:
            if rooms > 1:
                yield prefix
            return
        for value in range(rooms + 1):
            yield from extend(prefix + (value,), max(rooms, value + 1))

    yield from extend((0,), 1)


def bell(size):
    values = [1]
    for n in range(size):
        values.append(sum(comb(n, k) * values[k] for k in range(n + 1)))
    return values[-1]


def encode(panel_glyphs, orientations, slot):
    return tuple(5 * orient + digits[slot] for digits, orient in zip(panel_glyphs, orientations))


def dense(raw):
    alphabet = sorted({token for tape in raw for token in tape})
    chart = {token: i for i, token in enumerate(alphabet)}
    return alphabet, tuple(bytes(chart[item] for item in tape) for tape in raw)


def corpus_streams(glyphs, paths, orientations, route, slot):
    tapes = []
    for i, panel in enumerate(glyphs):
        token_sequence = encode(panel, orientations[i], slot)
        tapes.append(tuple(token_sequence[j] for j in paths[i][route]))
    return dense(tapes)


def csv_paths(panels):
    _, literal = load_literal()
    rows = defaultdict(lambda: defaultdict(list))
    with CSV_INPUT.open(newline="") as handle:
        for row in csv.DictReader(handle):
            rows[row["message"]][int(row["row_pair"])].append((int(row["index"]), row["type"]))
    paths = []
    oriented = []
    for panel in panels:
        groups = rows[panel.name]
        canon = [item for _, group in sorted(groups.items()) for item in group]
        forward = [[idx for idx, kind in group if kind == "up"] for _, group in sorted(groups.items())]
        backward = [[idx for idx, kind in group[::-1] if kind == "down"]
                    for _, group in sorted(groups.items())]
        local = [idx for a, b in zip(forward, backward) for idx in a + b]
        joined = [idx for group in forward + backward for idx in group]
        paths.append(tuple(tuple(idx for idx in path if idx) for path in
                           ([idx for idx, _ in canon], local, joined)))
        oriented.append(tuple(0 if kind == "up" else 1 for _, kind in canon))
    return paths, oriented, [tuple(tri[2] for tri in literal[panel.name]) for panel in panels], literal


def contradiction(sequence):
    position = 0
    found = {}
    previous = None
    for label, group in groupby(sequence):
        start = position
        length = len(list(group))
        position += length
        if start == 0 or position == len(sequence):
            continue
        prior = found.setdefault(label, (start, length))
        if prior[1] != length:
            return "fixed_length", prior, (start, length)
        if previous is not None and previous[1] == length:
            return "equal_neighbors", previous, (start, length)
        previous = start, length
    return None


def verify_witness(raw, labels, witness):
    kind, (a, alen), (b, blen) = witness
    clip = [labels[token] for token in raw[a - 1:b + blen + 1]]
    bounds = [i + a - 1 for i in range(1, len(clip)) if clip[i - 1] != clip[i]]
    runs = {lo: (hi - lo, clip[lo - a + 1]) for lo, hi in zip(bounds, bounds[1:])}
    assert runs[a][0] == alen and runs[b][0] == blen
    if kind == "fixed_length":
        assert runs[a][1] == runs[b][1] and alen != blen
    else:
        assert kind == "equal_neighbors"
        assert a + alen == b and runs[a][1] != runs[b][1] and alen == blen


def independent_exact(tapes):
    profiles = [independently_measure(tape) for tape in tapes]
    if not all(profiles[6:]) or sum(map(len, profiles[6:])) < 10:
        return False
    lookup = {}
    for profile in profiles[:6]:
        for room, length in profile:
            lookup.setdefault(room, length)
    return all(all(lookup.get(room) == length for room, length in panel)
               and all(left[1] != right[1] for left, right in zip(panel, panel[1:]))
               for panel in profiles)


def exact(tapes):
    counts, exposed = measure(tapes)
    return exposed and all(counts[i] == 0 for i in (1, 3, 5, 7))


def controls(paths, orientations):
    summary = []
    catalog = tuple((d + kind) % 3 for kind in range(2) for d in range(5))
    cycle = (0, 1, 1, 2, 2, 2)
    for route, slot in PROJECTIONS:
        tapes = []
        for panel_paths, types in zip(paths, orientations):
            path = panel_paths[route]
            payload = [(0, 0, 0)] * len(types)
            for clock, index in enumerate(path):
                kind = types[index]
                choices = [d for d in range(5) if catalog[kind * 5 + d] == cycle[clock % len(cycle)]]
                digits = [(clock + j) % 5 for j in range(3)]
                digits[slot] = choices[clock % len(choices)]
                payload[index] = tuple(digits)
            tokens = encode(payload, types, slot)
            tapes.append([catalog[tokens[index]] for index in path])
        assert exact(tapes) and independent_exact(tapes)
        mutant = [list(row) for row in tapes]
        mutant[6][2] = 2
        assert not exact(mutant) and not independent_exact(mutant)
        summary.append({"route": TRAVERSALS[route], "slot": slot, "map": catalog})
    return summary


def physical_witness(witness, route, paths, eye_trigrams):
    reason, first, second = witness
    output = []
    for start, length in (first, second):
        window = paths[0][route][start - 1:start + length + 1]
        output.append({"start": start, "length": length, "boundary_and_run": [eye_trigrams[j] for j in window]})
    return {"reason": reason, "visits": output}


def exhaust(glyphs, paths, orientation, replay_data=None):
    summaries = []
    for route, slot in PROJECTIONS:
        tokens, tapes = corpus_streams(glyphs, paths, orientation, route, slot)
        if replay_data is not None:
            paths_alt, orientation_alt, glyphs_alt, literal, first_panel = replay_data
            tokens_alt, independent = corpus_streams(glyphs_alt, paths_alt, orientation_alt, route, slot)
            assert tokens == tokens_alt and tapes == independent
        digest = hashlib.sha256()
        count = pairs_checked = 0
        witnesses = Counter()
        examples = {}
        exact_partitions = []
        later_checks = []
        for book in partitions(len(tokens)):
            count += 1
            chart = bytes(book) + bytes(range(len(book), 256))
            first = tapes[0].translate(chart)
            witness = contradiction(first)
            if witness is not None:
                reason, _, _ = witness
                witnesses[reason] += 1
                if replay_data is not None:
                    verify_witness(independent[0], book, witness)
                    pairs_checked += 1
                    digest.update(bytes(book) + repr(witness).encode("ascii") + b"\n")
                    if reason not in examples:
                        examples[reason] = {"book": book,
                                            **physical_witness(witness, route, paths_alt, literal[first_panel])}
                continue
            mapped = (first,) + tuple(row.translate(chart) for row in tapes[1:])
            passes = exact(mapped)
            if replay_data is not None:
                assert passes == independent_exact(tuple(row.translate(chart) for row in independent))
                counts, exposed = measure(mapped)
                later_checks.append({"book": book, "counts": counts, "exposed": exposed})
            if passes:
                if replay_data is None:
                    return True
                exact_partitions.append(book)
        assert count == bell(len(tokens)) - 1
        summaries.append({"route": TRAVERSALS[route], "slot": slot, "tokens": tokens, "partitions": count,
                          "contradictions_in_first_panel": dict(witnesses), "replayed": pairs_checked,
                          "replay_sha256": digest.hexdigest(), "examples": examples,
                          "later_checks": later_checks, "exact_partitions": exact_partitions})
    return summaries if replay_data is not None else False


def main():
    started = perf_counter()
    panels = inputs()
    paths, strata, glyphs = physical_layout(panels)
    oriented = [tuple(coords[0][0] % 2 for coords in panel.trigrams) for panel in panels]
    planted = controls(paths, oriented)
    independent = (*csv_paths(panels), panels[0].name)
    summaries = exhaust(glyphs, paths, oriented, independent)
    null = None
    if any(row["exact_partitions"] for row in summaries):
        rng = random.Random(SEED)
        hits = 0
        for _ in range(NULL_COUNT):
            replica = [sampled_panel(panel, groups, rng)[0] for panel, groups in zip(glyphs, strata)]
            hits += exhaust(replica, paths, oriented)
        null = {"hits": hits, "p": (1 + hits) / (1 + NULL_COUNT)}
    result = {"seconds": perf_counter() - started, "controls": planted, "results": summaries, "null": null,
              "menu_size": sum(row["partitions"] for row in summaries),
              "first_panel_rejects": sum(sum(row["contradictions_in_first_panel"].values()) for row in summaries),
              "surviving": sum(len(row["exact_partitions"]) for row in summaries)}
    (RESULT / "visit_orientation.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key not in {"controls", "results"}}))


if __name__ == "__main__":
    main()
