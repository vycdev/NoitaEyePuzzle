"""Build known-key sheets and bank-planted controls using only public sources."""
from hashlib import sha256
from itertools import pairwise
from random import Random

from eb2125_plants import BOOK_ALPHABET, SOURCE_BANKS, form_specs, prefix

from bv2128_protocol import LANE1, SEED, WORK, check, pin, verified, write

BOOKS = {
    "base-8": 139, "base-12": 16365,
    "V1-low": 95, "V1-high": 14956,
    "V2-8": 1695, "V2-12": 13845,
}
PLANS = {
    "base": (("base-8", "EN", (8,)), ("base-12", "FI", (12,))),
    "V1": (("V1-low", "EN", tuple(range(4, 8))), ("V1-high", "FI", tuple(range(17, 25)))),
    "V2": (("V2-8", "EN", (8,)), ("V2-12", "FI", (12,))),
}


def corpus(path, encoding):
    from nj1775_run import parse_body

    _, body = parse_body(path.read_text(encoding=encoding))
    assert len(body) >= 4000 and set(body) <= set(BOOK_ALPHABET + " ")
    return body


def sources():
    books = {}
    for label, number in BOOKS.items():
        path = WORK / "books" / f"pg{number}.txt"
        url = path.with_suffix(".url").read_text().strip()
        encoding = "latin-1" if url.endswith("-8.txt") else "utf-8-sig"
        body = corpus(path, encoding)
        books[label] = dict(number=number, catalog=f"https://www.gutenberg.org/ebooks/{number}",
                            download=url, file=pin(path), encoding=encoding,
                            normalized_sha256=sha256(body.encode()).hexdigest())
    forms = form_specs()
    for spec in forms.values():
        verified(spec, LANE1)
    return books, forms


def encode_sheet(plain, size, label, geometry, stop, *, inside):
    from cd2089_banks import tree_ok
    from cd2089_run import seed
    from dr2012_model import N, SPACE, encrypt, legal, make_key, replay, support, trace
    from el1774_model import universal_no_double
    from nj1775_model import bank
    from ra1941_model import derangement

    sites = list(bank("no-adjacent", seed(SEED, f"{label}/sites")))
    deck = Random(seed(SEED, f"{label}/deck")).sample(range(N), N)
    offset = int(inside)
    target = (sites[plain[0][offset]] + offset) % N
    at = deck.index(66)
    deck[target], deck[at] = deck[at], deck[target]
    rng = Random(seed(SEED, f"{label}/move"))
    for draw in range(1, 1001):
        check(stop)
        row = derangement(rng, rng.sample(range(N), size))
        if universal_no_double(row, SPACE, sites):
            break
    else:
        raise RuntimeError("No legal Separator move in 1,000 practice draws")

    key = make_key(deck, 1, sites, row)
    assert legal(key) and support(key) == size
    glyphs = encrypt(key, plain)
    assert trace(key, glyphs) == plain
    characters = sum(replay(key, plain, glyphs))
    doubles = sum(left == right for body in glyphs for left, right in pairwise(body))
    assert not doubles
    assert tree_ok([row[offset:] for row in glyphs], geometry)
    assert all(line[offset] == 66 for line in glyphs)
    if inside:
        assert len({row[0] for row in glyphs}) == 9
        assert len({row[0] for row in plain}) == 9 and all(row[0] != SPACE for row in plain)
    return glyphs, key, dict(roundtrip_characters=characters, adjacent_doubles=doubles,
                             size=size, support_draws=draw, distinct_initials=len({r[0] for r in glyphs}),
                             common_fork_start_clock=offset)


def known_sheets(geometry, stop):
    from cd2089_banks import tree_ok

    results = {}
    for variant, size in (("V1", 21), ("V2", 12)):
        inside = variant == "V2"
        rng = Random(f"{SEED}/known/{variant}")
        # Share exactly the registered branches at the same relative depths.
        lines = [[rng.randrange(25) for _ in range(30)] for _ in geometry["lengths"]]
        for i in range(1, len(lines)):
            pairs = [(left, depth) for left, right, depth in geometry["opening_pairs"] if right == i]
            source, depth = max(pairs, key=lambda row: row[1])
            lines[i][:depth] = lines[source][:depth]
            denied = {lines[left][d] for left, d in pairs if d == depth}
            lines[i][depth] = rng.choice(sorted(set(range(26)) - denied))
        assert tree_ok(lines, geometry)
        initials = rng.sample(range(26), len(lines)) if inside else []
        plain = [([initials[i]] if inside else []) + head
                 + rng.choices(range(27), k=length - len(head) - inside)
                 for i, (head, length) in enumerate(zip(lines, geometry["lengths"], strict=True))]
        label = f"known-{variant}"
        glyphs, key, receipt = encode_sheet(plain, size, label, geometry, stop, inside=inside)
        assert receipt["roundtrip_characters"] == 1027
        path = WORK / f"{label}.json"
        write(path, dict(key=key, plaintext=plain, ciphertext=glyphs))
        results[variant] = dict(receipt, material=pin(path))
    return results


def plant(variant, choose, cards, geometry, freeze, stop):
    from cd2089_banks import pattern, tree_ok

    check(stop)
    label, language, sizes = choose
    book = freeze["books"][label]
    source_bank = SOURCE_BANKS[language]
    choices = [i for i, row in enumerate(cards) if row["bank"] == source_bank]
    rng = Random(f"{SEED}/{label}/choice")
    index, size = rng.choice(choices), rng.choice(sizes)
    crib = cards[index]
    heads = prefix(freeze["forms"][language], crib["id"])
    assert pattern(heads) == crib["pattern"] and tree_ok(heads, geometry)
    body = corpus(verified(book["file"]), book["encoding"])
    assert sha256(body.encode()).hexdigest() == book["normalized_sha256"]
    rng = Random(f"{SEED}/{label}/suffix")
    offsets, plain = [], []
    for line, length in zip(heads, geometry["lengths"], strict=True):
        need = length - len(line)
        offset = rng.randrange(len(body) // 4, 3 * len(body) // 4 - need)
        offsets.append(offset)
        plain.append(line + [(BOOK_ALPHABET + " ").index(c) for c in body[offset:offset + need]])
    assert pattern(plain) == crib["pattern"]
    inside = variant == "V2"
    if inside:
        # Diagnostic: preserve 2105 geometry and put the original bank opening
        # at clocks 1-30. Its clock-zero projection is a different crib.
        initials = Random(f"{SEED}/{label}/initials").sample(range(26), len(plain))
        plain = [[initial] + row for initial, row in zip(initials, plain, strict=True)]
        assert pattern([row[1:] for row in plain]) == crib["pattern"]
    glyphs, key, receipt = encode_sheet(plain, size, label, geometry, stop, inside=inside)
    assert receipt["roundtrip_characters"] == 1027 + 9 * inside
    known_crib = pattern(plain)
    assert (known_crib == crib["pattern"]) == (not inside)
    path = WORK / f"{label}.json"
    write(path, dict(key=key, plaintext=plain, ciphertext=glyphs, exact_clock_zero_crib=known_crib))
    receipt.update(bank=source_bank, id=crib["id"], bank_index=index, draw_pool=len(choices),
                   book=book["number"], offsets=offsets, material=pin(path),
                   exact_original_bank_at_clock_zero=not inside,
                   original_bank_clock_start=int(inside))
    return glyphs, known_crib, receipt
