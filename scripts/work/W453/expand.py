"""Expand placement and whitespace while preserving the supplied Waite text."""

import itertools
import json
import random
import sys
import time
from collections import Counter, defaultdict

from replay import load_rows
from screen import FORMATS, QUOTE, RESERVED, ROOT
from shapes import (repeated_substrings, repeat_witness, replay_substrings,
                    shuffle_without_adjacent, signature)


SEED = 45320261213
PACKETS = 999


def build_variants():
    spaces = [i for i, char in enumerate(QUOTE) if char == " "]
    assert len(spaces) == 14
    letters = {i for i, char in enumerate(QUOTE) if char != " "}
    variants = []
    for mask in range(1 << len(spaces)):
        retained = {i for bit, i in enumerate(spaces) if mask & (1 << bit)}
        original_positions = tuple(sorted(letters | retained))
        text = "".join(QUOTE[i] for i in original_positions)
        assert len(set(text)) == (21 if retained else 20)
        variants.append((text, original_positions))
    assert variants[0][0] == FORMATS["compact"] and variants[-1][0] == FORMATS["spaced"]
    assert len({text for text, _ in variants}) == len(variants)
    return variants


def literal_library(variants):
    by_length = defaultdict(lambda: defaultdict(list))
    for mask, (text, _) in enumerate(variants):
        by_length[len(text)][signature(text)].append(mask)
    return by_length


def distinct_counts(body, length):
    """Independent sliding histogram for the necessary alphabet-size bound."""
    active = Counter(body[:length])
    sizes = [len(active)]
    for gone, added in zip(body, body[length:]):
        active[gone] -= 1
        if active[gone] == 0:
            del active[gone]
        active[added] += 1
        sizes.append(len(active))
    return sizes


def literal_screen(bodies, variants, partitions):
    witnesses = []
    counts = {}
    for wall, body in bodies.items():
        counts[wall] = {"positions": 0, "settings": 0, "min_edits": len(body), "suffix_min_edits": len(body)}
        for length, choices in partitions.items():
            if length > len(body):
                continue
            sample = next(iter(choices.values()))[0]
            alphabet = len(set(variants[sample][0]))
            assert alphabet == (20 if length == 67 else 21)
            sizes = distinct_counts(body, length)
            counts[wall]["positions"] += len(sizes)
            counts[wall]["settings"] += len(sizes) * sum(map(len, choices.values()))
            counts[wall]["min_edits"] = min(counts[wall]["min_edits"], min(sizes) - alphabet)
            counts[wall]["suffix_min_edits"] = min(counts[wall]["suffix_min_edits"], min(sizes[-2:]) - alphabet)
            for start, distinct in enumerate(sizes):
                window = body[start:start + length]
                assert distinct == len(set(window))
                matching = choices.get(signature(window), [])
                assert not matching or distinct == alphabet
                for mask in matching:
                    witnesses.append({"wall": wall, "mask": mask, "raw_start": start + 1, "length": length})
    return counts, witnesses


def literal_controls(variants, partitions):
    controls = []
    for mask, inset in ((0x1555, 3), (0x2AAA, 1)):
        quote, _ = variants[mask]
        key = {ch: i for i, ch in enumerate(sorted(set(quote)))}
        sequence = [key[ch] for ch in quote]
        body = [100, 101, 102] + sequence + list(range(103, 103 + inset))
        _, witnesses = literal_screen({"control": body}, variants, partitions)
        plant = {"wall": "control", "mask": mask, "raw_start": 4, "length": len(quote)}
        assert plant in witnesses
        change = next(i for i, char in enumerate(quote) if char in quote[:i])
        body[3 + change] = 124
        _, changed = literal_screen({"control": body}, variants, partitions)
        assert plant not in changed
        controls.append({"mask": mask, "inset": inset, "start": 4, "single_split_rejected": True})
    return controls


def shape_variants(variants, contexts):
    origins = {"spaced": tuple(range(len(QUOTE))),
               "compact": tuple(i for i, char in enumerate(QUOTE) if char != " ")}
    verified = []
    for mask, (text, positions) in enumerate(variants):
        mapped = {original: i for i, original in enumerate(positions)}
        for name, context in contexts.items():
            left, right, length = context["defining"]
            source_spans = [origins[name][i:i + length] for i in (left, right)]
            starts = [mapped[span[0]] for span in source_spans]
            if any(positions[i:i + length] != span for i, span in zip(starts, source_spans)):
                continue
            assert (text[starts[0]:starts[0] + length] == text[starts[1]:starts[1] + length]
                    == FORMATS[name][left:left + length])
            repeats = repeated_substrings(text)
            assert repeats == replay_substrings(text)
            verified.append({"mask": mask, "format": name, "starts": starts, "length": len(text), "repeats": repeats})
    return verified


def group_trials(body, variants):
    groups = defaultdict(list)
    for spec in variants:
        left, right = spec["starts"]
        for start in range(len(body) - spec["length"] + 1):
            groups[spec["format"], start + left, start + right].append((start, spec))
    return groups


