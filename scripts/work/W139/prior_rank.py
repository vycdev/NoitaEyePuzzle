#!/usr/bin/env python3
"""Fresh rank test with fixed routes and exact word-length controls."""

import argparse
from bisect import bisect_right
from collections import Counter
from itertools import permutations
import json
from math import comb
from pathlib import Path
import random

from coupled_runs import independent_reset
from experiment import (
    BANKS, BOOKS, CAPACITY, RESULTS, SCRATCH, WIDTHS, bank, digest, draw_separator,
    make_key, matrix_of, plant, read_book, read_json, replay_body, score_packet,
    timed_phase, utc, window_populations, write_json,
)
from spacing import SpacingDAG, routes_for_mask
from transport import A, B, Transports

SEEDS = (2026120313931, 2026120313932, 2026120313933, 2026120313934, 2026120313935)


def window_packets(books, language, exclusions, rng):
    used = [[] for _ in books]
    for row in exclusions:
        if row["id"].startswith(language) and row["id"].endswith("fixed"):
            for (runo, start), width in zip(row["source_windows"], WIDTHS):
                used[runo].append((start, start + width))
    for _ in range(8):
        packet = []
        for width in WIDTHS:
            cumulative = window_populations(books, width)
            for _ in range(10000):
                rank = rng.randrange(cumulative[-1])
                runo = bisect_right(cumulative, rank) - 1
                start = rank - cumulative[runo]
                if all(start + width <= left or right <= start for left, right in used[runo]):
                    used[runo].append((start, start + width))
                    packet.append((runo, start))
                    break
            else:
                raise RuntimeError("fresh window overlap cap")
        yield packet


def run_lengths(mask, width):
    boundaries = (-1, *mask, width)
    return [right - left - 1 for left, right in zip(boundaries, boundaries[1:])]


def shuffled_mask(lengths, rng):
    middle = lengths[2:-1]
    rng.shuffle(middle)
    cuts = []
    position = -1
    for run in (*lengths[:2], *middle):
        position += run + 1
        cuts.append(position)
    return tuple(cuts)


def mask_uses_route(dag, mask, incoming):
    nodes = (0, *(position + 1 for position in mask), dag.terminal)
    for left, right in zip(nodes, nodes[1:]):
        if right not in dag.edges[left]:
            return False
    for left, middle, right in zip(nodes, nodes[1:], nodes[2:]):
        eligible, _ = dag.edges[left][middle]
        _, next_j = dag.edges[middle][right]
        if not eligible[incoming] & next_j:
            return False
    return True


def layout_decoys(bodies, truth, incoming, rng):
    dags = [SpacingDAG(glyphs, CAPACITY) for glyphs in bodies]
    lengths = [run_lengths(mask, len(body)) for mask, body in zip(truth, bodies)]
    proposals = [0] * len(bodies)
    used = {truth}
    decoys = []
    assert all(mask_uses_route(dag, mask, incoming) for dag, mask in zip(dags, truth))
    assert independent_reset(bodies, truth, incoming)
    whole = 0
    capped_body = None
    while len(decoys) < 12 and whole < 1000:
        whole += 1
        selected = []
        for i, (dag, layout) in enumerate(zip(dags, lengths)):
            while proposals[i] < 10000:
                proposals[i] += 1
                proposal = shuffled_mask(layout, rng)
                if mask_uses_route(dag, proposal, incoming):
                    selected.append(proposal)
                    break
            else:
                capped_body = i
                break
        if capped_body is not None:
            break
        mask = tuple(selected)
        if mask in used:
            continue
        assert routes_for_mask(bodies, mask, CAPACITY) & (1 << incoming)
        assert independent_reset(bodies, mask, incoming)
        for actual, expected, body, original in zip(mask, lengths, bodies, truth):
            observed = run_lengths(actual, len(body))
            assert actual[:2] == original[:2] and observed[-1] == expected[-1]
            assert sorted(observed) == sorted(expected)
        used.add(mask)
        decoys.append(mask)
    return decoys, dict(decoys=len(decoys), proposals=proposals, packet_proposals=whole,
                       capped_body=capped_body, packet_cap=len(decoys) < 12 and whole >= 1000)


