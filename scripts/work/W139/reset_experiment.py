#!/usr/bin/env python3
"""Sample and replay tighter spacing controls with the reset state shared."""

import argparse
from collections import Counter
import json
from math import prod
import random

from coupled_runs import (
    CENTRAL, PinConflict, audit_constants, build_shared_count, independent_reset,
    merge_pins, pins_for_runs,
)
from experiment import CAPACITY, RESULTS, SCRATCH, digest, read_json, timed_phase, utc, write_json
from short_runs import max_run
from spacing import SpacingDAG, routes_for_mask

EDITION_LIMIT = {"EN": 20, "FI": 23}


def restricted_graph(glyphs, limit, no_adjacent=False):
    dag = SpacingDAG(glyphs, CAPACITY)
    for start, row in enumerate(dag.edges):
        for end in list(row):
            run_length = end - start - 1
            if run_length > limit or (no_adjacent and start and end < dag.terminal and run_length == 0):
                del row[end]
    return dag


def prefix_count(menu, count, prefix):
    start = middle = 0
    population = 0
    for target in prefix:
        for end, remaining, size in menu.choices(start, middle, count):
            if end == target + 1:
                start, middle, count = middle, end, remaining
                population = size
                break
        else:
            return 0, None
    return population, (start, middle, count)


def extension(menu, state, prefix, rank):
    start, middle, count = state
    mask = list(prefix)
    while middle != menu.dag.terminal:
        for end, remaining, ways in menu.choices(start, middle, count):
            if rank < ways:
                start, middle, count = middle, end, remaining
                if end != menu.dag.terminal:
                    mask.append(end - 1)
                break
            rank -= ways
        else:
            raise ValueError("restricted suffix rank outside population")
    assert rank == 0 and count == 0
    return tuple(mask)


def hard_decoys(bodies, truth, limit, rng, no_adjacent=False):
    assert all(len(mask) >= 2 for mask in truth)
    dags = [restricted_graph(glyphs, limit, no_adjacent) for glyphs in bodies]
    counts = list(map(len, truth))
    prefixes = [mask[:2] for mask in truth]
    routes = [[dag.menu(bit) for dag in dags] for bit in (1, 2, 3)]
    choices = [[prefix_count(menu, count, prefix)
                for menu, count, prefix in zip(menus, counts, prefixes)] for menus in routes]
    a, b, overlap = [prod(size for size, _ in group) for group in choices]
    population = a + b - overlap
    assert population >= 1
    wanted = min(12, population - 1)
    draws = []
    used = {truth}
    attempts = 0
    while len(draws) < wanted and attempts < 10000:
        attempts += 1
        route = int(rng.randrange(a + b) >= a)
        mask = tuple(extension(menu, state, prefix, rng.randrange(size))
                     for menu, (size, state), prefix in zip(routes[route], choices[route], prefixes))
        if mask in used:
            continue
        assert all(m[:2] == p and len(m) == c for m, p, c in zip(mask, prefixes, counts))
        assert all(max_run(m, len(body)) <= limit for m, body in zip(mask, bodies))
        if no_adjacent:
            assert all(right > left + 1 for m in mask for left, right in zip(m, m[1:]))
        mode = routes_for_mask(bodies, mask, CAPACITY)
        assert mode & (1 << route)
        if mode == 3 and rng.randrange(2):
            continue
        draws.append(mask)
        used.add(mask)
    return draws, dict(proposals=attempts, unique_masks=str(population),
                       route_sizes=list(map(str, (a, b, overlap))),
                       decoys=len(draws), cap=len(draws) < wanted)


def commit_hard_packets(stem, sample_seed, order_seed, no_adjacent=False, extra_paths=()):
    local = __import__("pathlib").Path(__file__).resolve().parent
    freeze = dict(
        sample_seed=sample_seed, order_seed=order_seed, no_adjacent=no_adjacent,
        main_seal=digest(SCRATCH / "seal.json"),
        protocol_sha256=digest(local.parents[2] / "notes/work/WORK_W139.md"),
        code_hashes={p.name: digest(p) for p in (local / "reset_experiment.py",
                                                local / "coupled_runs.py", *extra_paths)},
    )
    write_json(SCRATCH / (stem + "_freeze.json"), freeze)
    packets = read_json(SCRATCH / "packets.json")
    answer_path = SCRATCH / "answers.json"
    assert digest(answer_path) == read_json(SCRATCH / "prepare.json")["answers_sha256"]
    answers = read_json(answer_path)
    sample_rng, order_rng = random.Random(sample_seed), random.Random(order_seed)
    public = []
    secrets = []
    for i, (packet, answer) in enumerate(zip(packets, answers), 1):
        assert packet["id"] == answer["id"]
        truth = tuple(map(tuple, answer["mask"]))
        limit = EDITION_LIMIT[packet["id"][:2]]
        decoys, availability = hard_decoys(packet["bodies"], truth, limit, sample_rng, no_adjacent)
        rows = [(False, mask) for mask in decoys] + [(True, truth)]
        order_rng.shuffle(rows)
        public.append(dict(id=packet["id"], bodies=packet["bodies"], candidates=[mask for _, mask in rows]))
        secrets.append(dict(id=packet["id"], answer=next(i for i, (real, _) in enumerate(rows) if real),
                            availability=availability))
        if i % 12 == 0:
            print("Prepared", i, stem, "packets", flush=True)
    public_path = SCRATCH / (stem + "_packets.json")
    answers_path = SCRATCH / (stem + "_answers.json")
    write_json(public_path, public)
    write_json(answers_path, secrets)
    write_json(SCRATCH / (stem + "_commitment.json"),
               dict(public_sha256=digest(public_path), answers_sha256=digest(answers_path),
                    freeze_sha256=digest(SCRATCH / (stem + "_freeze.json"))))


