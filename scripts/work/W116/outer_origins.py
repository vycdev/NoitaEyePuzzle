#!/usr/bin/env python3
"""Check independent inner offsets and independent outer start phases together."""

from collections import Counter
from itertools import combinations, product
import json
from random import Random
from time import process_time

import closure
import main
import resets
import schedules
import variable


N = main.N
AUX = (-2, -1)


def time_row(a, b, body_count):
    row = [b[1] - a[1]] + [0] * body_count
    row[a[0] + 1] -= 1
    row[b[0] + 1] += 1
    return tuple(row)


def scale_identity(body_count):
    return -1, *AUX, (1,) + (0,) * body_count


def classify(selected, modulus):
    rank, forced = variable.graph_oracle(selected, modulus)
    if AUX in forced:
        return "INCONSISTENT", rank, forced
    if forced:
        return "COLLISION", rank, forced
    return "UNKNOWN", rank, forced


def check_proof(selected, rank, forced, raw, modulus):
    audit_rank, audit_forced, proof = variable.reduce_rows(selected, modulus)
    assert (rank, forced) == (audit_rank, audit_forced)
    if proof:
        variable.verify_coefficients(proof, raw(proof), modulus)
        assert ((proof["source"], proof["target"]) == AUX) == (AUX in forced)
    return proof


def tiny():
    rng = Random("W116/I/tiny")
    counts = Counter()
    for packet in range(120):
        rows = [(j, rng.randrange(3), rng.randrange(3),
                 (rng.randrange(-7, 8), rng.randrange(2), rng.randrange(2)))
                for j in range(packet % 11)]
        eq = [scale_identity(2), *( (j, label_a, label_b, (d, int(b == 0) - int(a == 0), int(b == 1) - int(a == 1)))
                                    for j, label_a, label_b, (d, a, b) in rows)]
        status, rank, forced = classify(eq, 5)
        raw = {j: (a, b, shift) for j, a, b, shift in eq}
        check_proof(eq, rank, forced, lambda _: raw, 5)
        completions = []
        for glyphs in product(range(5), repeat=3):
            for phases in product(range(5), repeat=2):
                if all((glyphs[label_b] - glyphs[label_a] - d - phases[b] + phases[a]) % 5 == 0
                       for _, label_a, label_b, (d, a, b) in rows):
                    completions.append(glyphs)
        if not completions:
            assert status == "INCONSISTENT" and AUX in forced
        else:
            expected = {p for p in combinations(range(3), 2)
                        if all(chart[p[0]] == chart[p[1]] for chart in completions)}
            assert AUX not in forced and forced == expected
            assert status == ("COLLISION" if expected else "UNKNOWN")
        counts[status] += 1
        counts["literal_assignments"] += 5 ** 5
    return dict(counts)


def known_plants(pairs, closed):
    rows = []
    for i in range(6):
        rng = Random(f"W116/I/shift/{i}")
        offsets = [rng.randrange(15) for _ in main.LENGTHS]
        outer = [rng.randrange(N) for _ in main.LENGTHS]
        inner = resets.literal_clocks(offsets, main.LENGTHS, 5, 3)
        seed = f"W116/I/plant/{i}"
        base, _ = schedules.make_plant(pairs, inner, seed)
        source_rng = Random(seed)
        plugs = [source_rng.sample(range(N), N) for _ in range(3)]
        wheel = source_rng.sample(range(N), N)
        rank = {label: i for i, label in enumerate(wheel)}
        cipher = []
        for b, (panel, clocks) in enumerate(zip(base, inner)):
            deck = wheel[outer[b]:] + wheel[:outer[b]]
            output = []
            for t, (glyph, setting) in enumerate(zip(panel, clocks)):
                token = plugs[setting].index((rank[glyph] - t) % N)
                output.append(wheel[(rank[glyph] + outer[b]) % N])
                assert output[-1] == deck[plugs[setting][token]]
                deck = deck[1:] + deck[:1]
            cipher.append(output)
        eqs = [scale_identity(len(main.LENGTHS))]
        for j, (a, b, _) in enumerate(closed):
            if inner[a[0]][a[1]] == inner[b[0]][b[1]]:
                left, right = cipher[a[0]][a[1]], cipher[b[0]][b[1]]
                assert (rank[right] - rank[left] - (b[1] - a[1]) - outer[b[0]] + outer[a[0]]) % N == 0
                eqs.append((j, left, right, time_row(a, b, len(main.LENGTHS))))
        state, rank, forced = classify(eqs, N)
        assert state == "UNKNOWN" and not forced
        assert (rank, forced) == variable.reduce_rows(eqs, N)[:2]
        rows.append({"inner_origins": offsets, "outer_origins": outer, "equations": len(eqs) - 1, "rank": rank})
    return rows


