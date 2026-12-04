"""Generate the W257 menus and replay them from separately read prefixes."""

from argparse import ArgumentParser
from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path
import random
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
BULK = ROOT / "generated/work_W257"
OUT = ROOT / "results/work/W257"
sys.path.insert(0, str(ROOT / "scripts/work/W237"))

from certify import OffsetOracle
from model import Packet
from reduced import reduce_menu
from replay import LENGTHS, NAMES, bounded_valid, csv_bodies, signature, verify_cut, verify_witness

CAP = 5


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def physical_bodies():
    messages = read_json(ROOT / "data/derived/messages.json")["messages"]
    assert tuple(messages) == NAMES
    output = []
    for name in NAMES:
        entry = messages[name]
        rows = entry["rows"]
        consumed = set()
        trigrams = []
        for r in range(0, len(rows), 2):
            for i in range(0, len(rows[r]), 3):
                triangles = [
                    ((r, i), (r, i + 1), (r + 1, i)),
                    ((r + 1, i + 2), (r + 1, i + 1), (r, i + 2)),
                ]
                for corners in triangles:
                    present = [(y, x) for y, x in corners if x < len(rows[y])]
                    if not present:
                        continue
                    assert len(present) == 3 and not consumed.intersection(present)
                    consumed.update(present)
                    code = 0
                    for y, x in present:
                        assert 0 <= rows[y][x] <= 4
                        code = code * 5 + rows[y][x]
                    trigrams.append(code)
        assert len(consumed) == sum(map(len, rows))
        assert trigrams == entry["values"]
        output.append(tuple(trigrams[1:]))
    result = tuple(output)
    assert tuple(map(len, result)) == LENGTHS
    assert all(body[0] == 66 for body in result)
    return result


def weight_menu(columns, certificates, n, slots, loose_n):
    """Independent capacity checks and the necessary single-label/column tests."""
    capacities = []
    for certificate in certificates:
        weights = certificate["weights"]
        maximum = certificate["max_strict"]
        assert len(weights) == n and all(type(w) is int for w in weights)
        assert sum(weights) == certificate["total"] and type(maximum) is int
        assert all(sum(weights[a] for a in block) <= maximum for block in columns)
        capacities.append((weights, maximum, sum(weights) - slots * maximum))

    possible = tuple(range(n))
    if loose_n:
        while possible:
            previous = possible
            for weights, _, demand in capacities:
                possible = tuple(a for a in possible if
                                 len(possible) >= loose_n and
                                 weights[a] + sum(sorted((weights[b] for b in possible if b != a),
                                                         reverse=True)[:loose_n - 1]) >= demand)
            if possible == previous:
                break
    else:
        possible = ()

    if len(possible) < loose_n:
        return [], possible, capacities
    floors = [(weights, maximum + demand -
               sum(sorted((weights[a] for a in possible), reverse=True)[:loose_n]))
              for weights, maximum, demand in capacities]
    kept = [block for block in columns
            if all(sum(weights[a] for a in block) >= floor for weights, floor in floors)]
    return kept, possible, capacities


def independent_strict(oracle, n):
    """Generate size layers by one-label extension with every smaller subset checked."""
    layer = {(a,) for a in range(n)}
    output = set(layer)
    for size in range(2, CAP + 1):
        next_layer = set()
        for block in layer:
            oracle.check_time()
            for a in range(block[0]):
                item = (a, *block)
                if (all(item[:i] + item[i + 1:] in layer for i in range(1, size))
                        and oracle.fits(1, item)):
                    next_layer.add(item)
        output.update(next_layer)
        layer = next_layer
    return sorted(output)


def independent_broad(oracle, strict, possible, sizes):
    strict = set(strict)
    output = []
    for size in sorted(set(sizes)):
        for group in combinations(possible, size):
            if group not in strict and oracle.fits(2, group):
                output.append(group)
    return output


def producer_menus(packet, strict, possible, sizes):
    strict = set(strict)
    broad = []
    for size in sorted(set(sizes)):
        for group in combinations(possible, size):
            if group not in strict and packet.assess(group, 2)[0] is None:
                broad.append(group)
    return broad


