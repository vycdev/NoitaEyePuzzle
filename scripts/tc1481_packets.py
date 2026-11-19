"""Prepare synthetic repeat plants and reconstruct the pinned 1479 pilot."""

from hashlib import sha256
import random

from cl1479_controls import independent_emit, random_rows
from cl1479_model import emit, relabel_agrees
from cl1479_pilot import LENGTHS, PILOT_SEED, PLANT_WINDOWS, SHUFFLE_SEED, phrase_at_length
from tc1481_run import ROOT, OUT, WORK, pin, read, write

A27 = "abcdefghijklmnopqrstuvwxyz "
OLD = "results/cribl1249_1479_20261119"
REPEAT = "results/repeatmatch_1478_20261119"
CACHE = "generated/rm1478"
GEOMETRY = f"{REPEAT}/STAGE0.json"
OLD_PILOT_INPUTS = f"{OLD}/generated/PILOT_INPUTS.json"


def geometry():
    return {w["id"]: w for w in read(GEOMETRY)["selections"]["S3"]["windows"]}


def positions(w, adjustment=0):
    return [(w["i"], w["s"]+adjustment), (w["j"], w["t"]+adjustment)]


def alphabet(text):
    return [A27.index(c) for c in text]


def encode(lines, key):
    args = key["deck"], key["readers"], key["moves"]
    cipher = [emit(row, *args) for row in lines]
    assert cipher == [independent_emit(row, *args) for row in lines]
    return cipher


def key_draw(rng, n, letters, no_double):
    readers = rng.sample(range(n), letters)
    moves = []
    for r in readers:
        while True:
            move, = random_rows(rng, n, 1, uniform=no_double)
            if not no_double or move[(r+1) % n] not in readers:
                moves.append(move)
                break
    return dict(readers=readers, moves=moves, deck=rng.sample(range(n), n))


def prose_draw(w, corpus, rng, shuffler):
    words = phrase_at_length(corpus, w["n"], rng)
    phrase = " ".join(words)
    starts = [rng.randrange(len(corpus)-length+1) for length in LENGTHS]
    plain = [alphabet(corpus[s:s+length]) for s, length in zip(starts, LENGTHS, strict=True)]
    copies = positions(w)
    for b, s in copies:
        plain[b][s:s+w["n"]] = alphabet(phrase)
    key = key_draw(rng, 83, 27, True)
    cipher = encode(plain, key)
    assert all(x != y for row in cipher for x, y in zip(row, row[1:]))
    windows = [cipher[b][s:s+w["n"]] for b, s in copies]
    assert relabel_agrees(windows)
    shuffles = []
    while len(shuffles) < 10:
        shuffled = words.copy()
        shuffler.shuffle(shuffled)
        candidate = " ".join(shuffled)
        if candidate != phrase and candidate not in shuffles:
            shuffles.append(candidate)
    return dict(window=w["id"], placements=[list(x) for x in copies], length=w["n"],
                copies=windows, true=phrase, shuffled=shuffles, distinct_true_letters=len(set(phrase)),
                ciphertext_sha256=sha256(bytes(sum(cipher, []))).hexdigest(), corpus_starts=starts,
                independent_replay_characters=sum(LENGTHS), ciphertext=cipher)


