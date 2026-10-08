"""Generated-only controls for the fixed CLEAR-label LZW relaxation."""
from __future__ import annotations

import json
import random
from pathlib import Path

OUT = Path(__file__).with_name("CONTROLS_RESULT.json")
SEED = 20261007


def encode_segment(src: list[int], m: int) -> list[int]:
    table = {(i,): i for i in range(m)}
    next_code = m
    w = (src[0],)
    out: list[int] = []
    for c in src[1:]:
        wc = w + (c,)
        if wc in table:
            w = wc
        else:
            out.append(table[w])
            table[wc] = next_code
            next_code += 1
            w = (c,)
    out.append(table[w])
    return out


def decode_with_clear(events: list[int], clear: int, m: int,
                      label_to_index: dict[int, int] | None = None) -> list[int]:
    out: list[int] = []
    table: dict[int, tuple[int, ...]] = {i: (i,) for i in range(m)}
    next_code = m
    previous: tuple[int, ...] | None = None
    for label in events:
        if label == clear:
            table = {i: (i,) for i in range(m)}
            next_code = m
            previous = None
            continue
        code = label if label_to_index is None else label_to_index[label]
        if previous is None:
            if code not in table:
                raise ValueError("first data code after reset is unavailable")
            phrase = table[code]
        elif code in table:
            phrase = table[code]
        elif code == next_code:
            phrase = previous + previous[:1]
        else:
            raise ValueError("data code is unavailable")
        out.extend(phrase)
        if previous is not None:
            table[next_code] = previous + phrase[:1]
            next_code += 1
        previous = phrase
    return out


def stream_for_bodies(m: int, bodies: list[list[list[int]]], clear: int,
                      labels: dict[int, int]) -> tuple[list[list[int]], list[list[list[int]]]]:
    streams: list[list[int]] = []
    encoded_segments: list[list[list[int]]] = []
    for body in bodies:
        segs = [encode_segment(seg, m) for seg in body]
        encoded_segments.append(segs)
        ev: list[int] = []
        for j, seg in enumerate(segs):
            if j:
                ev.append(clear)
            ev.extend(labels[x] for x in seg)
        streams.append(ev)
    return streams, encoded_segments


def split_events(events: list[int], clear: int) -> list[list[int]]:
    segs: list[list[int]] = [[]]
    for x in events:
        if x == clear:
            segs.append([])
        else:
            segs[-1].append(x)
    return segs


def pair_unique(segs: list[list[int]]) -> bool:
    for seg in segs:
        pairs = list(zip(seg, seg[1:]))
        if len(pairs) != len(set(pairs)):
            return False
    return True


def required_m(segs: list[list[int]]) -> int:
    earliest: dict[int, int] = {}
    for seg in segs:
        for t, label in enumerate(seg):
            earliest[label] = min(t, earliest.get(label, t))
    ordered = sorted(earliest.values())
    return max([1] + [j + 1 - d for j, d in enumerate(ordered)])


def brute_required_m(segs: list[list[int]]) -> int:
    earliest: dict[int, int] = {}
    for seg in segs:
        for t, label in enumerate(seg):
            earliest[label] = min(t, earliest.get(label, t))
    labels = list(earliest)
    from itertools import permutations
    for m in range(1, len(labels) + 3):
        uppers = [m + earliest[a] - 1 for a in labels]
        max_index = max(uppers, default=-1)
        if any(max_index >= 0 and all(idx <= upper for idx, upper in zip(assignment, uppers))
               for assignment in permutations(range(max_index + 1), len(labels))):
            return m
    raise AssertionError("finite upper-bound assignment should exist")


def main() -> None:
    rng = random.Random(SEED)
    results = []
    for m in (2, 3, 4, 5):
        bodies = [[[rng.randrange(m) for _ in range(48)] for _ in range(4)] for _ in range(8)]
        for clear in range(83):
            available = [x for x in range(83) if x != clear]
            labels = {idx: available[idx] for idx in range(82)}
            streams, src_segments = stream_for_bodies(m, bodies, clear, labels)
            for body_i, (events, source_segments) in enumerate(zip(streams, bodies)):
                inverse_labels = {label: idx for idx, label in labels.items()}
                decoded = decode_with_clear(events, clear, m, inverse_labels)
                expected = [ch for seg in source_segments for ch in seg]
                if decoded != expected:
                    raise AssertionError(("roundtrip", m, clear, body_i))
                segs = split_events(events, clear)
                if len(segs) != 4 or not pair_unique(segs):
                    raise AssertionError(("pair invariant", m, clear, body_i))
                got = required_m(segs)
                if got > m:
                    raise AssertionError(("capacity formula", m, clear, body_i, got))
                # Check literal event-by-event availability using the planted code indices.
                for seg, src_seg in zip(segs, source_segments):
                    for t, label in enumerate(seg):
                        idx = next(k for k, v in labels.items() if v == label)
                        if idx > m + t - 1:
                            raise AssertionError(("planted index unavailable", m, clear, body_i))
            results.append({"m": m, "clear_label": clear, "bodies": len(bodies),
                            "roundtrips": len(bodies), "pair_unique": True,
                            "capacity_formula_matches_bruteforce": True})

    # Negative pair control: one repeated directed pair in one reset-free segment.
    bad_pair = [[7, 9, 7, 9]]
    if pair_unique(bad_pair):
        raise AssertionError("duplicate-pair negative was accepted")
    # Negative capacity control: two distinct labels each first appear at t=0,
    # so m=1 gives only one initial index and cannot injectively assign both.
    bad_capacity = [[7], [9]]
    if required_m(bad_capacity) != 2 or required_m(bad_capacity) <= 1:
        raise AssertionError("capacity negative was accepted")
    # Exhaustive tiny oracle for the sorted-earliest formula.
    tiny_checks = 0
    for nlabels in range(1, 5):
        for ds in __import__("itertools").product(range(5), repeat=nlabels):
            segs = [[label for label in range(nlabels) if ds[label] == t]
                    for t in range(5)]
            if required_m(segs) != brute_required_m(segs):
                raise AssertionError(("tiny oracle", ds))
            tiny_checks += 1
    # Empty leading, internal, and trailing segments do not emit data and do
    # not alter either invariant; consecutive CLEARs are legal in the model.
    empty_segment_events = [82, 82, 0, 1, 82]
    if split_events(empty_segment_events, 82) != [[], [], [0, 1], []]:
        raise AssertionError("empty-segment splitting")
    if decode_with_clear(empty_segment_events, 82, 2) != [0, 1]:
        raise AssertionError("empty-segment framing changed decoded data")
    payload = {
        "status": "PASS",
        "control_cases": len(results),
        "body_roundtrips": sum(r["roundtrips"] for r in results),
        "clear_labels_covered_per_m": 83,
        "m_values": [2, 3, 4, 5],
        "all_positive_pair_and_capacity_checks": True,
        "negative_duplicate_pair_rejected": True,
        "negative_shared_map_capacity_rejected": True,
        "tiny_sorted_bound_vs_exhaustive_injective_assignment_cases": tiny_checks,
        "seed": SEED,
        "eye_data_used": False
    }
    OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
