"""Audit the dispersed unregistered search with exact predecessor signatures."""

from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, product
import json
import sys
import time

from carrier_audit import audit_prediction, replay_background
from common import CASES, LABELS, LENGTHS, OUTPUT, case_directory, dump, load, sha
from offset_audit import predecessor_distances
from replay import normalized_runes, replay_encoding
from unregistered import (
    ARMS, BASE, EXPERIMENT, MASK, PREDICTIONS, RADIX, REFERENCE, TRAINING,
    deleted_blocks, indexed, rolling, window_starts,
)


def bits_by_label(glyphs):
    bits = [0] * len(LABELS)
    for i, glyph in enumerate(glyphs):
        bits[glyph] |= 1 << i
    return bits


def bit_blocks(mask, size):
    blocks = []
    while mask:
        first = (mask & -mask).bit_length() - 1
        word = mask >> first
        run = (word ^ (word + 1)).bit_length() - 1
        end = first + 2 * run
        mask ^= ((1 << run) - 1) << first
        if run > 4 or end > size or mask & ((1 << end) - 1):
            return None
        blocks.append((first, end))
    return tuple(blocks)


def exact_index(body):
    values = body["glyphs"]
    width = body["width"]

    @lru_cache(maxsize=1024)
    def parse(blocks):
        if blocks is None or len(blocks) < 2:
            return set()
        dead = {pos for lo, hi in blocks for pos in range(lo, hi)}
        keep = [pos for pos in range(len(values)) if pos not in dead]
        marks = [lo for lo, _ in blocks]
        patterns = set()
        for start in range(len(keep) - width + 1):
            stop = start + width - 1
            if bisect_left(marks, keep[stop]) - bisect_right(marks, keep[start]) == 2:
                pattern = predecessor_distances([values[pos] for pos in keep[start:stop + 1]])
                patterns.add(pattern)
        return patterns

    return parse


def training_replay(panel, original):
    masks = [bits_by_label(body["glyphs"]) for body in panel]
    banks = [exact_index(body) for body in panel[:6]]
    rows = []
    attempts = [0, 0, 0]
    for a, b, c in combinations(LABELS, 3):
        points = 0
        for stage, i in enumerate((4, 2, 0)):
            ma, mb = masks[i], masks[i + 1]
            left = bit_blocks(ma[a] | ma[b] | ma[c], len(panel[i]["glyphs"]))
            right = bit_blocks(mb[a] | mb[b] | mb[c], len(panel[i + 1]["glyphs"]))
            if left is None or right is None or len(left) < 2 or len(right) < 2:
                break
            matches = banks[i](left) & banks[i + 1](right)
            if not matches:
                break
            points += max(pattern.count(0) for pattern in matches)
            attempts[stage] += 1
        else:
            active = masks[6]
            if bit_blocks(active[a] | active[b] | active[c], len(panel[6]["glyphs"])) is not None:
                rows.append([[a, b, c], points])
    assert rows == original["rows"] and attempts == original["pair_matches"]
    best = max((score for _, score in rows), default=0)
    top = [pool for pool, score in rows if score == best]
    assert original["best"] == best and original["ties"] == len(top)
    assert original["winner"] == (top[0] if len(top) == 1 else None)


def tiny_controls():
    checked = Counter()
    for n in range(1, 8):
        for glyphs in product(range(4), repeat=n):
            if any(a == b for a, b in zip(glyphs, glyphs[1:])):
                continue
            for width in range(1, n + 1):
                expected = []
                for i in range(n - width + 1):
                    h = 0
                    for distance in predecessor_distances(glyphs[i:i + width]):
                        h = (h * RADIX + distance) & MASK
                    expected.append(h)
                assert rolling(glyphs, width) == expected
                checked["rolling_windows"] += len(expected)
            glyph_index, bit_masks = indexed(glyphs), bits_by_label(glyphs)
            for pool in combinations(range(4), 3):
                blocks = deleted_blocks(glyph_index, pool, n)
                mask = 0
                for glyph in pool:
                    mask |= bit_masks[glyph]
                assert blocks == bit_blocks(mask, n)
                checked["physical_parses"] += 1
                if blocks is None:
                    continue
                dead = {pos for lo, hi in blocks for pos in range(lo, hi)}
                keep = [i for i in range(n) if i not in dead]
                starts = [a for a, _ in blocks]
                ranks = [bisect_left(keep, a) for a in starts]
                for width in range(1, len(keep) + 1):
                    expected = [i for i in range(len(keep) - width + 1)
                                if sum(keep[i] < j < keep[i + width - 1] for j in starts) == 2]
                    assert sorted(window_starts(ranks, len(keep), width)) == expected
                    checked["window_geometry"] += 1
    return dict(checked)


