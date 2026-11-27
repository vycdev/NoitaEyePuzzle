"""Public books, guarded synthetic passages and matched geometry admissions."""

from collections import Counter, defaultdict
from dataclasses import replace
from random import Random
from unittest.mock import patch

import ab1904_run as arc
import as1905_intake as arc_solver
import cc1886_run
import ce1888_practice
import fx1903_run as prior
from ce1888_score import release_cells, trimmed_windows
from cr1768_geometry import partition
from es1884_load import CELLS, INDEX, LENGTHS, ROOT, digest, pin, read
from es1884_practice import AvailableBook
from fm1577_common import decrypt, encrypt
from fs1883_geometry import forks
from gr1911_model import bijective_prefix, clause_cells, decode, encode, key_draw

OUT = ROOT / "results/glyphrows_1911_20261127"
SUPPLY = ROOT / "results/chartcheck_1886_20261127/EYE_SUPPLY_R.json"
CONTRACT = ROOT / "results/overlap_1251_20261110/REBUILT_CONTRACT.json"
CONTRACT_WINDOWS = CONTRACT.with_name("WINDOWS.json")
STEP1905 = ROOT / "results/arcsolve_1905_20261127/as1905_RESERVATIONS.json"
STEP1907 = ROOT / "results/stencil_1907_20261127"
STEP1908 = ROOT / "results/newangle_1908_20261127"
BACKBONE = (0, 1, 2, 3, 4, 5, 6, 7, 8, 13, 16, 17)
ALPHABET = prior.ALPHABET
LANGUAGES = ("English", "Finnish")
ARMS = ("Glyph rows", "L1249", "W4", "Row relabel")
SEED = "gr1911/v1"


def geometry():
    bundle = read(SUPPLY)
    assert read(SUPPLY.with_name("RECIPE_R.json"))["repaired_bundle"] == pin(SUPPLY)
    header = bundle["header"]
    pairs = [tuple(values) for values in header["opening_pairs"]]
    raw = bundle["windows"]
    rebuild = read(CONTRACT)["selections"]["S3"]
    assert tuple(rebuild["literal_compatible_backbone"]) == BACKBONE
    contract = read(CONTRACT_WINDOWS)["windows"]
    assert contract[:18] == raw
    assert len(pairs) == 36 and tuple(header["lengths"]) == LENGTHS
    assert [w["id"] for w in raw] == list(range(18))
    return (pairs, raw, trimmed_windows(bundle), release_cells(bundle)), header["receipts"]["glyphs"]


def union_hash(books):
    return digest({lang: book.forbidden for lang, book in books.items()})


