"""Published coordinates and fixed literal crib constraints for W226."""

from itertools import combinations
from pathlib import Path
import subprocess
import unicodedata


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W226"
NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
PAIRS = tuple(combinations(range(len(NAMES)), 2))
COORDINATES = {"queue": (8, 19, 23), "published": (9, 20, 24)}
FLANK = 6
DRAWS = 399
CLASSES = 83


def fold(token):
    return unicodedata.normalize("NFKD", token.upper()).encode("ascii", "ignore").decode("ascii")


GREETING, *TERMS = map(fold, ("ÄSÄNGÜ", "BITIG", "SÖZ", "ÖTÜG"))
LETTERS = tuple(sorted(set(GREETING + "".join(TERMS))))


def holdouts(term):
    seen = set(GREETING)
    held = []
    for offset, letter in enumerate(term):
        if letter in seen:
            held.append((term, offset, letter))
        seen.add(letter)
    return tuple(held)


HELD = {term: holdouts(term) for term in TERMS}


def utc():
    return subprocess.check_output(
        ["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True
    ).strip()


def first_inequality(a, b):
    return next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))


def depths(packet):
    return {pair: first_inequality(packet[pair[0]], packet[pair[1]]) for pair in PAIRS}


def published_tree(forks):
    early, middle, late = forks
    # Each smaller shared prefix overwrites its ancestor depth.
    result = dict.fromkeys(PAIRS, 2)
    for members, depth in (
        ((0, 1, 2), late),
        ((3, 4, 5, 6, 7, 8), 5),
        ((4, 6, 7, 8), early),
        ((6, 7, 8), middle),
    ):
        for pair in combinations(members, 2):
            result[pair] = depth
    return result
