"""Predeclared ambiguity, error-response, and null-distance checks."""

import argparse
import itertools
import time
from collections import Counter

from audit import check_solved, edge_counts, forward, impulse, independent_census
from samples import EulerSampler, encrypt
from selector import decode, legal, models, solve_ticket
from spec import (
    BODIES, BULK, KEYS, LENGTHS, MOD, OUT, PACKET_DRAWS, PALETTES, PREFIX,
    hamming, read, rng_for, text, utc, write,
)


def engineered(counts, cutoffs, tables):
    checks = []
    left_key, right_key = (1, 1), (2, 1)
    for label, expected_distance in (("near", 18), ("far", 1018)):
        latent = [
            [int(t in (24, 36)) if label == "near" else 1 + t % 3 for t in range(length)]
            for length in LENGTHS
        ]
        left = [encrypt(body, right_key) for body in latent]
        right = [encrypt(body, left_key) for body in latent]
        cipher = [encrypt(body, left_key) for body in left]
        assert [forward(body, right_key) for body in right] == cipher
        assert hamming(left, right) == expected_distance
        result = solve_ticket(cipher, tables, cutoffs)
        census = check_solved(cipher, result, counts, cutoffs)
        assert all(branch[left_key] == left and branch[right_key] == right
                   for branch in census.values())
        distinct = {tuple(tuple(body) for body in plain)
                    for branch in census.values() for plain in branch.values()}
        checks.append({
            "case": label, "certified_keys": [left_key, right_key],
            "certified_distance": expected_distance, "distinct_legal_plaintexts": len(distinct),
            "legal_keys": {lang: list(branch) for lang, branch in census.items()},
            "cpu_seconds": result["cpu_seconds"],
        })
    return checks


def propagation():
    length = max(LENGTHS)
    pulse = [1] + [0] * (length - 1)
    minimum_response_weight = length
    maximum_response_weight = 0
    zeros = Counter()
    for key in KEYS:
        weights = impulse(key, length)
        assert weights == decode(pulse, key)
        assert weights[0] and weights[1]
        assert all(x or y for x, y in zip(weights, weights[1:]))
        weight = sum(bool(x) for x in weights)
        minimum_response_weight = min(minimum_response_weight, weight)
        maximum_response_weight = max(maximum_response_weight, weight)
        zeros[length - weight] += 1
        for position in (24, length - 2, length - 1):
            edit = [0] * length
            edit[position] = 1
            by_forward = forward(edit, key)
            assert by_forward == encrypt(edit, key)
            assert [i for i, rank in enumerate(by_forward) if rank] == list(
                range(position, min(length, position + 3)))
    return {
        "keys": len(KEYS), "response_cells": len(KEYS) * length,
        "min_weight": minimum_response_weight, "max_weight": maximum_response_weight,
        "response_zero_histogram": dict(sorted(zeros.items())),
        "plaintext_pulse_positions": [24, length - 2, length - 1],
    }


def triples(body):
    return Counter(tuple(body[i:i + 3]) for i in range(len(body) - 2))


def score_order(ticket, plant, original, counts, cutoffs, tables):
    rand = rng_for("pressure", "trigram-order", ticket)
    samplers = [EulerSampler(list(zip(body, body[1:]))) for body in plant["text"]]
    cells = sum(LENGTHS)
    for proposal in range(1, PACKET_DRAWS + 1):
        paths = [sampler.draw(rand) for sampler in samplers]
        trial = [[pairs[0][0], *(pair[1] for pair in pairs)] for pairs in paths]
        changed = hamming(trial, plant["text"])
        if 100 * changed >= 70 * cells:
            break
    else:
        return {"ticket": ticket, "status": "incomplete", "draws": PACKET_DRAWS}, None
    for real, decoy in zip(plant["text"], trial):
        assert triples(real) == triples(decoy)
        assert real[:2] == decoy[:2] and real[-2:] == decoy[-2:]
    cipher = [encrypt(body, plant["key"]) for body in trial]
    solved = solve_ticket(cipher, tables, cutoffs)
    assert solved["status"] == "complete"
    check_solved(cipher, solved, counts, cutoffs)
    assert [forward(body, plant["key"]) for body in trial] == cipher
    nominated = plant["language"]
    wanted_key = plant["key"]
    before = next(row["score"] for row in original["census"]
                  if row["key"] == wanted_key and row["language"] == nominated)
    after = next(row["score"] for row in solved["census"]
                 if row["key"] == wanted_key and row["language"] == nominated)
    assert before == after
    return {
        "ticket": ticket, "status": "complete", "draws": proposal, "language": nominated,
        "changed_plain": changed, "changed_cipher": hamming(cipher, plant["cipher"]),
        "score_before": before, "score_after": after,
        "offer_language": solved["offer"]["language"] if solved["offer"] else None,
        "offer_key": solved["offer"]["key"] if solved["offer"] else None,
    }, solved


