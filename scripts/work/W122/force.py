"""Sound continuation by all-different support among the current heads."""

import slots
from oracle import trace


def popcount(bits):
    return bin(bits).count("1")


def members(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def hall(domains):
    """Return all supported edges, or None if no injective cover exists."""
    names = list(domains)
    unions = [0] * (1 << len(names))
    support = domains.copy()
    full = len(unions) - 1
    for subset in range(1, full + 1):
        bit = subset & -subset
        union = unions[subset ^ bit] | domains[names[bit.bit_length() - 1]]
        unions[subset] = union
        vertices, neighbors = popcount(subset), popcount(union)
        if neighbors < vertices:
            return None
        if neighbors == vertices:
            # A matching must allocate every slot in a tight subset's
            # neighborhood to that subset's glyphs.
            for other in members(full ^ subset):
                support[names[other]] &= ~union
    return support


def has_cover(options):
    assigned = {}

    def augment(glyph, seen):
        for slot in members(options[glyph]):
            if slot in seen:
                continue
            seen.add(slot)
            if slot not in assigned or augment(assigned[slot], seen):
                assigned[slot] = glyph
                return True
        return False

    return all(augment(glyph, set()) for glyph in sorted(options, key=lambda g: popcount(options[g])))


def by_matching(domains):
    """Independent support by fixing each edge and matching the remaining rows."""
    if not has_cover(domains):
        return None
    result = {}
    for glyph, mask in domains.items():
        legal = 0
        for slot in members(mask):
            bit = 1 << slot
            other = {g: m & ~bit for g, m in domains.items() if g != glyph}
            if has_cover(other):
                legal |= bit
        result[glyph] = legal
    return result


def forced_slots(support):
    return sorted(
        (glyph, mask.bit_length() - 1) for glyph, mask in support.items() if popcount(mask) == 1
    )


def forcing(cribs, ciphertext, schedule, bindings, size, alphabet_size):
    a, b, depth = schedule
    legal = {(a * p + b) % size: p for p in range(alphabet_size)}
    by_glyph = {glyph: slot for slot, glyph, _ in bindings}
    unbound = ((1 << size) - 1) ^ sum(1 << slot for slot in by_glyph.values())
    tapes = []
    for crib in cribs:
        tape = list(range(size))
        for p in crib:
            slots.move(tape, (a * p + b) % size, depth)
        tapes.append(tape)
    predictions = [[] for _ in cribs]
    learned, rounds = [], []
    while True:
        domains = {}
        for body, (wire, tape) in enumerate(zip(ciphertext, tapes)):
            output = predictions[body]
            while len(output) < len(wire):
                glyph = wire[len(output)]
                if glyph not in by_glyph:
                    allowed = sum(1 << tape[rank] for rank in legal) & unbound
                    domains[glyph] = domains.get(glyph, unbound) & allowed
                    break
                rank = tape.index(by_glyph[glyph])
                if rank not in legal:
                    return "rank", predictions, learned, rounds
                output.append(legal[rank])
                slots.move(tape, rank, depth)
        if not domains:
            return "complete", predictions, learned, rounds
        support = hall(domains)
        rounds.append((sorted(domains.items()), None if support is None else sorted(support.items())))
        if support is None:
            return "hall", predictions, learned, rounds
        forced = forced_slots(support)
        if not forced:
            return "stalled", predictions, learned, rounds
        for glyph, slot in forced:
            by_glyph[glyph] = slot
            unbound ^= 1 << slot
            learned.append((glyph, slot))


def literal(cribs, ciphertext, schedule, bindings, size, alphabet_size):
    """Independent physical tape using card glyphs and negative unset-slot tags."""
    a, b, depth = schedule
    inv = pow(a, -1, size)
    initial = [-slot - 1 for slot in range(size)]
    for slot, glyph, _ in bindings:
        initial[slot] = glyph
    decks = [trace(crib, initial, schedule)[1] for crib in cribs]
    predictions = [[] for _ in cribs]
    learned, rounds = [], []
    while True:
        domains = {}
        for output, deck, wire in zip(predictions, decks, ciphertext):
            for glyph in wire[len(output):]:
                if glyph not in deck:
                    allowed = {
                        -tag - 1 for rank, tag in enumerate(deck)
                        if tag < 0 and ((rank - b) * inv) % size < alphabet_size
                    }
                    domains[glyph] = domains[glyph] & allowed if glyph in domains else allowed
                    break
                rank = deck.index(glyph)
                p = ((rank - b) * inv) % size
                if p >= alphabet_size:
                    return "rank", predictions, learned, rounds
                output.append(p)
                deck.insert(depth, deck.pop(rank))
        if not domains:
            return "complete", predictions, learned, rounds
        masks = {glyph: sum(1 << slot for slot in places) for glyph, places in domains.items()}
        support = by_matching(masks)
        rounds.append((sorted(masks.items()), None if support is None else sorted(support.items())))
        if support is None:
            return "hall", predictions, learned, rounds
        singles = sorted((glyph, next(members(mask))) for glyph, mask in support.items() if popcount(mask) == 1)
        if not singles:
            return "stalled", predictions, learned, rounds
        for glyph, slot in singles:
            marker = -slot - 1
            for deck in decks:
                deck[deck.index(marker)] = glyph
            learned.append((glyph, slot))


def verified(*args):
    result = forcing(*args)
    assert result == literal(*args)
    return result
