"""Synthetic packet framing and independent physical certificate replay."""
from itertools import chain
from pathlib import Path

from ds1484_watch import WORK

ASSETS = Path("results/freshgate716c_1412_20261118/generated/intake/assets")


def graph(packet):
    """Match the frozen fg1412 known-prefix graph and insertion order."""
    ids = {(): 0}
    edges, observations = [], []
    for cipher, known in zip(packet["ciphertext"], packet["crib"], strict=True):
        prefix = ()
        for i, x in enumerate(known):
            if x is None:
                break
            observations.append((ids[prefix], packet["readers"][x], cipher[i]))
            if i+1 == len(known) or known[i+1] is None:
                break
            extended = (*prefix, x)
            if extended not in ids:
                ids[extended] = len(ids)
                edges.append((ids[prefix], ids[extended], x))
            prefix = extended
    return len(ids), edges, observations


def render(tag, packet, seconds, seed, *, key=None, tracker="-", keep_keys=False, expansion_limit=0, text_limit=0):
    n, a = packet["n"], packet["a"]
    language = packet["language"]
    assert packet["readers"] == [n*x//a for x in range(a)]
    names = [-1]*n if key is None else key["q"]
    moves = [list(range(n)), *([[-1]*n] * (a-1))] if key is None else key["T"]
    states, edges, observations = graph(packet)
    lines = [(n, a, 4, seconds, text_limit, seed, 0), names, *moves,
             (states, len(edges), len(observations)), *edges, *observations,
             "0", str(len(packet["ciphertext"]))]
    lines.extend([len(cipher), *cipher, *(-1 if x is None else x for x in crib)]
                 for cipher, crib in zip(packet["ciphertext"], packet["crib"], strict=True))
    lines.extend((str(ASSETS / f"lm_{language}.bin"), str(int(keep_keys)), "-",
                  str(ASSETS / f"S_{language}.bin"), "20000", f"{tracker} {expansion_limit} frequent"))
    path = WORK / "inputs" / f"{tag}.txt"
    path.write_text("\n".join(line if isinstance(line, str) else " ".join(map(str, line))
                              for line in lines) + "\n")
    return path


def legal_row(row, letter, readers, n):
    sites = list(range(n))
    if sorted(row) != sites or (letter == 0 and list(row) != sites):
        return False
    moved = [r for r in sites if row[r] != r]
    if len(moved) not in (0, 3, 4) or (len(moved) == 4 and any(row[row[r]] != r for r in moved)):
        return False
    return all((row[r]+1) % n != readers[letter] for r in readers)


def encrypt(text, q, moves, readers):
    n = len(q)
    result = []
    for body in text:
        deck = list(q)
        cipher = []
        for x in body:
            cipher.append(deck[readers[x]])
            deck = [deck[(old+1) % n] for old in moves[x]]
        result.append(cipher)
    return result


def decrypt(ciphertext, q, moves, readers, crib):
    """Push each glyph's position through the advance and the move."""
    n = len(q)
    lookup = {r:x for x, r in enumerate(readers)}
    prepare = []
    for row in moves:
        pull = [(r+1) % n for r in row]
        prepare.append([pull.index(r) for r in range(n)])
    reset = [q.index(card) for card in range(n)]
    result = []
    for cipher, known in zip(ciphertext, crib, strict=True):
        pos = reset[:]
        text = []
        for card, given in zip(cipher, known, strict=True):
            x = lookup.get(pos[card])
            if x is None or (given is not None and x != given):
                return None
            text.append(x)
            pos = [prepare[x][r] for r in pos]
        result.append(text)
    return result


def replay(packet, key):
    text, q, moves = (key[x] for x in ("plaintext", "q", "T"))
    n, a, readers = (packet[x] for x in ("n", "a", "readers"))
    assert sorted(q) == list(range(n)) and len(moves) == a
    assert all(legal_row(row, x, readers, n) for x, row in enumerate(moves))
    assert encrypt(text, q, moves, readers) == packet["ciphertext"]
    assert decrypt(packet["ciphertext"], q, moves, readers, packet["crib"]) == text
    return bytes(chain.from_iterable(text))
