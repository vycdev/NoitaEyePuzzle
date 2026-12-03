"""Follow-up B full-decision sensitivity and exact rotation survival."""

import argparse
from collections import Counter
import json
from random import Random
from time import perf_counter

from plants import DECOY_SEED, PLANTS, SEED, decoy_packet, generate_packet, true_call, verse_words
from replay import assert_replay
from screen import (DRAWS, OUT, ORDER, atlas_masks, free_positions, geometry, grade,
                    inclusive_tail, null_scores, packet_score, rebuild, rotations,
                    save, score_packet, shuffle_body, utc)

SEED_BASE = 14220262000


def retention(bodies, layouts, masks):
    free = free_positions(masks)
    result = []
    for i, (body, layout, cells, mask) in enumerate(zip(bodies, layouts, free, masks)):
        source = tuple(body[c] for c in cells)
        offset_menu = rotations(body, cells, source)
        retained = 0
        for offset in offset_menu:
            rotated_coordinates = rebuild(tuple(range(len(body))), cells,
                                          cells[offset:] + cells[:offset])
            location = {original: changed for changed, original in enumerate(rotated_coordinates)}
            hits = []
            for old_a, old_b, _ in layout:
                head = [location[p] for p in range(old_a, old_a + 2)]
                tail = [location[p] for p in range(old_b, old_b + 3)]
                a, b = head[0], tail[0]
                if (head == list(range(a, a + 2)) and tail == list(range(b, b + 3))
                        and 4 <= b - a <= 12 and mask.isdisjoint(range(a, b + 3))):
                    hits.append((a, b))
            retained += bool(grade((tuple(sorted(hits)),), 3)[0][0])
        result.append((i, retained, len(offset_menu)))
    return result


def pack(null):
    result = {"rotation_legal_offset_counts": null["rotation_legal_offset_counts"]}
    for kind in ("shuffle", "rotation"):
        arm = null[kind]
        result[kind] = {
            "seed": arm["seed"], "tail": arm["tail"],
            "score_counts": sorted(Counter(arm["scores"]).items()),
        }
        if "cap" in arm:
            result[kind]["cap"] = arm["cap"]
    return result


def capped_shuffle_and_rotation(bodies, masks, windows, observed, seed):
    """Reproduce the capped stream and finish the independent rotation arm."""
    free = free_positions(masks)
    source = [tuple(body[c] for c in f) for body, f in zip(bodies, free)]
    offsets = [rotations(body, f, vec) for body, f, vec in zip(bodies, free, source)]
    rng = Random(seed)
    scores = []
    cap = None
    for j in range(DRAWS):
        packet = []
        for i, body in enumerate(bodies):
            try:
                proposal, _ = shuffle_body(body, free[i], source[i], rng)
            except RuntimeError as error:
                cap = {"draw": j + 1, "panel": ORDER[i], "error": str(error)}
                break
            packet.append(proposal)
        if cap:
            break
        tested = score_packet(packet, windows)
        assert_replay(packet, tested)
        scores.append(packet_score(tested))
    assert cap is not None
    output = {"rotation_legal_offset_counts": list(map(len, offsets)),
              "shuffle": {"scores": scores, "seed": seed, "tail": None, "cap": cap}}
    rng = Random(seed + 1)
    scores = []
    for _ in range(DRAWS):
        packet = []
        for i, body in enumerate(bodies):
            shift = rng.choice(offsets[i])
            vec = source[i]
            proposal = rebuild(body, free[i], vec[shift:] + vec[:shift])
            assert Counter(proposal) == Counter(body)
            assert all(proposal[c] == body[c] for c in masks[i])
            packet.append(proposal)
        tested = score_packet(packet, windows)
        assert_replay(packet, tested)
        scores.append(packet_score(tested))
    output["rotation"] = {"scores": scores, "seed": seed + 1,
                          "tail": inclusive_tail(observed, scores)}
    return output


def passes_tails(packed):
    tails = [packed[k]["tail"] for k in ("shuffle", "rotation")]
    if any(tail is None for tail in tails):
        return None
    return all(20 * tail["numerator"] <= tail["denominator"] for tail in tails)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("start", type=int)
    parser.add_argument("stop", type=int)
    args = parser.parse_args()
    assert 0 <= args.start < args.stop <= PLANTS
    started = utc()
    timer = perf_counter()
    words = verse_words()
    masks = atlas_masks()
    windows = geometry(masks)
    rng = Random(SEED)
    decoy_rng = Random(DECOY_SEED)
    original = json.loads((OUT / "calibration.json").read_text(encoding="utf-8"))["pairs"]
    rows = []
    for j in range(args.stop):
        planted, layouts, marker, chart = generate_packet(words, j, windows, rng)
        decoys, moves = decoy_packet(planted, layouts, marker, masks, decoy_rng)
        if j < args.start:
            continue
        fixture = original[j]
        assert json.loads(json.dumps(layouts, ensure_ascii=False)) == fixture["layout"]
        assert json.loads(json.dumps(chart, ensure_ascii=False)) == fixture["chart"]
        assert moves == fixture["moves"]
        row = {"packet": j + 1, "rotation_retention": retention(planted, layouts, masks)}
        for a, (name, bodies) in enumerate((("plant", planted), ("decoy", decoys))):
            selected = score_packet(bodies, windows)
            assert json.loads(json.dumps(selected)) == fixture[name]
            score = packet_score(selected)
            seed = SEED_BASE + 4 * j + 2 * a
            try:
                null = null_scores(bodies, masks, windows, score, verify=assert_replay,
                                   shuffle_seed=seed, rotation_seed=seed + 1)
            except RuntimeError as error:
                if "No valid body permutation" not in str(error):
                    raise
                null = capped_shuffle_and_rotation(bodies, masks, windows, score, seed)
            packed = pack(null)
            p_pass = passes_tails(packed)
            row[name] = {"score": score, "structural_call": score[0] >= 3,
                         "true_marker_call": a == 0 and true_call(selected, layouts, marker),
                         "p_pass": p_pass, "nulls": packed}
        rows.append(row)
        print(f"{utc()} packet {j + 1} plant p-pass {row['plant']['p_pass']}", flush=True)
        save(f"plant_nulls_{args.start:02}_{args.stop:02}.json", {
            "started_utc": started, "last_completed_utc": utc(),
            "elapsed_seconds": perf_counter() - timer, "rows": rows,
        })


if __name__ == "__main__":
    main()