def weights(menu, route):
    origin = (A, B)[route]
    capacity = menu.capacity
    a_sites_left = capacity - int(route == 0)
    pairs = {
        bit: comb(capacity, table[0]) * comb(capacity - 1, a_sites_left - table[0])
        for table, bit in zip(menu.tables[origin], menu.indices[origin])
    }
    assert sum(pairs.values()) == comb(2 * capacity - 1, a_sites_left)
    return pairs


def check_prior():
    tested = {}
    for capacity in (1, 2, 3):
        menu = Transports(capacity)
        j = 2 * capacity
        permitted = [Counter(), Counter()]
        for permutation in permutations(range(j + 1)):
            if not capacity <= permutation[j] < j:
                continue
            route = permutation.index(j) // capacity
            table = [[0] * 3 for _ in range(3)]
            for site, dest in enumerate(permutation):
                table[site // capacity][dest // capacity] += 1
            permitted[route][menu.bit_for_matrix(table)] += 1
        for route, actual in enumerate(permitted):
            predicted = weights(menu, route)
            normalizer = sum(predicted.values())
            assert set(actual) == set(predicted)
            assert all(actual[bit] * normalizer == weight * sum(actual.values())
                       for bit, weight in predicted.items())
        tested[str(capacity)] = [sum(count.values()) for count in permitted]
    return tested


def prepare():
    main = read_json(RESULTS / "main.json")
    rng_windows, rng_key, rng_moves, rng_decoys, rng_order = [random.Random(seed) for seed in SEEDS]
    public = []
    answers = []
    file = Path(__file__).resolve()
    freeze_path = SCRATCH / "rank_freeze.json"
    write_json(freeze_path, dict(
        seeds=SEEDS, source_receipt=digest(RESULTS / "main.json"),
        books={language: digest(path) for language, path in BOOKS.items()},
        code={name: digest(file.with_name(name)) for name in (
            file.name, "experiment.py", "spacing.py", "transport.py", "coupled_runs.py",
        )},
        protocol_note_sha256=digest(file.parents[3] / "notes/work/WORK_W139.md"), prior_audit=check_prior(),
    ))
    for language, path in BOOKS.items():
        books = read_book(path, language)
        alphabet = "".join(sorted(set("".join(books)) - {" "}))
        for index, windows in enumerate(window_packets(books, language, main["packets"], rng_windows), 1):
            key = make_key(rng_key, alphabet)
            separator = draw_separator(rng_key)
            incoming = bank(separator.index(2 * CAPACITY))
            fixed, varying, mask, moves = plant(books, windows, alphabet, key, separator, rng_moves)
            for arm, bodies in (("fixed", fixed), ("varying", varying)):
                decoys, draw_info = layout_decoys(bodies, mask, incoming, rng_decoys)
                candidate = [(False, decoy) for decoy in decoys] + [(True, mask)]
                rng_order.shuffle(candidate)
                identifier = f"{language}{index:02d}-{arm}"
                public.append(dict(id=identifier, bodies=bodies, incoming=incoming,
                                   candidates=[row for _, row in candidate]))
                answers.append(dict(
                    id=identifier, answer=next(i for i, (real, _) in enumerate(candidate) if real),
                    draw=draw_info, windows=windows, alphabet=alphabet, key=key,
                    separator=separator, moving=moves if arm == "varying" else None,
                    matrix=matrix_of(separator), mask=mask,
                ))
        print("Prepared all fresh", language, "rank packets", flush=True)
    data, secret = SCRATCH / "rank_packets.json", SCRATCH / "rank_answers.json"
    write_json(data, public)
    write_json(secret, answers)
    write_json(SCRATCH / "rank_commitment.json",
               dict(public_sha256=digest(data), answers_sha256=digest(secret), freeze_sha256=digest(freeze_path)))


def score():
    data = SCRATCH / "rank_packets.json"
    freeze_path = SCRATCH / "rank_freeze.json"
    commitment = read_json(SCRATCH / "rank_commitment.json")
    assert digest(data) == commitment["public_sha256"] and digest(freeze_path) == commitment["freeze_sha256"]
    source_dir = Path(__file__).resolve().parent
    for script, hash_value in read_json(freeze_path)["code"].items():
        assert digest(source_dir / script) == hash_value
    menu = Transports(CAPACITY)
    prior = [weights(menu, route) for route in (0, 1)]
    scored = []
    for i, packet in enumerate(read_json(data), 1):
        checked = score_packet(packet, menu)
        rows = []
        route = packet["incoming"]
        for candidate in checked["candidates"]:
            assert candidate["baseline"] & (1 << route)
            support = int(candidate["common"], 16)
            mass = sum(weight for bit, weight in prior[route].items() if bit & support)
            rows.append(dict(support=candidate["common"], weight=str(mass),
                             boundaries=candidate["boundaries"]))
        scored.append(dict(id=packet["id"], candidates=rows, unique_boundaries=checked["unique_boundaries"]))
        if i % 8 == 0:
            print("Scored", i, "anonymous rank packets", flush=True)
    scores = SCRATCH / "rank_scores.json"
    write_json(scores, scored)
    write_json(SCRATCH / "rank_seal.json", dict(scores_sha256=digest(scores), sealed_utc=utc()))


def grade():
    freeze_path = SCRATCH / "rank_freeze.json"
    commitment = read_json(SCRATCH / "rank_commitment.json")
    seal = read_json(SCRATCH / "rank_seal.json")
    data, secret, scores = [SCRATCH / f"rank_{stem}.json" for stem in ("packets", "answers", "scores")]
    assert digest(data) == commitment["public_sha256"] and digest(secret) == commitment["answers_sha256"]
    assert digest(scores) == seal["scores_sha256"] and digest(freeze_path) == commitment["freeze_sha256"]
    packets, answers, sealed = map(read_json, (data, secret, scores))
    books = {lang: read_book(path, lang) for lang, path in BOOKS.items()}
    menu = Transports(CAPACITY)
    rows = []
    for packet, expected, sample in zip(packets, answers, sealed):
        name = packet["id"]
        assert name == expected["id"] == sample["id"]
        answer = expected["answer"]
        true = sample["candidates"][answer]
        assert packet["candidates"][answer] == expected["mask"]
        fixed = name.endswith("fixed")
        if fixed:
            assert int(true["support"], 16) & menu.bit_for_matrix(expected["matrix"])
        boundary_checks = 0
        for i, ((runo, start), width, glyphs, mask) in enumerate(
            zip(expected["windows"], WIDTHS, packet["bodies"], expected["mask"])
        ):
            text = books[name[:2]][runo][start:start + width]
            moves = [expected["separator"]] * len(mask) if fixed else expected["moving"][i]
            matrices = replay_body(*expected["key"], moves, glyphs, expected["alphabet"], text, menu)
            assert [index for index, _ in matrices] == mask
            boundary_checks += len(matrices)
        assert boundary_checks == true["boundaries"]
        actual_weight = int(true["weight"])
        alternatives = [int(row["weight"]) for i, row in enumerate(sample["candidates"]) if i != answer]
        rows.append(dict(id=name, fixed=fixed, source_windows=expected["windows"],
                         space_counts=list(map(len, expected["mask"])),
                         strict_winner=len(alternatives) == 12 and all(actual_weight > alt for alt in alternatives),
                         tied_alts=alternatives.count(actual_weight),
                         above_alt_count=sum(actual_weight > alt for alt in alternatives),
                         true_mass_weight=str(actual_weight), decoy_mass_weights=list(map(str, alternatives)),
                         draw=expected["draw"], unique_boundaries=sample["unique_boundaries"],
                         true_physical_emissions=sum(WIDTHS)))
    assert len(rows) == len(packets) == len(answers) == len(sealed) == 32
    aggregate = {}
    for arm in ("fixed", "varying"):
        own = [row for row in rows if row["id"].endswith(arm)]
        aggregate[arm] = dict(packets=len(own), complete_sets=sum(row["draw"]["decoys"] == 12 for row in own),
                              strict_winners=sum(row["strict_winner"] for row in own),
                              equal_score=sum(row["tied_alts"] for row in own),
                              above_score=sum(row["above_alt_count"] for row in own),
                              alternative_masks=sum(row["draw"]["decoys"] for row in own))
    write_json(RESULTS / "prior_rank.json", dict(packets=rows, aggregate=aggregate,
                                               seal=seal, commitment=commitment, settings=read_json(freeze_path)))
    print(json.dumps(aggregate), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("prepare", "score", "grade"))
    phase = parser.parse_args().phase
    stages = {"prepare": prepare, "score": score, "grade": grade}
    with timed_phase("rank_" + phase):
        stages[phase]()


if __name__ == "__main__":
    main()
