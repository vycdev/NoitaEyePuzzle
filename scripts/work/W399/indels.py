"""Bounded post-stem stream alignment for two stationary homophonic cribs."""

from __future__ import annotations

import json
import random
from collections import Counter, defaultdict
from itertools import combinations
from time import perf_counter
from typing import NamedTuple

from scripts.work.W399 import homophones, screen as run

BUDGET = 3
FULL_MASK = (1 << 83) - 1


class Alignment(NamedTuple):
    pairs: tuple
    deleted: tuple
    skipped: tuple
    consumed: int


def alignments(raw, source, budget=BUDGET, stem=9):
    """Enumerate canonical edit paths using only the supplied text and tape."""
    if len(raw) < stem:
        return
    chart = homophones.inverse(raw[:stem], source[:stem])
    if chart is None:
        return
    pairs = [(i, i) for i in range(stem)]
    deleted = []
    skipped = []

    def visit(i, j, remaining, skip_pending):
        if len(source) - i > len(raw) - j + remaining:
            return
        if i == len(source):
            if not skip_pending:
                yield Alignment(tuple(pairs), tuple(deleted), tuple(skipped), j)
            return
        if j < len(raw):
            glyph, char = raw[j], source[i]
            prior = chart.get(glyph)
            if prior is None or prior == char:
                chart[glyph] = char
                pairs.append((i, j))
                yield from visit(i + 1, j + 1, remaining, False)
                pairs.pop()
                if prior is None:
                    del chart[glyph]
        if remaining and not skip_pending:
            deleted.append(i)
            yield from visit(i + 1, j, remaining - 1, False)
            deleted.pop()
        if remaining and j + 1 < len(raw):
            skipped.append(j)
            yield from visit(i, j + 1, remaining - 1, True)
            skipped.pop()

    yield from visit(stem, stem, budget, False)


def geometry(atlas, lengths):
    for place in run.placements(atlas):
        length = place.legs[0][2] - place.legs[0][1]
        for move in range(length - 8):
            starts = tuple((panel, begin + move) for panel, begin, _ in place.legs)
            if all(begin + 39 - BUDGET <= lengths[panel] for panel, begin in starts):
                yield (*place.key, move), starts


def typed_alignment(raw, source, path):
    chart = {raw[j]: source[i] for i, j in path.pairs}
    teacher = {raw[j]: source[i] for i, j in path.pairs if i < 18}
    heldout = tuple((raw[j], source[i]) for i, j in path.pairs if i >= 18)
    return path, chart, teacher, heldout


def joint_alignments(left, right):
    left_path, left_chart, left_teacher, left_tail = left
    right_path, right_chart, right_teacher, right_tail = right
    impossible = 0
    for a, first in left_chart.items():
        for b, second in right_chart.items():
            if first != second:
                impossible |= 1 << ((b - a) % 83)
        if impossible == FULL_MASK:
            return
    candidates = FULL_MASK ^ impossible
    while candidates:
        edge = candidates & -candidates
        delta = edge.bit_length() - 1
        candidates ^= edge
        taught = left_teacher | {(glyph - delta) % 83: char for glyph, char in right_teacher.items()}
        left_count = sum(taught.get(glyph) == letter for glyph, letter in left_tail)
        right_count = sum(taught.get((glyph - delta) % 83) == letter for glyph, letter in right_tail)
        yield left_path, right_path, delta, (left_count, right_count)