def guarded_books(pairs, check):
    """Validate compact historical reservations, then replay each later draw."""
    inherited = read(STEP1905)
    english, en_audit = arc.english_source()
    finnish, fi_audit = prior.fresh_finnish()
    assert inherited["sources"] == {"English": en_audit, "Finnish": fi_audit}
    books = dict(English=english, Finnish=finnish)
    arc_guard = read(arc.PILOT_GUARD)
    assert inherited["prior_guard"] == pin(arc.PILOT_GUARD)
    assert arc_guard["sources"] == inherited["sources"]
    books = {lang: replace(book, forbidden=tuple(map(tuple, arc_guard["selected"][lang])))
             for lang, book in books.items()}
    for attempt in arc_guard["attempts"]:
        check()
        lang = attempt["seed"].split("/")[3]
        _, used, _ = prior.source_with_split(books[lang], attempt["seed"], pairs)
        assert digest(used) == digest(attempt["ranges"])
        books[lang] = arc_solver.reserve(books[lang], used)
    assert union_hash(books) == digest(inherited["inherited_union"])
    for attempt in inherited["attempts"]:
        check()
        lang = attempt["case"].split("-")[-1]
        _, used, _ = prior.source_with_split(books[lang], attempt["source_seed"], pairs)
        assert digest(used) == digest(attempt["ranges"])
        books[lang] = arc_solver.reserve(books[lang], used)
    assert union_hash(books) == digest(inherited["final_union"])
    parents = [pin(STEP1905)]
    draws = {"1904": len(arc_guard["attempts"]), "1905": len(inherited["attempts"])}
    for path in (STEP1907 / "st1907_CALIBRATION_RESERVATIONS.json",
                 STEP1907 / "st1907_PILOT_RESERVATIONS.json",
                 STEP1908 / "na1908_STAGE1_RESERVATIONS.json",
                 STEP1908 / "na1908_STAGE2_RESERVATIONS.json"):
        receipt = read(path)
        assert receipt["sources"] == inherited["sources"]
        declared_inherited = receipt.get("inherited_union_sha256",
                                         receipt.get("previous_union_sha256"))
        if path.stem == "st1907_PILOT_RESERVATIONS":
            # The old pilot logged its pre-calibration starting hash, then
            # actually replayed and excluded the calibration draws.
            assert declared_inherited == digest(inherited["final_union"])
        else:
            assert union_hash(books) == declared_inherited
        for attempt in receipt["attempts"]:
            check()
            lang = attempt["language"]
            _, used, _ = prior.source_with_split(books[lang], attempt["seed"], pairs)
            assert digest(used) == digest(attempt["ranges"])
            books[lang] = arc_solver.reserve(books[lang], used)
        assert union_hash(books) == receipt["final_union_sha256"]
        parents.append(pin(path))
        draws[path.stem] = len(receipt["attempts"])

    # Use the same audited supplemental edition for all new Finnish draws.
    path = STEP1908 / "na1908_STAGE2_CONTINUATION.json"
    continuation = read(path)
    interrupted = continuation["interrupted_draw"]
    blocked_finnish = arc_solver.reserve(books["Finnish"], interrupted["ranges"])
    assert digest(blocked_finnish.forbidden) == interrupted["reserved_union_sha256"]
    audit = continuation["sources"]["Finnish"]
    source = ROOT / audit["source"]["path"]
    raw = source.read_bytes()
    assert pin(source, raw) == audit["source"]
    lines = raw.decode("utf-8-sig").splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("*** START OF THE PROJECT GUTENBERG EBOOK"))
    end = next(i for i, line in enumerate(lines) if line.startswith("End of the Project Gutenberg EBook"))
    text = prior.normalize("\n".join(lines[start + 1:end]), "spaces").translate(prior.FOLD)
    assert len(text) == audit["normalized_chars"] and digest(text) == audit["normalized_sha256"]
    supplemental = AvailableBook(42697, text, (), audit)
    for draw in continuation["attempts"]:
        check()
        _, used, _ = prior.source_with_split(supplemental, draw["seed"], pairs)
        assert digest(used) == digest(draw["ranges"])
        supplemental = arc_solver.reserve(supplemental, used)
    assert union_hash({"Finnish": supplemental}) == continuation["final_union_sha256"]
    parents.append(pin(path))
    draws[path.stem] = len(continuation["attempts"])
    books["Finnish"] = supplemental
    return books, dict(parent_receipts=parents, replayed_draws=draws,
                       arc_guard=pin(arc.PILOT_GUARD), interrupted_51673=interrupted,
                       inherited_sources=inherited["sources"],
                       new_sources=dict(English=en_audit, Finnish=audit),
                       inherited_union_sha256=union_hash(books))


def replay_reservations(books, pairs, records, check):
    for record in records:
        check()
        language = record["language"]
        _, used, _ = prior.source_with_split(books[language], record["seed"], pairs)
        assert digest(used) == digest(record["ranges"])
        books[language] = arc_solver.reserve(books[language], used)


def source(books, pairs, language, seed, form):
    forms, used, passage = prior.source_with_split(books[language], seed, pairs)
    books[language] = arc_solver.reserve(books[language], used)
    return forms[form][0], passage, dict(language=language, seed=seed, ranges=used, form=form)


