"""Local framing and physical checks for the 29-card practice experiment."""
from datetime import datetime, timezone
from math import comb, factorial
import json
from pathlib import Path
from time import CLOCK_UPTIME_RAW, clock_gettime

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "generated/fm1577"
OUT = ROOT / "results/freemove29_1577_20261122"
PYTHON = Path.home() / "eyeloop/venv/bin/python"
GIB = 1 << 30
LAWS = {"L1249": 4, "W4": 4, "W8": 8, "free": None}
SEEDS = {
    "W4": {"en": 1577401, "fi": 1577402},
    "W8": {"en": 1577801, "fi": 1577802},
    "free": {"en": 1577901, "fi": 1577902},
}
NULL_SEEDS = {
    "W4": {"en": 1577411, "fi": 1577412},
    "W8": {"en": 1577811, "fi": 1577812},
    "free": {"en": 1577911, "fi": 1577912},
}
TOY_SEED = 1577007
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)


def awake():
    return clock_gettime(CLOCK_UPTIME_RAW)


def utc():
    return datetime.now(timezone.utc).isoformat()


def read(path):
    return json.loads(Path(path).read_text())


def write(path, data):
    path = Path(path)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(data, indent=2) + "\n")
    temporary.replace(path)


def legal(row, letter, readers, law, n):
    if sorted(row) != list(range(n)):
        return False
    moved = [i for i, old in enumerate(row) if i != old]
    if law == "L1249":
        return (not (letter == 0 and moved)
                and len(moved) in (0, 3, 4)
                and (len(moved) != 4 or all(row[row[i]] == i for i in moved))
                and all((row[i] + 1) % n != readers[letter] for i in readers))
    width = LAWS[law]
    return width is None or len(moved) <= width


def draw_row(rng, n, law):
    if LAWS[law] is None:
        return rng.sample(range(n), n)
    cap = min(n, LAWS[law])
    derangements = [1, 0]
    for k in range(2, cap + 1):
        derangements.append((k - 1) * (derangements[-1] + derangements[-2]))
    weights = [comb(n, k) * count for k, count in enumerate(derangements)]
    pick = rng.randrange(sum(weights))
    for k, weight in enumerate(weights):
        if pick < weight:
            break
        pick -= weight
    sites = rng.sample(range(n), k)
    order = rng.sample(sites, k)
    while any(x == y for x, y in zip(sites, order)):
        order = rng.sample(sites, k)
    row = list(range(n))
    for site, old in zip(sites, order, strict=True):
        row[site] = old
    return row


def encrypt(text, q, rows, readers):
    cipher = []
    for body in text:
        deck = q[:]
        line = []
        for letter in body:
            line.append(deck[readers[letter]])
            deck = [deck[(old + 1) % len(deck)] for old in rows[letter]]
        cipher.append(line)
    return cipher


def decrypt(cipher, q, rows, readers):
    # Independently push glyph positions instead of pulling the deck.
    n = len(q)
    pushes = []
    for row in rows:
        push = [None] * n
        for new, old in enumerate(row):
            push[(old + 1) % n] = new
        pushes.append(push)
    reading = {slot: letter for letter, slot in enumerate(readers)}
    reset = [q.index(glyph) for glyph in range(n)]
    bodies = []
    for line in cipher:
        positions = reset[:]
        body = []
        for glyph in line:
            letter = reading.get(positions[glyph])
            if letter is None:
                return None
            body.append(letter)
            positions = [pushes[letter][pos] for pos in positions]
        bodies.append(body)
    return bodies


def replay(packet, key, law):
    q, rows, text = (key[field] for field in ("q", "T", "plaintext"))
    n, readers = packet["n"], packet["sites"]
    assert len(readers) == packet["a"] == len(rows) and len(set(readers)) == len(readers)
    assert sorted(q) == list(range(n))
    assert all(legal(row, x, readers, law, n) for x, row in enumerate(rows))
    assert all(q[slot] == value for slot, value in packet["names"])
    assert all(rows[x] == row for x, row in packet["moves"])
    assert encrypt(text, q, rows, readers) == packet["ciphertext"]
    assert decrypt(packet["ciphertext"], q, rows, readers) == text
    for body, crib in zip(text, packet["crib"], strict=True):
        assert all(x == known or known is None for x, known in zip(body, crib, strict=True))
    return len(text)


def return_counts(cipher):
    cuts = []
    for j, line in enumerate(cipher):
        common = [next((i for i, pair in enumerate(zip(line, other)) if pair[0] != pair[1]),
                       min(len(line), len(other))) for other in cipher[:j]]
        cuts.append(max(common, default=0))
    by_gap = {gap: sum(line[i] == line[i + gap]
                       for line, cut in zip(cipher, cuts, strict=True)
                       for i in range(max(0, cut - gap), len(line) - gap))
              for gap in range(4, 41, 3)}
    return dict(count=sum(by_gap.values()), by_gap=by_gap, cuts=cuts)


def seen_entries(key, readers):
    """Follow each emitted glyph backwards to reset through the planted rows."""
    q, rows, text = (key[field] for field in ("q", "T", "plaintext"))
    seen = set()
    n = len(q)
    for body in text:
        for t, x in enumerate(body):
            at = readers[x]
            for earlier in reversed(body[:t]):
                seen.add((earlier, at))
                at = (rows[earlier][at] + 1) % n
    return seen
