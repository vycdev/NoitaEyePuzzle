"""Follow-up G conditional nulls for the visible-variation score."""

import argparse
from collections import Counter, defaultdict
import json
from random import Random
from time import perf_counter

from exposure import ARMS, arm_name, fixture_stream, project_windows
from plant_nulls import pack, passes_tails
from screen import (DRAWS, ORDER, OUT, TRAIN, atlas_masks, free_positions, geometry,
                    inclusive_tail, no_doubles, rebuild, rotations, save, shuffle_body, utc)
from variation import (PACKETS, SEEDS, compact_verse, genuine_scores, replay_arm, score,
                       variations)

SEED_BASE = 14220269000


def fast_arm(bodies, windows, arm):
    w, h, t = arm
    placements = tuple(project_windows(bodies, windows[w], h, t, w))
    ranks = {}
    for body, panel in zip(bodies[:TRAIN], placements[:TRAIN]):
        by_key = defaultdict(list)
        for a, b, key in panel:
            by_key[key].append((a, b))
        for key, hits in by_key.items():
            raw = ranks.setdefault(key, [0, 0, set()])
            raw[0] += bool(variations(hits, w, body, h, t)) if len(hits) > 1 else 0
            raw[1] += 1
            raw[2].update(b - a for a, b in hits)
    selected = min(ranks, key=lambda x: (-ranks[x][0], -ranks[x][1], -len(ranks[x][2]), x))
    priority = (*ranks[selected][:2], len(ranks[selected][2]))
    hits = tuple(tuple((a, b) for a, b, key in panel if key == selected) for panel in placements)
    parts = tuple(variations(hit, w, body, h, t) for hit, body in zip(hits, bodies))
    return {"key": selected, "training_priority": priority, "hits": hits,
            "participating": parts, "score": score(hits[TRAIN:], parts[TRAIN:])}


def selected_arms(bodies, windows, widths=(2, 3)):
    return {arm_name(arm): fast_arm(bodies, windows, arm) for arm in ARMS if arm[0] in widths}


def max_score(selected):
    return max(arm["score"] for arm in selected.values())


def verify_selection(packet, selection):
    for arm in ARMS:
        if arm_name(arm) in selection:
            assert selection[arm_name(arm)] == replay_arm(packet, arm), arm


def run_nulls(bodies, masks, windows, observed, seed, width_diagnostic=None,
              observed_width3=None, widths=(2, 3)):
    free = free_positions(masks)
    source = [tuple(body[cell] for cell in f) for body, f in zip(bodies, free)]
    counts = [Counter(body) for body in bodies]
    offsets = [rotations(body, f, vec) for body, f, vec in zip(bodies, free, source)]
    output = {"rotation_legal_offset_counts": list(map(len, offsets))}
    counts_replayed = {}
    for kind, seed in (("shuffle", seed), ("rotation", seed + 1)):
        rng = Random(seed)
        scores = []
        width2_scores = []
        width3_scores = []
        replayed = 0
        cap = None
        for j in range(DRAWS):
            packet = []
            for i, body in enumerate(bodies):
                f, vec = free[i], source[i]
                if kind == "shuffle":
                    try:
                        proposal, _ = shuffle_body(body, f, vec, rng)
                    except RuntimeError as error:
                        cap = {"draw": j + 1, "panel": ORDER[i], "error": str(error)}
                        break
                else:
                    shift = rng.choice(offsets[i])
                    proposal = rebuild(body, f, vec[shift:] + vec[:shift])
                assert len(proposal) == len(body) and no_doubles(proposal)
                assert Counter(proposal) == counts[i]
                assert all(proposal[cell] == body[cell] for cell in masks[i])
                packet.append(proposal)
            if cap:
                break
            selected = selected_arms(packet, windows, widths)
            ranked = max_score(selected)
            diagnostic_extreme = False
            if width_diagnostic is not None:
                w2 = max(a["score"] for key, a in selected.items() if key.startswith("2/"))
                w3 = max(a["score"] for key, a in selected.items() if key.startswith("3/"))
                assert ranked == max(w2, w3)
                width2_scores.append(w2)
                width3_scores.append(w3)
                diagnostic_extreme = w3[0] >= 3 and w3 >= observed_width3
            if j % 16 == 0 or ranked[0] >= 3 and ranked >= observed or diagnostic_extreme:
                verify_selection(packet, selected)
                replayed += 1
            scores.append(ranked)
        output[kind] = {"seed": seed, "scores": scores,
                        "tail": None if cap else inclusive_tail(observed, scores)}
        if cap:
            output[kind]["cap"] = cap
        counts_replayed[kind] = replayed
        if width_diagnostic is not None:
            width_diagnostic[kind] = {
                "width2_score_counts": sorted(Counter(width2_scores).items()),
                "width3_score_counts": sorted(Counter(width3_scores).items()),
                "width3_tail": None if cap else inclusive_tail(observed_width3, width3_scores),
                "width2_only_equal_or_greater": sum(a >= observed > b
                                                    for a, b in zip(width2_scores, width3_scores)),
            }
    return pack(output), counts_replayed


def analyze_arm(bodies, name, fixture, original, masks, windows, seed):
    selected = selected_arms(bodies, windows)
    verify_selection(bodies, selected)
    both = max_score(selected)
    assert list(both) == original["score"]
    if name == "plant":
        observed = max(genuine_scores(bodies, selected, fixture))
        assert original["true_call"]
    else:
        observed = both
    nulls, replayed = run_nulls(bodies, masks, windows, observed, seed)
    return {"observed_score": observed, "menu_score": both,
            "true_call": name == "plant", "structural_call": observed[0] >= 3,
            "p_pass": passes_tails(nulls), "nulls": nulls, "replayed_nulls": replayed}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group", choices=("first", "second", "diagnostic"))
    args = parser.parse_args()
    started = utc()
    timer = perf_counter()
    masks = atlas_masks()
    windows = geometry(masks)
    original = json.loads((OUT / "variation.json").read_text(encoding="utf-8"))["rows"]
    if args.group == "diagnostic":
        scope = {i: ("decoy",) for i, row in enumerate(original)
                 if i not in range(6, 12) and row.get("decoy", {}).get("variable", {}).get("call")}
    else:
        stations = range(6, 9) if args.group == "first" else range(9, 12)
        scope = dict.fromkeys(stations, ("plant", "decoy"))
        assert all("unavailable" not in original[i] for i in stations)
        assert any("unavailable" in row for row in original[:6])
    rows = []
    limit = max(scope) + 1 if scope else 0
    words = compact_verse()
    stream = fixture_stream(masks, windows, limit, 0, SEEDS, words)
    for j, (plant, decoy, fixture) in enumerate(stream):
        if j not in scope:
            continue
        row = {"packet": j + 1, "omission": fixture["omission"]}
        for name in scope[j]:
            a = 0 if name == "plant" else 1
            bodies = plant if a == 0 else decoy
            seed = SEED_BASE + 4 * j + 2 * a
            row[name] = analyze_arm(bodies, name, fixture, original[j][name]["variable"],
                                    masks, windows, seed)
            print(f"{utc()} visible variation packet {j + 1} {name}: {row[name]['p_pass']}", flush=True)
        rows.append(row)
        save(f"variation_nulls_{args.group}.json", {
            "started_utc": started, "last_completed_utc": utc(),
            "elapsed_seconds": perf_counter() - timer, "rows": rows,
        })
    if not rows:
        save(f"variation_nulls_{args.group}.json", {"started_utc": started,
             "last_completed_utc": utc(), "elapsed_seconds": perf_counter() - timer, "rows": []})


if __name__ == "__main__":
    main()
