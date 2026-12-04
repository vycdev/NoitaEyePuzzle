"""Match pairs of opposed chart wires and render the forward traversal."""

from itertools import groupby


def chart(alphabet, keyword):
    ordered = []
    for char in keyword + alphabet:
        if char not in ordered:
            ordered.append(char)
    return [alphabet.index(char) for char in ordered]


def wires(alphabet, left_keyword, right_keyword):
    left = chart(alphabet, left_keyword)
    right = chart(alphabet, right_keyword)
    size = len(alphabet)
    there = [None] * size
    back = [None] * size
    for entrance, wire in enumerate(left):
        exits = [i for i, opposing in enumerate(right) if (opposing + wire) % size == 0]
        exit_rank, = exits
        assert back[exit_rank] is None
        there[entrance] = exit_rank
        back[exit_rank] = entrance
    return tuple(there), tuple(back)


def forward(plain, name, stencil, frame, alphabet, inventory, clock, routing, reverse, tables):
    """Use physical slots to derive shifts independently of the CSV offsets."""
    size = len(alphabet)
    assert len(plain) + 1 == len(stencil)
    body = []
    for ordinal, slots in groupby(stencil[1:], key=lambda glyph: glyph.row_pair):
        width = sum(1 for _ in slots)
        origin = len(body)
        step = ordinal if clock == 'ordinal' else origin
        backwards = name[0] == 'W' if routing == 'side' else ordinal % 2 == 1
        table = tables[int(backwards != reverse)]
        for char in plain[origin:origin + width]:
            shifted = (alphabet.index(char) - step) % size
            image = (table[shifted] + step) % size
            body.append(inventory[image])
    assert len(body) == len(plain)
    return [frame] + body
