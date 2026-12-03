#!/usr/bin/env python3
"""Bound the number of inner settings with arbitrary periodic outer steps."""

from collections import Counter
import json
from random import Random
from time import process_time

import closure
import dwell
import main
import schedules
import variable


N = main.N
PERIOD = schedules.PERIOD
ALL = schedules.ALL


def plant_for_word(pairs, word, seed):
    clock = schedules.active_row_clocks(word)
    source_seed = seed + "/source"
    base, _ = schedules.make_plant(pairs, clock, source_seed)
    source_rng = Random(source_seed)
    decoder = [source_rng.sample(range(N), N) for _ in range(3)]
    original_wheel = source_rng.sample(range(N), N)
    tokens = tuple(tuple(decoder[q].index((original_wheel.index(glyph) - t) % N)
                         for t, (q, glyph) in enumerate(zip(clocks, cipher))) for clocks, cipher in zip(clock, base))
    assert all(tokens[a[0]][a[1]] == tokens[b[0]][b[1]] for a, b, _ in pairs)
    rng = Random(seed)
    decks = [rng.sample(range(N), N) for _ in range(3)]
    steps = [tuple(rng.randrange(1, N) for _ in range(PERIOD)) for _ in range(3)]
    offsets = [[rng.randrange(N) for _ in base] for _ in range(3)]
    inner = [rng.sample(range(N), N) for _ in range(3)]
    cipher = []
    for b, (plaintext, clocks) in enumerate(zip(tokens, clock)):
        rotating = [deck[offsets[s][b]:] + deck[:offsets[s][b]] for s, deck in enumerate(decks)]
        output = []
        for t, (letter, setting) in enumerate(zip(plaintext, clocks)):
            turn, r = divmod(t, PERIOD)
            displacement = turn * sum(steps[setting]) + sum(steps[setting][:r]) + offsets[setting][b]
            output.append(decks[setting][(displacement + inner[setting][letter]) % N])
            assert output[-1] == rotating[setting][inner[setting][letter]]
            rotating = [deck[steps[i][r]:] + deck[:steps[i][r]] for i, deck in enumerate(rotating)]
        cipher.append(tuple(output))
    return tuple(cipher)


def raw_equations(closed, bodies):
    return tuple((i, bodies[a[0]][a[1]], bodies[b[0]][b[1]], variable.increment(a, b, 0, True))
                 for i, (a, b, _) in enumerate(closed))


def selected_equations(equations, requirements, block):
    return [eq for eq, residues in zip(equations, requirements) if block & residues == residues]


def calibration(e_record, d_record, pairs, closed, requirements):
    assert len(e_record["plants"]) == len(d_record["controls"]) == 6
    assert all(not eq["forced_pairs"] for plant in e_record["plants"] for scope in plant["arms"].values() for eq in scope)
    assert all(all(state in {"SAT", "SPARSE"} for state in chart)
               for plant in d_record["controls"] for chart in plant["statuses"])
    controls = []
    for i, sizes in enumerate(((1, 2, 12), (1, 5, 9), (2, 5, 8), (3, 4, 8), (4, 4, 7), (4, 5, 6))):
        residues = Random(f"W116/G/schedule/{i}").sample(range(PERIOD), PERIOD)
        blocks, cursor = [], 0
        for size in sizes:
            blocks.append(schedules.mask(residues[cursor:cursor + size]))
            cursor += size
        clock = schedules.word_from(blocks, PERIOD)
        packet = plant_for_word(pairs, clock, f"W116/G/plant/{i}")
        all_equations = raw_equations(closed, packet)
        supports = []
        for block in blocks:
            eqs = selected_equations(all_equations, requirements, block)
            rank, forced = variable.graph_oracle(eqs, N)
            assert (rank, forced) == variable.reduce_rows(eqs, N)[:2] and not forced
            supports.append({"rank": rank, "equations": len(eqs)})
        controls.append({"blocks": blocks, "sizes": sizes, "supports": supports})
    return controls


def details_for(minimal, tags):
    contents = {"minimal_obstructions": minimal, "subset_tags": "".join(tags)}
    b = json.dumps(contents, separators=(",", ":"), sort_keys=True).encode("utf-8") + b"\n"
    if len(b) < 750000:
        return contents
    path = main.ROOT / "generated/work_W116/flex_details.json"
    with path.open("xb") as handle:
        handle.write(b)
    return {"path": str(path.relative_to(main.ROOT)), "bytes": len(b), "sha256": main.digest(b)}


