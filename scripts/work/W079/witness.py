"""Find and independently replay a small full-band contradiction witness."""

import hashlib
import time
from itertools import combinations
from pathlib import Path

from coverage import split_groups
from ring_order import PLAIN_RANKS, words_for
from trial import NAMES, NOTE, RECEIPTS, load_inputs, pin, save


PARTITION = (32, 24, True)


def keep_shortest(states, key, witness):
    current = states.get(key)
    if current is None or (len(witness), witness) < (len(current), current):
        states[key] = witness


def residue_options(cells, left, right, plain):
    all_pairs = frozenset((a, b) for a in left for b in right)
    running = {all_pairs: ()}
    for cell in cells:
        cipher = cell[2]
        allowed = frozenset((a, b) for a, b in all_pairs if (cipher - a - b) % 83 in plain)
        for pairs, chosen in list(running.items()):
            keep_shortest(running, pairs & allowed, chosen + (cell,))
    options = {}
    for pairs, chosen in running.items():
        keep_shortest(options, frozenset(a for a, b in pairs), chosen)
    return options


def minimum_witness(groups, left, right, plain):
    phases = sorted({phase for phase, _ in groups})
    best = None
    for phase in phases:
        active = {frozenset(left): ()}
        for (i, _), cells in sorted(groups.items()):
            if i != phase:
                continue
            next_active = {}
            for choices, observed in residue_options(cells, left, right, plain).items():
                for other_choices, accumulated in active.items():
                    chosen = tuple(sorted(accumulated + observed))
                    keep_shortest(next_active, choices & other_choices, chosen)
            active = next_active
        if frozenset() in active:
            cited = active[frozenset()]
            candidate = (len(cited), phase, cited)
            if best is None or candidate < best:
                best = candidate
    return best


def forward_replay(cited, left, right, plain):
    by_residue = {}
    for _, _, cipher, residue in cited:
        by_residue.setdefault(residue, set()).add(cipher)
    allowed = {
        a: {
            residue: [b for b in right if glyphs <= {(p + a + b) % 83 for p in plain}]
            for residue, glyphs in sorted(by_residue.items())
        }
        for a in left
    }
    return allowed


def check_witness(cited, left, right, plain):
    allowed = forward_replay(cited, left, right, plain)
    assert all(not all(allowed_by_residue.values()) for allowed_by_residue in allowed.values())
    drop_one = []
    for i in range(len(cited)):
        fewer = forward_replay(cited[:i] + cited[i + 1:], left, right, plain)
        feasible = [a for a, by_residue in fewer.items() if all(by_residue.values())]
        assert feasible
        drop_one.append(feasible)
    return allowed, drop_one


def verify_controls():
    both = {(0, 0): [(0, 32, 0, 0), (1, 32, 0, 0)], (0, 1): [(2, 32, 2, 1)]}
    positive = {(0, 0): both[0, 0], (0, 1): [(2, 32, 1, 1)]}
    for groups, expected in ((both, 2), (positive, None)):
        witness = minimum_witness(groups, (0, 1), (0, 1), {0})
        rows = [cell for group in groups.values() for cell in group]
        sizes = [
            count
            for count in range(len(rows) + 1)
            for cells in combinations(rows, count)
            if not any(all(v.values()) for v in forward_replay(cells, (0, 1), (0, 1), {0}).values())
        ]
        assert min(sizes, default=None) == (witness[0] if witness else None) == expected
        if witness:
            check_witness(witness[2], (0, 1), (0, 1), {0})


def main():
    started = time.perf_counter()
    protocol = NOTE.read_text(encoding="utf-8").split("### Follow-up 5", 1)[1]
    protocol = protocol.split("\n##", 1)[0].strip().encode()
    verify_controls()
    eyes, reference, chart, pins = load_inputs()
    rank = {glyph: r for r, glyph in enumerate(chart)}
    ranks = {name: [rank[g] for g in row[1:]] for name, row in eyes.items()}
    groups = {
        (i, j): [(NAMES.index(name), t, c, j) for name, t, c in cells]
        for (i, j), cells in split_groups(ranks, PARTITION).items()
    }
    left, right = (sorted(set(word)) for word in words_for("full-recorded", (1, 1)))
    witness = minimum_witness(groups, left, right, PLAIN_RANKS)
    verified = None
    if witness:
        _, phase, cited = witness
        allowed, drop_one = check_witness(cited, left, right, PLAIN_RANKS)
        observations = []
        for ordinal, t, c, j in cited:
            name = NAMES[ordinal]
            row = reference[name]
            assert chart[c] == row[t + 1] and t % 32 == phase
            previous = rank[row[t]]
            assert previous % 24 == j
            observations.append({
                "body": name, "body_index": t, "rank": c,
                "prev_rank": previous, "prev_residue": j,
            })
        verified = {
            "phase": phase, "observations": observations,
            "allowed_inner_ranks_by_outer_rank_and_residue": allowed,
            "allowed_outer_ranks_after_dropping_each_cell": drop_one,
        }
    receipt = {
        "command": "python3 -B scripts/work/W079/witness.py",
        "protocol_sha256": hashlib.sha256(protocol).hexdigest(),
        "script": pin(Path(__file__).resolve(), Path(__file__).read_bytes()),
        "input_pins": pins,
        "tiny_controls": 2,
        "witness": verified,
        "elapsed_seconds": time.perf_counter() - started,
    }
    save(RECEIPTS / "witness.json", receipt)
    print({"witness": verified, "elapsed_seconds": receipt["elapsed_seconds"]})


if __name__ == "__main__":
    main()
