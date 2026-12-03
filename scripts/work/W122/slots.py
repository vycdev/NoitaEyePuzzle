"""Primary implementation. The tape carries original slot IDs."""


def move(tape, rank, depth):
    slot = tape[rank]
    if rank < depth:
        tape[rank:depth + 1] = tape[rank + 1:depth + 1] + [slot]
    else:
        tape[depth:rank + 1] = [slot] + tape[depth:rank]


def scan(cribs, cipher, schedule, size, alphabet_size):
    """Return a conflict pair or the chronological first bindings."""
    a, b, depth = schedule
    reads = [(a * p + b) % size for p in range(alphabet_size)]
    width = len(cribs[0])
    slot_first = [-1] * size
    glyph_first = [-1] * size
    first_bindings = []
    for body, (crib, wire) in enumerate(zip(cribs, cipher)):
        tape = list(range(size))
        for i, (letter, glyph) in enumerate(zip(crib, wire)):
            rank = reads[letter]
            slot = tape[rank]
            here = body * width + i
            previous = slot_first[slot]
            if previous != -1 and previous != glyph_first[glyph]:
                return (previous, here, "slot"), None
            previous = glyph_first[glyph]
            if previous != -1 and previous != slot_first[slot]:
                return (previous, here, "glyph"), None
            if previous == -1:
                slot_first[slot] = glyph_first[glyph] = here
                first_bindings.append((slot, glyph, here))
            move(tape, rank, depth)
    return None, first_bindings


def project(cribs, following, schedule, bindings, size, alphabet_size):
    a, b, depth = schedule
    reads = [(a * p + b) % size for p in range(alphabet_size)]
    rank_to_letter = {rank: p for p, rank in enumerate(reads)}
    glyph_to_slot = {glyph: slot for slot, glyph, _ in bindings}
    result = []
    for crib, wire in zip(cribs, following):
        tape = list(range(size))
        for p in crib:
            move(tape, reads[p], depth)
        row = [None] * len(wire)
        for i, glyph in enumerate(wire):
            slot = glyph_to_slot.get(glyph)
            if slot is None:
                break
            rank = tape.index(slot)
            if rank not in rank_to_letter:
                break
            row[i] = rank_to_letter[rank]
            move(tape, rank, depth)
        result.append(row)
    return result