def payload(n, slots, sizes, strict, possible, capacities, broad, order=1):
    """Write simple text for the native solver, keeping all weights as exact integers."""
    unique = sorted({(tuple(w), m, d) for w, m, d in capacities})
    rows = [[n, slots, len(sizes), len(possible), len(unique), len(strict), len(broad), order],
            list(sizes), list(possible)]
    rows.extend([demand, *weights] for weights, _, demand in unique)
    rows.extend([len(group), *group] for group in strict)
    rows.extend([len(group), *group] for group in broad)
    return "\n".join(" ".join(map(str, row)) for row in rows) + "\n"


def groupings(n, slots, sizes, costs):
    """Independent unordered partition sweep, pivoting on the first remaining label."""
    counts = Counter(sizes)

    def visit(left, remaining_strict):
        if not left:
            return int(remaining_strict == 0 and not any(counts.values()))
        required = sum(size * k for size, k in counts.items())
        if not (remaining_strict <= len(left) - required <= CAP * remaining_strict):
            return 0
        total = 0
        for size in range(1, min(CAP, len(left)) + 1):
            for tail in combinations(left[1:], size - 1):
                group = (left[0], *tail)
                cost = costs[group]
                if not ((cost == 1 and remaining_strict) or (cost == 2 and counts[size])):
                    continue
                rest = tuple(label for label in left if label not in group)
                if cost == 2:
                    counts[size] -= 1
                total += visit(rest, remaining_strict - (cost == 1))
                if cost == 2:
                    counts[size] += 1
        return total

    return visit(tuple(range(n)), slots)


def tiny_packet(seed, sizes, mode):
    """Matched boundaries: break broad feasibility or split one strict component."""
    rng = random.Random(seed)
    n = sum(sizes) + 4
    alphabet = list(range(n))
    rng.shuffle(alphabet)
    groups = []
    cursor = 0
    for size in (*sizes, 2, 2):
        groups.append(alphabet[cursor:cursor + size])
        cursor += size
    if mode == "strict-break":
        groups = [*groups[:-1], groups[-1][:1], groups[-1][1:]]
    bodies = []
    for _ in range(2):
        body = []
        order = list(range(len(groups)))
        rng.shuffle(order)
        for index in order:
            block = groups[index][:]
            rng.shuffle(block)
            if index < len(sizes):
                run = 5 if mode == "broad-break" and index == 0 else 3
                body.extend(label for label in block for _ in range(run))
                body.extend(block * (5 - run))
            else:
                body.extend(block * 5)
        bodies.append(tuple(body))
    return n, tuple(bodies)


def literal_costs(bodies, n):
    """Direct bounded-offset oracle, using heredity to skip rejected supersets."""
    costs = {}
    for size in range(1, min(CAP, n) + 1):
        for block in combinations(range(n), size):
            floor = max((costs[pair] for pair in combinations(block, 2)), default=1) if size > 2 else 1
            costs[block] = next((lead for lead in range(floor, 3)
                                 if all(bounded_valid(body, block, lead) for body in bodies)), 3)
    return costs


def qualify(utc, deadline):
    rows = []
    for case in range(8):
        sizes = [(2, 2, 2), (2, 2, 3), (2, 3, 3)][case % 3]
        for mode in ("valid", "broad-break", "strict-break"):
            n, bodies = tiny_packet(257000 + case, sizes, mode)
            packet = Packet(bodies, n, deadline)
            columns = sorted(packet.strict_catalog(CAP, deadline))
            costs = literal_costs(bodies, n)
            assert columns == sorted(block for block, lead in costs.items() if lead == 1)
            rng = random.Random(257100 + case)
            weights = [rng.randrange(10) for _ in range(n)]
            certificates = [{"weights": weights, "total": sum(weights),
                             "max_strict": max(sum(weights[a] for a in group) for group in columns)},
                            {"weights": [0] * n, "total": 0, "max_strict": 0}]
            kept, loose, capacities = weight_menu(columns, certificates, n, 2, sum(sizes))
            old_kept, old_loose, _ = reduce_menu(columns, range(n), 2, sum(sizes), certificates)
            assert (kept, loose) == (old_kept, old_loose)
            broad = producer_menus(packet, columns, loose, sizes)
            assert set(broad) == {group for group, lead in costs.items()
                                  if lead == 2 and len(group) in sizes and set(group) <= set(loose)}
            partitions = groupings(n, 2, sizes, costs)
            expected = partitions > 0
            assert expected == (mode == "valid")
            filename = f"tiny_{len(rows):02d}.txt"
            (BULK / filename).write_text(payload(n, 2, sizes, kept, loose, capacities, broad),
                                         encoding="utf-8")
            rows.append({"file": filename, "n": n, "mode": mode, "sizes": sizes,
                         "oracle_fit": expected, "literal_covers": partitions,
                         "class_checks": len(costs)})
    write_json(BULK / "tiny.json", {"utc": utc, "fixtures": rows})
    print(f"tiny fixtures={len(rows)} class_checks={sum(r['class_checks'] for r in rows)}", flush=True)


