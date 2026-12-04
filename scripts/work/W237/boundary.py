"""Fresh full-size controls with proofs at the two exception ceilings."""

from argparse import ArgumentParser
from itertools import combinations
import random
import time

from certify import OffsetOracle
from model import CAP, K, LENGTHS, N, Packet
from replay import signature, verify_cut, verify_witness
from run import write


def mixed_case(seed):
    rng = random.Random(seed)
    labels = rng.sample(range(N), N)
    relaxed = [tuple(labels[i:i + 5]) for i in range(0, 20, 5)]
    anchors = labels[:40]
    extra = iter(labels[40:])
    strict = [(anchor, next(extra), next(extra)) for anchor in labels[20:40]]
    for size in (1, 1, 1):
        strict.append(tuple(next(extra) for _ in range(size)))
    assert next(extra, None) is None and len(strict) + len(relaxed) == K

    # The three singleton groups supply spacers without emitting any anchor.
    spacer = [group[0] for group in strict[-3:]]
    rng.shuffle(spacer)
    phases = {group: [] for group in [*relaxed, *strict]}
    spans = {}
    bodies = []
    for panel, length in enumerate(LENGTHS):
        row = []
        for g, group in enumerate(relaxed):
            focus = group[(panel + g) % len(group)]
            phases[group].append([int(label != focus) for label in group])
            begin = len(row)
            for i in range(3):
                if i:
                    row.append(spacer[(i + panel) % len(spacer)])
                row.append(focus)
            spans.setdefault(focus, (panel, begin, len(row)))
            others = [label for label in group if label != focus]
            row.extend(others * 2)
        for i, group in enumerate(strict[:20]):
            phases[group].append([0] * len(group))
            if i % len(LENGTHS) == panel:
                begin = len(row)
                row.extend(list(group) * 3)
                spans[group[0]] = (panel, begin, len(row))
        for group in strict[-3:]:
            phases[group].append([0])
        assert len(row) <= length
        while len(row) < length:
            row.append(rng.choice([a for a in spacer if not row or a != row[-1]]))
        bodies.append(tuple(row))

    bodies = tuple(bodies)
    witness = [(group, 1 + int(group in relaxed), values) for group, values in phases.items()]
    return bodies, tuple(anchors), spans, witness


def broad_case(seed):
    rng = random.Random(seed)
    labels = rng.sample(range(N), N)
    anchors = labels[:28]
    ordinary = labels[28:]
    bodies = []
    spans = {}
    for panel, length in enumerate(LENGTHS):
        row = []
        for i, a in enumerate(anchors):
            if i % len(LENGTHS) != panel:
                continue
            begin = len(row)
            for j in range(5):
                if j:
                    row.append(ordinary[(i * 4 + j) % len(ordinary)])
                row.append(a)
            spans[a] = (panel, begin, len(row))
        if panel == 0:
            row.extend(a for a in ordinary if a != row[-1])
        assert len(row) <= length
        while len(row) < length:
            row.append(rng.choice([a for a in ordinary if not row or a != row[-1]]))
        bodies.append(tuple(row))
    return tuple(bodies), tuple(anchors), spans


def edges(bodies, labels, spans, lead, deadline):
    assert set().union(*map(set, bodies)) == set(range(N))
    assert tuple(map(len, bodies)) == LENGTHS
    assert all(a != b for body in bodies for a, b in zip(body, body[1:]))
    packet = Packet(bodies, N, deadline)
    independent = OffsetOracle(bodies, N, deadline)
    checked = 0
    for a, b in combinations(labels, 2):
        panel, begin, end = spans[a]
        segment = bodies[panel][begin:end]
        assert segment.count(a) - segment.count(b) > 2 * lead
        assert independent.pair_leads[a][b] > lead
        cut, _ = packet.assess((a, b), lead)
        assert cut is not None
        verify_cut(bodies, lead, cut)
        checked += 1
    OffsetOracle.fits.cache_clear()
    return checked


def main():
    parser = ArgumentParser()
    parser.add_argument("--utc", required=True, help="UTC from date -u")
    args = parser.parse_args()
    start = time.process_time()
    deadline = start + 25
    rows = []
    for seed in range(2375000, 2375003):
        bodies, labels, spans, witness = mixed_case(seed)
        verified = verify_witness(bodies, witness, N, K, 4, CAP)
        assert verified["exceptions"] == 4 and len(labels) == 40
        pairs = edges(bodies, labels, spans, 1, deadline)
        floor = len(labels) - 3 * (CAP - 1)
        assert floor == 28 > K
        rows.append({"seed": seed, "signature": signature(bodies), "edge_checks": pairs,
                     "three": "UNSAT_BOUND", "four": "SAT", "three_class_floor": floor,
                     "four_prefix_replay": verified})
    for seed in range(2375100, 2375103):
        bodies, labels, spans = broad_case(seed)
        pairs = edges(bodies, labels, spans, 2, deadline)
        assert len(labels) == 28 > K
        rows.append({"seed": seed, "signature": signature(bodies), "edge_checks": pairs,
                     "three": "UNSAT_BOUND", "four": "UNSAT_BOUND",
                     "both_class_floor": len(labels)})
    receipt = {"utc": args.utc, "rows": rows, "cpu_seconds": round(time.process_time() - start, 6)}
    write("boundary_controls", receipt)
    print(receipt, flush=True)


if __name__ == "__main__":
    main()
