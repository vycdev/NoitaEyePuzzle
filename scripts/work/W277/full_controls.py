"""Known 83-label covers and matched, phase-only counterexamples."""

from argparse import ArgumentParser
from collections import Counter
import hashlib
from itertools import cycle, repeat
import random
import time

from bags import ARMS, BitStarts, BULK, DomainStarts, OffsetOracle, OUT, bounded, groups_at
from bags import vectors, write_json
from fixtures import literal_domains
from replay import LENGTHS

SHAPES = {"independent": tuple((i,) for i in range(9)),
          "first9": ((0, 1, 2), (3,), (4, 6, 7, 8), (5,)),
          "first5": ((0, 1, 2), (3, 4, 5, 6, 7, 8))}
REPAIR_BAG = 21


def permutation_rounds(labels, rng, first):
    remaining = list(labels)
    if first is not None:
        remaining.remove(first)
        yield first
    yield from rng.sample(remaining, len(remaining))
    while True:
        yield from rng.sample(labels, len(labels))


def make(seed):
    rng = random.Random(seed)
    palette = rng.sample(range(83), 83)
    widths = [3] * 21 + [2] * 3 + [4, 5, 5]
    bags = []
    left = 0
    for width in widths:
        bags.append(tuple(sorted(palette[left:left + width])))
        left += width
    membership = {a: i for i, bag in enumerate(bags) for a in bag}
    bodies = []
    for panel, length in enumerate(LENGTHS):
        anchor = [bag[0] for bag in bags[:9]]
        anchor[2] = bags[2][int(panel >= 3)]
        anchor[5] = bags[5][{3: 1, 5: 2}.get(panel, 0)]
        strict = [permutation_rounds(bag, rng, anchor[i] if i < 9 else None)
                  for i, bag in enumerate(bags[:24])]
        strict[REPAIR_BAG] = cycle(bags[REPAIR_BAG])
        motifs = []
        for bag in bags[24:]:
            a, *others = bag
            tail = rng.sample(others, len(others))
            motifs.append((a, a, a, *[x for label in tail for x in repeat(label, 2)], *tail))
        streams = [*strict, *(cycle(motif) for motif in motifs)]
        positions = [*range(9), *[g for _ in range(3) for g in range(24, 27)],
                     *[g for _ in range(3) for g in range(24)], REPAIR_BAG]
        if panel == 4:
            for j in range(3, max(map(len, motifs))):
                positions.extend(24 + i for i, motif in enumerate(motifs) if len(motif) > j)
        assert len(positions) <= length
        while len(positions) < length:
            positions.append(rng.choice([i for i in range(27) if i not in (positions[-1], REPAIR_BAG)]))
        assert all(a != b for a, b in zip(positions, positions[1:]))
        body = tuple(next(streams[g]) for g in positions)
        assert body[:9] == tuple(anchor)
        bodies.append(body)
    assert set().union(*map(set, bodies)) == set(range(83))
    for arm, width in ARMS.items():
        assert groups_at(bodies, width) == SHAPES[arm]
    altered = [list(body) for body in bodies]
    family = (0, 1, 2) if seed % 2 == 0 else (4, 6, 7, 8)
    panel_a, panel_b = rng.sample(family, 2)
    a, b = bags[REPAIR_BAG]
    for panel, word in ((panel_a, (a, a, b, b)), (panel_b, (b, b, a, a))):
        positions = [i for i, glyph in enumerate(bodies[panel]) if membership[glyph] == REPAIR_BAG]
        assert len(positions) == 4 and positions[0] >= 9
        for position, symbol in zip(positions, word, strict=True):
            altered[panel][position] = symbol
    edited = tuple(map(tuple, altered))
    assert tuple(map(Counter, bodies)) == tuple(map(Counter, edited))
    assert [b[:9] for b in bodies] == [b[:9] for b in edited]
    for panel, output in enumerate(edited):
        assert len(output) == LENGTHS[panel]
        assert all(c != d for c, d in zip(output, output[1:]))
        assert [x for x in output if membership[x] != REPAIR_BAG] == [
            x for x in bodies[panel] if membership[x] != REPAIR_BAG]
    return bags, tuple(bodies), edited, [panel_a, panel_b]


def grade(bags, bodies, deadline):
    rows = {}
    oracle = OffsetOracle(bodies, 83, deadline)
    independent = BitStarts(bodies, 83, SHAPES["independent"], deadline)
    raw = {bag: {lead: literal_domains(bodies, bag, lead) for lead in (1, 2)} for bag in bags}
    for arm, groups in SHAPES.items():
        producer = BitStarts(bodies, 83, groups, deadline, independent.matrices)
        checker = DomainStarts(oracle, groups)
        found, states, normalized_trials = {}, 0, 0
        for bag in bags:
            bounded(deadline)
            for L in (1, 2):
                start_menu = vectors(len(bag), L)
                domains = [sum(1 << i for i in range(len(start_menu))
                               if all(raw[bag][L][p] & (1 << i) for p in group))
                           for group in groups]
                assert tuple(domains) == tuple(producer.domains(bag, L))
                assert checker.fits(L, bag) == all(domains)
                normalized_trials += len(start_menu) * len(groups)
                if all(domains) and bag not in found:
                    found[bag] = L
                    states += sum(1 + len(body) for body in bodies)
        assert len(found) == 27
        rows[arm] = {"exception_sizes": sorted(len(bag) for bag, L in found.items() if L == 2),
                     "repaired_pair_lead": found[bags[REPAIR_BAG]],
                     "prefix_states": states, "normalized_cluster_vectors": normalized_trials}
    return rows


def main():
    parser = ArgumentParser()
    parser.add_argument("--utc", required=True)
    parser.add_argument("--cpu", default=90, type=float)
    parser.add_argument("--seed", type=int, choices=range(277500, 277512))
    parser.add_argument("--pause-between", type=float, default=0.0)
    args = parser.parse_args()
    start = time.process_time()
    deadline = start + args.cpu
    checks = []
    seeds = range(277500, 277512) if args.seed is None else [args.seed]
    for index, seed in enumerate(seeds):
        if index and args.pause_between:
            time.sleep(args.pause_between)
        bags, bodies, edited, panels = make(seed)
        clean = grade(bags, bodies, deadline)
        shifted = grade(bags, edited, deadline)
        for arm in ARMS:
            assert clean[arm]["exception_sizes"] == [4, 5, 5]
            assert clean[arm]["repaired_pair_lead"] == 1
            if arm == "independent":
                assert shifted[arm]["exception_sizes"] == [4, 5, 5]
                assert shifted[arm]["repaired_pair_lead"] == 1
            else:
                assert shifted[arm]["exception_sizes"] == [2, 4, 5, 5]
                assert shifted[arm]["repaired_pair_lead"] == 2
        sig = hashlib.sha256(b"\xff".join(map(bytes, bodies))).hexdigest()
        checks.append({"seed": seed, "signature": sig, "altered_panels": panels,
                       "altered_pair": bags[REPAIR_BAG], "clean": clean, "opposite": shifted})
    result = {"utc": args.utc, "fixtures": checks, "cpu_seconds": time.process_time() - start}
    path = OUT / "full_controls.json" if args.seed is None else BULK / f"full_control_{args.seed}.json"
    write_json(path, result)
    print("full-size matched covers", len(checks), result["cpu_seconds"], flush=True)


if __name__ == "__main__":
    main()