def old_source_text(book):
    stamp = book["normalized"]
    if (ROOT/stamp["path"]).is_file():
        assert pin(stamp["path"]) == stamp
        return (ROOT/stamp["path"]).read_text()
    import re
    from html import unescape
    from cl1479_sources import fetch, normalize_prose

    directory = WORK/"reconstructed_books"
    directory.mkdir(exist_ok=True)
    raw = ROOT/book["raw"]["path"]
    if raw.is_file():
        html = raw.read_text(encoding="utf-8-sig")
    else:
        _, html = fetch(book["url"], directory, book["language"]+"_"+stamp["sha256"][:12]+".html")
    article = re.sub(r"<(style|script)\b[^>]*>.*?</\1>", "", html, flags=re.S)
    article = re.sub(r'<span[^>]*class="[^"]*pagenum[^"]*"[^>]*>.*?</span>', "", article, flags=re.S)
    paragraphs = [unescape(re.sub(r"<[^>]*>", "", x)).strip()
                  for x in re.findall(r"<p\b[^>]*>(.*?)</p>", article, re.S)]
    headings = ("This work was published", "Please see this document's talk page",
                "This work is in the public domain", "Tämä teos on")
    body = normalize_prose(" ".join(p for p in paragraphs if len(p) >= 95 and
                                   len(p.split()) >= 15 and not p.startswith(headings)))
    if sha256(body.encode()).hexdigest() != stamp["sha256"]:
        raise ValueError(f"The frozen edition of {book['title']} could not be reproduced")
    (directory/(stamp["sha256"][:12]+".txt")).write_text(body)
    return body


def pilot_packets():
    # The cached local-only 1479 payload omitted the full sequences. Recreate
    # those sequences from exactly its source, RNG and key draw.
    historical = read(f"{OLD}/PILOT.json")
    manifest = read(f"{OLD}/MANIFEST.json")
    old_protocol = read(f"{OLD}/PROTOCOL.json")
    assert old_protocol["seed"]["plants"] == PILOT_SEED
    assert old_protocol["seed"]["shuffles"] == SHUFFLE_SEED
    assert tuple(old_protocol["plant_window_ids"]) == PLANT_WINDOWS
    if (ROOT/OLD_PILOT_INPUTS).is_file():
        cached_stamp = next(s for s in manifest["generated"] if s["path"] == OLD_PILOT_INPUTS)
        assert pin(OLD_PILOT_INPUTS) == cached_stamp
        cached = read(OLD_PILOT_INPUTS)
        recovered = "Read original candidate rows; replayed omitted ciphertext prefixes and messages."
    else:
        from cl1479_pilot import rank_bank, shapes

        windows, _ = shapes()
        banks = rank_bank(set(PLANT_WINDOWS), windows)
        cached = None
        recovered = "Rebuilt original candidates via the pinned 1478 rank and replayed all packets."
    books = read(f"{OLD}/SOURCES.json")["books"]
    books = [book for lang in ("en", "fi") for book in books if book["language"] == lang]
    rng, shuffler = random.Random(PILOT_SEED), random.Random(SHUFFLE_SEED)
    shapes_by_id = geometry()
    cases = []
    for k, (w, book) in enumerate(zip(PLANT_WINDOWS, books, strict=True)):
        case = prose_draw(shapes_by_id[w], old_source_text(book), rng, shuffler)
        case.update(case=f"{book['language']}{k%4}", book=book["title"], language=book["language"])
        if cached is not None:
            previous = cached[k]
            assert all(case[field] == value for field, value in previous.items()
                       if field not in ("wrong", "eligible_wrong"))
            case.update(wrong=previous["wrong"], eligible_wrong=previous["eligible_wrong"])
        else:
            bank = [r for r in banks[w] if r["phrase"] != case["true"]]
            case.update(wrong=bank[:10], eligible_wrong=len(bank))
        historical_case = historical["cases"][k]
        assert historical_case["ciphertext_sha256"] == case["ciphertext_sha256"]
        for category, items in (("wrong", [r["phrase"] for r in case["wrong"]]),
                                ("shuffle", case["shuffled"]), ("true", [case["true"]])):
            old_hashes = {row["sha256"] for row in historical["rows"] if row["case"] == case["case"]
                          and row["arm"] == "L1249" and row["category"] == category}
            assert old_hashes == {sha256(phrase.encode()).hexdigest() for phrase in items}
        cases.append(case)
    path = WORK/"PILOT_INPUTS.json"
    write(path, cases)
    return cases, recovered, pin(path)
