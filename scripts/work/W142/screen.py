"""Frozen W142 menu, exact nominations and two conditional nulls."""

from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path
import platform
from random import Random
import subprocess
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from work.W007.delayed_parity import INPUT, LENGTHS, ORDER, no_doubles, read_eye_bodies
from work.W056.screen import ATLAS, atlas_masks

WIDTHS = (2, 3)
TRAIN = 4
DISTANCES = range(4, 13)
SHUFFLE_SEED = 14220261205
ROTATION_SEED = 14220261206
DRAWS = 399
CAP = 10_000
OUT = ROOT / "results/work/W142"
MESSAGES = ROOT / "data/derived/messages.json"


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def free_positions(masks):
    return [tuple(i for i in range(n) if i not in mask) for n, mask in zip(LENGTHS, masks)]


def geometry(masks, endpoints_only=False):
    """Enumerate fixed coordinates before scanning any label values."""
    windows = {}
    for width in WIDTHS:
        by_panel = []
        for n, mask in zip(LENGTHS, masks):
            pairs = []
            for start in range(24, n):
                for distance in DISTANCES:
                    tail = start + distance
                    if tail + width > n:
                        continue
                    cells = range(start, tail + width)
                    if endpoints_only:
                        cells = (*range(start, start + 2), *range(tail, tail + width))
                    if mask.isdisjoint(cells):
                        pairs.append((start, tail))
            by_panel.append(tuple(pairs))
        windows[width] = tuple(by_panel)
    return windows


def key_at(body, start, tail, width):
    return body[start:start + 2], body[tail:tail + width]


def nominate(bodies, width, positions):
    support = {}
    for panel in range(TRAIN):
        body = bodies[panel]
        for start, tail in positions[panel]:
            key = key_at(body, start, tail, width)
            panels, distances = support.setdefault(key, (set(), set()))
            panels.add(panel)
            distances.add(tail - start)
    if not support:
        return None, 0
    key = min(support, key=lambda marker: (-len(support[marker][0]),
                                            -len(support[marker][1]), marker))
    return key, len(support)


def grade(hits, width):
    participating = []
    distinct = []
    for panel_hits in hits:
        distances = set()
        for (start, tail), (other_start, other_tail) in combinations(panel_hits, 2):
            assert start <= other_start
            distance = tail - start
            other_distance = other_tail - other_start
            if tail + width <= other_start and distance != other_distance:
                distances.update((distance, other_distance))
        participating.append(tuple(sorted(distances)))
        distinct.append(len({tail - start for start, tail in panel_hits}))
    score = (sum(bool(x) for x in participating), sum(map(len, participating)),
             sum(bool(x) for x in hits), sum(distinct))
    return score, tuple(participating)


def score_packet(bodies, windows):
    output = {}
    for width, positions in windows.items():
        key, menu = nominate(bodies, width, positions)
        hits = tuple(tuple((a, b) for a, b in allowed if key_at(body, a, b, width) == key)
                     for body, allowed in zip(bodies, positions))
        score, participating = grade(hits[TRAIN:], width)
        output[width] = {"key": key, "training_menu": menu, "hits": hits,
                         "score": score, "participating": participating}
    return output


def packet_score(output):
    return max(arm["score"] for arm in output.values())


def rebuild(body, free, values):
    proposal = list(body)
    for cell, label in zip(free, values):
        proposal[cell] = label
    return tuple(proposal)


def shuffle_body(body, free, source, rng):
    for attempt in range(1, CAP + 1):
        order = list(source)
        rng.shuffle(order)
        proposal = rebuild(body, free, order)
        if no_doubles(proposal):
            return proposal, attempt
    raise RuntimeError(f"No valid body permutation in {CAP} attempts")


def rotations(body, free, source):
    offsets = []
    for shift in range(len(free)):
        proposal = rebuild(body, free, source[shift:] + source[:shift])
        if no_doubles(proposal):
            offsets.append(shift)
    assert offsets and offsets[0] == 0
    return offsets


def inclusive_tail(observed, ranks):
    equal = sum(rank == observed for rank in ranks)
    greater = sum(rank > observed for rank in ranks)
    return {"equal": equal, "greater": greater,
            "numerator": 1 + equal + greater, "denominator": 1 + len(ranks)}


