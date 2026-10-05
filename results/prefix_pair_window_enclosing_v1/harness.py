"""Synthetic-only window selector, domain builder, and calibration runner.

No corpus/file access or calibration is performed on import.
"""
from __future__ import annotations

import argparse
import itertools
import json
import random
from pathlib import Path
from typing import Mapping, Sequence


N = 83
SEED = 2026100521
ALL83 = tuple(range(83))
ASCII = tuple([0] + list(range(33, 59)))


def select_windows(bodies: Mapping[str, Sequence[int]], max_span: int = 12) -> list[tuple[str, int, int, tuple[int, int]]]:
    """Select unique within-body windows joining distinct-label return intervals.

    Each interval is [first_occurrence, next_consecutive_occurrence+1). Every
    pair of intervals for distinct labels is considered, including nested,
    disjoint, and interleaved intervals. Qualification uses cardinality of the
    interval union, not the enclosing window length. Results are sorted tuples.
    """
    if max_span < 1:
        raise ValueError("max_span must be positive")
    selected = set()
    for body, values0 in bodies.items():
        values = list(values0)
        locations: dict[int, list[int]] = {}
        for i, label in enumerate(values):
            locations.setdefault(label, []).append(i)
        intervals = []
        for label, positions in locations.items():
            for s, t in zip(positions, positions[1:]):
                intervals.append((label, s, t + 1))
        intervals.sort()
        for left_i, one in enumerate(intervals):
            a, s1, e1 = one
            for b, s2, e2 in intervals[left_i + 1:]:
                if a == b:
                    continue
                # The actual solver window is the enclosing half-open interval.
                enclosing_span = max(e1, e2) - min(s1, s2)
                if enclosing_span <= max_span:
                    selected.add((str(body), min(s1, s2), max(e1, e2), tuple(sorted((a, b)))))
    return sorted(selected)



def selector_regression() -> dict:
    body = [0, 0, 9, 9, 9, 9, 1, 1]
    span4 = select_windows({"regression": body}, max_span=4)
    span8 = select_windows({"regression": body}, max_span=8)
    target = ("regression", 0, 8, (0, 1))
    if target in span4 or target not in span8:
        raise RuntimeError("enclosing-span selector regression failed")
    return {"body": body, "target_window": list(target[:3]) + [list(target[3])],
            "span4_rejected": target not in span4, "span8_allowed": target in span8}


def domains_for_body(ciphertext: Sequence[int], prior: str = "ALL83") -> list[list[int]]:
    """Return fixed event-local rank domains for the declared synthetic prior."""
    if prior == "ALL83":
        book = ALL83
    elif prior == "ASCII32":
        book = ASCII
    else:
        raise ValueError("prior must be ALL83 or ASCII32")
    book_set = set(book)
    out = []
    for i, label in enumerate(ciphertext):
        if i == 0:
            out.append(list(book))
        elif label == ciphertext[i - 1]:
            out.append([1] if 1 in book_set else [])
        else:
            out.append([q for q in book if q != 1])
    return out


def _encrypt(ranks: Sequence[int], initial_deck: Sequence[int]) -> list[int]:
    deck = list(initial_deck)
    cipher = []
    for i, q in enumerate(ranks):
        if not 0 <= q < N or (i > 0 and q == 1):
            raise ValueError("illegal planted rank sequence")
        cipher.append(deck[q])
        deck[:q + 1] = reversed(deck[:q + 1])
        deck = [deck[-1]] + deck[:-1]
    return cipher


def _position_after_prefix(ranks: Sequence[int], initial_deck: Sequence[int], label: int, stop: int) -> int:
    deck = list(initial_deck)
    for q in ranks[:stop]:
        deck[:q + 1] = reversed(deck[:q + 1])
        deck = [deck[-1]] + deck[:-1]
    return deck.index(label)


