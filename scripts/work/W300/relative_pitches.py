"""Literal circulants built from tonic-relative classes and signed intervals."""

import hashlib
import json
import random
import time
from collections import Counter
from itertools import permutations, product
from math import prod

import chain
import replay
import trial as literal
from trial import (
    ALPHABET, COUNT, GENERATED, PITCHED, PITCHES, RESULTS,
    bareiss, decode, inverse, matrix, multiply, palette_stats, used_sizes,
)

MODES = ("tonic-class", "signed-interval")


def rows_for(mode):
    rows = []
    for row in PITCHES:
        if mode == "tonic-class":
            rows.append(tuple((p - row[0]) % 12 for p in row))
        else:
            rows.append(tuple((b - a + 6) % 12 - 6 for a, b in zip(row, row[1:] + row[:1])))
    return tuple(rows)


def reference_rows(mode):
    """Build the same rows by walking the printed note names on the pitch wheel."""
    rows = []
    names = replay.CHROMATIC
    for notes in replay.PITCH_NAMES:
        if mode == "tonic-class":
            rotation = names.index(notes[0])
            wheel = names[rotation:] + names[:rotation]
            rows.append(tuple(wheel.index(note) for note in notes))
        else:
            result = []
            for start, finish in zip(notes, notes[1:] + notes[:1]):
                here = names.index(start)
                step = next(step for step in range(-6, 6) if names[(here + step) % 12] == finish)
                result.append(step)
            rows.append(tuple(result))
    return tuple(rows)


def scatter_determinant(row, width, transpose, diagonal):
    columns = []
    for active in range(width):
        column = [0] * width
        column[active] = diagonal
        for offset, weight in enumerate(row[:width]):
            destination = (active + (offset if transpose else -offset)) % width
            column[destination] += weight
        columns.append(column)

    total = 0
    for assignment in permutations(range(width)):
        sign = (-1) ** sum(a > b for index, a in enumerate(assignment) for b in assignment[index + 1:])
        total += sign * prod(columns[j][i] for j, i in enumerate(assignment))
    return total


def kernel_witness(operator):
    """Return a nonzero vector in the kernel of a singular field operator."""
    width = len(operator)
    work = [list(row) for row in operator]
    pivots = []
    for column in range(width):
        active = len(pivots)
        lead = next((row for row in range(active, width) if work[row][column] % 83), None)
        if lead is not None:
            work[active], work[lead] = work[lead], work[active]
            scale = pow(work[active][column], -1, 83)
            work[active] = [value * scale % 83 for value in work[active]]
            for row in range(width):
                if row != active:
                    factor = work[row][column]
                    work[row] = [(a - factor * b) % 83 for a, b in zip(work[row], work[active])]
            pivots.append(column)
    free = next(column for column in range(width) if column not in pivots)
    witness = [0] * width
    witness[free] = 1
    for row, col in enumerate(pivots):
        witness[col] = -work[row][free] % 83
    assert any(witness) and multiply(operator, witness) == (0,) * width
    return tuple(witness)


def audit(menu):
    determinants = {}
    collisions = {}
    basis_checks = 0
    for mode, phase, transpose, diagonal, width in product(MODES, range(2), (False, True), (0, 1), range(1, 6)):
        row = rows_for(mode)[phase]
        independent = reference_rows(mode)[phase]
        operator = matrix(row, width, transpose, diagonal)
        det = bareiss(operator)
        assert det == scatter_determinant(independent, width, transpose, diagonal)
        name = f"{mode}/{'AB'[phase]}/{int(transpose)}/{diagonal}/{width}"
        determinants[name] = [det, det % 83]
        undo = inverse(operator)
        assert (undo is None) == (det % 83 == 0)
        if undo is None:
            vector = kernel_witness(operator)
            assert replay.convolve(vector, independent, transpose, diagonal) == (0,) * width
            collisions[name] = vector
        for column in range(width):
            unit = tuple(int(index == column) for index in range(width))
            assert multiply(operator, unit) == replay.convolve(unit, independent, transpose, diagonal)
            basis_checks += 1

    supplied = []
    chart = tuple(glyph for glyph in range(125) if glyph % 3 != 1)[:83]
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    for index, (mode, setting) in enumerate(menu):
        bodies = []
        rows = rows_for(mode)
        ref = reference_rows(mode)
        assert rows == ref
        for phase, width in product(range(2), range(1, 6)):
            operator = matrix(rows[phase], width, setting.transpose, setting.diagonal)
            if inverse(operator) is None:
                continue
            full_legal = all(inverse(matrix(row, 5, setting.transpose, setting.diagonal)) is not None
                             for row in rows)
            panel = (index + width + phase) % 9
            scheduled = setting.starts[panel]
            full_before = 20 + (scheduled ^ phase)
            length = 5 * full_before + width
            language = (width + phase + index) % 2
            passage = (literal.EN, literal.FI)[language][index % 3]
            plain = tuple(ALPHABET.index(char) for char in passage[:length])
            clear = (117, 66)[:setting.clear_count]
            if full_legal:
                cipher = replay.encode(plain, clear, panel, setting, chart, rows=ref)
                assert decode(cipher, panel, setting, ranks, rows=rows) == plain
            else:
                plain = plain[:width]
                cipher = replay.convolve(plain, ref[phase], setting.transpose, setting.diagonal)
                assert multiply(inverse(operator), cipher) == plain
            bodies.append({"melody": "AB"[phase], "width": width, "length": len(plain),
                           "language": ("EN", "FI")[language]})
        assert set(body["language"] for body in bodies) == {"EN", "FI"}
        supplied.append({"cell": f"{mode}/{setting.label}", "bodies": bodies})
    return determinants, collisions, basis_checks, supplied


