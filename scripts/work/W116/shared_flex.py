#!/usr/bin/env python3
"""Cover uneven clock partitions with physical affine certificates for a shared wheel."""

from collections import Counter
import gzip
from itertools import combinations
import json
from random import Random
from time import process_time

import audit
import closure
import dwell
import flex
import main
import schedules
import variable


PERIOD = 15
N = 83


def coarsen(required, allowed, width, count):
    """Independently enumerate allowed color classes of the required residue components."""
    current = [{r} for r in range(width)]
    for a, b in required:
        merged = current[a] | current[b]
        for r in merged:
            current[r] = merged
    parts = sorted({schedules.mask(group) for group in current}, key=lambda block: (-bin(block).count("1"), block))

    def generate(at, slots):
        if count - len(slots) > len(parts) - at:
            return
        if at == len(parts):
            yield tuple(sorted(slots))
            return
        must_stay = parts[at]
        for i, block in enumerate(slots):
            union = block | must_stay
            if union in allowed:
                yield from generate(at + 1, (*slots[:i], union, *slots[i + 1:]))
        if len(slots) < count and must_stay in allowed:
            yield from generate(at + 1, (*slots, must_stay))

    return generate(0, ())


def covering(constraints, index):
    cover = index[None]
    for requirement in constraints:
        cover &= index[requirement]
    return cover