def same_edges_after_swap(body, i, j):
    def swapped(t):
        if t == i:
            return body[j]
        if t == j:
            return body[i]
        return body[t]

    touched = {i - 1, i, j - 1, j}
    removed = sorted((body[t], body[t + 1]) for t in touched)
    added = sorted((swapped(t), swapped(t + 1)) for t in touched)
    return removed == added


def transpositions(ticket, plant, counts, cutoffs, tables):
    ciphers = plant["cipher"]
    summary = {"eligible": 0, "equal_ranks": 0, "edge_matched": [], "palette_legal": []}
    offers = {}
    for body_index, body in enumerate(ciphers):
        swaps = []
        for i, j in itertools.combinations(range(PREFIX + 1, len(body) - 1), 2):
            if body[i] == body[j]:
                summary["equal_ranks"] += 1
                continue
            summary["eligible"] += 1
            if not same_edges_after_swap(body, i, j):
                continue
            trial = body[:]
            trial[i], trial[j] = body[j], body[i]
            swaps.append((i, j, trial))
        if not swaps:
            continue
        intact = ciphers[:body_index] + ciphers[body_index + 1:]
        intact_keys = {language: tuple(legal(intact, palette))
                       for language, palette in PALETTES.items()}
        for i, j, trial in swaps:
            assert Counter(body) == Counter(trial)
            assert trial[:PREFIX + 1] == body[:PREFIX + 1] and trial[-1] == body[-1]
            assert edge_counts(body) == edge_counts(trial)
            evidence = {
                "body": BODIES[body_index], "positions": [i, j],
                "cells_from_first_edit_to_end": len(body) - i,
            }
            summary["edge_matched"].append(evidence)
            restricted = {
                lang: set(legal([trial], palette, intact_keys[lang]))
                for lang, palette in PALETTES.items()
            }
            if not any(restricted.values()):
                continue
            edited = ciphers[:]
            edited[body_index] = trial
            verified = independent_census(edited)
            assert all(set(branch) == restricted[lang] for lang, branch in verified.items())
            solved = solve_ticket(edited, tables, cutoffs)
            assert solved["status"] == "complete"
            for row in solved["census"]:
                assert verified[row["language"]][tuple(row["key"])] == row["text"]
                assert all(forward(p, row["key"]) == c for p, c in zip(row["text"], edited))
            offer = solved["offer"]
            summary["palette_legal"].append({
                **evidence, "keys": {lang: sorted(keys) for lang, keys in restricted.items()},
                "offer_key": offer["key"] if offer else None,
                "changed_plain": hamming(offer["text"], plant["text"]) if offer else None,
            })
            if offer:
                offers[f"{ticket}-{BODIES[body_index]}-{i}-{j}"] = offer
    return summary, offers


def run():
    started = utc()
    cpu_start = time.process_time()
    development = read(BULK / "development.json")
    counts, cutoffs = development["counts"], development["cutoffs"]
    tables = models(counts)
    result = {"engineered": engineered(counts, cutoffs, tables), "propagation": propagation()}
    scores, swap_counts, offers = [], {}, {}
    for ticket, case in development["tickets"].items():
        if case["kind"] != "plant":
            continue
        summary, solved = score_order(ticket, case, development["solved"][ticket],
                                      counts, cutoffs, tables)
        scores.append(summary)
        if solved is not None and solved["offer"] is not None:
            offers[f"{ticket}-trigram-order"] = solved["offer"]
        swap_counts[ticket], nearby = transpositions(ticket, case, counts, cutoffs, tables)
        offers.update(nearby)
    transcripts = write(BULK / "pressure_offers.json", offers)
    write(OUT / "pressure.json", {
        **result, "trigram_order": scores, "transpositions": swap_counts,
        "pressure_offers_sha256": transcripts, "started": started, "finished": utc(),
        "cpu_seconds": time.process_time() - cpu_start,
    })
    print("trigram-matched offers", sum(row.get("offer_key") is not None for row in scores),
          "of", len(scores), "edge-matched swaps",
          sum(len(row["edge_matched"]) for row in swap_counts.values()), "offers", len(offers))


def review(tickets):
    offers = read(BULK / "pressure_offers.json")
    for ticket in tickets or offers:
        print(f"{ticket} | {offers[ticket]['language']} | {offers[ticket]['key']}")
        for name, body in zip(BODIES, offers[ticket]["text"]):
            print(f"{name}  {text(body)}")
        print()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("run", "review"))
    parser.add_argument("tickets", nargs="*")
    args = parser.parse_args()
    if args.command == "run":
        assert not args.tickets
        run()
    else:
        review(args.tickets)


if __name__ == "__main__":
    main()
