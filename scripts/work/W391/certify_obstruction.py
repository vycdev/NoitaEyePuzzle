"""Verify short-body and disjoint-fork contradictions from the sealed run."""

import hashlib
from itertools import combinations, product
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W391"
INPUT = ROOT / "generated/work_W391/scratch/sealed_input.json"
NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
PALETTES = {"EN": 26, "FI": 29}
RADIX = 82
TAPS = tuple(product((1, -1, 3), (1, -1, 2)))
DEPTH = 9


def pin(raw):
    return {"size": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def deletion_rank(previous, emitted):
    return tuple(label for label in range(RADIX + 1) if label != previous).index(emitted)


def prefix_counts(tape, size):
    assert tape[0] == 66 and len(tape) == DEPTH
    counts = [0] * (len(tape) + 1)
    counts[:2] = [RADIX * len(TAPS) * size] * 2
    reduced = [deletion_rank(prev, now) - prev * prev for prev, now in zip(tape, tape[1:])]
    for a, b in TAPS:
        # k = reduced[0] - a*p[0] - p[1], since the initial older glyph is zero.
        first, second, bias = 0, 1, 0
        affine_rows = []
        for t in range(2, len(tape)):
            first = (a * (1 - first)) % RADIX
            second = (1 - a * second) % RADIX
            bias = (reduced[t - 1] - reduced[0] - b * tape[t - 2] - a * bias) % RADIX
            affine_rows.append((first, second, bias))
        for head, next_letter in product(range(size), repeat=2):
            counts[2] += 1
            for n, (first, second, bias) in enumerate(affine_rows, 3):
                if (first * head + second * next_letter + bias) % RADIX >= size:
                    break
                counts[n] += 1
    return counts


def reconstruct_forks(wire):
    prefixes = set()
    for left, right in combinations(wire, 2):
        for t, (a, b) in enumerate(zip(left, right)):
            if a != b:
                prefixes.add(tuple(left[:t]))
                break
    forks = {}
    for prefix in sorted(prefixes, key=lambda row: (len(row), row)):
        t = len(prefix)
        assert t > 0
        forks[prefix] = {
            name: deletion_rank(prefix[-1], body[t])
            for name, body in zip(NAMES, wire)
            if len(body) > t and tuple(body[:t]) == prefix
        }
    return forks


def shifts(ranks, size):
    return [bias for bias in range(RADIX) if all((rank - bias) % RADIX < size for rank in ranks)]


def fork_obstruction(forks, size):
    pair_witnesses = [
        (pair, len(prefix) + 1)
        for prefix, branches in forks.items()
        for pair in combinations(branches, 2)
        if not shifts([branches[name] for name in pair], size)
    ]
    compatibility = []
    for n in range(1, len(NAMES) + 1):
        for bodies in combinations(NAMES, n):
            if all(shifts([branches[name] for name in bodies if name in branches], size)
                   for branches in forks.values()):
                compatibility.append(bodies)
    best = len(compatibility[-1])
    minimum_dropped = len(NAMES) - best
    disjoint = next(
        (items for items in combinations(pair_witnesses, minimum_dropped)
         if len({name for pair, _ in items for name in pair}) == 2 * minimum_dropped),
        None,
    )
    return {
        "nonempty_subsets_checked": 2 ** len(NAMES) - 1,
        "minimum_bodies_dropped": minimum_dropped,
        "minimum_drop_sets": [[name for name in NAMES if name not in bodies]
                              for bodies in compatibility if len(bodies) == best],
        "pair_witnesses": pair_witnesses,
        "disjoint_lower_bound_witness": disjoint,
    }


def main():
    attempt_raw = (OUT / "attempt.json").read_bytes()
    input_raw = INPUT.read_bytes()
    audit_raw = (OUT / "audit.json").read_bytes()
    seal_raw = (OUT / "seal.json").read_bytes()
    attempt = json.loads(attempt_raw)
    audit = json.loads(audit_raw)
    seal = json.loads(seal_raw)
    assert pin(attempt_raw) == seal["attempt"] and pin(input_raw) == attempt["input"]
    assert pin(seal_raw) == audit["seal"]
    wire = json.loads(input_raw)["wire"]
    forks = reconstruct_forks(wire)
    checked = {tuple(row["head_inclusive_prefix"]): row for row in audit["fork_audit"]}
    assert forks.keys() == checked.keys()
    report = {}
    for language, size in PALETTES.items():
        original = audit["prefix_audit"][language]
        counts = {name: prefix_counts(body[:DEPTH], size) for name, body in zip(NAMES, wire)}
        first_empty = {name: row.index(0) for name, row in counts.items()}
        assert first_empty == original["body_first_empty"]
        assert all(row == original["body_prefix_counts"][name][:DEPTH + 1] for name, row in counts.items())
        for prefix, branches in forks.items():
            earlier = checked[prefix]
            grouped = {name: branch["rank"] for branch in earlier["branches"] for name in branch["bodies"]}
            assert branches == grouped
            assert shifts(branches.values(), size) == earlier["palettes"][language]["allowed_biases"]
        report[language] = {
            "body_prefix_counts": counts, "first_empty": first_empty,
            "fork_obstruction": fork_obstruction(forks, size),
        }
    utc = subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()
    with (OUT / "obstruction.json").open("x", encoding="utf-8") as stream:
        json.dump({"utc": utc, "audit": pin(audit_raw), "sealed_input": pin(input_raw),
                   "palettes": report}, stream, sort_keys=True, separators=(",", ":"))
        stream.write("\n")


if __name__ == "__main__":
    main()
