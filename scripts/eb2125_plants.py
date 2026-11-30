"""Plant two exact recorded opening patterns on synthetic practice sheets."""

from hashlib import sha256
from random import Random
import json
from unittest.mock import patch

from eb2125_protocol import BOOKS, LANE1, PLANT_SEED, ROOT, SIZES, WORK, check, pin, read, verified, write

BOOK_ALPHABET = "abcdefghijklmnopqrstuvwxyz"
SOURCE_BANKS = {"EN": "980 A27_real", "FI": "980 A30_real"}
FORM_INDEX = LANE1 / "results/marathon68_980_20261103/MENU_INDEX980.json"


def sources():
    from nj1775_run import parse_body

    books = {}
    for lang, number in BOOKS.items():
        path = WORK / "books" / f"pg{number}.txt"
        raw = path.read_text(encoding="utf-8-sig")
        _, text = parse_body(raw)
        assert len(text) >= 4000
        assert set(text) <= set(BOOK_ALPHABET + " ")
        url = path.with_suffix(".url").read_text().strip()
        books[lang] = dict(number=number, file=pin(path), download=url,
                           catalog=f"https://www.gutenberg.org/ebooks/{number}",
                           normalized_sha256=sha256(text.encode()).hexdigest())
    return books


def form_specs():
    index = read(FORM_INDEX)
    return {lang: {k: index[bank.split()[1]][k] for k in ("bytes", "path", "sha256")}
            for lang, bank in SOURCE_BANKS.items()}


def prefix(spec, crib_id):
    path = verified(spec, LANE1)
    for line in path.read_text().splitlines():
        entry = json.loads(line)
        if entry["id"] == crib_id:
            lines = [line[:30] for line in entry["prefixes"]]
            assert len(lines) == 9 and all(len(line) == 30 for line in lines)
            chars = set("".join(lines)) - {" "}
            # Keep every equality class distinct when projecting Finnish
            # letters into the 26 ordinary reader labels.
            replacements = dict(zip(sorted(chars - set(BOOK_ALPHABET)),
                                    sorted(set(BOOK_ALPHABET) - chars)))
            assert len(chars) <= 26 and set(replacements) == chars - set(BOOK_ALPHABET)
            alphabet = BOOK_ALPHABET + " "
            return [[alphabet.index(replacements.get(c, c)) for c in line] for line in lines]
    raise ValueError(f"Bank ID missing from source manifest: {crib_id}")


def plant(lang, cards, geometry, freeze, deadline):
    from cd2089_banks import pattern, tree_ok
    import cd2089_run as generator
    from dr2012_model import encrypt, legal, replay, support, trace
    from nj1775_run import parse_body
    from rc2124_run import audit_sheet

    check(deadline)
    plan = freeze["positive_control"]
    source_bank = plan["source_banks"][lang]
    options = [i for i, row in enumerate(cards) if row["bank"] == source_bank]
    rng = Random(f"{PLANT_SEED}/{lang}/choice")
    index = rng.choice(options)
    size = rng.choice(SIZES)
    crib = cards[index]
    heads = prefix(plan["forms"][lang], crib["id"])
    assert pattern(heads) == crib["pattern"]
    book = plan["books"][lang]
    path = verified(book["file"], ROOT)
    _, text = parse_body(path.read_text(encoding="utf-8-sig"))
    assert sha256(text.encode()).hexdigest() == book["normalized_sha256"]
    rng = Random(f"{PLANT_SEED}/{lang}/text")
    alphabet = BOOK_ALPHABET + " "
    offsets = []
    plain = []
    for head, length in zip(heads, geometry["lengths"], strict=True):
        needed = length - len(head)
        offset = rng.randrange(len(text)//4, 3*len(text)//4 - needed)
        offsets.append(offset)
        plain.append(head + [alphabet.index(c) for c in text[offset:offset+needed]])
    assert tree_ok(plain, geometry)
    assert pattern(plain) == crib["pattern"]
    with patch.object(generator, "check", lambda: check(deadline)):
        key, glyphs, draws = generator.draw_cipher(plain, PLANT_SEED, lang, size)
    audit_sheet(glyphs, geometry)
    assert legal(key) and key["advance"] == 1 and support(key) == size
    assert trace(key, glyphs) == plain and encrypt(key, plain) == glyphs
    assert replay(key, plain, glyphs) == geometry["lengths"]
    material = WORK / f"PLANT_{lang}.json"
    write(material, dict(plaintext=plain, key=key, ciphertext=glyphs, pattern=crib["pattern"]))
    receipt = dict(bank=source_bank, id=crib["id"], bank_index=index, draw_pool=len(options),
                   size=size, source_number=book["number"], source_offsets=offsets,
                   moved_card_draws=draws, opening_cells_per_body=30, exact_bank_pattern=True,
                   roundtrip_characters=1027, adjacent_doubles=0, material=pin(material))
    return glyphs, receipt
