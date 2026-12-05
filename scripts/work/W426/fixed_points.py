"""Construct and verify disjoint banks with exactly one fixed point per row."""

import json
from time import perf_counter, process_time

import replay
from run import N, RESULTS, load_eyes, save, shift, utc


def fixed_points(moves):
    fixed = [[u for u, v in enumerate(row) if u == v] for row in moves]
    if any(len(points) != 1 for points in fixed):
        raise ValueError("each row needs exactly one fixed point")
    points = [row[0] for row in fixed]
    if len(set(points)) != len(points):
        raise ValueError("fixed points must be distinct across rows")
    return points


def switches(original, required):
    moves = [row.copy() for row in original]
    occupied = {(u, v) for row in moves for u, v in enumerate(row)}
    remaining = set(range(len(moves)))
    changes = []

    def candidates(row):
        inverse = {v: u for u, v in enumerate(row)}
        choices = []
        for u, v in enumerate(row):
            w = inverse[u]
            if w == v:
                continue
            if (u, v) in required or (w, u) in required:
                continue
            if (u, u) in occupied or (w, v) in occupied:
                continue
            choices.append((u, v, w))
        return choices

    while remaining:
        options = [(candidates(moves[i]), i) for i in sorted(remaining)]
        legal, index = min(options, key=lambda row: (len(row[0]), row[1]))
        if not legal:
            return None, changes
        u, v, w = legal[0]
        moves[index][u] = u
        moves[index][w] = v
        occupied.difference_update(((u, v), (w, u)))
        occupied.update(((u, u), (w, v)))
        remaining.remove(index)
        changes.append({"move": index, "fixed": u, "original_target": v,
                        "original_predecessor": w, "legal_switches_at_selection": len(legal)})
    return moves, changes


def verify_changes(original, moved, changes, observed):
    """Reconstruct the archived matrix from the original rows and switches."""
    updates = {change["move"]: change for change in changes}
    assert len(updates) == len(original) == len(moved)
    for i, original_row in enumerate(original):
        change = updates[i]
        u, v, w = (change["fixed"], change["original_target"], change["original_predecessor"])
        assert u != w and v != w
        assert original_row[u] == v and original_row[w] == u
        assert (u, v) not in observed and (w, u) not in observed
        target = [u if j == u else v if j == w else value
                  for j, value in enumerate(original_row)]
        assert target == moved[i]


def main():
    cpu, wall, start = process_time(), perf_counter(), utc()
    affine = [[(2 * u + offset) % N for u in range(N)] for offset in range(29)]
    replay.check_bank(N, False, affine, set(), 29)
    assert fixed_points(affine) == [(-offset) % N for offset in range(29)]
    loopless = [shift(i) for i in range(1, 30)]
    replay.check_bank(N, True, loopless, set(), 29)
    try:
        fixed_points(loopless)
    except ValueError:
        pass
    else:
        raise AssertionError("fixed-point validator accepted a loopless bank")

    eyes, _ = load_eyes()
    archived = json.loads((RESULTS / "eye_certificates.json").read_text(encoding="utf-8"))
    results = {}
    for scope, trim in (("retained", 0), ("trimmed", 1)):
        observed = replay.graph(eyes, trim)
        row = archived[scope + "_loopless"]
        assert [[u, v, count] for (u, v), count in sorted(observed.items())] == row["edge_counts"]
        cases = []
        for k, kind in ((row["minimum"], "minimum_bank"), (29, "bank_29")):
            original = row[kind]
            moved, changes = switches(original, observed)
            outcome = {"k": k, "status": "UNKNOWN" if moved is None else "FEASIBLE",
                       "changes": changes}
            if moved is not None:
                verify_changes(original, moved, changes, observed)
                colours = replay.check_bank(N, False, moved, observed, k)
                count = replay.replay_occurrences(eyes, trim, moved, colours)
                outcome.update({"fixed_points": fixed_points(moved), "replayed_pairs": count,
                                "bank": moved})
            cases.append(outcome)
        results[scope] = cases
    save("fixed_points.json", {"eyes": results, "affine_rows_verified": 29,
                               "loopless_validator_control": "rejected",
                               "utc_start": start, "utc_end": utc(),
                               "wall_seconds": perf_counter() - wall,
                               "process_seconds": process_time() - cpu})
    print({key: [(row["k"], row["status"]) for row in rows] for key, rows in results.items()})


if __name__ == "__main__":
    main()
