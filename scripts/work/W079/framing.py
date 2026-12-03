"""Recheck the indicator framing and preserve openings plus directed bigrams in nulls."""

import hashlib
import random
import time
from collections import Counter
from itertools import permutations
from pathlib import Path

from replay import encode
from trial import (
    BULK,
    MENU,
    NAMES,
    NOTE,
    NULL_COUNT,
    PLANT_LENGTHS,
    PLANT_TEXT,
    PRIMARY_SEED,
    RECEIPTS,
    describe,
    load_inputs,
    pin,
    run_menu,
    save,
)


KEEP = 24
FRAMES = {"canonical": 1, "indicator": 2}


def trail(row, keep, rng):
    head, tail = row[:keep - 1], row[keep - 1:]
    neighbors = {}
    for left, right in zip(tail, tail[1:]):
        neighbors.setdefault(left, []).append(right)
    for edges in neighbors.values():
        rng.shuffle(edges)

    stack, reverse_path = [tail[0]], []
    while stack:
        edges = neighbors.get(stack[-1])
        if edges:
            stack.append(edges.pop())
        else:
            reverse_path.append(stack.pop())
    return head + reverse_path[::-1]


def directed_pairs(row):
    return Counter((row[i - 1], row[i]) for i in range(1, len(row)))


def check_shuffle(original, candidate, keep):
    assert len(candidate) == len(original)
    assert candidate[:keep] == original[:keep] and candidate[-1] == original[-1]
    assert directed_pairs(candidate) == directed_pairs(original)
    assert Counter(candidate) == Counter(original)
    assert all(a != b for a, b in zip(candidate, candidate[1:]))


def verify_controls():
    cases = ([11, 0, 1, 0, 2, 0, 3, 4], [6, 7, 8, 9], [11, 0, 1, 0, 1, 0, 2, 0, 3])
    trail_counts = []
    for row in cases:
        expected = set()
        for middle in set(permutations(row[2:-1])):
            candidate = row[:2] + list(middle) + row[-1:]
            if directed_pairs(candidate) == directed_pairs(row):
                expected.add(tuple(candidate))
        observed = set()
        for seed in range(64):
            candidate = trail(row, 2, random.Random(seed))
            check_shuffle(row, candidate, 2)
            observed.add(tuple(candidate))
        assert observed == expected
        trail_counts.append(len(observed))
    assert trail_counts == [2, 1, 3]
    same_counts_wrong_edges = [11, 0, 1, 2, 0, 3, 0, 4]
    assert Counter(same_counts_wrong_edges) == Counter(cases[0])
    assert all(a != b for a, b in zip(same_counts_wrong_edges, same_counts_wrong_edges[1:]))
    try:
        check_shuffle(cases[0], same_counts_wrong_edges, 2)
    except AssertionError:
        pass
    else:
        raise AssertionError("Directed-pair audit accepted a mismatched trail")

    source = {
        name: text[:length - 1] for name, text, length in zip(NAMES, PLANT_TEXT, PLANT_LENGTHS)
    }
    chart = [glyph for glyph in range(125) if glyph % 3 != 1][:83]
    for setting in MENU:
        packet = {name: encode(text, setting, chart, (101, 66)) for name, text in source.items()}
        assert run_menu(packet, packet, chart, FRAMES["indicator"])[setting] == source
    return {
        "exhaustive_tiny_trail_counts": trail_counts,
        "tiny_seed_replays": 64 * len(cases),
        "unigram_only_mutation_rejected": True,
        "indicator_body_plants": len(MENU) * len(source),
    }


def better_sample(samples, framing, menu, replicate, prefix):
    for setting, texts in menu.items():
        for name, plain in texts.items():
            mutated_part = plain[KEEP - prefix + 1:]
            stats = describe(mutated_part)
            key = (framing, setting)
            previous = samples.get(key)
            if previous is None or stats["longest_letter_space_run"] > previous["longest_letter_space_run"]:
                samples[key] = {"replicate": replicate, "body": name, **stats}


def main():
    start = time.perf_counter()
    protocol = NOTE.read_text(encoding="utf-8").split("### Follow-up 1", 1)[1]
    protocol = protocol.split("\n##", 1)[0].strip().encode()
    controls = verify_controls()
    eyes, reference, chart, pins = load_inputs()
    eye_texts = {frame: run_menu(eyes, reference, chart, prefix) for frame, prefix in FRAMES.items()}
    master = random.Random(PRIMARY_SEED)
    for _ in range(NULL_COUNT):
        master.getrandbits(64)

    nulls, packet_info, samples = [], [], {}
    fingerprints, per_body_variants = set(), {name: set() for name in NAMES}
    for replicate in range(1, NULL_COUNT + 1):
        seed = master.getrandbits(64)
        rng = random.Random(seed)
        packet = {}
        changed = {}
        for name, raw in eyes.items():
            body = trail(raw[1:], KEEP, rng)
            check_shuffle(raw[1:], body, KEEP)
            packet[name] = raw[:1] + body
            changed[name] = sum(a != b for a, b in zip(body, raw[1:]))
            per_body_variants[name].add(tuple(body))
        fingerprints.add(tuple(tuple(row) for row in packet.values()))
        menus = {}
        for frame, prefix in FRAMES.items():
            menus[frame] = run_menu(packet, packet, chart, prefix)
            for setting, texts in menus[frame].items():
                for name, plain in texts.items():
                    # The dropped raw frame makes the protected raw prefix one glyph longer.
                    stop = KEEP + 1 - prefix
                    assert plain[:stop] == eye_texts[frame][setting][name][:stop]
            better_sample(samples, frame, menus[frame], replicate, prefix)
        packet_info.append({"seed": seed, "changed_cells_by_body": changed})
        nulls.append(menus)

    output = save(BULK / "framing_outputs.json", {"eyes": eye_texts, "nulls": nulls})
    receipt = {
        "command": "python3 -B scripts/work/W079/framing.py",
        "protocol_sha256": hashlib.sha256(protocol).hexdigest(),
        "script": pin(Path(__file__).resolve(), Path(__file__).read_bytes()),
        "input_pins": pins,
        "controls": controls,
        "protected_body_length": KEEP,
        "alternate_eye_replays": len(MENU) * len(NAMES),
        "null_replays": len(FRAMES) * len(MENU) * len(NAMES) * len(nulls),
        "null_packets": packet_info,
        "distinct_packets": len(fingerprints),
        "distinct_bodies": {name: len(variants) for name, variants in per_body_variants.items()},
        "eye_stats": {
            frame: {setting: {name: describe(s) for name, s in bodies.items()} for setting, bodies in menu.items()}
            for frame, menu in eye_texts.items()
        },
        "null_reading_sample": [{"framing": k[0], "setting": k[1], **v} for k, v in samples.items()],
        "output": output,
        "elapsed_seconds": time.perf_counter() - start,
    }
    save(RECEIPTS / "framing.json", receipt)
    print({key: receipt[key] for key in ("alternate_eye_replays", "null_replays", "distinct_packets", "elapsed_seconds")})


if __name__ == "__main__":
    main()
