"""Repertoire certificates over independent body starts, with no phase estimator."""

from collections import Counter
import itertools
from random import Random
from time import perf_counter, process_time

import physical
from run import (
    ALPHABET, DRIVERS, NAMES, RESULT, SHORT_NAMES, euler_draw, json_bytes, known_packets,
    load_corpus, now, settings,
)


def indexed_phase_masks(cipher, driver):
    letters = {char: i for i, char in enumerate(dict.fromkeys(driver))}
    width = len(driver)
    phase_banks = []
    for body in cipher:
        body_masks = []
        for phase in range(width):
            counts = [0] * len(letters)
            for t, rank in enumerate(body):
                letter = driver[(t + phase) % width]
                counts[letters[letter]] |= 1 << rank
            body_masks.append(tuple(counts))
        phase_banks.append(body_masks)
    return phase_banks


def phase_bound(phase_masks, indices):
    """Minimize the largest union size only. No indexing of winning starts."""
    best = 83
    for collection in itertools.product(*(phase_masks[i] for i in indices)):
        if len(indices) == 2:
            left, right = collection
            size = max(bin(a | b).count("1") for a, b in zip(left, right))
        else:
            left, middle, right = collection
            size = max(bin(a | b | c).count("1") for a, b, c in zip(left, middle, right))
        best = min(best, size)
    return best


def independent_bound(physical_cipher, driver, subset):
    # Use residue slices and actual symbol sets, unrelated to bitmask construction.
    body_sets = []
    for index in subset:
        body = physical_cipher[index]
        width = len(driver)
        res = [set(body[start::width]) for start in range(width)]
        per_phase = []
        for phase in range(width):
            by_char = {}
            for residue, ranks in enumerate(res):
                by_char.setdefault(driver[(residue + phase) % width], set()).update(ranks)
            per_phase.append(by_char)
        body_sets.append(per_phase)

    best = 83
    for phase_sets in itertools.product(*body_sets):
        upper = max(len(set.union(*(values[char] for values in phase_sets))) for char in set(driver))
        best = min(best, upper)
    return best


def one_driver(cipher, driver, replay=None):
    assert replay is None or replay == cipher
    masks = indexed_phase_masks(cipher, driver)
    winner = {}
    for packet_size in (2, 3):
        bounds = [
            (subset, phase_bound(masks, subset))
            for subset in itertools.combinations(range(len(cipher)), packet_size)
        ]
        subset, strongest = max(bounds, key=lambda row: row[1])
        if replay is not None:
            checked = independent_bound(replay, driver, subset)
            assert checked == strongest
        winner[str(packet_size)] = {
            "lower_bound": strongest,
            "first_maximizing_body_subset": [SHORT_NAMES[i] for i in subset],
            "number_of_subsets": len(bounds),
            "phase_choices_per_subset": len(driver) ** packet_size,
            "histogram_across_subsets": Counter(bound for _, bound in bounds),
        }
    return winner


def main():
    start, wall, cpu = now(), perf_counter(), process_time()
    menu = tuple(settings())
    messages, cipher = load_corpus()
    reconstructed = tuple(
        bytes(triangle[-1] for triangle in list(physical.physical_triangles(messages[name]["rows"]))[1:])
        for name in NAMES
    )
    eye = {driver: one_driver(cipher, driver, reconstructed) for driver in DRIVERS}

    plant_info, texts = known_packets(menu)
    plants = []
    for index, (plant, text) in enumerate(zip(plant_info, texts)):
        setting = menu[index % len(menu)]
        assert setting.name == plant["setting"]
        packet = physical.encode(text, ALPHABET, setting.driver, setting.chart)
        bounds = one_driver(packet, setting.driver)
        assert all(winner["lower_bound"] <= plant["plaintext_ranks_used"] for winner in bounds.values())
        plants.append({
            "seed": plant["seed"], "driver": setting.driver,
            "known_repertoire": plant["plaintext_ranks_used"], "bounds": bounds,
        })

    nulls = []
    for index in range(4):
        seed = 126200 + index
        rng = Random(seed)
        draw = tuple(bytes(euler_draw(body, rng)) for body in cipher)
        assert all(physical.same_trail(a, b) for a, b in zip(cipher, draw))
        nulls.append({"seed": seed, "bounds": {driver: one_driver(draw, driver) for driver in DRIVERS}})
    result = {
        "start_utc": start, "eye": eye, "known_text": plants, "exact_bigram_nulls": nulls,
    }
    result["end_utc"] = now()
    result["wall_seconds"] = perf_counter() - wall
    result["cpu_seconds"] = process_time() - cpu
    (RESULT / "phase_support.json").write_bytes(json_bytes(result))


if __name__ == "__main__":
    main()