def packet_text(raw, setting, chart, rows, ref, physical=None):
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    output = []
    for panel, stream in enumerate(raw):
        plain = decode(stream, panel, setting, ranks, rows=rows)
        replayed = replay.encode(plain, stream[:setting.clear_count], panel, setting, chart, rows=ref)
        assert replayed == stream
        if physical is not None:
            geometry, cells, glyphs = physical[panel]
            assert glyphs == replayed
            replay.render_physical(replayed, geometry, cells)
        output.append("".join(ALPHABET[rank] for rank in plain))
    return output


def main():
    start = time.monotonic()
    menu = tuple(product(MODES, PITCHED[:16]))
    determinants, collisions, basis, supplied = audit(menu)
    print(f"{len(determinants)} exact determinants, {len(collisions)} singular witnesses, "
          f"{basis} source basis checks and {len(supplied)} control packets.", flush=True)
    raw, physical, chart = literal.load_eyes()
    prefix = list(literal.null_packets(raw))
    order_rng = random.Random(chain.SEED_BLOCK_ORDER)
    order = {indicator: list(chain.shuffle_blocks(raw, indicator, order_rng)) for indicator in (False, True)}
    old = json.loads((RESULTS / "chain.json").read_text(encoding="utf-8"))
    assert [receipt for _, receipt in prefix] == old["prefix_null_seeds"]
    assert {str(frame): [receipt for _, receipt in cohort] for frame, cohort in order.items()} == old["block_order_null_seeds"]
    outputs = {}
    reports = []
    for mode, setting in menu:
        label = f"{mode}/{setting.label}"
        usage = used_sizes(raw, setting)
        rejected = [(phase, width) for phase, width in usage
                    if f"{mode}/{'AB'[phase]}/{int(setting.transpose)}/{setting.diagonal}/{width}" in collisions]
        row = {"cell": label, "used_sizes": usage, "singular": rejected}
        reports.append(row)
        if rejected:
            continue
        pitches, reference = rows_for(mode), reference_rows(mode)
        eye = packet_text(raw, setting, chart, pitches, reference, physical=physical)
        first = [packet_text(packet, setting, chart, pitches, reference) for packet, _ in prefix]
        second = [packet_text(packet, setting, chart, pitches, reference) for packet, _ in order[setting.indicator]]
        histogram = [Counter(body) for body in eye]
        assert all([Counter(body) for body in packet] == histogram for packet in second)
        stats = [palette_stats(body) for body in eye]
        row.update(**chain.peek(first), block_order=chain.peek(second),
                   eye_palette=sum(count for count, _ in stats),
                   eye_longest=max(length for _, length in stats))
        assert row["block_order"]["null_packet"] == 1
        outputs[label] = {"eye": eye, "nulls": first, "block_order": second}

    bulk = GENERATED / "relative_outputs.json"
    literal.write_json(bulk, outputs)
    receipt = {"regenerate": "python3 -B scripts/work/W300/relative_pitches.py",
               "script_seconds": time.monotonic() - start,
               "rows": {mode: rows_for(mode) for mode in MODES},
               "determinants_integer_and_F83": determinants,
               "singular_collision_witnesses": collisions, "basis_checks": basis,
               "plants": supplied, "null_packets_per_arm": COUNT, "menu": reports,
               "bulk": {"bytes": bulk.stat().st_size, "sha256": hashlib.sha256(bulk.read_bytes()).hexdigest()}}
    literal.write_json(RESULTS / "relative.json", receipt)
    print(f"{len(outputs)}/{len(menu)} invertible settings, {receipt['script_seconds']:.2f}s.", flush=True)


if __name__ == "__main__":
    main()