def eye(utc, deadline, independent):
    prior = ROOT / "results/work/W237"
    strict_weight = read_json(prior / "weights_eye.json")
    tight = read_json(prior / "relaxed_tight.json")
    subset = read_json(prior / "weight_subsets_eye.json")
    previous_replay = read_json(prior / "replay_reduced.json")
    reference = read_json(prior / "relaxed_eye_3.json")
    csv = csv_bodies()
    physical = physical_bodies()
    assert csv == physical
    sig = signature(csv)
    assert all(source["signature"] == sig for source in (strict_weight, tight, reference))
    assert previous_replay["frame"] == {"body_cells": 1027, "raw_cells": 1036}
    original = reference["decisions"]["3"]["witness"]
    verified = [verify_witness(bodies, original, 83, 27, 3, 5) for bodies in (physical, csv)]
    original_sizes = sorted(len(block) for block, lead, _ in original if lead == 2)
    assert original_sizes == [5, 5, 5] and all(x["exceptions"] == 3 for x in verified)
    certificates = [strict_weight["strict"], *tight["decisions"]["3"]["weight_cuts"]]
    assert len(certificates) == subset["weight_conditions"] == 26
    phase_source = csv if independent else physical
    if independent:
        oracle = OffsetOracle(phase_source, 83, deadline)
        columns = independent_strict(oracle, 83)
    else:
        packet = Packet(phase_source, 83, deadline)
        columns = sorted(packet.strict_catalog(CAP, deadline))
    assert Counter(map(len, columns)) == {1: 83, 2: 749, 3: 3527, 4: 10196, 5: 20736}
    kept, loose, capacities = weight_menu(columns, certificates, 83, 24, 14)
    old_kept, old_loose, _ = reduce_menu(columns, range(83), 24, 14, certificates)
    assert (kept, loose) == (old_kept, old_loose)
    assert len(kept) == 2522 and list(loose) == subset["eligible_labels"]
    base, capacity, _ = capacities[0]
    lower = (sum(base) + capacity - 1) // capacity
    assert lower == 38
    sizes = (4, 5, 5)
    if independent:
        broad = independent_broad(oracle, columns, loose, sizes)
        cycles = None
    else:
        broad = producer_menus(packet, columns, loose, sizes)
        cycles = Counter()
        for lead in (1, 2):
            for cut in packet.cuts[lead].values():
                verify_cut(phase_source, lead, cut)
                cycles[f"{lead}/{len(cut[1])}"] += 1
    stem = "checked" if independent else "eye"
    content = payload(83, 24, sizes, kept, loose, capacities, broad)
    (BULK / f"{stem}.txt").write_text(content, encoding="utf-8")
    sha = hashlib.sha256(content.encode()).hexdigest()
    prior_counts = {k: subset[k] for k in ("tested_subsets", "surviving_subsets")}
    output = {"utc": utc, "body_signature": sig, "payload_sha256": sha,
              "strict_floor": lower, "strict_columns": len(columns), "kept": len(kept),
              "possible_loose": list(loose), "prior_subset_counts": prior_counts,
              "broad_bags_by_size": Counter(map(len, broad)), "replayed_cycles": cycles,
              "reference_witness": verified, "cpu_seconds": time.process_time(),
              "projected_required_columns": Counter(
                  sum(a in loose for a in group) for group in kept)}
    write_json(OUT / f"catalog_{stem}.json", output)
    print(json.dumps(output, sort_keys=True), flush=True)


def main():
    parser = ArgumentParser()
    parser.add_argument("stage", choices=("tiny", "eye", "checked"))
    parser.add_argument("--utc", required=True)
    parser.add_argument("--cpu", required=True, type=int)
    args = parser.parse_args()
    deadline = time.process_time() + args.cpu
    if args.stage == "tiny":
        qualify(args.utc, deadline)
    else:
        eye(args.utc, deadline, args.stage == "checked")


if __name__ == "__main__":
    main()
