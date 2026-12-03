"""Independent site-to-card encoder in a frame that follows the read bank."""


def placement(keyword, alphabet, chart):
    remaining = list(chart)
    front = []
    for char in keyword:
        card = chart[alphabet.index(char)]
        if card in remaining:
            remaining.remove(card)
            front.append(card)
    return front + remaining


def partners(titles, alphabet):
    offsets = []
    for title in titles:
        letters = (char for char in title.upper() if 'A' <= char <= 'Z')
        offsets.append(1 + sum(alphabet.index(char) for char in letters) % 29)
    return [(reader + offsets[reader % len(offsets)]) % 30 for reader in range(30)]


def advance(deck, read, partner, active):
    """The copy retains physical order until the swap, then follows the bank."""
    moved = list(deck)
    if active:
        first, second = 2 * read, 2 * partner
        moved[first], moved[second] = moved[second], moved[first]
    return moved[1:] + moved[:1]


def encode(text, deck, start, alphabet, partner, mask):
    relative = deck[start:] + deck[:start]
    output = []
    for char in text:
        reader = alphabet.index(char)
        output.append(relative[2 * reader])
        relative = advance(relative, reader, partner[reader], mask[reader])
    return tuple(output), relative
