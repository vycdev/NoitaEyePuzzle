"""Historical synthetic packet validation and 43-card practice framing."""
from collections import Counter
from itertools import chain, permutations
from pathlib import Path
import random

from wm1439_runtime import WORK, load, verify

ASSETS = Path("results/freshgate716c_1412_20261118/generated/intake/assets")
DOMAINS = Path("results/domain43_1424_20261118")
PLANTS = ("1315001", "1315004")
FRACTIONS = ("90", "75", "716")
NULL_SEED = 1439099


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


def render(tag, packet, seconds, seed, *, key=None, tracker="-", keep_keys=False):
    n, a = packet["n"], packet["a"]
    language = packet["language"]
    assert packet["readers"] == [n*x//a for x in range(a)]
    names = [-1]*n if key is None else key["q"]
    moves = [list(range(n)), *([[-1]*n] * (a-1))] if key is None else key["T"]
    states, edges, observations = graph(packet)
    lines = [(n, a, 4, seconds, 0, seed, 0), names, *moves,
             (states, len(edges), len(observations)), *edges, *observations,
             "0", str(len(packet["ciphertext"]))]
    lines.extend([len(cipher), *cipher, *(-1 if x is None else x for x in crib)]
                 for cipher, crib in zip(packet["ciphertext"], packet["crib"], strict=True))
    lines.extend((str(ASSETS / f"lm_{language}.bin"), str(int(keep_keys)), "-",
                  str(ASSETS / f"S_{language}.bin"), "20000", f"{tracker} 0 frequent"))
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


def source(case):
    historical = load(DOMAINS / "STAGE0.json")["inputs"][case]
    pins = {k: verify(historical[k]) for k in ("packet", "answer")}
    packet, key = (load(pins[k]["path"]) for k in ("packet", "answer"))
    assert (packet["n"], packet["a"], [len(r) for r in key["plaintext"]]) == (
        43, 27, [98,102,117,101,136,123,118,119,113])
    assert len(replay(packet, key)) == 1027
    return packet, key, pins


def mask(packet, key, fraction):
    if fraction == "716":
        sizes = [43, 45, 51, 44, 59, 54, 52, 52, 49]
    else:
        sizes = [len(row)*int(fraction)//100 for row in key["plaintext"]]
    masked = dict(packet, crib=[row[:size] + [None]*(len(row)-size)
                               for size, row in zip(sizes, key["plaintext"], strict=True)])
    assert len(replay(masked, key)) == 1027
    return masked, sizes


def shuffle_suffix(packet, sizes):
    """Match the per-message suffix shuffle and maintain no adjacent repeats."""
    rng = random.Random(NULL_SEED)
    cipher, attempts = [], []
    for row, k in zip(packet["ciphertext"], sizes, strict=True):
        original = row[k:]
        suffix = original[:]
        for draw in range(1, 100001):
            rng.shuffle(suffix)
            if suffix != original and suffix[0] != row[k-1] and all(
                    x != y for x, y in zip(suffix, suffix[1:])):
                assert Counter(original) == Counter(suffix)
                cipher.append(row[:k] + suffix)
                attempts.append(draw)
                break
        else:
            raise RuntimeError("Could not generate a changed suffix shuffle without adjacent repeats")
    return dict(packet, ciphertext=cipher), attempts


def legal_tiny(n, readers):
    return [[row for row in permutations(range(n)) if legal_row(row, x, readers, n)]
            for x in range(len(readers))]


def write_tracker(case, key):
    path = WORK / "inputs" / f"{case}.truth"
    path.write_text(" ".join(map(str, chain(key["q"], *key["T"]))) + "\n")
    return path
