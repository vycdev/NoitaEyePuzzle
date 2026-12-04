"""Supplied-key model and paired source factory for W210."""
import hashlib
import json
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path
from random import Random

ROOT = Path(__file__).resolve().parents[3]
BOOK = ROOT / "data/reference_texts/kalevala_english_pg5186.txt"
BULK = ROOT / "generated/work_W210"
RESULTS = ROOT / "results/work/W210"
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
E4, W4 = 6, 7
STARTS = (40, 56)
WIDTH = 30
SLOTS = tuple(range(83))
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ "
SWAP_COUNTS = tuple(range(5))


@dataclass(frozen=True)
class Base:
    deck: tuple
    readers: tuple
    shuffle: tuple


def utc():
    return subprocess.check_output(
        ["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True
    ).strip()


def put(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as handle:
        json.dump(data, handle, sort_keys=True, separators=(",", ":"), allow_nan=False)
        handle.write("\n")


def get(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_runes():
    verse = BOOK.read_text(encoding="utf-8-sig").split("\nGLOSSARY\n", 1)[0]
    sections = re.split(r"^RUNE ([IVXLCDM]+)\.[ \t]*$\n", verse, flags=re.MULTILINE)
    runes = []
    for label, section in zip(sections[1::2], sections[2::2]):
        lines = [line.strip() for line in section.splitlines() if line.strip()]
        runes.append((label, re.sub(r"[^A-Z]", "", "".join(lines[1:]).upper())))
    assert len(runes) == 50 and len({label for label, _ in runes}) == 50
    assert min(len(letters) for _, letters in runes) >= max(LENGTHS)
    return runes


def draw_sources(runes, namespace, draw):
    rng = Random(f"W210/{namespace}/source/{draw}")
    tracts, coords = [], []
    for (rune, text), length in zip(rng.sample(runes, 10), (*LENGTHS, WIDTH)):
        start = rng.randrange(len(text) - length + 1)
        tracts.append(tuple(ALPHABET.index(letter) for letter in text[start:start + length]))
        coords.append((rune, start, length))
    return tuple(tracts[:-1]), tracts[-1], coords


def replace(text, start, content):
    return text[:start] + content + text[start + len(content):]


def copy_donor(original, donor, starts=STARTS):
    copied = list(original)
    for carrier, start in zip((E4, W4), starts):
        copied[carrier] = replace(original[carrier], start, donor)
    return tuple(copied)


def draw_base(namespace, draw):
    rng = Random(f"W210/{namespace}/base/{draw}")
    deck = tuple(rng.sample(SLOTS, len(SLOTS)))
    readers = tuple(rng.sample(SLOTS, len(ALPHABET)))
    reader_set = set(readers)
    destinations = rng.sample([p for p in SLOTS if p not in reader_set], len(readers))
    assigned = dict(zip(readers, destinations))
    used = set(destinations)
    remaining = [p for p in SLOTS if p not in used]
    rng.shuffle(remaining)
    rest = iter(remaining)
    shuffle = tuple(assigned[p] if p in assigned else next(rest) for p in SLOTS)
    return Base(deck, readers, shuffle)


def draw_swaps(base, namespace, draw, count):
    if count == 0:
        return ((),) * len(base.readers), 0
    rng = Random(f"W210/{namespace}/actions/{draw}/{count}")
    choices = []
    max_attempts = 0
    shuffle_inverse = inverse(base.shuffle)
    read_set = set(base.readers)
    for reader in base.readers:
        site = shuffle_inverse[reader]
        for attempt in range(1, 10001):
            sites = rng.sample(SLOTS, 2 * count)
            swaps = tuple(zip(sites[::2], sites[1::2]))
            # T is self-inverse, so only check the preimage of this letter's reader.
            preimage = site
            for left, right in swaps:
                if site == left:
                    preimage = right
                elif site == right:
                    preimage = left
            if preimage not in read_set:
                choices.append(swaps)
                max_attempts = max(max_attempts, attempt)
                break
        else:
            raise TimeoutError(f"UNKNOWN: legal-swap cap for {namespace}/{draw}/{count}/{reader}")
    return tuple(choices), max_attempts


def inverse(permutation):
    result = [None] * len(permutation)
    for source, target in enumerate(permutation):
        result[target] = source
    return tuple(result)


def pull_tables(base, swaps_by_letter):
    tables = []
    for swaps in swaps_by_letter:
        action = list(base.shuffle)
        for left, right in swaps:
            action[left], action[right] = action[right], action[left]
        tables.append(tuple(action))
    return tuple(tables)


def encode(base, tables, text):
    deck = base.deck
    out = []
    for letter in text:
        out.append(deck[base.readers[letter]])
        deck = tuple(deck[slot] for slot in tables[letter])
    return tuple(out)
