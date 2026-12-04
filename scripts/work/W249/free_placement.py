"""Look for the same two prayer clauses at every body position."""

from __future__ import annotations

import json
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations
from string import ascii_uppercase
from time import perf_counter

from scripts.tier1_numeric_isomorphs import pattern_and_order
from scripts.work.W249.replay import conflicting_pairs, physical_corpus
from scripts.work.W249.screen import (OUT, PANELS, append_fill, csv_corpus, double_positions, injective_bindings,
                                      source_templates, templates)


@dataclass(frozen=True, order=True)
class Occurrence:
    spacing: str
    panel: int
    start: int
    arm: int


def occurrences(bodies, variants):
    prefixes = set()
    found = {}
    for template in variants:
        width = len(template.prefix)
        pattern = pattern_and_order(template.prefix)[0]
        for panel, body in enumerate(bodies):
            for start in range(len(body) - width + 1):
                head = body[start:start + width]
                if pattern_and_order(head)[0] != pattern:
                    continue
                prefixes.add((template.spacing, panel, start))
                chart = dict(zip(template.prefix, head))
                offset = start + width
                for arm, text in enumerate(template.arms):
                    if offset + len(text) > len(body) or sum(c in chart for c in text) < 4:
                        continue
                    associations = tuple(zip(text, body[offset:offset + len(text)]))
                    if any(c in chart and chart[c] != v for c, v in associations):
                        continue
                    if injective_bindings(tuple(chart.items()) + associations) is not None:
                        found[Occurrence(template.spacing, panel, start, arm)] = (head, tuple(sorted(set(associations))))
    return prefixes, found


