"""Fixed pre-mixer and post-mixer ciphertext chaining for W300."""

import hashlib
import random
import time
from itertools import product

import trial as literal
from trial import (
    ALPHABET, COUNT, GENERATED, PANELS, PITCHED, PITCHES, PREFIX,
    RESULTS, SEED, clean_body, inverse, matrix, multiply, palette_stats,
)
import replay

MODES = ("after-mixer", "before-mixer")
SEED_BLOCK_ORDER = SEED + 131072


def add(left, right):
    return tuple((a + b) % 83 for a, b in zip(left, right))


def subtract(left, right):
    return tuple((a - b) % 83 for a, b in zip(left, right))


def decrypt(raw, panel, setting, chart_ranks, mode):
    cipher = tuple(chart_ranks[glyph] for glyph in raw[setting.clear_count:])
    prior = (0,) * 5
    plain = []
    phase = setting.starts[panel]
    for first in range(0, len(cipher), 5):
        block = cipher[first:first + 5]
        operator = inverse(matrix(PITCHES[phase], len(block), setting.transpose, setting.diagonal))
        assert operator is not None
        if mode == "after-mixer":
            result = multiply(operator, subtract(block, prior))
        else:
            result = subtract(multiply(operator, block), prior)
        plain.extend(result)
        prior = block
        phase ^= 1
    return tuple(plain)


def encrypt(plain, prefix, panel, setting, chart, mode):
    start_phase = setting.starts[panel]
    output = list(prefix)
    history = (0,) * 5
    for block, first in enumerate(range(0, len(plain), 5)):
        cells = plain[first:first + 5]
        row = replay.SOURCE_PITCHES[(start_phase + block) % 2]
        before = add(cells, history) if mode == "before-mixer" else cells
        mixed = replay.convolve(before, row, setting.transpose, setting.diagonal)
        history = add(mixed, history) if mode == "after-mixer" else mixed
        output.extend(chart[index] for index in history)
    return tuple(output)


def independent_unroll(plain, panel, setting, mode):
    """Sum source-block responses without a prior ciphertext in the forward routine."""
    blocks = [plain[first:first + 5] for first in range(0, len(plain), 5)]
    operators = [matrix(PITCHES[(setting.starts[panel] + block) % 2], len(cells),
                        setting.transpose, setting.diagonal) for block, cells in enumerate(blocks)]
    totals = [[0] * len(block) for block in blocks]
    for start, (operator, source) in enumerate(zip(operators, blocks)):
        contribution = multiply(operator, source)
        for target in range(start, len(blocks)):
            width = len(blocks[target])
            contribution = contribution[:width]
            if target != start and mode == "before-mixer":
                contribution = multiply(operators[target], contribution)
            for position, rank in enumerate(contribution):
                totals[target][position] += rank
    return tuple(value % 83 for block in totals for value in block)


def shuffle_blocks(raw, indicator, rng):
    clear = 2 if indicator else 1
    for _ in range(COUNT):
        seed = rng.getrandbits(64)
        packet_rng = random.Random(seed)
        attempts = []
        output = []
        for original in raw:
            by_phase = [[], []]
            for block, start in enumerate(range(clear, len(original) - 4, 5)):
                if start > PREFIX:
                    by_phase[block % 2].append(start)
            for attempt in range(1, 10001):
                shuffled = list(original)
                for starts in by_phase:
                    blocks = [original[start:start + 5] for start in starts]
                    packet_rng.shuffle(blocks)
                    for start, block in zip(starts, blocks):
                        shuffled[start:start + 5] = block
                if clean_body(shuffled[1:]):
                    break
            else:
                raise RuntimeError("block-order null budget exceeded")
            for starts in by_phase:
                assert sorted(tuple(shuffled[start:start + 5]) for start in starts) == sorted(
                    original[start:start + 5] for start in starts)
            first_shuffled = min(by_phase[0][0], by_phase[1][0])
            assert tuple(shuffled[:first_shuffled]) == original[:first_shuffled]
            last_end = max(by_phase[0][-1], by_phase[1][-1]) + 5
            assert tuple(shuffled[last_end:]) == original[last_end:]
            attempts.append(attempt)
            output.append(tuple(shuffled))
        yield output, {"seed": seed, "body_attempts": attempts}


