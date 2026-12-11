"""Check the published repeated-substring isomorph rule without fitting keys."""

import itertools
import json
import random
import sys
import time
from collections import Counter, defaultdict

from replay import load_rows
from screen import FORMATS, RESERVED, hits, source_constraints


SEED = 45320261212
PACKETS = 999
MAX_ATTEMPTS = 20_000
CONTEXT = {"spaced": ("east2", 37), "compact": ("east1", 32)}


def repeated_substrings(text):
    pairs = []
    for left, right in itertools.combinations(range(len(text)), 2):
        if left > 0 and text[left - 1] == text[right - 1]:
            continue
        length = 0
        while right + length < len(text) and text[left + length] == text[right + length]:
            length += 1
        if length >= 2:
            pairs.append((left, right, length))
    return pairs


def replay_substrings(text):
    repeated = []
    for length in range(2, len(text)):
        occurrences = defaultdict(list)
        for i in range(len(text) - length + 1):
            occurrences[text[i:i + length]].append(i)
        for starts in occurrences.values():
            for left, right in itertools.combinations(starts, 2):
                a, b = left + length, right + length
                if left and text[left - 1] == text[right - 1]:
                    continue
                if b < len(text) and text[a] == text[b]:
                    continue
                repeated.append((left, right, length))
    return sorted(repeated)


def signature(labels):
    first = {}
    return tuple(first.setdefault(glyph, i) for i, glyph in enumerate(labels))


def blocks(values, repeat):
    a, b, length = repeat
    return values[a:a + length], values[b:b + length]


def run_shape(values, repeats, defining, template):
    longest = [signature(block) for block in blocks(values, defining)]
    failures = []
    for repeat in repeats:
        left, right = blocks(values, repeat)
        if signature(left) != signature(right):
            failures.append(repeat)
    transfers = longest == [template, template]
    return longest, failures, transfers


def repeat_witness(labels, repeat):
    left, right = blocks(labels, repeat)
    for i, j in itertools.combinations(range(len(left)), 2):
        if (left[i] == left[j]) != (right[i] == right[j]):
            return (i, j)
    return None


def exact_record(values, spec, raw_start, triangles):
    longest, failures, transfers = run_shape(values, spec["repeats"], spec["defining"], spec["template"])
    recovered_failures = []
    for repeat in spec["repeats"]:
        witness = repeat_witness(values, repeat)
        if witness is not None:
            left, right, _ = repeat
            indices = [raw_start + start + i for start in (left, right) for i in witness]
            recovered_failures.append({"repeat": repeat, "triangles": [triangles[i] for i in indices]})
    assert [w["repeat"] for w in recovered_failures] == failures
    for labels, shape in zip(blocks(values, spec["defining"]), longest):
        pairs = tuple(itertools.combinations(range(len(labels)), 2))
        assert hits(shape, pairs) == hits(labels, pairs)
        assert all(triangles[raw_start + i]["value"] == glyph for i, glyph in enumerate(values))

    repeat_cells = [len(shape) - len(set(shape)) for shape in longest]
    return {
        "raw_window": [raw_start, raw_start + len(values)],
        "defining_shapes": longest,
        "defining_repeat_cells": repeat_cells,
        "defining_compatible": longest[0] == longest[1],
        "all_compatible": not failures,
        "failures": recovered_failures,
        "context_transfer": transfers and spec["template_eligible"],
        "qualified": not failures and transfers and spec["template_eligible"],
    }


def verify_controls(name, spec, context_labels, context_result):
    repeat = spec["defining"]
    relabeled = [(x + 1) % 125 for x in context_labels]
    longest, failures, transfers = run_shape(relabeled, spec["repeats"], repeat, spec["template"])
    assert longest == context_result["defining_shapes"]
    assert failures == [w["repeat"] for w in context_result["failures"]]
    assert transfers == context_result["defining_compatible"]

    first, second = blocks(relabeled, repeat)
    left_repeat, right_repeat = next((i, j) for i, j in itertools.combinations(range(len(first)), 2)
                                     if first[i] == first[j] and second[i] == second[j])
    changed = second.copy()
    changed[right_repeat] = next(x for x in range(125) if x not in relabeled)
    assert signature(first) != signature(changed)
    assert changed[left_repeat] != changed[right_repeat]

    phrase = blocks(FORMATS[name], repeat)[0]
    key = {ch: i for i, ch in enumerate(sorted(set(phrase)))}
    first = [key[ch] for ch in phrase]
    second = [key[ch] + 63 for ch in phrase]
    assert not set(first) & set(second)
    assert signature(first) == signature(second)
    right_repeat = next(i for i, value in enumerate(first) if value in first[:i])
    second[right_repeat] = 124
    assert signature(first) != signature(second)
    return {"transported_context_equal": True, "context_mutation_broke_shape": True,
            "disjoint_charts_agree": True, "disjoint_mutation_broke_shape": True}


