"""Draw natural-zero practice packets with committed 1775 geometry and moves."""
from hashlib import sha256
from random import Random
import re
from urllib.error import URLError
from urllib.request import urlopen

from el1774_model import IDENTITY, Practice, proposal
from ft1578_runtime import ROOT, pin, read, verify, write
from lw1780_layout import WORK, physical
from nj1606_common import mask
from nj1775_model import N, SITES, bank, practice_draw
from nj1775_run import mirror, parse_body
from w83_1758_common import legal_row

FRAME = ROOT / "results/commtrim_1761_20261125/PROTOCOL.json"
BOOKS = {
    "en": (28725, "Harding's Luck", "E. Nesbit", "English"),
    "fi": (75748, "Niniven lapset", "Maila Talvio", "Finnish"),
}
RESERVATIONS = {
    "sealed83_840_1739_20261124": ("V4W_FREEZE", "SEALED_INPUTS"),
    "bracket83_1749_20261125": ("BRACKET_PROTOCOL", "SEALED_PROTOCOL", "SEALED_INPUTS"),
    "sealw4_1763_20261125": ("STAGE0", "STAGE2"),
    "cribshape83_1767_20261125": ("FREEZE", "STAGE0"),
    "hiddenw4_1772_20261125": ("OPEN_BOOKS", "OPENED_INPUTS", "SEALED_PROTOCOL", "SEALED_INPUTS"),
    "sealcrib720_1773_20261125": ("FREEZE", "SEALED_INPUTS", "SOURCE_EXCLUSION_AT_FREEZE"),
    "layoutread_1776_20261125": ("PROTOCOL", "STAGE0"),
    "sealw4840_1777_20261125": ("STAGE0", "STAGE2"),
    "noadj_1775_20261125": ("PROTOCOL",),
    "eyelike_1774_20261125": ("PROTOCOL",),
}
ATTEMPTS = 64


def books():
    records = [ROOT / "notes/IDEAS.md"] + [
        ROOT / "results" / folder / f"{name}.json"
        for folder, names in RESERVATIONS.items() for name in names
    ]
    prior = {p: p.read_text() for p in records}
    sources = {}
    for country, (number, title, author, lang) in BOOKS.items():
        catalogue = f"https://www.gutenberg.org/ebooks/{number}"
        urls = (f"https://www.gutenberg.org/cache/epub/{number}/pg{number}.txt", mirror(number),
                mirror(number).replace("-0.txt", ".txt"))
        path = WORK / "sources" / f"pg{number}.txt"
        info = path.with_suffix(".json")
        if not info.exists():
            failures = []
            for url in urls:
                try:
                    with urlopen(url, timeout=25) as stream:
                        raw = stream.read(4_000_001)
                    assert 1000 < len(raw) <= 4_000_000
                    text = raw.decode("utf-8-sig")
                    header, plain = parse_body(text)
                    # Newer Gutenberg exports put the metadata below START.
                    metadata = header if header.strip() else text[:8192]
                    assert re.search(rf"^Language:\s*{lang}\b", metadata, re.M | re.I)
                    assert title.casefold() in metadata.casefold() and len(plain) >= 25000
                    path.write_bytes(raw)
                except (URLError, AssertionError, ValueError, UnicodeError) as error:
                    failures.append(f"{url} {error!r}")
                else:
                    source = dict(id=number, title=title, author=author, language=lang,
                                  catalogue=catalogue, fetch_url=url, raw=pin(path),
                                  normalized_sha256=sha256(plain.encode()).hexdigest(),
                                  normalized_chars=len(plain))
                    write(info, source)
                    break
            else:
                raise OSError("; ".join(failures))
        source = read(info)
        verify(source["raw"])
        patterns = [re.escape(title), rf"(?:pg|/ebooks/|/epub/|/files/){number}(?!\d)",
                    rf'"(?:id|book|gutenberg_id)"\s*:\s*"?{number}\b',
                    source["raw"]["sha256"], source["normalized_sha256"]]
        hits = [str(p.relative_to(ROOT)) for p, data in prior.items()
                if re.search("|".join(patterns), data, flags=re.I)]
        assert not hits, (title, hits)
        sources[country] = source
    return dict(books=sources, reviewed=[str(p.relative_to(ROOT)) for p in records])


def practice(specs):
    bodies = {}
    for book in specs.values():
        path = ROOT / verify(book["raw"])["path"]
        _, body = parse_body(path.read_text(encoding="utf-8-sig"))
        assert sha256(body.encode()).hexdigest() == book["normalized_sha256"]
        bodies[book["id"]] = body
    return Practice(read(FRAME)["framing"], bodies)


def derive(master, label):
    """Use a disjoint >=128-bit namespace from the earlier <=64-bit draws."""
    digest = sha256(f"LAYOUTW4_1780/{master}/{label}".encode()).digest()[:16]
    return (1 << 128) | int.from_bytes(digest, "big")


def draw(model, book, master, cuts):
    text, offsets = model.source(book, derive(master, "text"))
    discarded = []
    for attempt in range(ATTEMPTS):
        sites = list(bank("no-adjacent", derive(master, f"{attempt}/bank")))
        key_seed = derive(master, f"{attempt}/key")
        stats, ciphertext = practice_draw(model, text, "W4", sites, key_seed, audit=True)
        if not stats["doubles"]:
            break
        discarded.append(stats["doubles"])
    else:
        raise RuntimeError("64 whole-deck draws all had adjacent doubles")
    rng = Random(key_seed)
    reset = rng.sample(range(N), N)
    rows = [proposal("W4", letter, rng) for letter in range(len(SITES))]
    packet = mask(dict(n=N, a=len(sites), sites=sites, names=[], moves=[[0, IDENTITY]],
                       lm="-", source_model="-", ciphertext=ciphertext, crib=text), cuts)
    key = dict(q=reset, T=rows, plaintext=text)
    replay = physical(packet, key, frozen_law=False)
    excluded = [x for x, row in enumerate(rows) if not legal_row(row, x, sites, N, 4)]
    evidence = dict(book=book["id"], stats=stats, sites=sites, attempts=attempt + 1,
                    rejected_whole_deck_doubles=discarded, rejected_or_repaired_rows=0,
                    rows_excluded_by_frozen_no_double_predicate=excluded, physical=replay)
    return packet, key, evidence | {"offsets": offsets}


def grade(packet, key, truth):
    from sc1409_replay_io import text_hash

    physical(packet, truth, frozen_law=False)
    replay = physical(packet, key)
    residuals = [[m, i, planted, found]
                 for m, (left, right) in enumerate(zip(truth["plaintext"], key["plaintext"], strict=True))
                 for i, (planted, found) in enumerate(zip(left, right, strict=True)) if planted != found]
    correct = replay["letters"] - len(residuals)
    return dict(**replay, ciphertext_equivalent=True, residuals=residuals, correct=correct,
                qualifies=correct >= 1007, text_sha256=text_hash(key["plaintext"]))
