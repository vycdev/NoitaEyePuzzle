"""Classify every atlas-row subset by monotone rank-collision certificates."""

import time
from collections import Counter

from periodic_copies import add_scaled, atlas_scopes, plant
from phase_cycles import PHASE_COLUMNS, edge_equation, pair_offsets, project
from routes import N
from screen import ATLAS, GENERATED, NOTE, RESULTS, SEED, pin, read_atlas, read_eyes, write_json

UNKNOWN, PASSES_TEST, COLLISION = range(3)


def size(mask):
    return bin(mask).count("1")


def submasks(mask):
    remaining = mask
    while remaining:
        yield remaining
        remaining = (remaining - 1) & mask
    yield 0


def members(mask):
    while mask:
        bit = mask & -mask
        yield bit
        mask ^= bit


def classify(width, oracle, deadline):
    full = (1 << width) - 1
    grade = bytearray(full + 1)
    queries = {}
    lower, upper = [], []

    def evaluate(mask):
        if time.perf_counter() > deadline:
            raise TimeoutError
        if grade[mask] != UNKNOWN:
            return grade[mask] == COLLISION
        if mask not in queries:
            queries[mask] = oracle(mask)
        return queries[mask]

    try:
        masks = sorted(range(full + 1), key=lambda mask: (size(mask), mask), reverse=True)
        for mask in masks:
            if grade[mask] != UNKNOWN:
                continue
            if evaluate(mask):
                minimal = mask
                for bit in members(mask):
                    if evaluate(minimal ^ bit):
                        minimal ^= bit
                for addition in submasks(full ^ minimal):
                    superset = minimal | addition
                    assert grade[superset] != PASSES_TEST
                    grade[superset] = COLLISION
                lower.append(minimal)
            else:
                for subset in submasks(mask):
                    assert grade[subset] != COLLISION
                    grade[subset] = PASSES_TEST
                upper.append(mask)
            if (len(lower) + len(upper)) % 100 == 0:
                print("Boundary sets", len(lower), len(upper), "oracle calls", len(queries), flush=True)
    except TimeoutError:
        return grade, lower, upper, len(queries), False
    assert UNKNOWN not in grade
    return grade, lower, upper, len(queries), True


def verify_lattice(width, grade, lower, upper):
    domain = 1 << width
    low, high = bytearray(domain), bytearray(domain)
    for mask in lower:
        low[mask] = 1
    for mask in upper:
        high[mask] = 1
    for bit_position in range(width):
        bit = 1 << bit_position
        for lower_half in range(0, domain, 2 * bit):
            for below in range(lower_half, lower_half + bit):
                above = below | bit
                low[above] |= low[below]
                high[below] |= high[above]
    assert all(lo + hi == 1 for lo, hi in zip(low, high))
    assert all(g == (COLLISION if lo else PASSES_TEST) for g, lo in zip(grade, low))
    full = domain - 1
    assert all(all(not low[mask ^ bit] for bit in members(mask)) for mask in lower)
    assert all(all(not high[mask | bit] for bit in members(full ^ mask)) for mask in upper)


def collision_of(equations, glyph_base):
    """Fast echelon decision, with projection onto ranks and no key assignments."""
    pivots = {}
    for source in equations:
        row = source.copy()
        while row:
            col = min(row)
            if col >= glyph_base and len(row) == 2 and sum(row.values()) == N:
                return True
            if col not in pivots:
                inverse = pow(row[col], -1, N)
                pivots[col] = {k: v * inverse % N for k, v in row.items()}
                break
            add_scaled(row, pivots[col], -row[col])
    signatures = {}
    seen = set()
    for glyph in reversed(range(glyph_base, glyph_base + N)):
        if glyph not in pivots:
            vector = {glyph: 1}
        else:
            vector = {}
            for k, v in pivots[glyph].items():
                if k != glyph:
                    add_scaled(vector, signatures[k], -v)
        signatures[glyph] = vector
        signature = tuple(sorted(vector.items()))
        if signature in seen:
            return True
        seen.add(signature)
    return False


def compile_oracle(raw, rows):
    membership = {}
    for i, row in enumerate(rows):
        for pair in row:
            membership[pair] = membership.get(pair, 0) | 1 << i
    offsets = pair_offsets(membership, free_drift=True)
    glyph_base = PHASE_COLUMNS + len(offsets)
    records = [
        (bits, edge_equation(raw, pair, offsets, glyph_base, phases=True))
        for pair, bits in sorted(membership.items())
    ]

    def decide(mask):
        return collision_of((equation for bits, equation in records if bits & mask), glyph_base)

    return decide


