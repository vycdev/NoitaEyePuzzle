"""Separator sheets with one encrypted or external first glyph."""

from functools import cache
from hashlib import sha256
from itertools import combinations, pairwise
from random import Random
from typing import NamedTuple

from cd1917_intake import encode as independent_encrypt
from el1774_model import universal_no_double
from fm1577_common import decrypt, encrypt
from hi1827_sources import read_prose
from nj1775_model import bank
from ra1941_model import derangement
from wl2011_cases import draw_source, source_parts

from ft2105_runtime import LAYOUT, ROOT, WORK, pin, read, remaining

N, SPACE = 83, 26
SIZES = (8, 12, 16)
LANGUAGES = ("en", "fi")
LANE3_FIXTURE = (ROOT.with_name("NoitaEyePuzzle-lane3")
                 / "results/tiesize_2034_20261128/generated/sheets/pilot/pilot-SEP16-en1.json")
BOOK_PROTOCOL = ROOT / "results/cipheronly_2000_20261128/PROTOCOL.json"
# Four public works from the archived bilingual source design, using held-out
# quarter windows within each work. Keep the exact bytes from the archived pins.
BOOK_IDS = {"en0": "Great Expectations", "en1": "Jane Eyre",
            "fi0": "Toisten ihmisten lapset", "fi1": "Sydänmailta"}


class Book(NamedTuple):
    tokens: list[int]
    starts: dict[str, int]


def rng(label):
    return Random(int.from_bytes(sha256(f"ft2105-v1/{label}".encode()).digest()[:16], "big"))


@cache
def layout():
    source = read(LAYOUT)
    return {field: source[field] for field in ("n", "lengths", "opening_tree", "opening_pairs")} | {
        "windows": [],  # The pilot matches the opening tree, not optional suffix ties.
    }


def lengths(rows):
    return [[i, j, next((t for t, (a, b) in enumerate(zip(left, right)) if a != b),
                        min(len(left), len(right)))]
            for (i, left), (j, right) in combinations(enumerate(rows), 2)]


def draw_key(size, label, readers=None):
    if readers is None:
        readers = list(bank("no-adjacent", rng(f"{label}/bank").getrandbits(128)))
    generator = rng(f"{label}/space")
    identity = list(range(N))
    for _ in range(1000):
        move = derangement(generator, generator.sample(range(N), size))
        if universal_no_double(move, SPACE, readers):
            return {"q": rng(f"{label}/deck").sample(range(N), N),
                    "readers": readers, "moves": [identity] * SPACE + [move]}
    raise RuntimeError(f"No legal space move drawn for {label}")


def encrypt_checked(text, key):
    q, moves, readers = (key[field] for field in ("q", "moves", "readers"))
    assert all(universal_no_double(row, letter, readers) for letter, row in enumerate(moves))
    cipher = encrypt(text, q, moves, readers)
    assert decrypt(cipher, q, moves, readers) == text
    assert independent_encrypt(readers, q, moves, text) == cipher
    assert all(a != b for row in cipher for a, b in pairwise(row))
    return cipher


def enumerate_support(key):
    return sum(i != old for i, old in enumerate(key["moves"][SPACE]))


def use_book_inputs():
    """Copy only the pinned public editions to this task's local storage."""
    specs = read(BOOK_PROTOCOL)["plant_specs"]
    result = {}
    for name, title in BOOK_IDS.items():
        spec = specs[name]
        assert spec["title"] == title
        target = WORK / "books" / f"pg{spec['id']}.txt"
        if not target.is_file():
            candidates = [base / entry["path"]
                          for base in (ROOT, ROOT.with_name("NoitaEyePuzzle-lane3"))
                          for entry in (spec["raw"], spec["source_pin"])]
            candidate = next(path for path in candidates if path.is_file())
            assert pin(candidate)["sha256"] == spec["raw"]["sha256"]
            target.parent.mkdir(exist_ok=True)
            target.write_bytes(candidate.read_bytes())
        actual = pin(target)
        assert actual["sha256"] == spec["raw"]["sha256"]
        result[name] = {"id": spec["id"], "title": title, "raw": actual}
    return result


def book(spec):
    path = ROOT / spec["raw"]["path"]
    assert pin(path) == spec["raw"]
    prose, starts, _ = read_prose(path, spec["id"], spec["title"], "en" if spec["id"] in {1400, 1260} else "fi")
    return Book([SPACE if ch == " " else ord(ch) - 97 for ch in prose], dict(starts))


def pick_initials(source, label):
    weights = {ord(ch) - 97: count for ch, count in sorted(source.starts.items())}
    generator = rng(f"{label}/initials")
    result = []
    for _ in range(9):
        value = generator.choices(list(weights), weights=list(weights.values()))[0]
        result.append(value)
        del weights[value]
    return result


def synthetic_body(source, label, phase):
    geometry = layout()
    midpoint = len(source.tokens) // 2
    section = source.tokens[:midpoint] if phase.startswith("pilot") else source.tokens[midpoint:]
    return draw_source(geometry, section, f"ft2105-v1/{label}", parts())[0]


@cache
def parts():
    return source_parts(layout())


def matched_outside(body, label):
    # Choose from the label alphabet without consulting the key. The only
    # conditioning is distinct frames and no doubles at the joined boundary.
    assert len({row[0] for row in body}) == 1
    forbidden = body[0][0]
    frames = rng(f"{label}/external").sample([g for g in range(N) if g != forbidden], 9)
    return [[frame, *row] for frame, row in zip(frames, body, strict=True)]


def check_geometry(rows, geometry):
    assert list(map(len, rows)) == [n + 1 for n in geometry["lengths"]]
    assert len({row[0] for row in rows}) == 9
    assert lengths([row[1:] for row in rows]) == geometry["opening_pairs"]
    assert all(a != b for row in rows for a, b in pairwise(row))


def paired_sheet(phase, lang, size, i, source):
    if remaining() <= 90:
        raise TimeoutError("Closeout reserve reached during sheet generation")
    label = f"{phase}/{lang}/{size}/{i}"
    text = synthetic_body(source, label, phase)
    # Condition only on the shared body inventory, before assigning either
    # arm's first glyphs. Separator sheets can occasionally omit a card.
    for attempt in range(100):
        key = draw_key(size, f"{label}/attempt-{attempt}")
        outside_key = key | {"q": key["q"][1:] + key["q"][:1]}
        outside_body = encrypt_checked(text, outside_key)
        if len({g for row in outside_body for g in row}) == N:
            break
    else:
        raise RuntimeError(f"No full-inventory synthetic key drawn for {label}")
    initials = pick_initials(source, label)
    inside_text = [[a, *row] for a, row in zip(initials, text, strict=True)]
    inside = encrypt_checked(inside_text, key)
    # Every first letter applies the same pure advance. A rotated initial
    # deck in the outside arm makes its suffix exactly equal.
    assert [row[1:] for row in inside] == outside_body
    outside = matched_outside(outside_body, label)
    for arm in (inside, outside):
        check_geometry(arm, layout())
        assert len({g for row in arm for g in row}) == N
    return {"inside": inside, "outside": outside, "known_key": key,
            "body_tokens": text, "inside_initials": initials, "label": label,
            "inventory_key_attempts": attempt + 1}
