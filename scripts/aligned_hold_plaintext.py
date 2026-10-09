"""Key-free same-time selector relations for a common-reset fixed-hold deck."""

import argparse
import hashlib
import itertools
import json
from pathlib import Path
import random
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/aligned_hold_plaintext_v1"


def canonical(values):
    names = {}
    return [names.setdefault(v, len(names)) for v in values]


def normalized(words, n):
    if not words or any(not w for w in words):
        raise ValueError("Require nonempty messages")
    if len({w[0] for w in words}) != 1:
        raise ValueError("Require common first output for post-first reset anchor")
    rows = []
    for w in words:
        if any(not 0 <= c < n for c in w) or any(a == b for a, b in zip(w, w[1:])):
            raise ValueError("Labels must be in range and adjacent outputs distinct")
        inverse = list(range(n))
        row = [w[0]]
        for previous, current in zip(w, w[1:]):
            row.append(inverse[current])
            inverse[previous], inverse[current] = inverse[current], inverse[previous]
        rows.append(row)
    return rows


def partitions(rows):
    columns = []
    for t in range(max(map(len, rows))):
        present = [i for i, row in enumerate(rows) if t < len(row)]
        columns.append((present, canonical([rows[i][t] for i in present])))
    return columns


def encode(initial, base, word):
    # Literal physical position operations, independent of the label extractor.
    deck, out = list(initial), []
    hold = len(deck) - 1
    assert base[hold] == hold
    for p in word:
        assert p != hold
        out.append(deck[p])
        deck[p], deck[hold] = deck[hold], deck[p]
        deck = [deck[base[j]] for j in range(len(deck))]
    return out


def controls(protocol):
    started = time.monotonic()
    pairs = comparisons = keys = full_events = full_columns = 0
    for n in protocol["tiny_sizes"]:
        words = list(itertools.product(range(n - 1), repeat=protocol["tiny_length"]))
        groups = [[w for w in words if w[0] == first] for first in range(n - 1)]
        for initial in itertools.permutations(range(n)):
            for tail in itertools.permutations(range(n - 1)):
                base = tuple(tail) + (n - 1,)
                keys += 1
                for group in groups:
                    tapes = [encode(initial, base, word) for word in group]
                    frames = normalized(tapes, n)
                    for i, left in enumerate(group):
                        for j, right in enumerate(group):
                            for t in range(protocol["tiny_length"]):
                                assert (frames[i][t] == frames[j][t]) == (left[t] == right[t])
                                comparisons += 1
                            pairs += 1
                assert time.monotonic() - started <= protocol["control_budget_seconds"], "CONTROL_CAP"
    for seed in protocol["visible_83_seeds"]:
        rng = random.Random(seed)
        initial = list(range(83)); rng.shuffle(initial)
        base = list(range(82)); rng.shuffle(base); base.append(82)
        book = rng.sample(range(82), 27)
        words = [[book[0]] + [rng.choice(book) for _ in range(length - 1)]
                 for length in protocol["visible_lengths"]]
        tapes = [encode(initial, base, word) for word in words]
        frames = normalized(tapes, 83)
        assert partitions(frames) == partitions(words)
        full_events += sum(map(len, words))
        full_columns += max(map(len, words))
        assert time.monotonic() - started <= protocol["control_budget_seconds"], "CONTROL_CAP"
    for bad in ([], [[]], [[0, 1], [1, 0]], [[0, 0]], [[0, 3]]):
        try:
            normalized(bad, 3)
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid anchor/range/repeat accepted")
    return {"status": "PASS_CORRECTNESS_ONLY", "tiny_keys": keys, "tiny_word_pairs": pairs,
            "tiny_column_comparisons": comparisons, "visible_83_keys": len(protocol["visible_83_seeds"]),
            "visible_83_events": full_events, "visible_83_columns": full_columns,
            "invalid_inputs_rejected": 5, "eye_input_reads": 0,
            "scope": "Known-key physical controls; no unknown-key recovery or blinding."}


def extract(protocol):
    controls_raw = (OUT / "CONTROLS.json").read_bytes()
    previous = json.loads(controls_raw)
    assert previous["status"] == "PASS_CORRECTNESS_ONLY"
    assert previous["protocol_sha256"] == hashlib.sha256((OUT / "PROTOCOL.json").read_bytes()).hexdigest()
    data = (ROOT / protocol["input"]).read_bytes()
    assert hashlib.sha256(data).hexdigest() == protocol["input_sha256"]
    packet = json.loads(data)
    names, words = zip(*packet["body_rows"])
    assert list(names) == protocol["names"]
    assert list(map(len, words)) == protocol["visible_lengths"]
    frames = normalized(words, 83)
    columns = partitions(frames)
    runs = []
    for t, (present, partition) in enumerate(columns):
        if runs and runs[-1][2:] == [present, partition]:
            runs[-1][1] = t + 1
        else:
            runs.append([t, t + 1, present, partition])
    summaries = []
    for a in range(len(words)):
        for b in range(a + 1, len(words)):
            length = min(len(words[a]), len(words[b]))
            equal = [t for t in range(length) if frames[a][t] == frames[b][t]]
            newly_equal = [t for t in equal if words[a][t] != words[b][t]]
            newly_unequal = [t for t in range(length) if frames[a][t] != frames[b][t]
                             and words[a][t] == words[b][t]]
            summaries.append({"messages": [names[a], names[b]], "aligned_length": length,
                              "selector_equal_count": len(equal),
                              "selector_equal_cipher_unequal_body_indices": newly_equal,
                              "selector_unequal_cipher_equal_body_indices": newly_unequal})
    encoded = json.dumps(columns, separators=(",", ":")).encode()
    return {"status": "CONDITIONAL_ALIGNED_SELECTOR_PROFILE", "names": names,
            "lengths": list(map(len, words)), "body_index_to_full_position": "Add2; zero-based body to one-based full",
            "columns": len(columns), "events": sum(map(len, words)),
            "column_partition_sha256": hashlib.sha256(encoded).hexdigest(),
            "column_runs_start_stop_present_indices_partition": runs, "pairs": summaries,
            "controls_sha256": hashlib.sha256(controls_raw).hexdigest(),
            "scope": "Exact within-column selector equality conditional on the specified fixed-hold family. "
                     "Character equality additionally needs a stationary injective unit map. "
                     "Not a key, letter assignment, source identification or holdout."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["controls", "extract"])
    args = parser.parse_args()
    raw = (OUT / "PROTOCOL.json").read_bytes()
    protocol = json.loads(raw)
    for name, expected in protocol["frozen_files"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected, name
    result = controls(protocol) if args.mode == "controls" else extract(protocol)
    result["protocol_sha256"] = hashlib.sha256(raw).hexdigest()
    dest = OUT / ("CONTROLS.json" if args.mode == "controls" else "RESULT.json")
    with dest.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print(json.dumps({k: v for k, v in result.items() if k not in
                      ("column_runs_start_stop_present_indices_partition", "pairs")}))


if __name__ == "__main__":
    main()