def project(text, passage, seed, pairs, windows):
    """Extend the 1888 prose projection to assert every raw window literally."""
    equal, unequal = clause_cells(pairs, windows)
    a, b = cc1886_run.PAIR
    lo, hi = cc1886_run.FIRST, cc1886_run.LAST
    installed = list(text)
    installed[a] = text[a][:lo] + passage + text[a][hi:]
    installed[b] = text[b][:lo + 1] + passage + text[b][hi + 1:]
    raw_labels = partition(CELLS, equal)
    forced = {p for p in range(lo, hi)
              if raw_labels[INDEX[a, p]] == raw_labels[INDEX[b, p + 1]]}
    # The original edit band 68..82 is already glued by the raw windows.
    generator = Random(f"{seed}/split-edit")
    edit_count = generator.randint(1, 3)
    starts = [p for p in range(lo, hi + 1 - edit_count)
              if all(k not in forced for k in range(p, p + edit_count))]
    edit_start = generator.choice(starts)
    edits = set(range(edit_start, edit_start + edit_count))
    equal += [((a, p), (b, p + 1)) for p in range(lo, hi) if p not in edits]
    labels = partition(CELLS, equal)
    clusters = defaultdict(list)
    for cell, label in zip(CELLS, labels, strict=True):
        clusters[label].append(cell)
    by_group = {}
    for label, members in clusters.items():
        natural = [installed[a][p] for i, p in members if i == a and lo <= p < hi]
        opts = natural or [installed[i][p] for i, p in members]
        by_group[label] = Counter(opts).most_common(1)[0][0]
    for p in edits:
        left, right = labels[INDEX[a, p]], labels[INDEX[b, p + 1]]
        assert left != right
        by_group[right] = generator.choice(ALPHABET.replace(by_group[left], ""))
    rows = ["".join(by_group[labels[INDEX[i, p]]] for p in range(length))
            for i, length in enumerate(LENGTHS)]
    assert forks(rows) == pairs
    assert all(rows[i][p] == rows[j][q] for (i, p), (j, q) in equal)
    assert all(rows[i][p] != rows[j][q] for (i, p), (j, q) in unequal)
    assert {p for p in range(lo, hi) if rows[a][p] != rows[b][p + 1]} == edits
    values = [[ALPHABET.index(letter) for letter in row] for row in rows]
    return values, dict(edits=sorted(edits), split_offsets_forced=sorted(forced),
                        projected_characters=sum(a != b for r, s in zip(installed, rows, strict=True)
                                                 for a, b in zip(r, s, strict=True)))


def make_control(law, seed):
    with patch.object(ce1888_practice, "ALPHABET", ALPHABET):
        return ce1888_practice.make_key(law, seed)


def physical(law, plain, seed, minority=3, verify=True):
    if law == ARMS[0]:
        key = key_draw(seed, minority)
        rows = encode(plain, key)
        if verify:
            assert decode(rows, key) == plain and encode(plain, key) == rows
    else:
        key = make_control(law, seed)
        rows = encrypt(plain, *key)
        if verify:
            assert decrypt(rows, *key) == plain and encrypt(plain, *key) == rows
    return rows, key


def survival(packet, windows):
    return [bijective_prefix(packet[w["i"]][w["s"]:w["s"] + w["n"]],
                              packet[w["j"]][w["t"]:w["t"] + w["n"]])
            for w in windows]


def admitted(rows, shape):
    return prior.matches_geometry(rows, *shape)


def row_relabel(rows, shape, seed):
    generator = Random(seed)
    for attempt in range(1, 129):
        relabelled, moved = prior.matched(rows, shape, generator)
        if admitted(relabelled, shape) and moved:
            return relabelled, dict(seed=seed, attempts=attempt, moved=moved)
    return None, dict(seed=seed, attempts=128)