def null_scores(bodies, masks, windows, observed, count=DRAWS, verify=None,
                shuffle_seed=SHUFFLE_SEED, rotation_seed=ROTATION_SEED):
    free = free_positions(masks)
    source = [tuple(body[cell] for cell in f) for body, f in zip(bodies, free)]
    counts = [Counter(body) for body in bodies]
    offsets = [rotations(body, f, labels) for body, f, labels in zip(bodies, free, source)]
    output = {}
    for kind, seed in (("shuffle", shuffle_seed), ("rotation", rotation_seed)):
        rng = Random(seed)
        scores = []
        decisions = []
        for _ in range(count):
            packet = []
            choices = []
            for i, body in enumerate(bodies):
                if kind == "shuffle":
                    proposal, choice = shuffle_body(body, free[i], source[i], rng)
                else:
                    choice = rng.choice(offsets[i])
                    vec = source[i]
                    proposal = rebuild(body, free[i], vec[choice:] + vec[:choice])
                assert len(proposal) == len(body)
                assert Counter(proposal) == counts[i] and no_doubles(proposal)
                assert all(proposal[cell] == body[cell] for cell in masks[i])
                packet.append(proposal)
                choices.append(choice)
            scored = score_packet(packet, windows)
            if verify:
                verify(packet, scored)
            scores.append(packet_score(scored))
            decisions.append(choices)
        output[kind] = {"scores": scores, "choices": decisions, "seed": seed,
                        "tail": inclusive_tail(observed, scores)}
    output["rotation_legal_offset_counts"] = list(map(len, offsets))
    return output


def save(name, value):
    path = OUT / name
    encoded = json.dumps(value, separators=(",", ":"), ensure_ascii=False) + "\n"
    assert len(encoded.encode("utf-8")) < 1024**2
    path.write_text(encoded, encoding="utf-8")


def main():
    from plants import CORPUS, run_plants
    from replay import assert_replay, check_geometry, load_physical, verify_selected_positions

    started = utc()
    timer = perf_counter()
    masks = atlas_masks()
    windows = geometry(masks)
    check_geometry(masks, windows)
    calibration = run_plants(masks, windows)
    save("calibration.json", {"started_utc": started, "finished_utc": utc(),
                             "elapsed_seconds": perf_counter() - timer, **calibration})
    print(f"Calibration complete at {utc()}: {calibration['counts']}", flush=True)

    eye_started = utc()
    eye_timer = perf_counter()
    bodies = read_eye_bodies()
    baseline, physical_coordinates = load_physical()
    assert baseline == bodies
    eye = score_packet(bodies, windows)
    assert_replay(bodies, eye)
    verify_selected_positions(baseline, eye)
    observed = packet_score(eye)
    print(f"Scored Eye packet at {utc()}: {observed}", flush=True)
    null = null_scores(bodies, masks, windows, observed, verify=assert_replay)
    print(f"Both Eye nulls complete at {utc()}", flush=True)
    records = {}
    for width, arm in eye.items():
        records[width] = [
            {"panel": ORDER[i], "head": physical_coordinates[i][a:a + 2],
             "tail": physical_coordinates[i][b:b + width], "body_start": a, "tail_start": b}
            for i, panel in enumerate(arm["hits"]) for a, b in panel
        ]
    pins = {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in (ATLAS, INPUT, MESSAGES, CORPUS, Path(__file__).resolve(),
                         Path(__file__).with_name("replay.py").resolve(),
                         Path(__file__).with_name("plants.py").resolve())}
    save("eye.json", {
        "started_utc": eye_started, "finished_utc": utc(),
        "elapsed_seconds": perf_counter() - eye_timer, "python": platform.python_version(),
        "order": ORDER, "free_cells": list(map(len, free_positions(masks))),
        "windows": {width: list(map(len, per_panel)) for width, per_panel in windows.items()},
        "selected": eye, "selected_physical_coordinates": records, "menu_score": observed,
        "null": null, "sha256": pins,
    })


if __name__ == "__main__":
    main()