def bits_for_partitions(partitions, width):
    pairs = tuple(combinations(range(width), 2))
    buffers = {pair: bytearray((len(partitions) + 7) // 8) for pair in pairs}
    for i, partition in enumerate(partitions):
        byte, bit = divmod(i, 8)
        for block in partition:
            slots = [j for j in range(width) if (block >> j) & 1]
            for pair in combinations(slots, 2):
                buffers[pair][byte] |= 1 << bit
    return {None: (1 << len(partitions)) - 1,
            **{pair: int.from_bytes(data, "little") for pair, data in buffers.items()}}


def tiny():
    rng = Random("W116/M/tiny")
    parts = sorted(tuple(sorted(p)) for p in schedules.balanced_partitions(4, 2))
    allowed = {1 << r for r in range(4)} | {block for part in parts for block in part}
    fixed = bits_for_partitions(parts, 4)
    totals = Counter()
    for i in range(96):
        raw = [(rng.randrange(4), rng.randrange(4), rng.randrange(3), rng.randrange(3),
                (rng.randrange(5), rng.randrange(5))) for _ in range(i % 11)]
        for p in parts:
            word = schedules.word_from(p, 4)
            active = [(j, a, b, delta) for j, (ra, rb, a, b, delta) in enumerate(raw) if word[ra] == word[rb]]
            rank, forced, proof = variable.reduce_rows(active, 5)
            assert (rank, forced) == variable.graph_oracle(active, 5)
            if proof:
                required = {tuple(sorted(raw[j][:2])) for j, _ in proof["equation_terms"] if raw[j][0] != raw[j][1]}
                mask = covering(required, fixed)
                literal_coverage = set(coarsen(required, allowed, 4, 2))
                assert literal_coverage == {part for p_id, part in enumerate(parts) if (mask >> p_id) & 1}
                for part in literal_coverage:
                    phase = schedules.word_from(part, 4)
                    eq = [(j, a, b, delta) for j, (ra, rb, a, b, delta) in enumerate(raw) if phase[ra] == phase[rb]]
                    assert (proof["source"], proof["target"]) in variable.graph_oracle(eq, 5)[1]
                totals["independent_coverage_checks"] += 1
            totals["partition_cases"] += 1
    return dict(totals)


def common_plant(pairs, closed, i, sizes):
    order = Random(f"W116/M/schedule/{i}").sample(range(PERIOD), PERIOD)
    blocks, cursor = [], 0
    for size in sizes:
        blocks.append(schedules.mask(order[cursor:cursor + size]))
        cursor += size
    word = schedules.word_from(blocks, PERIOD)
    seed = f"W116/M/plant/{i}"
    clock = schedules.active_row_clocks(word)
    supplied, _ = schedules.make_plant(pairs, clock, seed)
    rng = Random(seed)
    inner = [rng.sample(range(N), N) for _ in range(3)]
    wheel = rng.sample(range(N), N)
    coords = {g: pos for pos, g in enumerate(wheel)}
    jumps = [rng.randrange(1, N) for _ in range(PERIOD)]
    starts = [rng.randrange(N) for _ in supplied]
    output = []
    for b, (panel, stages) in enumerate(zip(supplied, clock)):
        deck = wheel[starts[b]:] + wheel[:starts[b]]
        body = []
        for t, (g, stage) in enumerate(zip(panel, stages)):
            token = inner[stage].index((coords[g] - t) % N)
            q, r = divmod(t, PERIOD)
            slot = (q * sum(jumps) + sum(jumps[:r]) + starts[b] + inner[stage][token]) % N
            body.append(wheel[slot])
            assert body[-1] == deck[inner[stage][token]]
            deck = deck[jumps[r]:] + deck[:jumps[r]]
        output.append(body)
    active = [eq for eq, (a, b, _) in zip(flex.raw_equations(closed, output), closed)
              if word[a[1] % PERIOD] == word[b[1] % PERIOD]]
    rank, forced = variable.graph_oracle(active, N)
    assert (rank, forced) == variable.reduce_rows(active, N)[:2] and not forced
    return {"blocks": blocks, "rank": rank, "equations": len(active)}


def normalized_requirements(closed):
    return tuple(tuple(sorted((a[1] % PERIOD, b[1] % PERIOD))) for a, b, _ in closed)


def experiment(pairs, closed, regmap, bodies, physical, g_result, scan_limit):
    proof_set = audit.linked(g_result["details"], "flex_details.json")
    allowed = {i for i, status in enumerate(proof_set["subset_tags"][1:], 1) if status == "A"}
    n, iterator = audit.counts(allowed, 3, listing=True)
    assert n == g_result["partition_counts"]["3"] == 374474
    all_requirements = normalized_requirements(closed)
    requirement_count = Counter(all_requirements)

    def support(partition):
        clock = schedules.word_from(partition, PERIOD)
        return sum(count for (a, b), count in requirement_count.items() if clock[a] == clock[b])

    partitions = sorted((tuple(sorted(s)) for s in iterator), key=lambda s: (-support(s), s))
    assert len(set(partitions)) == n
    index = bits_for_partitions(partitions, PERIOD)
    ids = {part: i for i, part in enumerate(partitions)}
    equations = flex.raw_equations(closed, bodies)
    remaining, tested, covered = index[None], 0, 0
    unknowns, records = [], []
    while remaining and process_time() < scan_limit:
        next_index = (remaining & -remaining).bit_length() - 1
        partition = partitions[next_index]
        clock = schedules.word_from(partition, PERIOD)
        active = [eq for (a, b), eq in zip(all_requirements, equations) if clock[a] == clock[b]]
        rank, forced = variable.graph_oracle(active, N)
        checked_rank, checked_forced, proof = variable.reduce_rows(active, N)
        assert (rank, forced) == (checked_rank, checked_forced)
        tested += 1
        if proof:
            eqs = {}
            requirements = set()
            for i, _ in proof["equation_terms"]:
                a, b, _ = closed[i]
                closure.check_physical_path(closed[i], pairs, regmap)
                eqs[i] = (physical[a[0]][a[1]], physical[b[0]][b[1]], variable.clock_for_replay(a, b, 0, True))
                r, s = all_requirements[i]
                assert clock[r] == clock[s]
                if r != s:
                    requirements.add((r, s))
            variable.verify_coefficients(proof, eqs, N)
            scope = covering(requirements, index)
            assert scope & (1 << next_index)
            gain = bin(scope & remaining).count("1")
            remaining &= ~scope
            covered += gain
            records.append({"partition": partition, "requirements": sorted(requirements), "proof": proof, "gain": gain})
        else:
            unknowns.append(partition)
            remaining &= ~(1 << next_index)
    new_work_cpu = process_time()
    audit_deadline = new_work_cpu + 120.0
    independent = index[None]
    verified = 0
    unknown_bits = sum(1 << ids[p] for p in unknowns)
    for row in records:
        required = tuple(map(tuple, row["requirements"]))
        expected = covering(required, index)
        for p in coarsen(required, allowed, PERIOD, 3):
            pos = ids[p]
            assert (expected >> pos) & 1
            expected ^= 1 << pos
            if process_time() >= audit_deadline:
                break
        if process_time() >= audit_deadline:
            break
        assert expected == 0
        scope = covering(required, index)
        assert not scope & unknown_bits
        independent &= ~scope
        verified += 1
    still = bin(independent).count("1")
    audit_covered = n - still
    filepath = main.ROOT / "generated/work_W116/shared_flex_proofs.jsonl.gz"
    with filepath.open("xb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as writer:
            for row in records:
                writer.write(json.dumps(row, separators=(",", ":")).encode("utf-8") + b"\n")
    data = filepath.read_bytes()
    return {"status": "COMPLETE" if still == len(unknowns) else "CAP", "nominated": tested,
            "certificates": len(records), "independently_replayed_certificates": verified,
            "raw_covered": covered, "audited_covered": audit_covered, "unresolved": len(unknowns),
            "unverified_or_unrun": still - len(unknowns), "first_unresolved": unknowns[0] if unknowns else None,
            "raw_remaining": bin(remaining).count("1"), "coverage_audit_cpu_s": process_time() - new_work_cpu,
            "details": {"path": str(filepath.relative_to(main.ROOT)), "bytes": len(data), "sha256": main.digest(data)}}


def run():
    start = process_time()
    atlas, pairs, _, regmap, _ = main.load_geometry()
    closed, _ = closure.closed_pairs(pairs, regmap)
    prior = audit.load("flex")
    small = tiny()
    plants = [common_plant(pairs, closed, i, sizes)
              for i, sizes in enumerate(((1, 2, 12), (1, 5, 9), (2, 5, 8), (3, 4, 8), (4, 4, 7), (4, 5, 6)))]
    raw, bodies, physical = main.load_eye()
    assert prior["input_sha256"] == {path: main.digest(data) for path, data in raw.items()}
    result = experiment(pairs, closed, regmap, bodies, physical, prior, process_time() + 540.0)
    result.update(tiny=small, plants=plants, atlas_sha256=main.digest(atlas),
                  code_sha256=main.digest(main.Path(__file__).read_bytes()), cpu_s=process_time() - start)
    main.dump("shared_flex.json", result)
    print(f"shared flex: {result['status']}; {result['cpu_s']:.3f} CPU s")


if __name__ == "__main__":
    run()