def audit():
    start = time.monotonic()
    manifest = load(BASE / "manifest.json")
    for path, digest in manifest["files_sha256"].items():
        assert sha(BASE / path) == digest
    fits, prediction, reference = load(TRAINING), load(PREDICTIONS), load(REFERENCE)
    assert prediction["training_sha256"] == sha(TRAINING)
    assert prediction["reference_sha256"] == sha(REFERENCE) == load(OUTPUT / "carrier.json")["reference_sha256"]
    index = {int(width): {predecessor_distances(bytes.fromhex(key)): set(sources)
                          for key, sources in entry["patterns"].items()}
             for width, entry in reference.items()}
    runes = normalized_runes()
    rows = []
    for case in range(CASES):
        raw = load(case_directory(EXPERIMENT, "truth", case) / "key.json")
        true_pool = raw["pool"]
        fragment = raw["fragments"][-1]
        rune, width = fragment["rune"], len(fragment["source"])
        assert rune == 27 + case and width == 25 + case % 10
        row = {"pool": true_pool, "source_rune": rune, "width": width}
        for arm in ARMS:
            bodies = [load(case_directory(EXPERIMENT, split, case) / f"{arm}.json")
                      for split in ("training", "withheld")]
            training_replay(bodies[0], fits[case][arm])
            true_positions = []
            for i, (body, latent) in enumerate(zip(bodies[0] + bodies[1], raw["bodies"])):
                proof = replay_encoding(latent["base"][arm], latent["key"], arm,
                                        {"pool": true_pool, "body": i}, runes,
                                        {**manifest, "fragments": raw["fragments"]})
                replayed, positions = replay_background(latent["base"][arm], latent["background"],
                                                        latent["trimmed"], true_pool)
                assert body.keys() == {"glyphs", "width"}
                assert body["glyphs"] == replayed["glyphs"] and body["width"] == replayed["width"]
                if i >= 7:
                    true_positions.append([positions[pos] for pos in proof[0]])
            pool = fits[case][arm]["winner"]
            row[arm] = {"right_pool": pool == true_pool, "ties": fits[case][arm]["ties"],
                        "pool_matches_by_prefix": fits[case][arm]["pair_matches"]}
            for mode in ("linked", "constant"):
                row[arm][mode] = audit_prediction(bodies[1], prediction["cases"][case][arm][mode], pool,
                                                true_positions, mode, index[width], rune)
        rows.append(row)
        if (case + 1) % 4 == 0:
            print(f"unregistered audit: {case + 1}/{CASES} pairs in {time.monotonic() - start:.1f}s", flush=True)
    summary = {}
    for arm in ARMS:
        summary[arm] = {"right_pool": sum(row[arm]["right_pool"] for row in rows)}
        for mode in ("linked", "constant"):
            entries = [row[arm][mode] for row in rows]
            summary[arm][mode] = {field: sum(row[field] for row in entries)
                                  for field in ("true_in_menu", "source_free_exact", "ref_exact", "excluded_exact")}
            summary[arm][mode]["ref_anonymous"] = sum(row["ref_matches"] == 1 for row in entries)
    enough = sum(row["linked"]["right_pool"] and row["linked"]["linked"]["true_in_menu"] for row in rows)
    exact = sum(row["linked"]["right_pool"] and row["linked"]["linked"]["ref_exact"] for row in rows)
    wins = [i for i, row in enumerate(rows) if row["linked"]["right_pool"]
            and row["linked"]["linked"]["ref_exact"] and not row["linked"]["constant"]["ref_exact"]]
    summary["exact_pool_and_true_pair_in_menu"] = enough
    summary["exact_pool_and_ref"] = exact
    summary["wins_equal_removal"] = wins
    summary["qualified"] = (enough >= 18 and exact >= 18 and len(wins) >= 12
                            and summary["permuted"]["linked"]["ref_anonymous"] <= 2)
    dump(OUTPUT / "unregistered.json", {
        "summary": summary, "rows": rows, "seconds": time.monotonic() - start,
        "pool_checks": 91881 * CASES * len(ARMS), "physical_cells": sum(LENGTHS) * CASES * len(ARMS),
        "training_sha256": sha(TRAINING), "predicted_sha256": sha(PREDICTIONS),
        "manifest_sha256": sha(BASE / "manifest.json"),
    })
    print(json.dumps({**summary, "seconds": time.monotonic() - start}, sort_keys=True))


if __name__ == "__main__":
    if sys.argv[1:] == ["tiny"]:
        result = tiny_controls()
        dump(OUTPUT / "unregistered_tiny.json", result)
        print(json.dumps(result, sort_keys=True))
    else:
        audit()
