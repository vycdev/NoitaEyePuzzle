"""Replay a small contradiction requiring more than one outer ring position."""

import hashlib
import time
from itertools import combinations, product
from pathlib import Path

from ring_order import PLAIN_RANKS, words_for
from trial import NAMES, NOTE, RECEIPTS, load_inputs, pin, save


def inner_support(cells, phases, left, right, plain):
    support = {phase: {} for phase in phases}
    full = (1 << len(right)) - 1
    for _, _, glyph, phase, residue in cells:
        masks = support[phase].setdefault(residue, [full] * len(left))
        for i, a in enumerate(left):
            eligible = sum(1 << j for j, b in enumerate(right) if (glyph - a - b) % 83 in plain)
            masks[i] &= eligible
    return support


def compatible(support, phases, left, right):
    full = (1 << len(right)) - 1
    fallback = [full] * len(left)
    residues = sorted({residue for phase in phases for residue in support[phase]})
    for letters in product(range(len(left)), repeat=len(phases)):
        for residue in residues:
            common = full
            for phase, index in zip(phases, letters):
                common &= support[phase].get(residue, fallback)[index]
            if not common:
                break
        else:
            return True
    return False


def replay(cells, phases, left, right, plain):
    by_residue = {}
    for _, _, c, phase, residue in cells:
        by_residue.setdefault(residue, []).append((phase, c))
    count = 0
    eliminated_by = {}
    for outer in product(left, repeat=len(phases)):
        value = dict(zip(phases, outer))
        for residue, observations in sorted(by_residue.items()):
            if not any(
                all(c in {(p + value[phase] + b) % 83 for p in plain} for phase, c in observations)
                for b in right
            ):
                eliminated_by[residue] = eliminated_by.get(residue, 0) + 1
                break
        else:
            count += 1
    return count, eliminated_by


def verify_controls():
    phases, left, right, plain = (0, 1), (0, 1), (0, 1), {0}
    conflict = [(0, 0, 0, 0, 0), (1, 0, 2, 1, 0)]
    positive = [(0, 0, 0, 0, 0), (1, 0, 1, 1, 0)]
    for cells, expected in ((conflict, 0), (positive, 1)):
        assert replay(cells, phases, left, right, plain)[0] == expected
        assert compatible(inner_support(cells, phases, left, right, plain), phases, left, right) == bool(expected)
        assert all(replay([cell], phases, left, right, plain)[0] for cell in cells)


def main():
    started = time.perf_counter()
    protocol = NOTE.read_text(encoding="utf-8").split("### Follow-up 6", 1)[1]
    protocol = protocol.split("\n##", 1)[0].strip().encode()
    verify_controls()
    eyes, reference, chart, pins = load_inputs()
    chart_ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    cells = []
    for ordinal, name in enumerate(NAMES):
        body = [chart_ranks[glyph] for glyph in eyes[name][1:]]
        for t in range(1, len(body)):
            cells.append((ordinal, t, body[t], t % 32, body[t - 1] % 24))

    left, right = (sorted(set(word)) for word in words_for("full-recorded", (1, 1)))
    phases = range(32)
    support = inner_support(cells, phases, left, right, PLAIN_RANKS)
    counts = {}
    selected = None
    for width in (2, 3):
        bad, checked = 0, 0
        for subset in combinations(phases, width):
            checked += 1
            if not compatible(support, subset, left, right):
                bad += 1
                if selected is None:
                    selected = subset
        counts[width] = {"tested": checked, "contradictions": bad}
        if selected:
            break

    witness = None
    if selected:
        cited = [cell for cell in cells if cell[3] in selected]
        assert not replay(cited, selected, left, right, PLAIN_RANKS)[0]
        for i in range(len(cited) - 1, -1, -1):
            shorter = cited[:i] + cited[i + 1:]
            if not replay(shorter, selected, left, right, PLAIN_RANKS)[0]:
                cited = shorter
        compatible_count, reasons = replay(cited, selected, left, right, PLAIN_RANKS)
        assert compatible_count == 0 and sum(reasons.values()) == len(left) ** len(selected)
        drop_one = [
            replay(cited[:i] + cited[i + 1:], selected, left, right, PLAIN_RANKS)[0]
            for i in range(len(cited))
        ]
        assert all(drop_one)
        clues = []
        for ordinal, t, c, phase, residue in cited:
            name, row = NAMES[ordinal], reference[NAMES[ordinal]]
            assert chart[c] == row[t + 1] and t % 32 == phase
            previous = chart_ranks[row[t]]
            assert previous % 24 == residue
            clues.append({
                "body": name, "body_index": t, "rank": c,
                "outer_phase": phase, "prev_rank": previous, "prev_residue": residue,
            })
        witness = {
            "outer_phases": selected, "observations": clues,
            "outer_tuples_eliminated_by_first_conflicting_inner_residue": reasons,
            "compatible_outer_tuples_after_each_removal": drop_one,
        }
    receipt = {
        "command": "python3 -B scripts/work/W079/coupled_witness.py",
        "protocol_sha256": hashlib.sha256(protocol).hexdigest(),
        "script": pin(Path(__file__).resolve(), Path(__file__).read_bytes()),
        "input_pins": pins,
        "tiny_controls": 2,
        "counts": counts, "witness": witness,
        "elapsed_seconds": time.perf_counter() - started,
    }
    save(RECEIPTS / "coupled_witness.json", receipt)
    print({"counts": counts, "witness": witness, "elapsed_seconds": receipt["elapsed_seconds"]})


if __name__ == "__main__":
    main()