def equal_pair_set(labels):
    return {(i, j) for i, j in itertools.combinations(range(len(labels)), 2) if labels[i] == labels[j]}


def compatible_repeats(values, repeats):
    for a, b, length in repeats:
        if signature(values[a:a + length]) != signature(values[b:b + length]):
            return False
    return True


def shape_screen(body, groups, contexts):
    counts = Counter()
    transfers = []
    for (name, a, b), trials in groups.items():
        spec = contexts[name]
        length = spec["defining"][2]
        left, right = body[a:a + length], body[b:b + length]
        pattern = signature(left)
        compatible = pattern == signature(right)
        assert compatible == (equal_pair_set(left) == equal_pair_set(right))
        counts["trial_count"] += len(trials)
        counts["physical_block_pairs"] += 1
        if not compatible:
            continue
        counts["defining_trials"] += len(trials)
        counts["defining_physical_pairs"] += 1
        for start, variant in trials:
            end = start + variant["length"]
            values = body[start:end]
            all_equal = compatible_repeats(values, variant["repeats"])
            counts["all_repeat_trials"] += all_equal
            if pattern != tuple(spec["template"]):
                continue
            assert equal_pair_set(left) == equal_pair_set(right) == equal_pair_set(spec["template"])
            assert all_equal == all(repeat_witness(values, repeat) is None for repeat in variant["repeats"])
            transfers.append({"raw_start": start + 1, "inset": len(body) - end, "format": name,
                              "mask": variant["mask"], "raw_block_pair": [a + 1, b + 1],
                              "all_repeats_compatible": all_equal,
                              "qualified": all_equal and spec["template_eligible"]})
    return dict(counts), transfers


def evaluate_null(bodies, groups, contexts):
    rng = random.Random(SEED)
    eligible = [name for name, spec in contexts.items() if spec["template_eligible"]]
    histograms = {wall: Counter(body) for wall, body in bodies.items()}
    successes = settings = attempts = largest_attempt_count = 0
    for _ in range(PACKETS):
        packet_hits = 0
        for wall, body in bodies.items():
            shuffled, tries = shuffle_without_adjacent(body, rng)
            assert Counter(shuffled) == histograms[wall]
            attempts += tries
            largest_attempt_count = max(largest_attempt_count, tries)
            for name in eligible:
                template = tuple(contexts[name]["template"])
                size = len(template)
                matching = [i for i in range(len(body) - size + 1) if signature(shuffled[i:i + size]) == template]
                for a, b in itertools.combinations(matching, 2):
                    for start, variant in groups[wall].get((name, a, b), ()):
                        values = shuffled[start:start + variant["length"]]
                        packet_hits += compatible_repeats(values, variant["repeats"])
        settings += packet_hits
        successes += packet_hits > 0
    return {"seed": SEED, "packets": PACKETS, "attempts": attempts, "largest_attempt_count": largest_attempt_count,
            "qualifying_packets": successes, "qualifying_trials": settings,
            "inclusive_tail_if_qualified": (successes + 1) / (PACKETS + 1)}


def main(started_utc):
    start = time.perf_counter()
    variants = build_variants()
    partitions = literal_library(variants)
    literal_plants = literal_controls(variants, partitions)
    contexts = json.loads((ROOT / "results/work/W453/shapes.json").read_text(encoding="utf-8"))["sources"]
    shape_options = shape_variants(variants, contexts)
    physical = load_rows()
    bodies = {wall: [cell["value"] for cell in physical[wall][1:]] for wall in RESERVED}

    example = [cell["value"] for cell in physical["east2"][37:118]]
    filler = [x for x in range(125) if x not in example][:6]
    plant = filler[:3] + example + filler[3:]
    _, plant_transfers = shape_screen(plant, group_trials(plant, shape_options), contexts)
    assert any(h["mask"] == len(variants) - 1 and h["raw_start"] == 4 and h["inset"] == 3 and h["qualified"]
               for h in plant_transfers)

    literal_counts, literal_witnesses = literal_screen(bodies, variants, partitions)
    groups = {wall: group_trials(body, shape_options) for wall, body in bodies.items()}
    shapes = {}
    for wall, body in bodies.items():
        counts, transfers = shape_screen(body, groups[wall], contexts)
        for entry in transfers:
            entry["physical_block_start_triangles"] = [physical[wall][i] for i in entry["raw_block_pair"]]
        shapes[wall] = {"counts": counts, "transfers": transfers}

    null = evaluate_null(bodies, groups, contexts)
    print(json.dumps({
        "started_utc": started_utc,
        "elapsed_seconds": time.perf_counter() - start,
        "format_count": len(variants),
        "shape_format_counts": Counter(spec["format"] for spec in shape_options),
        "literal_control_plants": literal_plants,
        "shape_control_transfers": plant_transfers,
        "literal_counts": literal_counts,
        "literal_witnesses": literal_witnesses,
        "shapes": shapes,
        "null": null,
    }, separators=(",", ":")))


if __name__ == "__main__":
    main(sys.argv[1])