def evaluate(text, sites, bodies):
    quotes = {order: tuple(head + tail for head, tail in zip(*parts))
              for order, parts in homophones.ordered_quotes(text).items()}
    cache = {}
    metrics = defaultdict(Counter)
    physical_hits = {f"{order}/{law}": {} for order in run.ORDERS for law in run.LAWS}
    joint_witnesses = []
    leg_data = []
    for key, source_sites in sites.items():
        words = quotes[key[2]]
        choices = []
        for (panel, begin), word in zip(source_sites, words):
            index = panel, begin, word
            if index not in cache:
                raw = bodies[panel][begin:begin + 39 + BUDGET]
                results = [typed_alignment(raw, word, path) for path in alignments(raw, word)]
                cache[index] = results
                leg_data.append([panel, begin, word, len(results)])
            choices.append(cache[index])
        for bucket in (metrics["all"], metrics[key[2]]):
            bucket["paired_geometry"] += 1
            bucket["independent_locations"] += bool(choices[0] and choices[1])
            bucket["independent_path_pairs"] += len(choices[0]) * len(choices[1])
        found = set()
        for left in choices[0]:
            for right in choices[1]:
                for a, b, delta, counts in joint_alignments(left, right):
                    labels = ("shift",) if delta else ("shift", "common")
                    for law in labels:
                        found.add(law)
                        metrics["all"][f"{law}_path_fits"] += 1
                        metrics[key[2]][f"{law}_path_fits"] += 1
                    if len(joint_witnesses) < 20:
                        joint_witnesses.append({"key": key, "deleted": [a.deleted, b.deleted],
                                                "skipped": [a.skipped, b.skipped], "delta": delta,
                                                "forecast_counts": counts})
                    if min(counts) >= 5:
                        spans = tuple((panel, begin, begin + path.consumed)
                                      for (panel, begin), path in zip(source_sites, (a, b)))
                        for law in labels:
                            metrics["all"][f"{law}_qualifying_paths"] += 1
                            metrics[key[2]][f"{law}_qualifying_paths"] += 1
                            physical_hits[f"{key[2]}/{law}"].setdefault(spans, key)
        for law in found:
            metrics["all"][f"{law}_locations"] += 1
            metrics[key[2]][f"{law}_locations"] += 1
    summary = {}
    for arm, locations in physical_hits.items():
        pair = next(([locations[a], locations[b]] for a, b in combinations(locations, 2) if run.disjoint(a, b)), None)
        summary[arm] = {"score": int(bool(locations)) + int(bool(pair)), "pairs": pair, "spans": len(locations)}
    return {"counts": metrics, "scores": summary, "joint_witnesses": joint_witnesses, "leg_path_counts": leg_data}


def choose_edits(rng, drop_count):
    omit = []
    if drop_count:
        omit.append(rng.randrange(9, 18))
        if drop_count > 1:
            omit.extend(rng.sample(range(18, 38), drop_count - 1))
    if drop_count == 0:
        before = sorted([rng.randrange(10, 18)] + rng.sample(range(19, 39), 2))
    else:
        before = sorted(rng.sample(range(19, 39), 3 - drop_count))
    return set(omit), set(before)


def write_leg(raw, word, chart, spare, edits, rng, taught):
    omitted, insert_before = edits
    path, skipped = [], []
    for i, char in enumerate(word):
        if i in insert_before:
            skipped.append(len(raw))
            raw.append(rng.choice([glyph for glyph in spare if not raw or glyph != raw[-1]]))
        if i not in omitted:
            path.append((i, len(raw)))
            choices = [glyph for glyph in chart[char] if not raw or glyph != raw[-1]]
            learned = [glyph for glyph in choices if glyph in taught]
            raw.append(learned[0] if learned else choices[0])
            if i < 18:
                taught.add(raw[-1])
    return Alignment(tuple(path), tuple(sorted(omitted)), tuple(skipped), len(raw))


def control_negatives(cases, quotes, index):
    negatives = []
    for packet in cases[::3]:
        item = packet["truth"][0]
        key = tuple(item["key"])
        panel, begin = index[key][0]
        raw = packet["bodies"][panel]
        positions = [(i, j) for i in range(9) for j in range(i + 2, 9)
                     if quotes[0][i] != quotes[0][j] and raw[begin + i] not in (raw[begin + j - 1], raw[begin + j + 1])]
        i, j = positions[0]
        damaged = raw[begin:begin + 42]
        damaged[j] = damaged[i]
        heads, tails = run.split_quotes(quotes, key[2])
        if list(alignments(damaged, heads[0] + tails[0])):
            raise ValueError("An indel path evaded a pinned stem contradiction")
        negatives.append({"order": packet["order"], "law": packet["law"], "ordinal": packet["ordinal"],
                          "key": key, "copy": [i, j]})
    if len(negatives) != 16:
        raise ValueError("Unbalanced stem-negative control set")
    return negatives