def bounded_trial(pairs, closed, groups, regmap, bodies, physical, deadline):
    count = len(main.LENGTHS)
    auxiliary = scale_identity(count)
    expressions = tuple((i, bodies[a[0]][a[1]], bodies[b[0]][b[1]], time_row(a, b, count))
                        for i, (a, b, _) in enumerate(closed))
    direct = {tuple(sorted((a, b))) for a, b, _ in pairs}

    def equations(mask):
        return [auxiliary, *(expressions[i] for i in resets.bit_indices(mask))]

    def raw(proof):
        terms = {}
        for i, _ in proof["equation_terms"]:
            if i == -1:
                terms[i] = auxiliary[1:]
                continue
            a, b, _ = closed[i]
            closure.check_physical_path(closed[i], pairs, regmap)
            # Count per-body starts as plus at destination and minus at origin.
            adjusted = (b[1] - a[1], *(int(b[0] == k) - int(a[0] == k) for k in range(count)))
            terms[i] = (physical[a[0]][a[1]], physical[b[0]][b[1]], adjusted)
        return terms

    possible, local, receipts = [], [], []
    for group in groups:
        survivors, certs = [], {}
        unique, assignments = Counter(), Counter()
        for mask, (origins, multiplicity) in resets.schedules_by_mask(closed, group, 5, 3).items():
            if process_time() >= deadline:
                return {"status": "CAP_LOCAL", "completed_groups": local, "partial_group": dict(unique)}
            expanded = resets.expand_offsets(group, origins, count)
            assert resets.independently_selected(closed, expanded, group, main.LENGTHS, 5, 3) == mask
            active = equations(mask)
            status, rank, forced = classify(active, N)
            unique[status] += 1
            assignments[status] += multiplicity
            if status == "UNKNOWN":
                direct_count = sum(tuple(sorted(closed[i][:2])) in direct for i in resets.bit_indices(mask))
                survivors.append((direct_count, len(active) - 1, mask, origins, multiplicity))
            else:
                proof = check_proof(active, rank, forced, raw, N)
                assert proof
                certs[mask] = {"kind": status, "proof": proof}
        survivors.sort(key=lambda row: (-row[0], -row[1], row[2]))
        possible.append(survivors)
        local.append({"bodies": group, "unique_masks": dict(unique), "assignments": dict(assignments)})
        receipts.append(certs)
        print(f"outer origins group {group}: {dict(assignments)}", flush=True)
    exams = []
    grade = "IMPOSSIBLE"
    for direct_count, edge_count, mask, a, b in resets.joint_candidates(*possible):
        if process_time() >= deadline:
            grade = "CAP_JOINT"
            break
        offsets = [0] * count
        for bodies_in_group, row in zip(groups, (a, b)):
            for i, origin in zip(bodies_in_group, row[3]):
                offsets[i] = origin
        assert resets.independently_selected(closed, offsets, range(count), main.LENGTHS, 5, 3) == mask
        active = equations(mask)
        state, rank, forced = classify(active, N)
        proof = check_proof(active, rank, forced, raw, N)
        exams.append({"mask": mask, "direct": direct_count, "closure": edge_count, "rank": rank,
                      "status": state, "proof": proof, "offsets": offsets, "multiplicity": a[4] * b[4]})
        if state == "UNKNOWN":
            grade = state
            break
    return {"status": grade, "local": local,
            "untested_joint_masks": len(possible[0]) * len(possible[1]) - len(exams), "tested_joint_masks": len(exams),
            "last_joint": exams[-1] if exams else None, "details": linked_details(receipts, exams[:-1])}


def linked_details(certs, exams):
    details = {"local": certs, "joint": exams}
    data = json.dumps(details, separators=(",", ":"), sort_keys=True).encode("utf-8") + b"\n"
    if len(data) < 750000:
        return details
    dest = main.ROOT / "generated/work_W116/outer_origins_detail.json"
    with dest.open("xb") as handle:
        handle.write(data)
    return {"path": str(dest.relative_to(main.ROOT)), "bytes": len(data), "sha256": main.digest(data)}


def run():
    start = process_time()
    atlas, pairs, tags, regmap, _ = main.load_geometry()
    closed, _ = closure.closed_pairs(pairs, regmap)
    groups = tuple(tuple(sorted({a[0] for left, right, names in pairs if any(tag in cores for tag in names)
                                 for a in (left, right)})) for cores in tags)
    control = tiny()
    plants = known_plants(pairs, closed)
    inputs, bodies, physical = main.load_eye()
    result = bounded_trial(pairs, closed, groups, regmap, bodies, physical, process_time() + 420)
    result.update(tiny=control, controls=plants, atlas_sha256=main.digest(atlas),
                  input_sha256={path: main.digest(data) for path, data in inputs.items()},
                  code_sha256=main.digest(main.Path(__file__).read_bytes()), cpu_s=process_time() - start)
    main.dump("outer_origins.json", result)
    print(f"outer origins: {result['status']}; {result['cpu_s']:.3f} CPU s")


if __name__ == "__main__":
    run()
