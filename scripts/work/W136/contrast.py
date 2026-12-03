"""Joint start-group limits and exact tests of the two witnessed shuffles."""

from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path
import random
import time

from activation import certificate
from controls import ALPHABET, LINKED, PERIOD, matched_null
from count_sources import falling
from group_pruning import Verified, audit_partitions, wall_limit
from groups import order_splits, origins_for
from literal import check_roles, physical_bodies, supports
from roles import bits
from run import CPU_LIMIT, NOTE, OUT, compare_witness, digest, earlier_cpu, read, utc
from search import Capped


def normalize(origins):
    return tuple((phase - origins[0]) % PERIOD for phase in origins)


def joint(engine, deadline, first_only):
    counts = Counter()
    witnesses = []
    period = engine.period
    body_count = engine.packed.n
    anchor_size = body_count - 4
    nominal = 0

    def visit(placed, pending, word):
        if not pending:
            witnesses.append(origins_for(*zip(*placed), body_count))
            return first_only
        group = pending[0]
        used = sum(1 << phase for _, phase in placed)
        mask = engine.mask & ~used
        domains = []
        for earlier, shift in placed:
            allowed, offsets = engine.allowed(earlier, group, deadline)
            mask &= engine.rotate(allowed, shift)
            domains.append((shift, offsets))
        domain = [bit.bit_length() - 1 for bit in bits(mask)]
        assert domain == [phase for phase in range(period) if not used & (1 << phase)
                          and all((phase - shift) % period in allowed for shift, allowed in domains)]
        branches_left = len(pending) - 1
        per_branch = falling(period - len(placed) - 1, branches_left)
        counts["pair_excluded"] += (period - len(placed) - len(domain)) * per_branch
        for offset in domain:
            wall_limit(deadline)
            next_placed = (*placed, (group, offset))
            grown = word | engine.packed.rotated(group, offset)
            result = engine.checked(grown, next_placed)
            if result == "passes" and visit(next_placed, pending[1:], grown):
                return True
            if result != "passes":
                counts[result] += per_branch
        return False

    try:
        for group in range(1, engine.packed.full):
            if bin(group).count("1") != anchor_size:
                continue
            rest = [1 << i for i in range(body_count) if not group & (1 << i)]
            for one, two in combinations(rest, 2):
                wall_limit(deadline)
                pending = [one | two, *(mask for mask in rest if mask not in (one, two))]
                counts["partitions"] += 1
                nominal += falling(period - 1, 3)
                if any(engine.packed.grades[part] != "passes" for part in (group, *pending)):
                    counts["group_excluded"] += falling(period - 1, 3)
                    continue
                pending.sort(key=lambda mask: (len(engine.allowed(group, mask, deadline)[1]), mask))
                if visit(((group, 0),), pending, engine.packed.base[group]):
                    return "witness", counts, witnesses
    except Capped:
        return "capped", counts, witnesses
    assert nominal == sum(counts.values()) - counts["partitions"] + len(witnesses)
    return "exhausted", counts, witnesses


def tiny(deadline):
    rng = random.Random("W136|joint-tiny")
    trials = Counter()
    for number in range(16):
        period = rng.randrange(4, 6)
        if number % 2:
            starts = [0, 0, 1, 1, 2, 3]
            rng.shuffle(starts)
            packet = []
            for origin in starts:
                body = []
                last = None
                for t in range(rng.randrange(period, period + 3)):
                    role = rng.choice([role for role in range(3) if (last, role) not in LINKED])
                    body.append((origin + t + (1, 0, -1)[role]) % period)
                    last = role
                packet.append(tuple(body))
        else:
            packet = tuple(tuple(rng.randrange(period) for _ in range(rng.randrange(1, period + 2)))
                           for _ in range(6))
        engine = Verified(packet, period, 3)
        expected = set()
        for suffix in product(range(period), repeat=5):
            origins = (0, *suffix)
            groups = Counter(origins)
            if sorted(groups.values()) != [1, 1, 2, 2]:
                continue
            trials["direct_candidates"] += 1
            if check_roles(supports(packet, period, origins), 3)[0] == "passes":
                for phase, size in groups.items():
                    if size == 2:
                        expected.add(tuple((shift - phase) % period for shift in origins))
        status, _, witnesses = joint(engine, deadline, first_only=False)
        assert status == "exhausted" and set(witnesses) == expected
        assert len(witnesses) == len(expected)
        assert not number % 2 or witnesses
        trials["cases"] += 1
        trials["witnesses"] += len(witnesses)
    return dict(trials)


