"""Independent physical replay for the synthetic L1249 puzzle."""
import json

def legal_row(row, n, readers, x):
    identity = list(range(n))
    if sorted(row) != identity or (x == 0 and list(row) != identity):
        return False
    # An allowed nonidentity is a 3-cycle or two disjoint swaps.
    changed = [i for i, v in enumerate(row) if i != v]
    if len(changed) not in (0, 3, 4):
        return False
    if len(changed) == 4 and any(row[row[i]] != i for i in changed):
        return False
    return all((row[r] + 1) % n != readers[x] for r in readers)


def encrypt(packet, q, rows, text):
    cipher = []
    n, readers = packet["n"], packet["readers"]
    for message in text:
        deck = list(q)
        body = []
        for letter in message:
            body.append(deck[readers[letter]])
            deck = [deck[(site + 1) % n] for site in rows[letter]]
        cipher.append(body)
    return cipher


def decrypt(packet, q, rows):
    n = packet["n"]
    readers = {site: x for x, site in enumerate(packet["readers"])}
    initial = {glyph: site for site, glyph in enumerate(q)}
    updates = [{(old + 1) % n: new for new, old in enumerate(row)} for row in rows]
    text = []
    for cipher in packet["ciphertext"]:
        positions = initial.copy()
        body = []
        for glyph in cipher:
            letter = readers[positions[glyph]]
            body.append(letter)
            positions = {g: updates[letter][site] for g, site in positions.items()}
        text.append(body)
    return text


def physical(packet, key, text, names=None, moves=None):
    q, rows = key["q"], key["T"]
    n, a = packet["n"], packet["a"]
    assert sorted(q) == list(range(n)) and len(rows) == a
    assert all(legal_row(row, n, packet["readers"], x) for x, row in enumerate(rows))
    assert all(q[card] == glyph for card, glyph in (names or {}).items())
    assert all(rows[x] == row for x, row in (moves or {}).items())
    assert encrypt(packet, q, rows, text) == packet["ciphertext"]
    assert decrypt(packet, q, rows) == text
    for crib, body in zip(packet["crib"], text, strict=True):
        assert all(x is None or x == y for x, y in zip(crib, body, strict=True))


def read_jsonl(path):
    if path.is_file():
        with path.open() as f:
            return [json.loads(line) for line in f]
    return []
