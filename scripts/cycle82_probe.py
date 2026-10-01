"""Fixed hold plus one nonhold cycle: exact arbitrary-code-set bounds.

No equal-plaintext motif equations. All primitive deck operations here are
literal, independent of the holdswap research helpers. No optional solver is
required; finite address search uses translations and bipartite matching.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[1]
SIZE = 83
PERIOD = 82
NAMES = ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"]


def rotate(mask, distance, period):
    distance %= period
    full = (1 << period) - 1
    return ((mask << distance) | (mask >> (period - distance))) & full


def frame(sequence, hold, size):
    deck = list(range(size))
    result = []
    for card in sequence:
        coordinate = deck.index(card)
        result.append(coordinate)
        deck[coordinate], deck[hold] = deck[hold], deck[coordinate]
    return result


def encrypt(plaintext, base, hold, initial):
    deck, cipher = list(initial), []
    for coordinate in plaintext:
        assert coordinate != hold
        cipher.append(deck[coordinate])
        deck[coordinate], deck[hold] = deck[hold], deck[coordinate]
        moved = [None] * len(deck)
        for old, card in enumerate(deck):
            moved[base[old]] = card
        deck = moved
    return cipher


def decrypt(cipher, base, hold, initial):
    deck, plaintext = list(initial), []
    for card in cipher:
        coordinate = deck.index(card)
        assert coordinate != hold
        plaintext.append(coordinate)
        deck[coordinate], deck[hold] = deck[hold], deck[coordinate]
        moved = [None] * len(deck)
        for old, value in enumerate(deck):
            moved[base[old]] = value
        deck = moved
    return plaintext


def gauge(base, hold, initial):
    gauged = [None] * len(base)
    for old, image in enumerate(base):
        gauged[initial[old]] = initial[image]
    return gauged, initial[hold]


def address(base, hold):
    first = min(label for label in range(len(base)) if label != hold)
    result, current = {}, first
    for coordinate in range(len(base) - 1):
        assert current not in result and current != hold
        result[current] = coordinate
        current = base[current]
    assert current == first and len(result) == len(base) - 1
    return result


def time_masks(sequences, hold, size):
    period = size - 1
    times, events = defaultdict(set), defaultdict(list)
    for name, seq in sequences.items():
        for t, label in enumerate(frame(seq, hold, size)):
            if label == hold:
                return None, {"type": "forbidden_hold_selection", "message": name,
                              "step": t, "cipher_card": seq[t]}
            times[label].add(t % period)
            events[label].append([name, t])
    masks = {label: sum(1 << t for t in residues) for label, residues in times.items()}
    return masks, events


def triple_bound(masks, period, count=3):
    labels = sorted(masks, key=lambda label: (-masks[label].bit_count(), label))[:count]
    if len(labels) < 3:
        return {"status": "too_few_labels"}
    a, b, c = (masks[label] for label in labels)
    rotations_b = [rotate(b, d, period) for d in range(period)]
    rotations_c = [rotate(c, d, period) for d in range(period)]
    best, witness, examined = period + 1, None, 0
    histogram = defaultdict(int)
    for x in range(1, period):
        pair = a | rotations_b[x]
        for y in range(1, period):
            if x == y:
                continue
            cardinality = (pair | rotations_c[y]).bit_count()
            histogram[cardinality] += 1
            examined += 1
            if cardinality < best:
                best, witness = cardinality, [0, x, y]
    return {"labels": labels, "time_residue_sets": [[t for t in range(period) if masks[l] >> t & 1]
                                                      for l in labels],
            "minimum_union_cardinality": best, "minimizing_distinct_addresses": witness,
            "address_assignments_exhausted": examined,
            "union_cardinality_histogram": {str(k): v for k, v in sorted(histogram.items())}}


def verify_triple(certificate, period):
    """Independent ordinary-set calculation, not the bitmask search routine."""
    sets = [set(ts) for ts in certificate["time_residue_sets"]]
    minimum, count = period + 1, 0
    histogram = defaultdict(int)
    for a in range(1, period):
        pair = sets[0] | {(t + a) % period for t in sets[1]}
        for b in range(1, period):
            if a == b:
                continue
            size = len(pair | {(t + b) % period for t in sets[2]})
            minimum = min(minimum, size)
            histogram[size] += 1
            count += 1
    assert minimum == certificate["minimum_union_cardinality"]
    assert count == certificate["address_assignments_exhausted"]
    assert dict(histogram) == {int(k): v for k, v in certificate["union_cardinality_histogram"].items()}
    return True


def four_bound(masks, period):
    labels = sorted(masks, key=lambda label: (-masks[label].bit_count(), label))[:4]
    rotations = [[rotate(masks[l], d, period) for d in range(period)] for l in labels]
    best, witness = period + 1, None
    checked, pruned = 0, 0
    for a in range(1, period):
        pair = rotations[0][0] | rotations[1][a]
        for b in range(1, period):
            if a == b:
                continue
            triple = pair | rotations[2][b]
            if triple.bit_count() >= best:
                # Adding a fourth set cannot shrink this already-large union.
                pruned += period - 3
                continue
            for c in range(1, period):
                if c == a or c == b:
                    continue
                checked += 1
                cardinality = (triple | rotations[3][c]).bit_count()
                if cardinality < best:
                    best, witness = cardinality, [0, a, b, c]
    return {"labels": labels,
            "time_residue_sets": [[t for t in range(period) if masks[l] >> t & 1] for l in labels],
            "minimum_union_cardinality": best, "minimizing_distinct_addresses": witness,
            "terminal_address_assignments_checked": checked,
            "address_assignments_pruned_by_union_bound": pruned,
            "address_assignments_accounted": checked + pruned}


def verify_four(certificate, period):
    """Verify lower bound and matching upper witness with ordinary Python sets."""
    sets = [set(ts) for ts in certificate["time_residue_sets"]]
    target = certificate["minimum_union_cardinality"]
    coordinates = certificate["minimizing_distinct_addresses"]
    assert coordinates[0] == 0 and len(set(coordinates)) == 4
    assert all(0 <= d < period for d in coordinates)
    witness_union = set().union(*[{(t + d) % period for t in ts}
                                  for ts, d in zip(sets, coordinates)])
    assert len(witness_union) == target
    accounted = 0
    for a in range(1, period):
        pair = sets[0] | {(t + a) % period for t in sets[1]}
        for b in range(1, period):
            if a == b:
                continue
            triple = pair | {(t + b) % period for t in sets[2]}
            if len(triple) >= target:
                accounted += period - 3
                continue
            for c in range(1, period):
                if c == a or c == b:
                    continue
                assert len(triple | {(t + c) % period for t in sets[3]}) >= target
                accounted += 1
    assert accounted == (period - 1) * (period - 2) * (period - 3)
    assert certificate["address_assignments_accounted"] == accounted
    return True


def matching(domains, used):
    """Return a distinct-address completion if the necessary domains permit it."""
    assigned = {}
    def augment(label, seen):
        for coordinate in domains[label]:
            if coordinate in used or coordinate in seen:
                continue
            seen.add(coordinate)
            if coordinate not in assigned or augment(assigned[coordinate], seen):
                assigned[coordinate] = label
                return True
        return False
    for label in sorted(domains, key=lambda l: (len(domains[l]), l)):
        if not augment(label, set()):
            return None
    return {label: coordinate for coordinate, label in assigned.items()}


def fit_addresses(masks, period, alphabet_max, node_limit=100000):
    """Exact finite search over one cycle address permutation and common P.

    A full P saturates the capacity constraint, so all remaining variables can
    be finished by bipartite matching. Before saturation, translated-set union
    and matching domains are necessary pruning conditions, never exclusions
    by themselves. Unobserved labels receive all remaining addresses.
    """
    labels = sorted(masks, key=lambda l: (-masks[l].bit_count(), l))
    anchor = labels[0]
    if masks[anchor].bit_count() > alphabet_max:
        return {"status": "unsat", "nodes": 0, "node_limit": node_limit,
                "individual_label_support_lower_bound": masks[anchor].bit_count()}
    rotations = {l: [rotate(masks[l], d, period) for d in range(period)] for l in labels}
    nodes, limited = 0, False
    def search(selected, union):
        nonlocal nodes, limited
        nodes += 1
        if nodes > node_limit:
            limited = True
            return None
        used = set(selected.values())
        domains = {l: [d for d in range(period) if d not in used
                       and (union | rotations[l][d]).bit_count() <= alphabet_max]
                   for l in labels if l not in selected}
        if any(not d for d in domains.values()):
            return None
        completion = matching(domains, used)
        if completion is None:
            return None
        if not domains:
            return dict(selected), union
        if union.bit_count() == alphabet_max:
            return {**selected, **completion}, union
        label = min(domains, key=lambda l: (len(domains[l]), -masks[l].bit_count(), l))
        choices = sorted(domains[label], key=lambda d: ((union | rotations[label][d]).bit_count(), d))
        for d in choices:
            selected[label] = d
            found = search(selected, union | rotations[label][d])
            selected.pop(label)
            if found is not None:
                return found
            if limited:
                return None
        return None
    found = search({anchor: 0}, masks[anchor])
    if found is None:
        return {"status": "unknown_node_limit" if limited else "unsat", "nodes": nodes,
                "node_limit": node_limit}
    cycle, plaintext_mask = found
    used = set(cycle.values())
    absent = sorted(set(range(period)) - used)
    missing = sorted(set(range(period + 1)) - set(cycle))
    # Exactly one missing label is hold when all labels were observed. Caller
    # completes any additional unobserved nonhold labels using free addresses.
    return {"status": "sat", "nodes": nodes, "node_limit": node_limit,
            "observed_cycle_addresses": cycle,
            "unused_cycle_addresses": absent, "unobserved_labels_including_hold": missing,
            "plaintext_coordinate_support": [d for d in range(period) if plaintext_mask >> d & 1]}


def fitted_key(row, hold, size):
    cycle = {int(k): v for k, v in row["observed_cycle_addresses"].items()}
    available = sorted(set(range(size - 1)) - set(cycle.values()))
    missing = sorted(set(range(size)) - {hold} - set(cycle))
    assert len(available) == len(missing)
    cycle.update(zip(missing, available))
    inverse = {v: label for label, v in cycle.items()}
    base = [None] * size
    base[hold] = hold
    for label, coordinate in cycle.items():
        base[label] = inverse[(coordinate + 1) % (size - 1)]
    return base, cycle


def planted(lengths, seed=8202701):
    rng = random.Random(seed)
    hold = rng.randrange(SIZE)
    order = [label for label in range(SIZE) if label != hold]
    rng.shuffle(order)
    base = list(range(SIZE))
    for a, b in zip(order, order[1:] + order[:1]):
        base[a] = b
    initial = list(range(SIZE))
    rng.shuffle(initial)
    codes = rng.sample(order, 27)
    plain = {n: [codes[0]] + [rng.choice(codes) for _ in range(lengths[n] - 1)] for n in NAMES}
    cipher = {n: encrypt(p, base, hold, initial) for n, p in plain.items()}
    return {"seed": seed, "base": base, "hold": hold, "initial": initial,
            "codes": codes, "plaintext": plain, "ciphertext": cipher}


def controls(lengths, node_limit):
    positive = planted(lengths)
    base, hold = gauge(positive["base"], positive["hold"], positive["initial"])
    known_addresses = address(base, hold)
    known_plain = {n: [positive["initial"][p] for p in plain]
                   for n, plain in positive["plaintext"].items()}
    masks, _ = time_masks(positive["ciphertext"], hold, SIZE)
    support = set()
    for n, seq in positive["ciphertext"].items():
        decoded = decrypt(seq, base, hold, list(range(SIZE)))
        assert decoded == known_plain[n]
        assert encrypt(decoded, base, hold, list(range(SIZE))) == seq
        for t, label in enumerate(frame(seq, hold, SIZE)):
            assert known_addresses[decoded[t]] == (known_addresses[label] + t) % PERIOD
            support.add(known_addresses[decoded[t]])
    assert len(support) == 27
    triple = triple_bound(masks, PERIOD)
    assert triple["minimum_union_cardinality"] <= 27
    verify_triple(triple, PERIOD)
    fourth = four_bound(masks, PERIOD)
    assert fourth["minimum_union_cardinality"] <= 27
    verify_four(fourth, PERIOD)
    # Unknown key inference gets only the first eight ciphertexts and K27.
    # Neither the hold, cycle, reset deck, code positions nor plain text enters.
    training = {n: positive["ciphertext"][n] for n in NAMES[:-1]}
    attempts, recovered = [], None
    for candidate in range(SIZE):
        observed, cert = time_masks(training, candidate, SIZE)
        if observed is None:
            attempts.append({"hold": candidate, "status": "forbidden_hold_selection"})
            continue
        bound = triple_bound(observed, PERIOD)
        if bound["minimum_union_cardinality"] > 27:
            attempts.append({"hold": candidate, "status": "unsat_three_label_bound",
                             "minimum_union": bound["minimum_union_cardinality"]})
            continue
        row = fit_addresses(observed, PERIOD, 27, node_limit)
        attempts.append({"hold": candidate, **row})
        if row["status"] == "sat":
            fitted, inferred = fitted_key(row, candidate, SIZE)
            for n, seq in training.items():
                decoded = decrypt(seq, fitted, candidate, list(range(SIZE)))
                assert encrypt(decoded, fitted, candidate, list(range(SIZE))) == seq
                assert len({inferred[p] for p in decoded}) <= 27
            predicted = decrypt(positive["ciphertext"][NAMES[-1]], fitted, candidate, list(range(SIZE)))
            recovered = {"hold": candidate, "base": fitted,
                         "training_replay_count": sum(len(s) for s in training.values()),
                         "hold_matches_gauged_true_hold": candidate == hold,
                         "base_matches_gauged_true_base": fitted == base,
                         "withheld_output_count": len(predicted),
                         "withheld_plaintext_exact_match": predicted == known_plain[NAMES[-1]],
                         "withheld_plaintext_coordinates": predicted}
            break
    return {"seed": positive["seed"], "body_lengths": lengths,
            "known_key_literal_gauge_frame_replay": True,
            "known_key_output_count": sum(lengths.values()), "known_key_arbitrary_code_support": len(support),
            "gauged_true_hold": hold, "gauged_true_base": base,
            "three_label_unknown_address_positive": triple,
            "four_label_unknown_address_positive": fourth,
            "unknown_key_training_holds": attempts, "unknown_key_recovery": recovered,
            "actual_unknown_key_and_withheld_recovery_passed": bool(recovered
                and recovered["hold_matches_gauged_true_hold"]
                and recovered["base_matches_gauged_true_base"]
                and recovered["withheld_plaintext_exact_match"])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--node-limit", type=int, default=100000)
    parser.add_argument("--output", type=Path, default=ROOT / "results/cycle82_probe.json")
    args = parser.parse_args()
    raw = (ROOT / "data/derived/messages.json").read_bytes()
    data = json.loads(raw)["messages"]
    seqs = {n: data[n]["values"][1:] for n in NAMES}
    result = {"status": "EXACT RESTRICTED CYCLE CAPACITY AUDIT; no Eye decoder claimed",
              "corpus_sha256": hashlib.sha256(raw).hexdigest(),
              "model": "common reset, emit/swap fixed hold, then one82-cycle on other coordinates",
              "alphabet": "one common arbitrary nonheld code set of size<=27",
              "body_output_count": sum(len(s) for s in seqs.values()),
              "conditional_plaintext_equalities": 0,
              "controls": controls({n: len(s) for n, s in seqs.items()}, args.node_limit),
              "eye_hold_cases": [],
              "limits": ["Only the marker is excluded; every body event is constrained.",
                         "Three-label bounds are necessary for full key existence, not sufficient positive witnesses.",
                         "Unknown/node-limit never means UNSAT.",
                         "A cardinality fit without plaintext/key selection is not a decoder.",
                         "Other cycle structures, moving holds, message-specific reset decks, and larger alphabets are outside this claim."]}
    four_cache = {}
    for hold in range(SIZE):
        masks, details = time_masks(seqs, hold, SIZE)
        if masks is None:
            result["eye_hold_cases"].append({"hold": hold, "status": "unsat", "certificate": details})
            continue
        certificate = triple_bound(masks, PERIOD)
        verify_triple(certificate, PERIOD)
        labels = sorted(masks, key=lambda l: (-masks[l].bit_count(), l))[:4]
        signature = tuple(masks[l] for l in labels)
        if signature not in four_cache:
            fourth = four_bound(masks, PERIOD)
            verify_four(fourth, PERIOD)
            four_cache[signature] = fourth
        fourth = {**four_cache[signature], "labels": labels,
                  "source_events": {str(l): details[l] for l in labels}}
        result["eye_hold_cases"].append({"hold": hold,
             "status": "unsat" if certificate["minimum_union_cardinality"] > 27 else "not_excluded",
             "observed_frame_labels": len(masks),
             "certificate": {"type": "three_distinct_cycle_addresses", **certificate,
                             "source_events": {str(l): details[l] for l in certificate["labels"]}},
             "four_label_certificate": fourth})
    result["all_holds_excluded"] = all(row["status"] == "unsat" for row in result["eye_hold_cases"])
    result["unique_four_label_bound_patterns"] = len(four_cache)
    result["global_alphabet_necessary_lower_bound"] = min(row["four_label_certificate"]["minimum_union_cardinality"]
                                                         for row in result["eye_hold_cases"] if "four_label_certificate" in row)
    result["all_holds_excluded_for_support_at_most"] = result["global_alphabet_necessary_lower_bound"] - 1
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"all_holds_excluded": result["all_holds_excluded"],
                      "unknown_key_and_withheld_calibration": result["controls"]["actual_unknown_key_and_withheld_recovery_passed"]}), flush=True)


if __name__ == "__main__":
    main()
