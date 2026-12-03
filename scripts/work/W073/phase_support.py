"""Screen phase-support capacities for a single bijective chart."""

import hashlib
import json
import random
import time
from collections import Counter
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, product

from footprint import INVENTORIES, partition, planted_packet
from framing import FRAMES
from replay_copies import MESSAGES, as_clocks, reconstruct
from screen import ALPHABET, CSV_PATH, MODULUS, NOTE, RESULT, SEED, read_bodies, write_json

PROFILE_NAMES = ("with_punctuation", "with_digits")
PHASES = 20


@lru_cache(maxsize=None)
def upward_families(width):
    patterns = range(1, 1 << width)
    closed = []
    for keep in range(1, 1 << len(patterns)):
        family = tuple(i for i in patterns if keep & 1 << (i - 1))
        if all(j in family for i in family for j in patterns if i & j == i):
            closed.append(family)
    return tuple(closed)


def minimal_members(family):
    return tuple(i for i in family if not any(j != i and i & j == j for j in family))


def by_intersections(shifts, families, bits):
    intersections = [0] * (1 << len(shifts))
    intersections[0] = bits
    for pattern in range(1, len(intersections)):
        low = pattern & -pattern
        intersections[pattern] = intersections[pattern ^ low] & shifts[low.bit_length() - 1]
    return [bin(union(intersections[i] for i in family)).count("1") for family in families]


def union(masks):
    result = 0
    for mask in masks:
        result |= mask
    return result


def by_regions(shifts, families, bits):
    census = []
    for pattern in range(1, 1 << len(shifts)):
        region = bits
        for i, mask in enumerate(shifts):
            region &= mask if pattern & (1 << i) else bits ^ mask
        census.append(bin(region).count("1"))
    return [sum(census[pattern - 1] for pattern in family) for family in families]


def translated_masks(inventory, modulus):
    return [sum(1 << ((rank + shift) % modulus) for rank in inventory)
            for shift in range(modulus)]