def plant_audit(menu):
    test = tuple(range(1, 13))
    chart = tuple(range(83))
    glyph_ranks = dict(enumerate(chart))
    fixture = {
        "after-mixer": (12, 80, 7, 2, 17, 80, 68, 66, 34, 77, 27, 19),
        "before-mixer": (12, 80, 7, 2, 17, 45, 28, 23, 17, 78, 14, 33),
    }
    for mode, expected in fixture.items():
        witness = (117,) + expected
        assert encrypt(test, (117,), 0, PITCHED[0], chart, mode) == witness
        assert decrypt(witness, 0, PITCHED[0], glyph_ranks, mode) == test
        assert independent_unroll(test, 0, PITCHED[0], mode) == expected

    sparse = tuple(glyph for glyph in range(125) if glyph % 3 != 1)[:83]
    glyph_ranks = {glyph: rank for rank, glyph in enumerate(sparse)}
    packets = []
    for draw, (mode, setting) in enumerate(menu):
        bodies = []
        for phase, residue in product(range(2), range(5)):
            panel = (2 * residue + phase + draw) % len(PANELS)
            full_before_tail = 20 + (setting.starts[panel] ^ phase)
            width = residue or 5
            length = full_before_tail * 5 + width
            language = (residue + phase + draw) % 2
            source = (literal.EN, literal.FI)[language][(draw + phase) % 3]
            plain = tuple(ALPHABET.index(char) for char in source[:length])
            assert len(plain) == length
            assert (setting.starts[panel] + (length - 1) // 5) % 2 == phase
            assert (length - 1) % 5 + 1 == width
            prefix = (117, 66)[:setting.clear_count]
            cipher = encrypt(plain, prefix, panel, setting, sparse, mode)
            assert prefix + tuple(sparse[index] for index in independent_unroll(plain, panel, setting, mode)) == cipher
            assert decrypt(cipher, panel, setting, glyph_ranks, mode) == plain
            bodies.append((PANELS[panel], "AB"[phase], width, length, ("EN", "FI")[language]))
        packets.append({"cell": f"{mode}/{setting.label}", "bodies": bodies})
    return packets


def peek(texts):
    stats = [[palette_stats(body) for body in packet] for packet in texts]
    totals = [sum(count for count, _ in packet) for packet in stats]
    best_packet = max(range(COUNT), key=totals.__getitem__)
    best_body = max(product(range(COUNT), range(len(PANELS))),
                    key=lambda index: stats[index[0]][index[1]][1])
    return {"null_packet": best_packet + 1,
            "null_body": [best_body[0] + 1, PANELS[best_body[1]]],
            "null_palette_range": [min(totals), max(totals)],
            "null_longest": stats[best_body[0]][best_body[1]][1]}


def verify_selected(cipher_packets, text_packets, pick, setting, chart, mode):
    packet_index = pick["null_packet"] - 1
    body_index, panel_name = pick["null_body"]
    selected = {(packet_index, panel) for panel in range(len(PANELS))}
    selected.add((body_index - 1, PANELS.index(panel_name)))
    for draw, panel in selected:
        stream = cipher_packets[draw][0][panel]
        plain = tuple(ALPHABET.index(char) for char in text_packets[draw][panel])
        expected = tuple(chart[index] for index in independent_unroll(plain, panel, setting, mode))
        assert stream[setting.clear_count:] == expected
    return len(selected)


def main():
    start = time.monotonic()
    menu = tuple(product(MODES, PITCHED[:16]))
    plants = plant_audit(menu)
    print(f"{len(plants)} bilingual chained plants and both worked recurrences passed.", flush=True)
    raw, reference, chart = literal.load_eyes()
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    prefix_nulls = list(literal.null_packets(raw))
    rng = random.Random(SEED_BLOCK_ORDER)
    order_nulls = {frame: list(shuffle_blocks(raw, frame, rng)) for frame in (False, True)}

    def replay_packet(packet, setting, mode, physical):
        texts = []
        for panel, stream in enumerate(packet):
            plain = decrypt(stream, panel, setting, ranks, mode)
            encoded = encrypt(plain, stream[:setting.clear_count], panel, setting, chart, mode)
            assert stream == encoded
            if physical:
                rows, cells, glyphs = reference[panel]
                assert glyphs == encoded
                replay.render_physical(encoded, rows, cells)
                independent = independent_unroll(plain, panel, setting, mode)
                assert stream[setting.clear_count:] == tuple(chart[rank] for rank in independent)
            texts.append("".join(ALPHABET[rank] for rank in plain))
        return texts

    receipts = []
    outputs = {}
    replay_count = 0
    for mode, setting in menu:
        label = f"{mode}/{setting.label}"
        eye_text = replay_packet(raw, setting, mode, physical=True)
        eye_stats = [palette_stats(body) for body in eye_text]
        replay_count += len(PANELS)
        variants = {}
        choices = {}
        for arm, cohort in (("prefix24", prefix_nulls), ("block_order", order_nulls[setting.indicator])):
            texts = [replay_packet(packet, setting, mode, physical=False) for packet, _ in cohort]
            variants[arm] = texts
            choices[arm] = peek(texts)
            replay_count += verify_selected(cohort, texts, choices[arm], setting, chart, mode)
        receipts.append({"cell": label, **choices["prefix24"], "block_order": choices["block_order"],
                         "eye_palette": sum(count for count, _ in eye_stats),
                         "eye_longest": max(run for _, run in eye_stats)})
        outputs[label] = {"eye": eye_text, "nulls": variants["prefix24"], "block_order": variants["block_order"]}

    bulk = GENERATED / "chain_outputs.json"
    literal.write_json(bulk, outputs)
    receipt = {"script_seconds": time.monotonic() - start,
               "regenerate": "python3 -B scripts/work/W300/chain.py",
               "independently_unrolled_bodies": replay_count,
               "prefix_null_seeds": [record for _, record in prefix_nulls],
               "block_order_null_seeds": {str(frame): [record for _, record in cohort]
                                          for frame, cohort in order_nulls.items()},
               "bulk": {"bytes": bulk.stat().st_size, "sha256": hashlib.sha256(bulk.read_bytes()).hexdigest()},
               "plants": plants, "menu": receipts}
    literal.write_json(RESULTS / "chain.json", receipt)
    print(f"{len(receipts)} settings, {replay_count} Eye and selected null unrolling checks, "
          f"{receipt['script_seconds']:.2f}s.", flush=True)


if __name__ == "__main__":
    main()
