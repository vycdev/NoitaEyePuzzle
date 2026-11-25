"""Public prose and whole-key draws for the synthetic reader experiment."""
from collections import Counter, deque
from hashlib import sha256
from random import Random
import re
from urllib.error import URLError
from urllib.request import urlopen

from el1774_model import IDENTITY, Practice, proposal
from fm1577_common import decrypt, encrypt
from ft1578_runtime import ROOT, pin, read, verify
from ls1748_data import LENGTHS
from nj1775_model import N, SITES, bank, practice_draw, separated
from nj1775_run import book_identity, mirror, parse_body

WORK = ROOT / "generated/layoutread_1776"
FRAME = ROOT / "results/commtrim_1761_20261125/PROTOCOL.json"
PREVIOUS = [ROOT / f"results/{tag}_20261125/PROTOCOL.json" for tag in
            ("resetname_1770", "readerset_1771", "eyelike_1774", "noadj_1775")]
BOOKS = {
    "en0": (1874, "The Railway Children", "E. Nesbit"),
    "en1": (345, "Dracula", "Bram Stoker"),
    "fi0": (13663, "Papin rouva", "Juhani Aho"),
    "fi1": (13580, "Helsinkiin", "Juhani Aho"),
}
PLANTS = {
    "en-l1249": ("en0", "L1249", "no-adjacent"),
    "fi-l1249": ("fi0", "L1249", "no-adjacent"),
    "en-w4": ("en1", "W4", "no-adjacent"),
    "fi-w4": ("fi1", "W4", "no-adjacent"),
    "en-floor": ("en0", "L1249", "floor"),
    "fi-floor": ("fi1", "W4", "floor"),
}


def seed(label):
    return int.from_bytes(sha256(f"LAYOUTREAD_1776/{label}".encode()).digest()[:8], "big")


def books():
    excluded = []
    for path in PREVIOUS:
        old = read(path)["books"]
        if "1771" in path.parent.name:
            excluded.extend(book for fold in old.values() for book in fold.values())
        else:
            excluded.extend(old.values())
    recorded = {}
    for tag, (number, title, author) in BOOKS.items():
        path = WORK / "sources" / f"pg{number}.txt"
        public = f"https://www.gutenberg.org/cache/epub/{number}/pg{number}.txt"
        urls = [mirror(number), public, f"https://www.gutenberg.org/ebooks/{number}.txt.utf-8"]
        for url in urls:
            try:
                if not path.is_file():
                    with urlopen(url, timeout=20) as stream:
                        payload = stream.read(4_000_001)
                    assert 1_000 < len(payload) <= 4_000_000
                    path.write_bytes(payload)
                raw = path.read_text(encoding="utf-8-sig")
                header, body = parse_body(raw)
                language = "english" if tag.startswith("en") else "finnish"
                metadata = re.search(r"^Language:\s*(\w+)", header, re.I | re.M)
                assert metadata[1].lower() == language if metadata else (
                    f"EBOOK {number} ***" in raw[:800] and title.lower() in body[:200])
                assert len(body) >= 25_000
                break
            except (AssertionError, URLError, UnicodeError, ValueError):
                path.unlink(missing_ok=True)
        else:
            raise OSError(f"Cannot fetch public Gutenberg text {number}")
        spec = dict(id=number, title=title, author=author, language=tag[:2],
                    catalog=f"https://www.gutenberg.org/ebooks/{number}", fetch_url=url,
                    raw=pin(path), normalized_sha256=sha256(body.encode()).hexdigest(),
                    normalized_chars=len(body))
        assert all(all(x != y for x, y in zip(book_identity(spec), book_identity(old), strict=True))
                   for old in excluded)
        excluded.append(spec)
        recorded[tag] = spec
    return recorded


def source_practice(specs):
    bodies = {}
    for spec in specs.values():
        path = ROOT / verify(spec["raw"])["path"]
        body = parse_body(path.read_text(encoding="utf-8-sig"))[1]
        assert sha256(body.encode()).hexdigest() == spec["normalized_sha256"]
        bodies[spec["id"]] = body
    return Practice(read(FRAME)["framing"], bodies)


def draw(practice, spec, law, layout, tag, *, qualify=True):
    text_seed = seed(tag + "/prose")
    text, offsets = practice.source(spec, text_seed)
    for attempt in range(64):
        reader_seed = seed(f"{tag}/{attempt}/reader")
        key_seed = seed(f"{tag}/{attempt}/key")
        readers = list(bank(layout, reader_seed))
        stats, ciphertext = practice_draw(practice, text, law, readers, key_seed)
        if not qualify or stats["doubles"] == 0:
            break
    else:
        raise RuntimeError(f"{tag} exhausted 64 independent key draws")
    rng = Random(key_seed)
    reset = rng.sample(IDENTITY, N)
    rows = [proposal(law, letter, rng) for letter in range(len(SITES))]
    packet = dict(n=N, a=len(SITES), names=[], moves=[[0, IDENTITY]], lm="-", source_model="-",
                  sites=readers, ciphertext=ciphertext, crib=text)
    key = dict(q=reset, T=rows, plaintext=text)
    evidence = physical(packet, key, law)
    assert evidence["letters"] == sum(LENGTHS)
    return packet, key, dict(book=spec["id"], law=law, layout=layout, offsets=offsets, seed=text_seed,
                             reader_seed=reader_seed, key_seed=key_seed, attempts=attempt + 1,
                             stats=stats, replay=evidence)


def physical(packet, key, law):
    text, reset, rows = key["plaintext"], key["q"], key["T"]
    readers, ciphertext = packet["sites"], packet["ciphertext"]
    assert separated(readers, N) and sorted(reset) == IDENTITY and rows[0] == IDENTITY
    assert len(readers) == len(rows) == 27
    for row in rows:
        assert sorted(row) == IDENTITY
        moved = [i for i in range(N) if i != row[i]]
        assert len(moved) <= 4
        if law == "L1249":
            assert len(moved) in (0, 3, 4)
            assert len(moved) != 4 or all(row[row[i]] == i for i in moved)
    assert encrypt(text, reset, rows, readers) == ciphertext
    assert decrypt(ciphertext, reset, rows, readers) == text
    for letters, glyphs in zip(text, ciphertext, strict=True):
        deck = deque(reset)
        for letter, glyph in zip(letters, glyphs, strict=True):
            assert deck[readers[letter]] == glyph
            deck.rotate(-1)
            deck = deque(deck[old] for old in rows[letter])
        for letter, glyph in zip(reversed(letters), reversed(glyphs), strict=True):
            prev = [None] * N
            for site, old in enumerate(rows[letter]):
                prev[(old + 1) % N] = deck[site]
            assert prev[readers[letter]] == glyph
            deck = prev
        assert list(deck) == reset
    return dict(messages=len(text), letters=sum(map(len, text)), forward=True, reverse=True, decoded=True)


def shuffled(packet, tag):
    rng = Random(seed(tag + "/shuffle"))
    crib = [body.copy() for body in packet["crib"]]
    for row, old in zip(crib, packet["crib"], strict=True):
        rng.shuffle(row)
        assert Counter(row) == Counter(old) and row != old
    return packet | {"crib": crib}


def canonical(readers):
    return [(r - readers[0]) % N for r in readers]


def rotate_key(key, original_zero):
    return key | {
        "q": [key["q"][(r + original_zero) % N] for r in range(N)],
        "T": [[(row[(r + original_zero) % N] - original_zero) % N for r in range(N)] for row in key["T"]],
    }
