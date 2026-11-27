"""Known-key Noita deck controls conditioned on exact visible copy geometry."""

from random import Random

from el1774_model import universal_no_double
from fm1577_common import decrypt, encrypt
from nj1775_model import bank
from ra1941_model import derangement

from nc1957_model import CARDS, refill


def exact_key(law, seed, tick):
    rng = Random(seed)
    readers = bank("no-adjacent", rng.getrandbits(64))
    identity = list(range(CARDS))
    if law == "W4":
        while True:
            tick()
            move = derangement(rng, rng.sample(range(CARDS), 4))
            if all(universal_no_double(move, rank, readers) for rank in range(1, 27)):
                return [identity] + [move] * 26, readers
    assert law == "Separator16"
    while True:
        tick()
        move = derangement(rng, rng.sample(range(CARDS), 16))
        if universal_no_double(move, 26, readers):
            return [identity] * 26 + [move], readers


def domains(law, frame, key):
    """Make legal output domains by fixing the move type at each clock."""
    rows, readers = key
    deck = list(range(CARDS))
    times = []
    for t in range(max(frame.lengths)):
        if law == "W4":
            # Every admitted rank makes the same legal four-site move.
            allowed = range(1, 27)
        else:
            # Emit a real space move once on the shared prefix. Later moves are advances.
            allowed = [26] if t == 1 else range(26)
        times.append([deck[readers[rank]] for rank in allowed])
        move = rows[allowed[0]]
        deck = [deck[(old + 1) % CARDS] for old in move]
    return {cell: times[cell[1]] for cell in frame.cells()}


def exact_deck(base, frame, key, law, seed, tick, cap):
    """Draw a fresh reset order and re-fill cells outside fixed window and fork halos."""
    rng = Random(seed)
    reset = rng.sample(range(CARDS), CARDS)
    rows, readers = key
    allowed = {cell: [reset[g] for g in names]
               for cell, names in domains(law, frame, key).items()}
    original = [[reset[g] for g in row] for row in base]
    trial, attempt = refill(original, frame, rng, lambda i, t: allowed[(i, t)], tick, cap)
    text = decrypt(trial, reset, rows, readers)
    assert text is not None and encrypt(text, reset, rows, readers) == trial
    if law == "W4":
        assert all(rank != 0 for row in text for rank in row)
    else:
        assert all([t for t, rank in enumerate(row) if rank == 26] == [1] for row in text)
    return trial, attempt
