"""Reconstruct the physical packet and certify palette failures by forward extension."""

import hashlib
import itertools
import json
from dataclasses import dataclass

from corpus import triangles
from work.W292 import framing


@dataclass
class PhysicalPacket:
    wire: dict
    rows: dict
    chart: tuple
    raw_frames: list
    bodies: list

    def replay(self, plaintext, key, indicator):
        """Restore the external marker and replay all glyphs to physical eyes."""
        assert len(plaintext) == len(self.bodies)
        digits = 0
        for name, raw_frame, plain in zip(framing.NAMES, self.raw_frames, plaintext):
            payload = framing.forward(plain, key)
            glyphs = [raw_frame, self.chart[indicator], *(self.chart[rank] for rank in payload)]
            expected = self.wire[name]
            assert len(glyphs) == len(expected), name
            rebuilt = [framing.glyph_cell(cell, glyph) for cell, glyph in zip(expected, glyphs)]
            assert rebuilt == expected and framing.restore_rows(rebuilt) == self.rows[name], name
            digits += 3 * len(glyphs)
        return {
            "bodies": len(plaintext), "arithmetic_cells": sum(map(len, plaintext)),
            "external_indicators": len(plaintext), "raw_frames": len(plaintext),
            "physical_orientations": digits,
        }

    def describe(self, names, indicator):
        bodies = [
            {
                "body": name, "raw_frame": raw_frame, "canonical_length": len(body),
                "indicator": body[0], "arithmetic_length": len(body) - 1,
                "first_arithmetic_rank": body[1],
                "internal_indicator_raw_indices": [
                    index for index, rank in enumerate(body[1:], 2) if rank == indicator
                ],
            }
            for name, raw_frame, body in zip(names, self.raw_frames, self.bodies)
        ]
        return {
            "bodies": bodies, "chart": list(self.chart),
            "raw_triangles_compared": sum(map(len, self.wire.values())),
            "physical_orientations_compared": sum(len(row) for rows in self.rows.values() for row in rows),
            "removed_raw_index": 0, "indicator_raw_index": 1, "arithmetic_start_raw_index": 2,
        }


def reconstruct(csv_raw, json_raw, modulus, require_full_chart=True):
    csv_wire = framing.read_csv(csv_raw.decode("utf-8").splitlines())
    messages = json.loads(json_raw)["messages"]
    physical_wire = framing.read_physical(messages, triangles)
    rows = {name: messages[name]["rows"] for name in framing.NAMES}
    framing.compare_wires(csv_wire, physical_wire, rows)

    chart, frames, bodies = framing.frame_packet(csv_wire)
    assert (chart, frames, bodies) == framing.frame_packet(physical_wire)
    fixed_chart = tuple(range(modulus))
    if require_full_chart:
        assert chart == fixed_chart, "Unexpected canonical glyph chart"
    else:
        assert set(chart) <= set(fixed_chart), "Synthetic glyph lies outside the fixed chart"
        bodies = [[chart[rank] for rank in body] for body in bodies]
    return PhysicalPacket(csv_wire, rows, fixed_chart, frames, bodies)


def prefix_masks(payloads, keys, palette, modulus, depth):
    """Test legal forward next-symbol choices over the fixed key menu."""
    shifts = [{(symbol + offset) % modulus: symbol for symbol in palette} for offset in range(modulus)]
    masks = []
    for body in payloads:
        prefix = body[:depth]
        found = [(1 << len(keys)) - 1, *([0] * len(prefix))]
        for bit, (a, b) in enumerate(keys):
            last, older = 0, 0
            flag = 1 << bit
            for index, cipher in enumerate(prefix, 1):
                current = shifts[(a * last + b * older) % modulus].get(cipher)
                if current is None:
                    break
                found[index] |= flag
                older, last = last, current
        masks.append(found)
    return masks


def intersection(masks, positions, depth):
    positions = iter(positions)
    first = masks[next(positions)]
    shared = first[min(depth, len(first) - 1)]
    for position in positions:
        row = masks[position]
        shared &= row[min(depth, len(row) - 1)]
    return shared


def count(mask):
    return bin(mask).count("1")


def first_empty(masks):
    return next((depth for depth, mask in enumerate(masks) if mask == 0), None)


def prefix_certificate(bodies, names, keys, palettes, modulus, legal, depth=24):
    payloads = [body[1:] for body in bodies]
    certificate = {}
    key_indices = {key: index for index, key in enumerate(keys)}
    for language, palette in palettes.items():
        masks = prefix_masks(payloads, keys, palette, modulus, depth)
        positions = range(len(masks))
        shared = [intersection(masks, positions, length) for length in range(depth + 1)]
        for key in legal[language]:
            assert shared[-1] & (1 << key_indices[key]), (language, key)
        earliest = first_empty(shared)
        witnesses = []
        if earliest is not None:
            assert not legal[language]
            for size in range(1, len(masks) + 1):
                witnesses = [
                    [names[position] for position in subset]
                    for subset in itertools.combinations(positions, size)
                    if intersection(masks, subset, earliest) == 0
                ]
                if witnesses:
                    break
        packed_masks = json.dumps([[format(mask, "x") for mask in row] for row in masks]).encode()
        certificate[language] = {
            "joint_prefix_counts": [count(mask) for mask in shared],
            "joint_first_empty": earliest, "smallest_body_subsets_at_first_empty": witnesses,
            "body_prefix_counts": {name: [count(mask) for mask in row] for name, row in zip(names, masks)},
            "body_first_empty": {name: first_empty(row) for name, row in zip(names, masks)},
            "body_mask_sha256": hashlib.sha256(packed_masks).hexdigest(),
        }
    return {
        "positions_per_body": depth, "arithmetic_prefixes": dict(zip(names, (p[:depth] for p in payloads))),
        "languages": certificate,
    }


def tiny_forward_control():
    receipts = []
    for modulus in (3, 5):
        keys = tuple(itertools.product(range(1, modulus), repeat=2))
        palette = range(modulus - 1)
        reference = {}
        transfers = {}
        for length in (2, 3):
            for bit, (a, b) in enumerate(keys):
                for plain in itertools.product(palette, repeat=length):
                    padded = (0, 0, *plain)
                    cipher = tuple((x + a * y + b * z) % modulus
                                   for x, y, z in zip(plain, padded[1:], padded))
                    for width in range(length + 1):
                        prefix = cipher[:width]
                        reference[prefix] = reference.get(prefix, 0) | (1 << bit)
            tapes = list(itertools.product(range(modulus), repeat=length))
            found = prefix_masks(tapes, keys, palette, modulus, length)
            for tape, masks in zip(tapes, found):
                assert masks == [reference.get(tape[:width], 0) for width in range(length + 1)]
                transfers[tape] = masks
        conflicts, comparisons = 0, 0
        for left in itertools.product(range(modulus), repeat=3):
            for right in itertools.product(range(modulus), repeat=2):
                masks = [transfers[left], transfers[right]]
                for depth in range(4):
                    expected = reference.get(left[:depth], 0) & reference.get(right[:depth], 0)
                    assert intersection(masks, (0, 1), depth) == expected
                    comparisons += 1
                left_legal, right_legal = reference.get(left, 0), reference.get(right, 0)
                conflicts += bool(left_legal and right_legal and not (left_legal & right_legal))
        receipts.append({
            "modulus": modulus, "two_body_tapes": modulus ** 5,
            "joint_prefix_comparisons": comparisons, "incompatible_nonempty_pairs": conflicts,
        })
    assert any(row["incompatible_nonempty_pairs"] for row in receipts)
    return receipts