def score_reset_packet(packet, require_bounds):
    bodies = packet["bodies"]
    cases = []
    for masks in packet["candidates"]:
        route = routes_for_mask(bodies, masks, CAPACITY)
        assert route
        largest_run = max(max_run(mask, len(body)) for mask, body in zip(masks, bodies))
        scope = largest_run <= 38
        assert scope or not require_bounds
        reset_routes, projections = 0, []
        reset_conflicts = {}
        for incoming in (0, 1):
            if not route & (1 << incoming):
                continue
            pins = [pins_for_runs(glyphs, mask, incoming) for glyphs, mask in zip(bodies, masks)]
            try:
                reset = merge_pins(panel[0] for panel in pins)
            except PinConflict as exc:
                assert not independent_reset(bodies, masks, incoming)
                reset_conflicts[incoming] = exc.args[0]
                continue
            assert independent_reset(bodies, masks, incoming)
            reset_routes |= 1 << incoming
            if scope:
                witness = build_shared_count(bodies, masks, incoming, pins, reset)
                projections.append(dict(route=incoming, witness_sha256=witness.fingerprint(),
                                        **witness.replay(bodies, masks, CENTRAL[incoming])))
        cases.append(dict(baseline=route, reset=reset_routes, reset_conflicts=reset_conflicts,
                          max_run=largest_run, projections=projections))
    return dict(id=packet["id"], cases=cases)


def score():
    audit_constants()
    hard_inputs = SCRATCH / "reset_packets.json"
    commitment = read_json(SCRATCH / "reset_commitment.json")
    assert digest(hard_inputs) == commitment["public_sha256"]
    hard_hash = digest(SCRATCH / "reset_freeze.json")
    assert hard_hash == commitment["freeze_sha256"]
    out = {}
    for name, path in (("primary", SCRATCH / "packets.json"), ("restricted", hard_inputs)):
        rows = []
        for i, packet in enumerate(read_json(path), 1):
            rows.append(score_reset_packet(packet, require_bounds=name == "restricted"))
            if i % 16 == 0:
                print("Verified", i, name, "reset packets", flush=True)
        out[name] = rows
    path = SCRATCH / "reset_scores.json"
    write_json(path, out)
    write_json(SCRATCH / "reset_seal.json",
               dict(scores_sha256=digest(path), frozen_sha256=hard_hash, sealed_utc=utc()))


def stats(rows):
    results = Counter()
    for row in rows:
        results["cases"] += 1
        results["outside_38"] += row["max_run"] > 38
        results["reset_rejected"] += row["reset"] == 0
        results["witnessed_masks"] += bool(row["projections"])
        results["witnesses"] += len(row["projections"])
        results["physical_emissions"] += sum(p["physical_emissions"] for p in row["projections"])
    return results


def grade():
    scored_path = SCRATCH / "reset_scores.json"
    assert digest(scored_path) == read_json(SCRATCH / "reset_seal.json")["scores_sha256"]
    before = read_json(SCRATCH / "reset_commitment.json")
    assert digest(SCRATCH / "reset_answers.json") == before["answers_sha256"]
    primary_commitment = read_json(SCRATCH / "prepare.json")
    assert digest(SCRATCH / "answers.json") == primary_commitment["answers_sha256"]
    results = {}
    for name, source in (("primary", "answers.json"), ("restricted", "reset_answers.json")):
        scores = read_json(scored_path)[name]
        answers = read_json(SCRATCH / source)
        metrics = {}
        per_packet = []
        for arm in ("fixed", "varying"):
            true, decoy = [], []
            for entry, labels in zip(scores, answers):
                assert entry["id"] == labels["id"]
                if not entry["id"].endswith(arm):
                    continue
                truth = entry["cases"][labels["answer"]]
                others = [row for i, row in enumerate(entry["cases"]) if i != labels["answer"]]
                assert len(others) == labels["availability"]["decoys" if name == "restricted" else "decoys_drawn"]
                if arm == "fixed":
                    assert truth["projections"]
                true.append(truth)
                decoy.extend(others)
                per_packet.append(dict(id=entry["id"], exact_availability=labels["availability"],
                                       true=stats([truth]), decoy=stats(others),
                                       true_replays=truth["projections"]))
            metrics[arm] = dict(truth=stats(true), decoys=stats(decoy))
        results[name] = dict(metrics=metrics, packets=per_packet)
    write_json(RESULTS / "coupled_reset.json",
               dict(results=results, seal=read_json(SCRATCH / "reset_seal.json"),
                    commitment=before, frozen=read_json(SCRATCH / "reset_freeze.json")))
    print(json.dumps({arm: row["metrics"] for arm, row in results.items()}), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("prepare", "score", "grade"))
    phase = parser.parse_args().phase
    stages = {"prepare": lambda: commit_hard_packets("reset", 2026120313911, 2026120313912),
              "score": score, "grade": grade}
    with timed_phase("reset_" + phase):
        stages[phase]()


if __name__ == "__main__":
    main()
