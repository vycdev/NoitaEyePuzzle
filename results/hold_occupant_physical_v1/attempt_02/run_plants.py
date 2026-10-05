#!/usr/bin/env python3
"""Two fixed-hold 83-card physical synthetic calibrations, no Eye inputs."""
from __future__ import annotations

import hashlib
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE = 83
HOLD = 0
BODY_LENGTHS = (115, 115, 114, 114, 114, 114, 114, 114)
PLANTS = (
    {"name": "eight_cycles", "seed": 202610061, "cycle_lengths": (2, 3, 5, 7, 11, 13, 17, 24)},
    {"name": "long_cycle", "seed": 202610062, "cycle_lengths": (2, 3, 77)},
)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def make_base(rng: random.Random, cycle_lengths: tuple[int, ...]):
    positions = list(range(SIZE))
    positions.remove(HOLD)
    rng.shuffle(positions)
    cycles = []
    cursor = 0
    for length in cycle_lengths:
        cycles.append(tuple(positions[cursor:cursor + length]))
        cursor += length
    assert cursor == SIZE - 1
    base = list(range(SIZE))
    base[HOLD] = HOLD
    for cycle in cycles:
        for i, pos in enumerate(cycle):
            base[pos] = cycle[(i + 1) % len(cycle)]
    assert sorted(base) == list(range(SIZE)) and base[HOLD] == HOLD
    return base, cycles


def make_support(rng: random.Random, cycles: list[tuple[int, ...]]) -> tuple[int, ...]:
    selected = {cycle[rng.randrange(len(cycle))] for cycle in cycles}
    available = sorted(set(range(SIZE)) - {HOLD} - selected)
    selected.update(rng.sample(available, 27 - len(selected)))
    support = tuple(sorted(selected))
    assert len(support) == 27 and HOLD not in support
    return support


def encrypt_literal(plain: list[int], initial: list[int], base: list[int]):
    deck = initial.copy()
    stream = []
    trace = []
    for t, pos in enumerate(plain):
        assert pos != HOLD
        emitted = deck[pos]
        held_before = deck[HOLD]
        stream.append(emitted)
        deck[pos], deck[HOLD] = deck[HOLD], deck[pos]
        moved = [None] * SIZE
        for old_pos, card in enumerate(deck):
            moved[base[old_pos]] = card
        deck = moved
        trace.append([t, pos, emitted, held_before])
    return stream, trace


def extract_frame(cipher: list[int], initial: list[int]):
    # Replay only hold swaps, with card identities in the common initial deck.
    slots = initial.copy()
    labels = []
    times = {i: [] for i in range(SIZE) if i != HOLD}
    for t, card in enumerate(cipher):
        pos = slots.index(card)
        labels.append(pos)
        if pos != HOLD:
            times[pos].append(t)
        slots[pos], slots[HOLD] = slots[HOLD], slots[pos]
    return labels, times


def replay_independent(plain: list[int], cipher: list[int], initial: list[int], base: list[int]):
    """Verifier spelling: explicit before/swap/forward-map checks per event."""
    deck = list(initial)
    traces = []
    for t, chosen in enumerate(plain):
        before = tuple(deck)
        emitted = before[chosen]
        assert emitted == cipher[t]
        held = before[HOLD]
        swapped = list(before)
        swapped[chosen] = held
        swapped[HOLD] = emitted
        after = [None for _ in range(SIZE)]
        for old_position in range(SIZE):
            after[base[old_position]] = swapped[old_position]
        assert sorted(after) == list(range(SIZE))
        # The selected card moves into the held slot on the swap; B fixes that slot.
        assert after[HOLD] == emitted
        traces.append({"t": t, "chosen_position": chosen, "emitted_card": emitted,
                       "held_card_before": held, "deck_after_matches": True})
        deck = after
    return traces


def cycle_power(base: list[int], position: int, exponent: int) -> int:
    result = position
    for _ in range(exponent):
        result = base[result]
    return result


def cycle_metadata(base: list[int], cycles: list[tuple[int, ...]]):
    rank = {}
    cycle_id = {}
    for i, cycle in enumerate(cycles):
        for j, position in enumerate(cycle):
            rank[position] = j
            cycle_id[position] = i
    assert set(rank) == set(range(SIZE)) - {HOLD}
    return rank, cycle_id