def _plant(prior: str) -> dict:
    deck_rng = random.Random(SEED)
    initial = list(range(N))
    deck_rng.shuffle(initial)
    rank_rng = random.Random(SEED)
    qbook = list(ALL83 if prior == "ALL83" else ASCII)
    random_later = [q for q in qbook if q != 1]
    bodies = {}
    for body_id in ("body_a", "body_b"):
        ranks = [33] * 12 + [rank_rng.choice(random_later) for _ in range(20)]
        bodies[body_id] = {"ranks": ranks, "ciphertext": _encrypt(ranks, initial)}
    return {"schema": "prefix-pair-window-plant-v1", "prior": prior, "N": N,
            "seed": SEED, "initial_deck": initial, "bodies": bodies,
            "plant_policy": "One shuffled common initial deck; reset that deck per body. Each 32-event body has ranks 33 for events 0..11, then 20 fixed-seed uniform draws from the prior's rank set excluding 1. No adjacent ciphertext repeats by construction."}


def _solve_window(plant: dict, window: tuple[str, int, int, tuple[int, int]], prior: str, cap: int) -> dict:
    body, start, end, pair = window
    record = plant["bodies"][body]
    cipher = record["ciphertext"][start:end]
    rank_domains = domains_for_body(record["ciphertext"], prior)[start:end]
    from results.prefix_pair_solver_v1.solver import solve_pair
    solved = solve_pair(N, cipher, pair, rank_domains, transition_cap=cap)
    planted_start = [_position_after_prefix(record["ranks"], plant["initial_deck"], label, start) for label in pair]
    planted_ranks = record["ranks"][start:end]
    if solved["status"] == "UNKNOWN_CAP":
        start_retained = None
        all_ranks_retained = None
    else:
        start_retained = planted_start in solved["initial_pairs_supported"]
        all_ranks_retained = all(q in supported for q, supported in zip(planted_ranks, solved["rank_supports"]))
    return {"window": [body, start, end, list(pair)], "ciphertext_window": cipher,
            "rank_domains": rank_domains, "planted_start_positions": planted_start,
            "planted_ranks": planted_ranks, "solver": solved,
            "planted_start_retained": start_retained,
            "all_planted_ranks_retained": all_ranks_retained}


def calibrate(prior: str, output_dir: str | Path, transition_cap: int = 2_000_000, limit: int = 12) -> dict:
    """Generate a fresh deterministic plant and solve first lexicographic windows."""
    outdir = Path(output_dir)
    outdir.mkdir(parents=True, exist_ok=True)
    regression = selector_regression()
    plant = _plant(prior)
    plant_path = outdir / f"{prior}_plant.json"
    plant_path.write_text(json.dumps(plant, indent=2) + "\n", encoding="utf-8")
    bodies = {name: row["ciphertext"] for name, row in plant["bodies"].items()}
    all_windows = select_windows(bodies, max_span=12)
    chosen = all_windows[:limit]
    receipt = {"status": "RUNNING", "prior": prior, "seed": SEED,
               "total_windows": len(all_windows), "selected_windows": [list(w[:3]) + [list(w[3])] for w in chosen],
               "transition_cap_each": transition_cap, "plant_file": plant_path.name,
               "selector_regression": regression, "window_results": []}
    results_path = outdir / f"{prior}_window_results.json"
    def flush(): results_path.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    flush()
    for w in chosen:
        row = _solve_window(plant, w, prior, transition_cap)
        receipt["window_results"].append(row)
        flush()
    caps = sum(r["solver"]["status"] == "UNKNOWN_CAP" for r in receipt["window_results"])
    receipt["status"] = "COMPLETE_SYNTHETIC" if len(chosen) == limit else "COMPLETE_FEWER_THAN_LIMIT"
    receipt["cap_count"] = caps
    receipt["zero_windows"] = len(chosen) == 0
    receipt["uncapped_positive_retention_failures"] = [r["window"] for r in receipt["window_results"]
        if r["solver"]["status"] != "UNKNOWN_CAP" and
        (not r["planted_start_retained"] or not r["all_planted_ranks_retained"])]
    flush()
    return receipt


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prior", choices=("ALL83", "ASCII32"), required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--transition-cap", type=int, default=2_000_000)
    args = parser.parse_args()
    import sys
    sys.path.insert(0, str(Path.cwd()))
    result = calibrate(args.prior, args.output_dir, args.transition_cap, limit=12)
    print(json.dumps({k: result[k] for k in ("status", "prior", "total_windows", "cap_count", "zero_windows", "uncapped_positive_retention_failures")}, indent=2))

if __name__ == "__main__":
    main()
