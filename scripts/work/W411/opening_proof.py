"""Replay the two-body obstruction from the sealed wire, without a selector."""

import hashlib
from itertools import product
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W411"
RADIX = 82
TAPS = tuple(product((1, -1, 3), (1, -1, 2)))


def pin(raw):
    return {"size": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def load_selected_prefixes():
    seal_raw = (OUT / "seal.json").read_bytes()
    seal = json.loads(seal_raw)
    attempt_raw = (OUT / "attempt.json").read_bytes()
    assert pin(attempt_raw) == seal["attempt"]
    attempt = json.loads(attempt_raw)
    audit_raw = (OUT / "audit.json").read_bytes()
    audit = json.loads(audit_raw)
    assert audit["seal"] == pin(seal_raw) and audit["independent_census_agrees"]
    wire_raw = (ROOT / "generated/work_W411/scratch/frozen_input.json").read_bytes()
    assert pin(wire_raw) == attempt["input"]
    wire = json.loads(wire_raw)["wire"]
    names = [entry["body"] for entry in attempt["frame"]["bodies"]]
    prefixes = audit["prefixes"]
    for row in prefixes.values():
        assert row["joint_first_empty"] == 6
        assert row["smallest_body_subsets_at_first_empty"] == [["W2", "W3"]]
    return {name: wire[names.index(name)][:6] for name in ("W2", "W3")}, prefixes, pin(audit_raw)


def polynomial(tape, a, b):
    """Coefficients of implied p[t] as constant + initial*h + offset*k."""
    constant, initial, offset = 0, 1, 0
    result = []
    for lag, previous, now in zip([0, *tape[:-2]], tape, tape[1:]):
        deletion_rank = now - (now > previous)
        constant = (deletion_rank - b * lag - previous ** 2 - a * constant) % RADIX
        initial = (-a * initial) % RADIX
        offset = (-1 - a * offset) % RADIX
        result.append((constant, initial, offset))
    return result


def masked_heads(terms, size):
    """Keep heads at each possible offset for every subset of palette checks."""
    rows = [[(1 << size) - 1] * RADIX]
    for constant, initial, offset in terms:
        single = [
            sum(1 << h for h in range(size) if (constant + initial * h + offset * k) % RADIX < size)
            for k in range(RADIX)
        ]
        rows += [[prior & permitted for prior, permitted in zip(row, single)] for row in rows]
    return rows


def literal_emit(tape, source, h, k, a, b):
    state = [0, (source[0] + (66 - h) % (RADIX + 1)) % (RADIX + 1)]
    for prev_source, current_source in zip(source, source[1:]):
        chart = [label for label in range(RADIX + 1) if label != state[-1]]
        state.append(chart[(current_source + k + a * prev_source + b * state[-2] + state[-1] ** 2) % RADIX])
    assert state[1:] == tape


def language_proof(tapes, size, prior):
    names = list(tapes)
    terms = {tap: [polynomial(tape, *tap) for tape in tapes.values()] for tap in TAPS}
    tables = {tap: [masked_heads(poly, size) for poly in panels] for tap, panels in terms.items()}

    def paired(left_checks, right_checks):
        return [
            (a, b, k, left, right)
            for (a, b), tables_by_panel in tables.items()
            for k, (left, right) in enumerate(zip(tables_by_panel[0][left_checks],
                                                   tables_by_panel[1][right_checks]))
            if left and right
        ]

    all_checks = len(next(iter(tables.values()))[0]) - 1
    for panel_index, name in enumerate(names):
        counts = [
            sum(bin(heads).count("1") for panels in tables.values()
                for heads in panels[panel_index][(1 << max(0, length - 1)) - 1])
            for length in range(7)
        ]
        assert counts == prior["body_prefix_key_counts"][name][:7], name
    before_last = all_checks >> 1
    surviving_taps = [
        {"a": a, "b": b, "joint_offsets_after_five": [row[2] for row in paired(before_last, before_last)
                                                       if row[:2] == (a, b)],
         "six_cell_offsets": {
             name: [k for k, heads in enumerate(panel[all_checks]) if heads]
             for name, panel in zip(names, panels)}}
        for (a, b), panels in tables.items()
    ]
    assert paired(before_last, before_last) and not paired(all_checks, all_checks)

    positions = [(i, t) for i in range(len(tapes)) for t in range(2, 7)]
    def checks_of(mask):
        return mask & all_checks, mask >> 5

    def positions_of(mask):
        return [[names[i], t] for j, (i, t) in enumerate(positions) if (mask >> j) & 1]

    rejected = [mask for mask in range(1 << len(positions)) if not paired(*checks_of(mask))]
    minimum = min(bin(mask).count("1") for mask in rejected)
    minimal_masks = [mask for mask in rejected if bin(mask).count("1") == minimum]
    first = minimal_masks[0]
    proper_examples = []
    for j in range(len(positions)):
        if not (first >> j) & 1:
            continue
        remaining = first ^ (1 << j)
        left_checks, right_checks = checks_of(remaining)
        candidates = paired(left_checks, right_checks)
        assert candidates
        a, b, k, left, right = candidates[0]
        dropped_body, dropped_pos = positions[j]
        witness = {}
        for name, coefficients, heads, checks in zip(names, terms[a, b], (left, right),
                                                       (left_checks, right_checks)):
            h = (heads & -heads).bit_length() - 1
            source = [h, *((c + u * h + v * k) % RADIX for c, u, v in coefficients)]
            assert source[0] < size
            assert all(source[t + 1] < size for t in range(5) if (checks >> t) & 1)
            literal_emit(tapes[name], source, h, k, a, b)
            witness[name] = source
        assert witness[names[dropped_body]][dropped_pos - 1] >= size
        proper_examples.append({"dropped": positions_of(1 << j)[0], "remaining_bases": len(candidates),
                                "base": [k, a, b], "implied_ranks": witness})

    return {
        "tap_rows": surviving_taps,
        "pair_base_counts_by_prefix": [
            len(paired((1 << max(0, i - 1)) - 1, (1 << max(0, i - 1)) - 1)) for i in range(7)
        ],
        "tested_check_subsets": 1 << len(positions),
        "rejected_by_number_of_checks": [
            sum(bin(mask).count("1") == size for mask in rejected) for size in range(len(positions) + 1)
        ],
        "minimum_number_of_checks": minimum,
        "all_minimum_subsets": [positions_of(mask) for mask in minimal_masks],
        "proper_subset_forward_witnesses": proper_examples,
    }


def main():
    tapes, prior, audit_pin = load_selected_prefixes()
    record = {
        "utc": subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip(),
        "audit": audit_pin, "retained_prefixes": tapes,
        "deletion_ranks": {name: [y - (y > x) for x, y in zip(body, body[1:])]
                           for name, body in tapes.items()},
        "languages": {name: language_proof(tapes, size, prior[name])
                      for name, size in (("EN", 26), ("FI", 29))},
    }
    with (OUT / "opening_proof.json").open("x", encoding="utf-8") as file:
        json.dump(record, file, sort_keys=True, separators=(",", ":"))
        file.write("\n")
    for name, row in record["languages"].items():
        print(name, row["pair_base_counts_by_prefix"], row["minimum_number_of_checks"],
              row["all_minimum_subsets"])


if __name__ == "__main__":
    main()