def shuffle_without_adjacent(body, rng):
    for attempt in range(1, MAX_ATTEMPTS + 1):
        shuffled = body.copy()
        rng.shuffle(shuffled)
        if all(a != b for a, b in zip(shuffled, shuffled[1:])):
            return shuffled, attempt
    raise RuntimeError("rejection sampler exceeded the fixed attempt cap")


def null_packets(sources, bodies):
    rng = random.Random(SEED)
    menu = list(itertools.product(RESERVED, FORMATS, (0, 1)))
    packet_counts = Counter({"defining": 0, "all": 0, "qualified": 0})
    setting_counts = packet_counts.copy()
    histograms = {wall: Counter(body) for wall, body in bodies.items()}
    attempts = max_attempts = 0
    for _ in range(PACKETS):
        shuffled = {}
        for wall in RESERVED:
            shuffled[wall], used = shuffle_without_adjacent(bodies[wall], rng)
            assert Counter(shuffled[wall]) == histograms[wall]
            attempts += used
            max_attempts = max(max_attempts, used)
        found = Counter()
        for wall, name, inset in menu:
            spec = sources[name]
            body = shuffled[wall]
            end = len(body) - inset
            window = body[end - len(FORMATS[name]):end]
            longest, failures, transfers = run_shape(window, spec["repeats"], spec["defining"], spec["template"])
            found["defining"] += longest[0] == longest[1]
            found["all"] += not failures
            found["qualified"] += not failures and transfers and spec["template_eligible"]
        setting_counts.update(found)
        packet_counts.update({key: int(count > 0) for key, count in found.items()})
    return {"seed": SEED, "packets": PACKETS, "attempts": attempts, "largest_attempt_count": max_attempts,
            "setting_counts": setting_counts, "packet_counts": packet_counts,
            "inclusive_tail_if_qualified": (1 + packet_counts["qualified"]) / (1 + PACKETS)}


def main(started_utc):
    start = time.perf_counter()
    constraints = source_constraints()
    sources = {}
    for name, quote in FORMATS.items():
        repeats = repeated_substrings(quote)
        assert repeats == replay_substrings(quote)
        left, right = constraints[name]["defining_pairs"][0]
        defining = (left, right, len(constraints[name]["defining_pairs"]))
        assert defining == max(repeats, key=lambda repeat: repeat[2])
        sources[name] = {"repeats": repeats, "defining": defining}

    physical = load_rows()
    bodies = {wall: [triangle["value"] for triangle in physical[wall][1:]] for wall in RESERVED}
    contexts = {}
    controls = {}
    for name, (wall, raw_start) in CONTEXT.items():
        triangles = physical[wall]
        labels = [triangle["value"] for triangle in triangles[raw_start:]]
        spec = sources[name]
        a, b = [signature(block) for block in blocks(labels, spec["defining"])]
        spec["template"] = a
        spec["template_eligible"] = a == b and len(a) - len(set(a)) >= 5
        assert len(labels) == len(FORMATS[name])
        contexts[wall] = exact_record(labels, spec, raw_start, triangles)
        controls[name] = verify_controls(name, spec, labels, contexts[wall])

    windows = []
    for wall, name, inset in itertools.product(RESERVED, FORMATS, (0, 1)):
        triangles = physical[wall]
        end = len(triangles) - inset
        raw_start = end - len(FORMATS[name])
        values = [cell["value"] for cell in triangles[raw_start:end]]
        result = exact_record(values, sources[name], raw_start, triangles)
        windows.append({"wall": wall, "format": name, "inset": inset, **result})

    null = null_packets(sources, bodies)
    print(json.dumps({
        "started_utc": started_utc,
        "elapsed_seconds": time.perf_counter() - start,
        "sources": sources,
        "controls": controls,
        "context": contexts,
        "windows": windows,
        "null": null,
    }, separators=(",", ":")))


if __name__ == "__main__":
    main(sys.argv[1])