def experiment(pairs, closed, regmap, requirements, bodies, physical, deadline):
    equations = raw_equations(closed, bodies)
    tags = ["?"] * (ALL + 1)
    tags[0] = "-"
    forbidden, minimal = set(), {}
    audited_available = 0
    for block in range(1, ALL + 1):
        if process_time() >= deadline - 30:
            break
        if any((block ^ bit) in forbidden for bit in (1 << r for r in range(PERIOD)) if block & bit):
            forbidden.add(block)
            tags[block] = "P"
            continue
        selected = selected_equations(equations, requirements, block)
        rank, forced = variable.graph_oracle(selected, N)
        if not forced:
            tags[block] = "A"
            if bin(block).count("1") >= 5:
                assert variable.reduce_rows(selected, N)[:2] == (rank, forced)
                audited_available += 1
            continue
        forbidden.add(block)
        tags[block] = "X"
        new_rank, new_forced, proof = variable.reduce_rows(selected, N)
        assert (rank, forced) == (new_rank, new_forced) and proof
        terms = {}
        for i, _ in proof["equation_terms"]:
            a, b, _ = closed[i]
            assert requirements[i] & block == requirements[i]
            closure.check_physical_path(closed[i], pairs, regmap)
            terms[i] = (physical[a[0]][a[1]], physical[b[0]][b[1]], variable.clock_for_replay(a, b, 0, True))
        variable.verify_coefficients(proof, terms, N)
        minimal[block] = {"support": len(selected), "rank": rank, "proof": proof}
    proven_forbidden = {block | other for block in minimal for other in dwell.subsets(ALL ^ block)}
    assert forbidden <= proven_forbidden
    admissible = set(range(1, ALL + 1)) - proven_forbidden
    local_status = {"subset_summary": dict(Counter(tags[1:])), "audited_available": audited_available,
                    "forbidden_supersets_after_propagation": len(proven_forbidden),
                    "details": details_for(minimal, tags)}
    try:
        dp = dwell.fast_count(admissible, PERIOD, deadline)
        counts = dp[-1]
        assert counts == dwell.replay_count(admissible, PERIOD, deadline)
    except TimeoutError:
        return {**local_status, "status": "CAP_PARTITIONS"}
    minimum = next(i for i, count in enumerate(counts) if count)
    partition = next(dwell.fixed_cardinality(admissible, dp, ALL, minimum))
    verified = []
    for block in partition:
        selected = selected_equations(equations, requirements, block)
        rank, forced = variable.graph_oracle(selected, N)
        assert (rank, forced) == variable.reduce_rows(selected, N)[:2]
        verified.append({"block": block, "rank": rank, "forced_pairs": len(forced), "support": len(selected)})
    return {**local_status, "status": "COMPLETE" if "?" not in tags else "PARTIAL_SUBSETS",
            "partition_counts": dict(enumerate(counts)), "minimum_not_certified_impossible": minimum,
            "example_partition": verified, "available_size": dict(Counter(bin(mask).count("1") for mask in admissible))}


def run():
    start = process_time()
    atlas, pairs, _, regmap, _ = main.load_geometry()
    closed, _ = closure.closed_pairs(pairs, regmap)
    requirements = tuple((1 << (a[1] % PERIOD)) | (1 << (b[1] % PERIOD)) for a, b, _ in closed)
    e, d = (json.loads((main.OUT / (stem + ".json")).read_bytes()) for stem in ("variable", "dwell"))
    assert e["atlas_sha256"] == d["atlas_sha256"] == main.digest(atlas)
    plants = calibration(e, d, pairs, closed, requirements)
    raw, bodies, physical = main.load_eye()
    result = experiment(pairs, closed, regmap, requirements, bodies, physical, process_time() + 360.0)
    result.update(plants=plants, atlas_sha256=main.digest(atlas),
                  input_sha256={path: main.digest(data) for path, data in raw.items()},
                  code_sha256=main.digest(main.Path(__file__).read_bytes()), cpu_s=process_time() - start)
    main.dump("flex.json", result)
    print(f"flex: {result['status']}; {result['cpu_s']:.3f} CPU s")


if __name__ == "__main__":
    run()
