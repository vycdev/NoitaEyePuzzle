"""Forward block placement with a row-derived reset clock."""

from functools import lru_cache
from string import ascii_uppercase


ALPHABET = ascii_uppercase + "ÅÄÖ " + "".join(
    chr(codepoint) for codepoint in range(33, 127) if chr(codepoint) not in ascii_uppercase
)[:53]
LETTER_RANK = {letter: rank for rank, letter in enumerate(ALPHABET)}


def physical_widths(rows):
    widths = []
    for upper, lower in zip(rows[::2], rows[1::2]):
        count, leftover = divmod(len(upper) + len(lower), 3)
        assert leftover == 0
        widths.append(count)
    return tuple(widths)


@lru_cache(maxsize=None)
def slots(setting, raw_widths):
    """Return each emitted cell's source index and modular shift."""
    remaining_frame = 2
    widths = []
    for width in raw_widths:
        dropped = min(remaining_frame, width)
        widths.append(width - dropped)
        remaining_frame -= dropped
    assert remaining_frame == 0
    if setting.reset == "body":
        widths = [sum(widths)]

    slots_by_emit = [None] * sum(widths)
    segment_start = 0
    for width in widths:
        for block_start in range(0, width, 9):
            size = min(9, width - block_start)
            clocks = range(block_start, block_start + size)
            priorities = [LETTER_RANK[setting.sort_key[t % len(setting.sort_key)]] for t in clocks]
            start = segment_start + block_start
            for i, t in enumerate(clocks):
                j = i
                if setting.mode != "identity":
                    j = sum(priority < priorities[i] or (priority == priorities[i] and k < i)
                            for k, priority in enumerate(priorities))
                if setting.mode == "zero":
                    translation = 0
                else:
                    translation = LETTER_RANK[setting.add_key[t % len(setting.add_key)]]
                assert slots_by_emit[start + j] is None
                slots_by_emit[start + j] = start + i, translation
        segment_start += width
    assert all(slot is not None for slot in slots_by_emit)
    return tuple(slots_by_emit)


def encode(text, setting, chart, raw_widths, raw_frame):
    route = slots(setting, raw_widths)
    assert len(text) == len(route)
    return (raw_frame, 66, *(chart[(LETTER_RANK[text[i]] + shift) % 83] for i, shift in route))