def catalogue(inventory, modulus, width, reference=False, first_relative=None):
    families = upward_families(width)
    minima = tuple(map(minimal_members, families))
    chart = (1 << modulus) - 1
    masks = translated_masks(inventory, modulus)
    fixed = (masks[0],) if first_relative is None else (masks[0], masks[first_relative])
    n_templates = modulus ** (width - len(fixed))
    storage = [[bytearray((n_templates + 7) // 8) for _ in range(modulus + 1)]
               for _ in families]
    for template, more in enumerate(product(masks, repeat=width - len(fixed))):
        shifted = fixed + more
        capacities = (by_regions(shifted, families, chart) if reference
                      else by_intersections(shifted, minima, chart))
        byte, bit = divmod(template, 8)
        for entry, capacity in zip(storage, capacities):
            entry[capacity][byte] |= 1 << bit
    thresholds = []
    for exact in storage:
        bits = [int.from_bytes(block, "little") for block in exact]
        for i in range(modulus - 1, -1, -1):
            bits[i] |= bits[i + 1]
        thresholds.append(bits)
    return tuple(zip(families, thresholds))


def label_histogram(phase_sets):
    memberships = {}
    for index, support in enumerate(phase_sets):
        for glyph in support:
            memberships[glyph] = memberships.get(glyph, 0) | 1 << index
    return Counter(memberships.values())


def by_membership(phase_sets):
    observed = set().union(*phase_sets)
    return Counter(
        sum(2 ** index for index, support in enumerate(phase_sets) if glyph in support)
        for glyph in observed
    )


def admitted(catalog, histogram):
    allowed = catalog[0][1][0]
    for patterns, threshold in catalog:
        required = sum(histogram[pattern] for pattern in patterns)
        allowed &= threshold[required]
        if not allowed:
            break
    return allowed


def has_matching(domains):
    owners = {}

    def assign(glyph, visited):
        for rank in domains[glyph]:
            if rank in visited:
                continue
            visited.add(rank)
            if rank not in owners or assign(owners[rank], visited):
                owners[rank] = glyph
                return True
        return False

    return all(assign(glyph, set()) for glyph in sorted(domains, key=lambda x: len(domains[x])))


def match_all(sets, inventory, modulus):
    glyphs = set().union(*sets)
    base = [frozenset((rank + shift) % modulus for rank in inventory)
            for shift in range(modulus)]
    allowed = 0
    for index, other in enumerate(product(base, repeat=len(sets) - 1)):
        translated = (base[0],) + other
        domains = {
            glyph: set.intersection(*(set(ranks) for support, ranks in zip(sets, translated)
                                      if glyph in support))
            for glyph in glyphs
        }
        if has_matching(domains):
            allowed |= 1 << index
    return allowed


def tiny_controls():
    supports = [frozenset(values) for count in (2, 3) for values in combinations(range(5), count)]
    catalogues = {width: catalogue((0, 1, 2), 5, width) for width in (2, 3)}
    checked = Counter()
    triple_only = 0
    for width in (2, 3):
        for example in combinations_with_replacement(supports, width):
            mask = admitted(catalogues[width], label_histogram(example))
            assert mask == match_all(example, (0, 1, 2), 5)
            checked[width] += 1
            if width == 3 and not mask and all(
                admitted(catalogues[2], label_histogram(pair)) for pair in combinations(example, 2)
            ):
                triple_only += 1
    generator = random.Random(SEED)
    for _ in range(246):
        generator.getrandbits(64)
    seed = generator.getrandbits(64)
    rng = random.Random(seed)
    larger = catalogue((0, 1, 3), 7, 3)
    for _ in range(64):
        test = [set(rng.sample(range(7), rng.choice((2, 3)))) for _ in range(3)]
        assert admitted(larger, label_histogram(test)) == match_all(test, (0, 1, 3), 7)
    return {"size_five_pairs": checked[2], "size_five_triples": checked[3],
            "size_five_triple_only_negatives": triple_only, "size_seven_triples": 64,
            "size_seven_seed": seed}


def full_controls(banked, inventories):
    positives = 0
    negatives = 0
    overlap = {}
    for name in PROFILE_NAMES:
        inventory = inventories[name]
        largest = max(len(inventory.intersection((rank + shift) % MODULUS for rank in inventory))
                      for shift in range(1, MODULUS))
        overlap[name] = largest
        if largest < len(inventory) - 1:
            left = set(range(len(inventory)))
            right = set(range(1, len(inventory) + 1))
            assert not admitted(banked[name, 2], label_histogram((left, right)))
            negatives += 1
        for skip, carry in FRAMES.values():
            for replicate in range(8):
                bodies = planted_packet(replicate, INVENTORIES[name], skip, carry)
                phases = partition(bodies, skip, carry, by_body=False)
                phase_sets = {phase: set(row) for phase, row in phases.items()}
                if replicate % 2:
                    phase_sets = {phase: {(17 * rank + 29) % MODULUS for rank in row}
                                  for phase, row in phase_sets.items()}
                for width in (2, 3):
                    for phase_tuple in combinations(sorted(phase_sets), width):
                        sets = tuple(phase_sets[i] for i in phase_tuple)
                        assert admitted(banked[name, width], label_histogram(sets))
                positives += 1
    return {"full_positive_packets": positives, "full_negative_pairs": negatives,
            "max_nonzero_translation_intersection": overlap}


def check_projections(sets, banked, counter):
    return {
        f"{name}/{width}": [
            phase_tuple for phase_tuple in combinations(sorted(sets), width)
            if not admitted(catalog, counter(tuple(sets[i] for i in phase_tuple)))
        ]
        for (name, width), catalog in banked.items()
    }


def main():
    begin = time.perf_counter()
    protocol = NOTE.read_text().split("## Follow-up 4 —", 1)[1]
    protocol = protocol.split("\n## ", 1)[0].strip()
    tiny = tiny_controls()
    inventories = {name: {ALPHABET.index(letter) for letter in INVENTORIES[name]}
                   for name in PROFILE_NAMES}
    primary = {(name, width): catalogue(ranks, MODULUS, width)
               for name, ranks in inventories.items() for width in (2, 3)}
    reference = {(name, width): catalogue(ranks, MODULUS, width, reference=True)
                 for name, ranks in inventories.items() for width in (2, 3)}
    assert primary == reference
    full = full_controls(primary, inventories)
    _, bodies, _ = read_bodies(CSV_PATH.read_bytes())
    physical = reconstruct()
    output = {}
    for frame, (skip, carry) in FRAMES.items():
        phase_groups = partition(bodies, skip, carry, by_body=False)
        phase_sets = {phase: set(row) for phase, row in phase_groups.items()}
        alternative = {phase: set() for phase in range(PHASES)}
        for glyph, phase in as_clocks(physical, frame).values():
            alternative[phase].add(glyph)
        assert len(phase_sets) == PHASES and phase_sets == alternative
        output[frame] = check_projections(phase_sets, primary, label_histogram)
        assert output[frame] == check_projections(alternative, reference, by_membership)
    receipt = {
        "command": "python3 -B scripts/work/W073/phase_support.py",
        "protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
        "messages_sha256": hashlib.sha256(MESSAGES.read_bytes()).hexdigest(),
        "templates_per_pair_and_triple": [83, 6889],
        "projections_per_frame_and_inventory": [190, 1140],
        "tiny_controls": tiny,
        "full_controls": full,
        "rejected": output,
        "elapsed_seconds": time.perf_counter() - begin,
    }
    write_json(RESULT / "phase_support.json", receipt)
    print(json.dumps({frame: {name: len(rejected) for name, rejected in details.items()}
                      for frame, details in output.items()}, indent=2))


if __name__ == "__main__":
    main()
