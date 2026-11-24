"""Use the existing exact repair with full-width 83-card position masks."""

import inspect
import sys

import numpy as np


def position_bits(masks, cards):
    width = (cards + 7) // 8
    payload = b"".join(mask.to_bytes(width, "little") for mask in masks)
    slots = np.frombuffer(payload, dtype=np.uint8).reshape(-1, cards, width)
    glyphs = np.unpackbits(slots, axis=2, count=cards, bitorder="little")
    return glyphs.transpose(0, 2, 1).astype(np.bool_, copy=False)


def check():
    import random

    generator = random.Random(1723)
    for cards in (29, 43, 57, 64, 65, 83):
        masks = [0, 1, 1 << (cards - 1), (1 << cards) - 1]
        masks += [generator.getrandbits(cards) for _ in range(3 * cards - len(masks))]
        result = position_bits(masks, cards)
        expected = np.asarray([[(mask >> glyph) & 1 for mask in masks]
                               for glyph in range(cards)], dtype=bool).reshape(cards, 3, cards)
        assert np.array_equal(result, expected.transpose(1, 0, 2))
        if cards <= 64:
            slots = np.asarray(masks, dtype=np.uint64).reshape(-1, cards)
            bits = np.left_shift(np.uint64(1), np.arange(cards, dtype=np.uint64))
            assert np.array_equal(result, (slots[:, None, :] & bits[None, :, None]) != 0)
    return {"legacy_equivalence_widths": [29, 43, 57, 64], "scalar_equivalence_widths": [29, 43, 57, 64, 65, 83],
            "top_bit_included": True, "exact_boolean_comparison": True}


def install():
    import sp1710_search
    import w4r1482_paths as paths

    source = inspect.getsource(paths.add_prefix_paths)
    old = ("    slot_masks = np.asarray(masks, dtype=np.uint64).reshape(-1, n)\n"
           "    position_bits = np.left_shift(np.uint64(1), np.arange(n, dtype=np.uint64))\n"
           "    original = (slot_masks[:, None, :] & position_bits[None, :, None]) != 0\n")
    assert source.count(old) == 1
    scope = vars(paths) | {"full_width_position_bits": position_bits}
    replacement = "    original = full_width_position_bits(masks, n)\n"
    exec(compile(source.replace(old, replacement), paths.__file__, "exec"), scope)
    sp1710_search.add_prefix_paths = scope["add_prefix_paths"]


if __name__ == "__main__":
    from sh1723_worker import main

    if sys.argv[2].startswith("repair"):
        install()
    main()