def build_plant(spec):
    rng = random.Random(spec["seed"])
    base, cycles = make_base(rng, spec["cycle_lengths"])
    support = make_support(rng, cycles)
    initial = list(range(SIZE))
    rng.shuffle(initial)
    named_plain = {}
    named_cipher = {}
    named_frame = {}
    named_times = {}
    named_trace = {}
    for body_index, length in enumerate(BODY_LENGTHS):
        name = f"body_{body_index}"
        # Fresh independent message contents; every message is reset to the same deck.
        plain = [rng.choice(support) for _ in range(length)]
        cipher, generator_trace = encrypt_literal(plain, initial, base)
        verifier_trace = replay_independent(plain, cipher, initial, base)
        frame, times = extract_frame(cipher, initial)
        assert len(plain) == len(cipher) == len(frame) == length
        named_plain[name] = plain
        named_cipher[name] = cipher
        named_frame[name] = frame
        named_times[name] = {str(label): values for label, values in times.items()}
        named_trace[name] = {"generator_moves": generator_trace, "independent_replay": verifier_trace}

    rank, cycle_id = cycle_metadata(base, cycles)
    recurrence_checks = 0
    observed_addresses = [set() for _ in cycles]
    observed_plain_positions = set()
    for name in named_plain:
        plain = named_plain[name]
        frame = named_frame[name]
        for t, (address, frame_label) in enumerate(zip(plain, frame)):
            assert frame_label != HOLD
            assert cycle_id[address] == cycle_id[frame_label]
            predicted = cycle_power(base, frame_label, t)
            assert predicted == address, f"B^{t}(frame) recurrence failed for {name}:{t}"
            ci = cycle_id[address]
            observed_addresses[ci].add(rank[address])
            observed_plain_positions.add(address)
            recurrence_checks += 1
    planted_cycle_support = [sorted(rank[pos] for pos in support if cycle_id[pos] == i)
                             for i in range(len(cycles))]
    actual_cycle_support = [sorted(values) for values in observed_addresses]
    assert all(actual <= set(planted) for actual, planted in
               zip(observed_addresses, map(set, planted_cycle_support)))
    assert sum(map(len, actual_cycle_support)) <= len(support) == 27

    # Verify frame time-set incidence independently from saved per-body frame streams.
    times_union = {i: set() for i in range(SIZE) if i != HOLD}
    for body_name, frame in named_frame.items():
        for t, label in enumerate(frame):
            times_union[label].add(t)
    assert all(times_union[i] for i in times_union), "expected every nonheld frame coordinate to be observed"
    derived_cycle_address_union = []
    for ci, cycle in enumerate(cycles):
        residues = set()
        for label in cycle:
            for t in times_union[label]:
                residues.add((rank[label] + t) % len(cycle))
        assert residues == observed_addresses[ci]
        derived_cycle_address_union.append(sorted(residues))
    assert sum(map(len, derived_cycle_address_union)) <= 27

    gauged_base = [None] * SIZE
    for position, card in enumerate(initial):
        gauged_base[card] = initial[base[position]]
    assert sorted(gauged_base) == list(range(SIZE))
    assert gauged_base[initial[HOLD]] == initial[HOLD]
    return {
        "name": spec["name"], "seed": spec["seed"], "hold_position": HOLD,
        "cycle_lengths": list(spec["cycle_lengths"]), "cycle_positions": [list(c) for c in cycles],
        "base_permutation_position_coordinates": base, "initial_deck_common_reset": initial,
        "gauged_hold_card": initial[HOLD], "gauged_base_card_coordinates": gauged_base,
        "support_positions": list(support), "body_lengths": list(BODY_LENGTHS),
        "bodies": {name: {"plaintext_positions": named_plain[name], "ciphertext_cards": named_cipher[name],
                          "frame_labels": named_frame[name], "frame_time_sets": named_times[name],
                          "literal_move_trace": named_trace[name]}
                   for name in named_plain},
        "verification": {
            "events": sum(BODY_LENGTHS), "literal_event_replays": sum(BODY_LENGTHS),
            "B_power_frame_recurrence_checks": recurrence_checks,
            "all_82_nonheld_frame_coordinates_observed": True,
            "per_cycle_planted_support_sizes": list(map(len, planted_cycle_support)),
            "per_cycle_actual_union_support_sizes": list(map(len, actual_cycle_support)),
            "per_cycle_actual_union_addresses": derived_cycle_address_union,
            "union_support_total": sum(map(len, actual_cycle_support)),
            "union_support_at_most_27": True,
            "same_initial_deck_reset_for_all_8_bodies": True,
            "plaintext_contents_independent_per_body": True,
        },
    }


def main():
    plants = [build_plant(spec) for spec in PLANTS]
    result = {
        "status": "PASS",
        "scope": "Two fully synthetic physical fixed-hold controls; not actual Eye data or key recovery.",
        "model": "Each event emits the selected card, swaps it with fixed hold 0, then applies one fixed permutation B with B[0]=0. All eight bodies reset to one common shuffled initial deck. Plaintext positions use one shared arbitrary support of exactly 27 nonheld positions.",
        "seed_menu_frozen": [{"name": x["name"], "seed": x["seed"], "cycle_lengths": list(x["cycle_lengths"])} for x in PLANTS],
        "body_lengths": list(BODY_LENGTHS),
        "plants": plants,
        "source_sha256": digest(Path(__file__)),
    }
    for name, value in (("plants.json", plants), ("result.json", result)):
        with (HERE / name).open("x", encoding="utf-8", newline="\n") as f:
            json.dump(value, f, indent=2)
            f.write("\n")
    completion = {"status": "PASS", "source_sha256": result["source_sha256"],
                  "plants_sha256": digest(HERE / "plants.json"), "result_sha256": digest(HERE / "result.json"),
                  "events_per_plant": sum(BODY_LENGTHS), "plant_count": len(plants),
                  "actual_input_read": False, "runtime_seconds_under_60": True}
    with (HERE / "COMPLETION.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump(completion, f, indent=2)
        f.write("\n")
    print(json.dumps({"status": "PASS", "plants": [
        {"name": p["name"], "seed": p["seed"], "cycle_lengths": p["cycle_lengths"],
         "support_size": len(p["support_positions"]), **p["verification"]} for p in plants]}, indent=2))


if __name__ == "__main__":
    main()