def null_case(packet, original, number, seeded_witness, deadline):
    generated, attempts = matched_null(packet, number)
    assert attempts == original["attempts"]
    assert digest(b"".join(map(bytes, generated))) == original["packet_sha256"]
    engine = Verified(generated, PERIOD, ALPHABET)
    first = normalize(seeded_witness)
    assert compare_witness(generated, engine.engine, first)["status"] == "passes"
    lower = 1 if engine.packed.grades[-1] == "passes" else 2
    upper = len(set(first))
    data = {"number": number, "base_witness": first, "activation": [certificate(generated, first, deadline)]}
    if lower == 1:
        common = (0,) * len(generated)
        assert compare_witness(generated, engine.engine, common)["status"] == "passes"
        data.update(minimum_distinct_origins=[1, 1], new_witness=common)
        data["activation"].append(certificate(generated, common, deadline))
        return data
    pairs = order_splits(len(packet), 2)
    left = engine.packed.search(pairs, deadline, first_only=False)
    right = engine.literal.search(pairs, deadline, first_only=False)
    if "capped" not in (left[0], right[0]):
        assert left == right
        if not left[2]:
            lower = max(lower, 3)
    data["two_origins"] = {"status": [left[0], right[0]], "witnesses": len(left[2]), "counts": left[1]}
    second = left[2][0] if left[2] else None
    if second:
        upper = min(upper, 2)
    elif upper > 3 and left[0] == right[0] == "exhausted":
        status, counts, witnesses = engine.all_three(audit_partitions(len(packet)), deadline, first_only=True)
        data["three_origins"] = {"status": status, "counts": counts, "witnesses": len(witnesses)}
        if witnesses:
            second = witnesses[0]
            upper = 3
        elif status == "exhausted":
            lower = max(lower, 4)
    if second:
        assert compare_witness(generated, engine.engine, second)["status"] == "passes"
        data["new_witness"] = second
        data["activation"].append(certificate(generated, second, deadline))
    data["minimum_distinct_origins"] = [lower, upper]
    return data


def main():
    begin = time.process_time()
    start_utc = utc()
    wall = time.perf_counter()
    previous_cpu = earlier_cpu() + read("groups_attempt")["cpu_seconds_charged"]
    for stage in ("beam", "activation", "residue_null", "groups", "sharing_null", "source_counts", "group_pruning"):
        previous_cpu += read(stage)["cpu_seconds"]
    deadline = begin + CPU_LIMIT - previous_cpu - 2
    data = {"tiny": tiny(deadline)}
    packet = physical_bodies()
    engine = Verified(packet, PERIOD, ALPHABET)
    status, counts, witnesses = joint(engine, min(time.process_time() + 110, deadline), first_only=True)
    data["eyes"] = {"status": status, "counts": counts, "nominal_tuples": 401708160}
    if witnesses:
        origins = normalize(witnesses[0])
        assert sorted(Counter(origins).values()) == [1, 1, 2, 5]
        witness = compare_witness(packet, engine.engine, origins)
        assert witness["status"] == "passes"
        data["eyes"].update(witness=witness, activation=certificate(packet, origins, deadline))
    original = {row["number"]: row for row in read("nulls")["rows"]}
    beam = {row["number"]: row["witness"] for row in read("beam")["rows"] if row["case"] == "null"}
    seeded = {3: original[3]["tree"]["survivors"][0], 5: beam[5]["origins"]}
    data["nulls"] = []
    for number, witness in seeded.items():
        if time.process_time() >= deadline:
            data["nulls"].append({"number": number, "status": "aggregate cap"})
            continue
        data["nulls"].append(null_case(packet, original[number], number, witness,
                                       min(time.process_time() + 125, deadline)))
    protocol = NOTE.read_text().split("### Follow-up H")[1].split("\n##", 1)[0].strip()
    cpu = time.process_time() - begin
    assert previous_cpu + cpu < CPU_LIMIT
    data.update(
        protocol_sha256=digest(protocol.encode()), script_sha256=digest(Path(__file__).read_bytes()),
        cpu_seconds=cpu, previous_cpu_seconds=previous_cpu,
        start_utc=start_utc, end_utc=utc(), wall_seconds=time.perf_counter() - wall,
    )
    output = OUT / "contrast.json"
    assert not output.exists()
    output.write_text(json.dumps(data, separators=(",", ":"), sort_keys=True) + "\n")
    print("joint bounds and controls", data["eyes"]["status"],
          [(row["number"], row.get("minimum_distinct_origins")) for row in data["nulls"]],
          data["start_utc"], data["end_utc"], round(cpu, 3), flush=True)


if __name__ == "__main__":
    main()