def controls(quotes, atlas, sites, lengths):
    rng = random.Random(39920261209)
    cases = []
    glyph_domain = sorted(set("".join(quotes)))
    for order, (heads, tails) in homophones.ordered_quotes(quotes).items():
        words = tuple(head + tail for head, tail in zip(heads, tails))
        eligible = {key: tuple((panel, begin, begin + 42) for panel, begin in legs) for key, legs in sites.items()
                    if key[2] == order and all(begin + 42 <= lengths[panel] for panel, begin in legs)}
        for law in run.LAWS:
            for ordinal in range(12):
                first = rng.choice([key for key in eligible if key[1] == ordinal % 2])
                second = rng.choice([key for key in eligible if run.disjoint(eligible[first], eligible[key])])
                bodies = {panel: [None] * length for panel, length in lengths.items()}
                truth = []
                for key in (first, second):
                    values = rng.sample(range(83), 83)
                    chart = {c: values[3 * i:3 * i + 3] for i, c in enumerate(glyph_domain)}
                    spare = values[3 * len(glyph_domain):]
                    delta = 0 if law == "common" else rng.randrange(1, 83)
                    paths = []
                    typed = []
                    for side, ((panel, begin), word) in enumerate(zip(sites[key], words)):
                        raw = []
                        edit = choose_edits(rng, (ordinal + side) % 4)
                        path = write_leg(raw, word, chart, spare, edit, rng, set())
                        shifted = [(glyph + (delta if side else 0)) % 83 for glyph in raw]
                        if path not in alignments(shifted, word):
                            raise ValueError("A supplied alignment did not replay")
                        bodies[panel][begin:begin + len(raw)] = shifted
                        typed.append(typed_alignment(shifted, word, path))
                        paths.append(path)
                    hit = next((counts for _, _, d, counts in joint_alignments(*typed) if d == delta), None)
                    if hit is None or min(hit) < 5:
                        raise ValueError(f"Synthetic edit control did not qualify at {key}: {hit}")
                    truth.append({"key": key, "chart": chart, "delta": delta, "paths": paths, "forecast_counts": hit})
                homophones.fill_unplanted(bodies, rng)
                result = evaluate(quotes, sites, bodies)
                if result["scores"][f"{order}/{law}"]["score"] != 2:
                    raise ValueError("Synthetic indel control did not find disjoint hits")
                cases.append({"order": order, "law": law, "ordinal": ordinal, "truth": truth,
                              "bodies": bodies, "summary": result["scores"]})
    return cases


def main():
    start = perf_counter()
    quotes, atlas, bodies = run.read_quotes(), run.read_atlas(), run.read_csv()
    lengths = {panel: len(body) for panel, body in bodies.items()}
    sites = dict(geometry(atlas, lengths))
    cases = controls(quotes, atlas, sites, lengths)
    mutated = control_negatives(cases, quotes, sites)
    path = run.GENERATED / "indel_controls.json"
    run.write_json(path, {"cases": cases, "negative": mutated})
    result = evaluate(quotes, sites, bodies)
    if run.menu_score(result["scores"]):
        primary = json.loads((run.OUT / "PRIMARY.json").read_text(encoding="utf-8"))
        result["null_scores"] = []
        for item in primary["nulls"]:
            comparison = evaluate(tuple(item["quotes"]), sites, bodies)
            result["null_scores"].append(run.menu_score(comparison["scores"]))
    else:
        result["null_scores"] = []
    result.update(control_packets=len(cases), control_negatives=len(mutated), controls_checksum=run.digest(path),
                  runtime_seconds=perf_counter() - start)
    run.write_json(run.OUT / "INDELS.json", result)
    print(json.dumps({key: value for key, value in result.items() if key not in ("leg_path_counts", "null_scores")}))


if __name__ == "__main__":
    main()