def toy_control(deadline):
    expected_failures = [5, 146, 104]

    def planted_rule(mask):
        return any(mask & witness == witness for witness in expected_failures)

    grade, lower, upper, _, complete = classify(8, planted_rule, deadline)
    assert complete and sorted(lower) == sorted(expected_failures)
    assert all(g == (COLLISION if planted_rule(mask) else PASSES_TEST) for mask, g in enumerate(grade))
    verify_lattice(8, grade, lower, upper)


def scope_for(mask, rows):
    return set().union(*(row for i, row in enumerate(rows) if mask & (1 << i)))


def mask_names(mask):
    return [f"P{bit.bit_length():02d}" for bit in members(mask)]


def main():
    start = time.perf_counter()
    deadline = start + 1500
    assert "## Follow-up 5 as fixed before running" in NOTE.read_text(encoding="utf-8")
    toy_control(deadline)
    atlas = read_atlas()
    scopes = atlas_scopes(atlas)
    rows = [scopes[row[0]] for row in atlas]
    width = len(rows)
    eyes = read_eyes()
    lengths = {panel: len(row) for panel, row in eyes.items()}
    control = plant(lengths, scopes["all"], SEED + 1601, permute_chart=True)
    clean, lower, upper, q, complete = classify(width, compile_oracle(control, rows), deadline)
    assert complete and clean.count(PASSES_TEST) == 1 << width and not lower and len(upper) == q == 1
    verify_lattice(width, clean, lower, upper)

    grade, lower, upper, queries, complete = classify(width, compile_oracle(eyes, rows), deadline)
    print("Census", len(lower), len(upper), queries, complete, flush=True)
    replay = []
    replayed = {"rejected": 0, "collision_free": 0, "early": 0}
    if complete:
        try:
            for sets, status in ((lower, "rejected"), (upper, "collision_free")):
                for mask in sorted(sets):
                    if time.perf_counter() > deadline:
                        raise TimeoutError
                    check = project(eyes, scope_for(mask, rows), free_drift=True)
                    assert bool(check["forced_pair_count"]) == (status == "rejected")
                    replay.append({"mask": mask, "status": status, **check})
                    replayed[status] += 1
            for mask in range(32):
                if time.perf_counter() > deadline:
                    raise TimeoutError
                check = project(eyes, scope_for(mask, rows), free_drift=True)
                assert (grade[mask] == COLLISION) == bool(check["forced_pair_count"])
                replayed["early"] += 1
            verify_lattice(width, grade, lower, upper)
        except TimeoutError:
            complete = False
    detail = write_json(GENERATED / "subset_boundary_replay.json", replay)
    counts = Counter((size(mask), state) for mask, state in enumerate(grade))
    receipt = {
        "command": "python3 -B scripts/work/W182/subset_census.py",
        "input": pin(ATLAS), "queries": queries, "complete": complete,
        "boundary_replay": detail, "replayed": replayed,
        "counts_by_size": [
            {"size": k, "collision_free": counts[k, PASSES_TEST],
             "rejected": counts[k, COLLISION], "unknown": counts[k, UNKNOWN]}
            for k in range(width + 1)
        ],
        "minimal_rejected_masks": sorted(lower),
        "maximal_collision_free_masks": sorted(upper),
        "elapsed_seconds": time.perf_counter() - start,
    }
    if complete:
        smallest = min(map(size, lower))
        largest = max(map(size, upper))
        biggest_masks = [mask for mask in upper if size(mask) == largest]
        kept_pairs = max(len(scope_for(mask, rows)) for mask in biggest_masks)
        receipt.update({
            "smallest_rejected_size": smallest, "largest_passing_size": largest,
            "smallest_rejected": [mask_names(mask) for mask in sorted(lower) if size(mask) == smallest],
            "largest_passing_count": len(biggest_masks),
            "largest_passing_max_pairs": kept_pairs,
            "largest_passing_with_max_pairs": [
                mask_names(mask) for mask in sorted(biggest_masks) if len(scope_for(mask, rows)) == kept_pairs
            ],
        })
    write_json(RESULTS / "subset_census.json", receipt)
    print({k: v for k, v in receipt.items() if not k.endswith("masks")})


if __name__ == "__main__":
    main()
