"""Bounded blind stochastic cyclic-order recovery for adjacent-swap ciphers.

Known rank sets are declared before ciphertext generation. True keys and
individual plaintext ranks are withheld from the search and checked afterward.
Failure or a timeout never excludes a cipher. No Eye search without calibration.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import random
import time

import adjacent_rotation_bv as fixture

ROOT = Path(__file__).resolve().parents[1]


def fast_decode(cipher, cycle, pointer=0):
    size = len(cycle)
    slots = list(cycle)
    positions = [0] * size
    for slot, card in enumerate(slots):
        positions[card] = slot
    ranks = []
    for card in cipher:
        selected = positions[card]
        ranks.append((selected-pointer) % size)
        following = selected+1
        if following == size:
            following = 0
        other = slots[following]
        slots[selected], slots[following] = other, card
        positions[other], positions[card] = selected, following
        pointer = selected
    return ranks


def literal_encode(ranks, initial):
    deck, cipher = list(initial), []
    for rank in ranks:
        cipher.append(deck[rank])
        deck = deck[rank:] + deck[:rank]
        deck[0], deck[1] = deck[1], deck[0]
    return cipher


def small_declared_plant():
    size, codes = 11, [0, 4, 6, 8]
    rng = random.Random(8305201)
    key = list(range(size))
    rng.shuffle(key)
    lengths = {"train_a": 34, "train_b": 39, "train_c": 37, "train_d": 36, "withheld": 31}
    specs = [
        {"reference": ["train_a", 4], "other": ["train_b", 6], "length": 7},
        {"reference": ["train_a", 11], "other": ["train_b", 15], "length": 3},
        {"reference": ["train_a", 12], "other": ["train_c", 9], "length": 5},
        {"reference": ["train_a", 14], "other": ["train_d", 7], "length": 4},
        {"reference": ["train_a", 6], "other": ["withheld", 8], "length": 6},
    ]
    parent = {(name, i): (name, i) for name, count in lengths.items() for i in range(count)}
    def find(event):
        if parent[event] != event:
            parent[event] = find(parent[event])
        return parent[event]
    for spec in specs:
        a, ai = spec["reference"]
        b, bi = spec["other"]
        for k in range(spec["length"]):
            parent[find((a, ai+k))] = find((b, bi+k))
    assigned = {find(event): rng.choice(codes) for event in parent}
    for name, code in zip(list(lengths)[:-1], codes):
        assigned[find((name, 0))] = code
    plain = {name: [assigned[find((name, i))] for i in range(count)] for name, count in lengths.items()}
    cipher = {name: literal_encode(seq, key) for name, seq in plain.items()}
    return {"size": size, "seed": 8305201, "initial_order": key, "plaintext_positions": plain,
            "ciphertext": cipher, "specs": specs, "codebook": codes,
            "declared_codebook_prior": "N11 diagnostic; ranks0,4,6,8 fixed before generation"}


def public_training(plant):
    names = list(plant["ciphertext"])
    cipher = {name: plant["ciphertext"][name] for name in names[:-1]}
    specs = [s for s in plant["specs"] if s["reference"][0] in cipher and s["other"][0] in cipher]
    return {"size": plant["size"], "ciphertext": cipher, "specs": specs,
            "allowed_ranks": list(plant["codebook"]), "training_messages": names[:-1], "withheld_messages": names[-1:]}


class Objective:
    def __init__(self, public):
        self.size = public["size"]
        self.book = set(public["allowed_ranks"])
        self.names = list(public["ciphertext"])
        self.cipher = [public["ciphertext"][name] for name in self.names]
        index = {name: i for i, name in enumerate(self.names)}
        self.pairs = [(index[a], ai+k, index[b], bi+k) for spec in public["specs"]
                      for a, ai in [spec["reference"]] for b, bi in [spec["other"]] for k in range(spec["length"])]
        self.first = Counter(seq[0] for seq in self.cipher)
        self.distance = [min(min((rank-q) % self.size, (q-rank) % self.size) for q in self.book)
                         for rank in range(self.size)]
        self.square = [d*d for d in self.distance]

    def evaluate(self, cycle, equality_weight=2, full=False):
        ranks, membership, violations = [], 0, 0
        for cipher in self.cipher:
            decoded = fast_decode(cipher, cycle)
            ranks.append(decoded)
            membership += sum(self.square[p] for p in decoded[1:])
            if full:
                violations += sum(p not in self.book for p in decoded[1:])
        positions = [0] * self.size
        for slot, card in enumerate(cycle):
            positions[card] = slot
        head_cost, head = min((sum(weight*self.square[(positions[card]-pointer) % self.size]
                                   for card, weight in self.first.items()), pointer) for pointer in range(self.size))
        membership += head_cost
        equality, unequal = 0, 0
        for a, ai, b, bi in self.pairs:
            difference = abs(ranks[a][ai]-ranks[b][bi])
            difference = min(difference, self.size-difference)
            equality += difference*difference
            if full:
                unequal += bool(difference)
        score = membership+equality_weight*equality
        if not full:
            return score, head
        for message, cipher in enumerate(self.cipher):
            ranks[message][0] = (positions[cipher[0]]-head) % self.size
            violations += ranks[message][0] not in self.book
        return {"objective_score": score, "membership_square_cost": membership,
                "equality_square_cost": equality, "rank_membership_violations": violations,
                "suffix_equality_violations": unequal, "selected_training_head": head,
                "training_positions": dict(zip(self.names, ranks))}


def mutate(cycle, rng):
    key = list(cycle)
    size = len(key)
    choice = rng.random()
    a = rng.randrange(size)
    if choice < 0.7:
        b = (a+rng.choice((-3, -2, -1, 1, 2, 3))) % size
        key[a], key[b] = key[b], key[a]
    elif choice < 0.9:
        b = rng.randrange(size)
        key[a], key[b] = key[b], key[a]
    else:
        b = rng.randrange(size)
        key.insert(b, key.pop(a))
    anchor = key.index(0)
    return key[anchor:] + key[:anchor]


def search(public, seconds, seed, iteration_limit=None):
    objective = Objective(public)
    rng = random.Random(seed)
    started = time.perf_counter()
    best = list(range(public["size"]))
    rng.shuffle(best)
    best = fixture.canonical_cycle(best)
    best_score, _ = objective.evaluate(best)
    initial_score = best_score
    attempts, accepted, restarts = 0, 0, 0
    history = [{"iteration": 0, "best_score": best_score}]
    size = public["size"]
    length = 3000 if size == 11 else 5000
    while time.perf_counter()-started < seconds and best_score and (iteration_limit is None or attempts < iteration_limit):
        if restarts and restarts % 3:
            current = list(best)
            for _ in range(3 if size == 11 else 12):
                current = mutate(current, rng)
        else:
            current = list(range(size))
            rng.shuffle(current)
            current = fixture.canonical_cycle(current)
        current_score, _ = objective.evaluate(current)
        temperature = max(2.0, current_score/(30 if size == 11 else 60))
        for step in range(length):
            if time.perf_counter()-started >= seconds or best_score == 0 or (iteration_limit is not None and attempts >= iteration_limit):
                break
            proposal = mutate(current, rng)
            score, _ = objective.evaluate(proposal)
            attempts += 1
            heat = temperature * (0.001 ** (step/max(1, length-1)))
            delta = score-current_score
            if delta <= 0 or rng.random() < math.exp(-delta/max(0.01, heat)):
                current, current_score = proposal, score
                accepted += 1
            if score < best_score:
                best, best_score = proposal, score
                history.append({"iteration": attempts, "best_score": best_score})
        restarts += 1
        if restarts % 2 == 0:
            print(json.dumps({"size": size, "iterations": attempts, "best_score": best_score,
                              "elapsed_seconds": round(time.perf_counter()-started, 2)}), flush=True)
    details = objective.evaluate(best, full=True)
    assert details["objective_score"] == best_score
    head = details["selected_training_head"]
    key = best[head:] + best[:head]
    for name, cipher in public["ciphertext"].items():
        assert details["training_positions"][name] == fixture.decode(cipher, key)
        assert literal_encode(details["training_positions"][name], key) == cipher
    return {"status": "training_constraints_satisfied" if best_score == 0 else "bounded_search_incomplete",
            "seed": seed, "budget_seconds": seconds, "elapsed_seconds": round(time.perf_counter()-started, 4),
            "iteration_limit": iteration_limit,
            "iterations": attempts, "accepted_proposals": accepted, "restarts": restarts,
            "initial_objective_score": initial_score, "improvement_history": history,
            "candidate_cyclic_order": best, "candidate_initial_order": key,
            "objective": "squared circular distance to frozen rank set +2*squared circular suffix-equality distance; first ranks optimize one common head",
            "blind_inputs": public, "true_key_supplied_to_search": False, "individual_true_ranks_supplied_to_search": False,
            "training_ciphertext_replay_verified": True, **details}


def compare_after_search(result, plant):
    key = result["candidate_initial_order"]
    held = result["blind_inputs"]["withheld_messages"]
    predictions = {name: fast_decode(plant["ciphertext"][name], key) for name in held}
    true_objective = Objective(result["blind_inputs"]).evaluate(fixture.canonical_cycle(plant["initial_order"]), full=True)
    assert true_objective["objective_score"] == 0
    result["post_search_calibration"] = {
        "true_key_zero_objective_checked_after_candidate_selection": True,
        "true_cyclic_order_matches": fixture.canonical_cycle(key) == fixture.canonical_cycle(plant["initial_order"]),
        "true_initial_order_matches": key == plant["initial_order"],
        "withheld_predictions": predictions,
        "withheld_tail_exact": all(seq[1:] == plant["plaintext_positions"][name][1:] for name, seq in predictions.items()),
        "withheld_full_exact": all(seq == plant["plaintext_positions"][name] for name, seq in predictions.items()),
        "withheld_rank_prior_satisfied": all(p in plant["codebook"] for seq in predictions.values() for p in seq),
        "truth_access_policy": "True key/plaintext and ninth ciphertext read only after the candidate was selected."}
    check = result["post_search_calibration"]
    result["full_size_calibration_success"] = plant["size"] == 83 and result["objective_score"] == 0 and check["true_cyclic_order_matches"] and check["withheld_tail_exact"]


def controls():
    rng, checks = random.Random(8305200), 0
    for size in (5, 11, 83):
        for _ in range(10):
            key = list(range(size))
            rng.shuffle(key)
            ranks = [rng.randrange(size)]+[rng.choice([p for p in range(size) if p != 1]) for _ in range(100)]
            cipher = literal_encode(ranks, key)
            assert fast_decode(cipher, key) == ranks == fixture.decode(cipher, key)
            for head in (0, 1, size-1):
                rotated = key[head:] + key[:head]
                assert fast_decode(cipher, key, head) == fixture.decode(cipher, rotated)
            checks += len(cipher)*4
    return {"seed": 8305200, "literal_fast_decode_and_head_checks": checks}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--small-seconds", type=float, default=8)
    parser.add_argument("--full-seconds", type=float, default=52)
    parser.add_argument("--small-iterations", type=int)
    parser.add_argument("--full-iterations", type=int)
    args = parser.parse_args()
    small = small_declared_plant()
    full = fixture.load_case("plant", "suffix", "ascii32-upper-space", True)
    result = {"status": "BOUNDED BLIND ORDER SEARCH; no Eye decoder",
              "corpus_sha256": hashlib.sha256((ROOT / "data/derived/messages.json").read_bytes()).hexdigest(),
              "controls": controls(), "trials": []}
    for plant, seconds, seed, limit in [(small, args.small_seconds, 8305203, args.small_iterations),
                                     (full, args.full_seconds, 8305204, args.full_iterations)]:
        public = public_training(plant)
        trial = search(public, seconds, seed, limit)
        compare_after_search(trial, plant)
        trial["plant_seed"] = plant["seed"]
        trial["declared_codebook_prior"] = plant["declared_codebook_prior"]
        result["trials"].append(trial)
        print(json.dumps({"size": plant["size"], "score": trial["objective_score"],
                          "rank_violations": trial["rank_membership_violations"],
                          "equality_violations": trial["suffix_equality_violations"],
                          "true_cycle_matches": trial["post_search_calibration"]["true_cyclic_order_matches"],
                          "withheld_tail_exact": trial["post_search_calibration"]["withheld_tail_exact"]}), flush=True)
    result["eye_search_run"] = False
    result["eye_search_gate"] = "A full-size blind calibration must recover the true cycle and withheld tail before any Eye search."
    result["reproducibility"] = "Timed stochastic optional evidence; seeds and exact achieved iteration counts recorded. Not a deterministic exclusion artifact."
    (ROOT / "results/adjacent_order_search.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