def joint_witness(found, variants):
    groups = defaultdict(lambda: ([], []))
    for slot, (head, pairs) in sorted(found.items()):
        groups[slot.spacing, head][slot.arm].append((slot, pairs))
    by_name = {v.spacing: v for v in variants}
    best = ()
    for (spacing, head), (left, right) in groups.items():
        prefix = tuple(zip(by_name[spacing].prefix, head))
        for n in range(max(1, len(best) // 2), min(len(left), len(right), len(PANELS) // 2) + 1):
            for a_set in combinations(left, n):
                if len({slot.panel for slot, _ in a_set}) < n:
                    continue
                for b_set in combinations(right, n):
                    entries = a_set + b_set
                    if len({slot.panel for slot, _ in entries}) < 2 * n:
                        continue
                    cells = prefix + tuple(cell for _, data in entries for cell in data)
                    if injective_bindings(cells) is None:
                        continue
                    slots = tuple(sorted(slot for slot, _ in entries))
                    if len(slots) > len(best) or slots < best:
                        best = slots
    return best


def independent(bodies, variants):
    prefixes = set()
    actual = {}
    accepted = defaultdict(list)
    for template in variants:
        width = len(template.prefix)
        relations = [(i, j, template.prefix[i] == template.prefix[j]) for i, j in combinations(range(width), 2)]
        for panel, body in enumerate(bodies):
            for end in range(width, len(body) + 1):
                head = body[end - width:end]
                if any((head[i] == head[j]) != same for i, j, same in relations):
                    continue
                prefixes.add((template.spacing, panel, end - width))
                for arm in (0, 1):
                    text = template.arms[arm]
                    tail = body[end:end + len(text)]
                    if len(tail) != len(text):
                        continue
                    predictable = [(i, template.prefix.index(c)) for i, c in enumerate(text) if c in template.prefix]
                    if len(predictable) < 4 or any(tail[i] != head[j] for i, j in predictable):
                        continue
                    all_cells = tuple(zip(template.prefix + text, head + tail))
                    if conflicting_pairs(all_cells):
                        continue
                    slot = Occurrence(template.spacing, panel, end - width, arm)
                    actual[slot] = (head, tuple(sorted(set(zip(text, tail)))))
                    accepted[template.spacing, head].append((slot, all_cells))
    witnessed = ()
    for target in accepted.values():
        for count in range(max(2, len(witnessed)), min(len(target), len(PANELS) - 1) + 1, 2):
            for group in combinations(target, count):
                if len({slot.panel for slot, _ in group}) != count or sum(slot.arm for slot, _ in group) * 2 != count:
                    continue
                if conflicting_pairs(tuple(cell for _, cells in group for cell in cells)):
                    continue
                slots = tuple(sorted(slot for slot, _ in group))
                if len(slots) > len(witnessed) or slots < witnessed:
                    witnessed = slots
    return prefixes, actual, witnessed


def analyze(bodies, variants, physical=None):
    prefixes, found = occurrences(bodies, variants)
    witness = joint_witness(found, variants)
    assert (prefixes, found, witness) == independent(bodies if physical is None else physical, variants)
    return prefixes, found, witness


def practice(variants, lengths):
    rng = random.Random(202612043249)
    outcomes = []
    for i in range(24):
        template = variants[i % len(variants)]
        alphabet = ascii_uppercase + " "
        palette = rng.sample(range(83), 83)
        charts = (dict(zip(alphabet, palette[:27])), dict(zip(alphabet, palette[27:54])))
        background = palette[54:]
        panels = rng.sample(range(len(lengths)), 4)
        bases = [append_fill(rng, (), background, length) for length in lengths]
        starts = rng.sample(range(5, 65), 4)
        expected = set()
        for switched in (False, True):
            bodies = bases.copy()
            for j, (panel, start) in enumerate(zip(panels, starts)):
                local = charts[1 if switched and j >= 2 else 0]
                arm = j % 2
                text = template.prefix + template.arms[arm]
                encoded = tuple(local[c] for c in text)
                inverse = {v: c for c, v in local.items()}
                assert "".join(inverse[v] for v in encoded) == text
                assert start + len(encoded) < len(bodies[panel])
                bodies[panel] = bodies[panel][:start] + encoded + bodies[panel][start + len(encoded):]
                expected.add(Occurrence(template.spacing, panel, start, arm))
            _, hits, witness = analyze(tuple(bodies), variants)
            assert expected <= hits.keys()
            assert len(witness) == (2 if switched else 4)
            outcomes.append({"spacing": template.spacing, "two_charts": switched, "support": len(hits),
                             "disjoint_pairs": len(witness) // 2})
    return outcomes


def source_draw(variants, rng):
    template = variants[0]
    compact = variants[1]
    doubles = tuple(double_positions(compact.prefix + arm) for arm in compact.arms)
    letters = [c for c in template.prefix if c != " "]
    proposals = 0
    while True:
        proposals += 1
        rng.shuffle(letters)
        rep = iter(letters)
        prefix = "".join(" " if c == " " else next(rep) for c in template.prefix)
        text = tuple(prefix + arm for arm in template.arms)
        if tuple(double_positions(s.replace(" ", "")) for s in text) == doubles:
            return templates(text), proposals


def ciphertext_draw(bodies, labels, rng):
    generated = [[] for _ in bodies]
    total = 0
    for clock in range(max(map(len, bodies))):
        current = [(i, body[clock]) for i, body in enumerate(bodies) if len(body) > clock]
        classes = sorted({v for _, v in current})
        for attempt in range(1, 1001):
            mapping = dict(zip(classes, rng.sample(labels, len(classes))))
            if not clock or all(mapping[v] != generated[i][-1] for i, v in current):
                total += attempt
                break
        else:
            raise RuntimeError(f"Ciphertext-null cap at clock {clock}")
        for i, v in current:
            generated[i].append(mapping[v])
    result = tuple(tuple(body) for body in generated)
    assert list(map(len, result)) == list(map(len, bodies))
    assert not any(double_positions(body) for body in result)
    for i, j in combinations(range(len(bodies)), 2):
        assert all((a == b) == (c == d) for (a, b), (c, d) in zip(zip(bodies[i], bodies[j]), zip(result[i], result[j])))
    return result, total


def describe(slot):
    return {"spacing": slot.spacing, "panel": PANELS[slot.panel], "start": slot.start, "arm": slot.arm}


def sizes(lengths, variants):
    result = {}
    for template in variants:
        width = len(template.prefix)
        a, b = ([max(0, length - width - len(arm) + 1) for length in lengths] for arm in template.arms)
        result[template.spacing] = {"prefix_windows": sum(max(0, n - width + 1) for n in lengths),
                                    "arm_windows": [sum(a), sum(b)],
                                    "possible_pairs": sum(a[i] * b[j] for i in range(len(a)) for j in range(len(b)) if i != j)}
    return result


def main():
    start_time = perf_counter()
    variants, _ = source_templates()
    records = csv_corpus()
    lengths = [len(row) - 1 for row in records]
    controls = practice(variants, lengths)
    bodies = tuple(tuple(int(r["value"]) for r in panel[1:]) for panel in records)
    second_input = physical_corpus(records)
    rebuilt = tuple(tuple(r["value"] for r in panel[1:]) for panel in second_input)
    prefixes, accepted, witness = analyze(bodies, variants, rebuilt)

    source_rng = random.Random(202612044249)
    clock_rng = random.Random(202612045249)
    labels = sorted({v for row in bodies for v in row})
    assert len(labels) == 83
    source_scores, clock_scores = [], []
    for _ in range(399):
        shuffled, attempts = source_draw(variants, source_rng)
        source = analyze(bodies, shuffled, rebuilt)
        source_scores.append({"prefix": len(source[0]), "full": len(source[1]), "score": len(source[2]) // 2,
                              "proposals": attempts, "spaced_prefix": shuffled[0].prefix})
        changed, attempts = ciphertext_draw(bodies, labels, clock_rng)
        clock = analyze(changed, variants)
        clock_scores.append({"prefix": len(clock[0]), "full": len(clock[1]), "score": len(clock[2]) // 2,
                             "proposals": attempts})

    score = len(witness) // 2
    tails = [1 + sum(r["score"] >= score for r in group) for group in (source_scores, clock_scores)]
    receipt = {"menu": sizes(lengths, variants), "controls": controls,
               "prefix_hits": [{"spacing": spacing, "panel": PANELS[panel], "start": start}
                               for spacing, panel, start in sorted(prefixes)],
               "accepted": [describe(o) for o in sorted(accepted)],
               "joint_witness": [describe(o) for o in witness], "score": score,
               "source_null": source_scores, "clock_null": clock_scores, "tail": [tails, 400],
               "runtime_seconds": perf_counter() - start_time}
    OUT.with_name("free_placement.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"menu": receipt["menu"], "prefixes": len(prefixes), "full": len(accepted),
                      "score": score, "tails": tails, "seconds": receipt["runtime_seconds"]}))


if __name__ == "__main__":
    main()
