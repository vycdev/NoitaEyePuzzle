"""W267 follow-up E: joint opportunity bounds under free origins and splits."""

import json
import time
from collections import Counter, defaultdict

from exposure import leg_bit
from origins import origins_menu
from replay import ATLAS, NAMES, OUT, PERIODS, eye_records, physical_bodies, sha, utc


def rows_and_dependencies(atlas, pupils, frames):
    touching = defaultdict(int)
    registrations = defaultdict(int)
    for name, a, b in atlas:
        bit = leg_bit(name)
        touching[a] |= bit
        touching[b] |= bit
        if pupils[a[0]][a[1]][-1] == pupils[b[0]][b[1]][-1] == 0:
            registrations[a, b] |= bit
    rows = [(a, b, frames[a[0]][a[1]], suppliers, touching[a] | touching[b])
            for (a, b), suppliers in registrations.items()]
    assert len({frozenset((a, b)) for a, b, _, _, _ in rows}) == len(rows)
    return rows


def audit_pairs(rows, period):
    alternatives = [[] for _ in rows]
    for i, (a, b, label, _, blockers) in enumerate(rows):
        for c, d, other, suppliers, _ in rows:
            usable = suppliers & ~blockers
            if label == other and usable:
                alternatives[i].append((c[0], a[0], (a[1] - c[1]) % period,
                                        d[0], b[0], (b[1] - d[1]) % period, usable))
    return alternatives


def group_bound(rows, origins, p):
    sources_by_key = defaultdict(int)
    keys = []
    diagonals = []
    for a, b, x, suppliers, _ in rows:
        phases = (a[1] + origins[a[0]]) % p, (b[1] + origins[b[0]]) % p
        key = (*phases, x)
        keys.append(key)
        diagonals.append(phases[0] == phases[1])
        sources_by_key[key] |= suppliers
    usable = tuple(sources_by_key[key] & ~row[-1] for key, row in zip(keys, rows))
    return tuple(diagonals), usable, len(rows) - len(sources_by_key)


def independent_bound(rows, tests, origins, period):
    masks = []
    diagonals = []
    for (a, b, _, _, _), cases in zip(rows, tests):
        diagonals.append((b[1] - a[1] + origins[b[0]] - origins[a[0]]) % period == 0)
        mask = 0
        for u, v, r, w, z, s, possible in cases:
            if (origins[u] - origins[v]) % period == r and (origins[w] - origins[z]) % period == s:
                mask |= possible
        masks.append(mask)
    return tuple(diagonals), tuple(masks)


def possible_split(diagonal, suppliers, blockers, deadline):
    usable = 0
    for mask in suppliers:
        usable |= mask
    seen = 0
    diagonal_dependencies = [d for yes, d in zip(diagonal, blockers) if yes]
    mapping_dependencies = [(s, d) for s, d in zip(suppliers, blockers) if s]
    mask = usable
    while mask:
        seen += 1
        if sum(not mask & d for d in diagonal_dependencies) >= 8:
            if sum(bool(mask & s) and not mask & d for s, d in mapping_dependencies) >= 8:
                return mask, seen
        if seen % 1024 == 0 and time.monotonic() > deadline:
            raise TimeoutError("joint exposure split budget exceeded")
        mask = (mask - 1) & usable
    return None, seen


def literal_audit(atlas, pupils, frames, origins, p, mask):
    train, hold = {}, {}
    for name, a, b in atlas:
        table = train if leg_bit(name) & mask else hold
        table.setdefault(tuple(sorted((a, b))), (a, b))
    occupied = {cell for edge in train.values() for cell in edge}
    held = [edge for edge in hold.values() if occupied.isdisjoint(edge)]
    center = lambda a, b: pupils[a[0]][a[1]][-1] == pupils[b[0]][b[1]][-1] == 0
    phase = lambda cell: (cell[1] + origins[cell[0]]) % p
    key = lambda a, b: (phase(a), phase(b), frames[a[0]][a[1]])
    choices = {key(a, b) for a, b in train.values() if center(a, b)}
    equal = [(a, b) for a, b in held if center(a, b) and phase(a) == phase(b)]
    guesses = [(a, b) for a, b in held if center(a, b) and key(a, b) in choices]
    assert min(len(equal), len(guesses)) >= 8
    return {"training_legs": [f"P{i + 1:02}" for i in range(18) if mask & (1 << i)],
            "equal_phase": len(equal), "optimistic_mapped": len(guesses),
            "equal_phase_edges": equal, "optimistic_mapped_edges": guesses}


def compute(atlas, rows, frames, pupils, p, deadline):
    bodies = sorted({panel for _, a, b in atlas for panel, _ in (a, b)})
    tests = audit_pairs(rows, p)
    blockers = [row[-1] for row in rows]
    totals = Counter()
    maximums = [-1] * 4
    max_joint_origin = None
    evaluated = {}
    witness = None
    audited = 0
    for i, origins in enumerate(origins_menu(bodies, p)):
        diagonal, suppliers, repeats = group_bound(rows, origins, p)
        assert independent_bound(rows, tests, origins, p) == (diagonal, suppliers)
        cap_equal, cap_mapped = sum(diagonal), sum(bool(mask) for mask in suppliers)
        bound = (cap_equal, cap_mapped, repeats, min(cap_equal, cap_mapped))
        if bound[-1] > maximums[-1]:
            max_joint_origin = dict(origins)
        maximums = [max(a, b) for a, b in zip(bound, maximums)]
        totals["origins"] += 1
        totals["equal_floor_upper_bound"] += cap_equal >= 8
        totals["mapped_floor_upper_bound"] += cap_mapped >= 8
        totals["both_floors_upper_bound"] += min(cap_equal, cap_mapped) >= 8
        if min(cap_equal, cap_mapped) >= 8:
            profile = diagonal, suppliers
            if profile not in evaluated:
                evaluated[profile], scanned = possible_split(*profile, blockers, deadline)
                totals["training_splits_checked"] += scanned
            mask = evaluated[profile]
            if mask is not None:
                result = literal_audit(atlas, pupils, frames, origins, p, mask)
                audited += 1
                totals["origins_with_joint_split"] += 1
                if witness is None:
                    witness = {"origin": {NAMES[panel]: shift for panel, shift in origins.items()}, **result}
        if i % 1024 == 0 and time.monotonic() > deadline:
            raise TimeoutError("joint exposure origin budget exceeded")
    assert totals["origins"] == p ** (len(bodies) - 1)
    return {"counts": dict(totals), "profiles_examined_for_joint_split": len(evaluated),
            "max_individual_bounds": maximums, "max_joint_upper_bound_origin": max_joint_origin,
            "first_joint_witness": witness, "literal_joint_witnesses_audited": audited}


def main():
    started, tick = utc(), time.monotonic()
    atlas = eye_records()
    frames, pupils = physical_bodies()
    rows = rows_and_dependencies(atlas, pupils, frames)
    deadline = tick + 240
    results = {p: compute(atlas, rows, frames, pupils, p, deadline) for p in PERIODS}
    output = {"started": started, "atlas_sha256": sha(ATLAS), "both_center_edges": len(rows),
              "bound_order": ["equal", "individually_mappable", "pooled_repeats", "joint_minimum"],
              "periods": results, "finished": utc(), "seconds": time.monotonic() - tick}
    (OUT / "free_exposure.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({p: {k: row[k] for k in ("counts", "max_individual_bounds")} for p, row in results.items()}))


if __name__ == "__main__":
    main()
