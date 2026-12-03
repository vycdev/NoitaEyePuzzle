"""Reconstruct trigrams from physical rows and verify copy certificates."""

import hashlib
import json
import re
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES, triangles

ROOT_RECEIPTS = ROOT / "results/work/W073"
MODULUS = 83
PERIOD = 20
ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
MESSAGES = ROOT / "data/derived/messages.json"


def reconstruct():
    payload = json.loads(MESSAGES.read_text(encoding="utf-8"))["messages"]
    bodies = {}
    for label in NAMES:
        message = payload[label]
        rebuilt = [glyph["value"] for glyph in triangles(message["rows"])]
        assert rebuilt == message["values"]
        alias = label[0].upper() + label[-1]
        bodies[alias] = rebuilt[1:]
    return bodies


def coords():
    passages = {}
    source = ATLAS.read_text(encoding="utf-8").split("## Passage table\n", 1)[1]
    source = source.split("## ", 1)[0]
    for line in source.splitlines():
        if not line.startswith("| P"):
            continue
        name, pair = [column.strip() for column in line.split("|")[1:3]]
        left, right = pair.split("/")
        a, b = left.strip()[:2], right.strip()[:2]
        start, stop = map(int, re.findall(r"\d+", left)[1:])
        begin, end = map(int, re.findall(r"\d+", right)[1:])
        assert stop - start == end - begin
        passages[name] = [(a, i, b, j) for i, j in zip(range(start, stop), range(begin, end))]
    assert len(passages) == 18
    return passages


def as_clocks(bodies, frame):
    rows = {}
    global_index = 0
    for body, glyphs in bodies.items():
        skip = frame.startswith("skip_")
        for i, glyph in enumerate(glyphs):
            if skip and i == 0:
                continue
            pulse = global_index if frame.endswith("_carry") else i - int(skip)
            rows[body, i] = glyph, pulse % PERIOD
            global_index += 1
    return rows


def verify(proof, observations):
    state = Counter()
    indices = set()
    for index, coefficient in proof["coefficients"]:
        assert 0 <= index < len(observations)
        assert 0 < coefficient < MODULUS
        assert index not in indices
        indices.add(index)
        left, right = observations[index]
        a, p = left
        b, q = right
        state["C", a] -= coefficient
        state["C", b] += coefficient
        state["S", p] += coefficient
        state["S", q] -= coefficient
    a, b = proof["labels"]
    assert 0 <= a < MODULUS and 0 <= b < MODULUS and a != b
    actual = {key: value % MODULUS for key, value in state.items() if value % MODULUS}
    assert actual == {("C", a): MODULUS - 1, ("C", b): 1}
    return indices


def brute_mismatches(observations, ranks):
    by_phases = defaultdict(list)
    for (a, p), (b, q) in observations:
        by_phases[p, q].append((ranks[a], ranks[b]))
    return sum(
        min(sum((a + shift) % MODULUS != b for a, b in glyphs)
            for shift in ([0] if p == q else range(MODULUS)))
        for (p, q), glyphs in by_phases.items()
    )


def main():
    begin = time.perf_counter()
    source = (ROOT_RECEIPTS / "copies.json").read_bytes()
    receipt = json.loads(source)
    bodies = reconstruct()
    passages = coords()
    ranks = {glyph: rank for rank, glyph in enumerate(sorted(set().union(*bodies.values())))}
    output = {"message_sha256": hashlib.sha256(MESSAGES.read_bytes()).hexdigest(),
              "certificates_sha256": hashlib.sha256(source).hexdigest(),
              "observations": sum(map(len, passages.values())),
              "canonical_cells": sum(map(len, bodies.values())), "frames": {}}
    for frame, frame_data in receipt["frames"].items():
        clocks = as_clocks(bodies, frame)
        pooled = []
        certificate_count = coefficient_count = 0
        for passage, pairs in passages.items():
            obs = [(clocks[a, i], clocks[b, j]) for a, i, b, j in pairs]
            pooled.extend(obs)
            target = frame_data["windows"][passage]
            assert target["width"] == len(obs)
            assert len({(q - p) % PERIOD for (_, p), (_, q) in obs}) == 1
            assert all((q - p) % PERIOD == target["phase_difference"] for (_, p), (_, q) in obs)
            assert sum(a != b and p == q for (a, p), (b, q) in obs) == target["same_phase_differences"]
            assert brute_mismatches(obs, ranks) == target["sorted_chart_mismatch_lower_bound"]
            used = set()
            for proof in target["independent_collision_certificates"]:
                indices = verify(proof, obs)
                assert indices.isdisjoint(used)
                used.update(indices)
                coefficient_count += len(indices)
                certificate_count += 1
        if frame_data["pooled_collision"]:
            coefficient_count += len(verify(frame_data["pooled_collision"], pooled))
            certificate_count += 1
        output["frames"][frame] = {"windows": len(passages),
                                   "certificates": certificate_count,
                                   "nonzero_coefficients": coefficient_count}
    output["elapsed_seconds"] = time.perf_counter() - begin
    text = json.dumps(output, indent=2) + "\n"
    (ROOT_RECEIPTS / "copy_replay.json").write_text(text)
    print(text, end="")


if __name__ == "__main__":
    main()
