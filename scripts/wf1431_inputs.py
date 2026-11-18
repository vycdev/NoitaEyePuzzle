"""Prepare the named public corpus and revealed synthetic practice packets."""
import collections
from collections import Counter
import hashlib
import html
from itertools import permutations
import random
import re
import shutil
import unicodedata
from urllib.request import Request, urlopen

from cr1413_common import definitions, geometry
import gf1430_inputs as old
from lb1394_common import ROOT, evaluate_witness, load, pin, verify_pin, write

WORK = ROOT / "generated/wf1431"
PREVIOUS_WORK = old.WORK
OUT = ROOT / "results/wordfill_1431_20261118"
PRIOR = ROOT / "results/gapfill_1430_20261118"
R2_LM = ROOT / "results/tctime_1298_20261111/LM.json"
R2_SOURCES = R2_LM.with_name("SOURCES.json")
ROWGATE = ROOT / "results/rowgate_1351_20261117"
COPYRUNG = ROOT / "results/copyrung_1413_20261118/PROTOCOL.json"
FRESH1358 = ROOT / "results/bank2_1358_20261117/FRESH_SOURCE_SELECTION.json"
CASES = old.CASES
NULL = old.NULL
PORT = old.PORT
LEXICON_LIMIT = 50_000
ABC = "abcdefghijklmnopqrstuvwxyz "

definitions(ROOT / "scripts/tq1283_common.py", {"normalize"}, globals())


def model_path(language):
    return WORK / "sources" / f"words_{language}.txt"


def source_aliases(book):
    def alias(value):
        value = unicodedata.normalize("NFKD", value.casefold())
        value = "".join(ch for ch in value if not unicodedata.combining(ch))
        return "".join(ch for ch in value if ch.isalnum())

    values = [book["id"], book["title"], book["url"], *book.get("title_aliases", []),
              *book.get("provider_links", []), *map(str, book.get("PG_aliases", []))]
    return {alias(v) for v in values}


def normalized_hash(text):
    return hashlib.sha256(normalize(text).encode()).hexdigest()


def restore_body(book):
    raw = ROOT / book["raw"]["path"]
    if not raw.is_file():
        raw = WORK / "sources" / f"train_{book['language']}{book['index']}.raw"
        request = Request(book["url"], headers={"User-Agent": "Mozilla/5.0 (public puzzle prose)"})
        with urlopen(request, timeout=40) as response:
            raw.write_bytes(response.read())
    raw_pin = verify_pin(book["raw"], raw)
    source = raw.read_text(encoding="utf-8-sig")
    if book["id"].startswith("PG:"):
        lo = re.search(r"\*\*\* START OF .*?\*\*\*", source)
        hi = re.search(r"\*\*\* END OF .*?\*\*\*", source)
        body = source[lo.end():hi.start()]
    else:
        paragraphs = [html.unescape(re.sub("<[^>]+>", "", p)).strip()
                      for p in re.findall(r"<p\b[^>]*>(.*?)</p>", source, re.S)]
        body = "\n\n".join(p for p in paragraphs if len(p) > 160 and len(p.split()) > 25) + "\n"
    path = WORK / "sources" / f"train_{book['language']}{book['index']}.txt"
    path.write_text(body)
    return body, verify_pin(book["body"], path), raw_pin


def train():
    catalog = load(R2_SOURCES)["books"]
    r2 = load(R2_LM)["models"]
    en_a = next(b for b in load(ROWGATE / "SOURCES.json")["books"] if b["tag"] == "EN_a")
    en_c = next(b for b in load(FRESH1358)["books"] if b["tag"] == "EN_c")
    copy = load(COPYRUNG)["books"]
    plants = {
        "EN_a": (en_a, old.LANE2 / en_a["body"]["path"]),
        "EN_c": (en_c, old.LANE2 / en_c["body"]["path"]),
        "en1": (copy[1], PREVIOUS_WORK / "sources/en1.txt"),
        "fi0": (copy[2], PREVIOUS_WORK / "sources/fi0.txt"),
    }
    null_base = load(ROWGATE / "SEALED_INPUTS.json")["null"]
    assert null_base["base"] == "EN_a"
    verify_pin(null_base["input"], old.LANE2 / null_base["input"]["path"])
    original_null = load(old.LANE2 / null_base["input"]["path"])
    packet_null, _ = old.port_packet(NULL)
    assert packet_null["ciphertext"] == original_null["ciphertext"]
    assert packet_null["crib"] == [[x if x is not None else -1 for x in row] for row in original_null["crib"]]
    exclusions = {}
    for case, (book, body_path) in plants.items():
        concrete = verify_pin(book["body"], body_path)
        exclusions[case] = dict(id=book["id"], title=book["title"], url=book["url"],
                               aliases=sorted(source_aliases(book)), body=concrete,
                               normalized_sha256=normalized_hash(body_path.read_text()))
    exclusions[NULL] = dict(exclusions["EN_a"], derived_from="EN_a",
                            original_packet=verify_pin(null_base["input"], old.LANE2 / null_base["input"]["path"]),
                            shuffle_seed=null_base["shuffle_seed"])
    result = {}
    for model in r2:
        language = model["language"]
        bodies, sources = [], []
        for source_id in model["training"]:
            book = next(b for b in catalog if b["id"] == source_id and b["role"] == "train")
            body, body_pin, raw = restore_body(book)
            digest = normalized_hash(body)
            aliases = source_aliases(book)
            for other in exclusions.values():
                assert not aliases.intersection(other["aliases"]), (book["id"], other["id"])
                assert body_pin["sha256"] != other["body"]["sha256"]
                assert digest != other["normalized_sha256"]
            bodies.append(normalize(body))
            sources.append(dict(id=book["id"], title=book["title"], url=book["url"], raw=raw,
                                body=body_pin, aliases=sorted(aliases), normalized_sha256=digest))
        assert sum(map(len, bodies)) == model["training_letters"]
        corpora = [body.split() for body in bodies]
        counts = Counter(word for corpus in corpora for word in corpus)
        selected = sorted(counts, key=lambda word: (-counts[word], word))[:LEXICON_LIMIT]
        ids = {word: i for i, word in enumerate(selected)}
        pairs = Counter((ids[left], ids[right]) for corpus in corpora
                        for left, right in zip(corpus, corpus[1:])
                        if left in ids and right in ids)
        path = model_path(language)
        with path.open("w") as stream:
            stream.write(f"{len(selected)} {len(pairs)}\n")
            stream.writelines(f"{word} {counts[word]}\n" for word in selected)
            stream.writelines(f"{left} {right} {count}\n" for (left, right), count in sorted(pairs.items()))
        result[language] = dict(sources=sources, model=pin(path), tokens=sum(map(len, corpora)),
                                types=len(selected), bigrams=len(pairs))
    return dict(source_of_training_ids=pin(R2_LM), source_catalog=pin(R2_SOURCES),
                exclusion_sources=[pin(p) for p in (ROWGATE / "SOURCES.json", FRESH1358, COPYRUNG)],
                exclusions=exclusions, max_types=LEXICON_LIMIT, models=result,
                audit="Disjoint by source ID, whole-title and provider aliases, raw body and normalized body hashes.")


def prepare():
    historical = load(PRIOR / "INPUTS.json")
    assets = historical["models"]
    for spec in assets.values():
        verify_pin(spec)
    bulk = {row["path"]: row for row in load(PRIOR / "BULK_MANIFEST.json")["files"]}
    inventory = {}
    for case, specs in historical["cases"].items():
        prior_packet = verify_pin(specs["local"])
        packet_path = WORK / "inputs" / f"{case}.json"
        shutil.copyfile(ROOT / prior_packet["path"], packet_path)
        packet = load(packet_path)
        for row, length in zip(packet["crib"], old.PREFIX, strict=True):
            assert all(x >= 0 for x in row[:length]) and all(x == -1 for x in row[length:])
        row = dict(packet=pin(packet_path), historical=specs)
        if case in ("EN_a", "EN_c", NULL):
            current, _ = old.port_packet(case)
            verify_pin(specs["packet_source"])
            assert packet == current
        else:
            path = PREVIOUS_WORK / "inputs" / f"{case}.answer.json"
            verify_pin(specs["pinned_answer"], path)
        if case != NULL:
            answer_name = f"generated/gf1430/inputs/{case}.witness.json"
            answer = WORK / "inputs" / f"{case}.witness.json"
            verify_pin(bulk[answer_name])
            shutil.copyfile(ROOT / answer_name, answer)
            assert len(evaluate_witness(load(answer), packet)) == 1027
            row["witness"] = pin(answer)
        inventory[case] = row
    return dict(cases=inventory, letter_tables=assets, previous_manifest=pin(PRIOR / "BULK_MANIFEST.json"))


def pilot_packet():
    book = next(b for b in load(ROWGATE / "SOURCES.json")["books"] if b["tag"] == "EN_a")
    seals = ROWGATE / "SEALED_INPUTS.json"
    seeds = next(r for r in load(seals)["plants"] if r["tag"] == "EN_a")
    path = old.LANE2 / book["body"]["path"]
    body_pin = verify_pin(book["body"], path)
    geometry_data = geometry()
    env = dict(collections=collections, random=random, normalize=normalize, ABC=ABC, L=geometry_data["lengths"],
               NODES=geometry_data["opening_tree"], ROOT=ROOT, read=load)
    definitions(ROOT / "scripts/tq1283_model.py", {"source", "Union"}, env)
    definitions(ROOT / "scripts/tq1283_common.py", {"keygen", "legal", "defect", "readers"}, env)
    text, _ = env["source"](path.read_text(), seeds["text_seed"])
    key, _ = env["keygen"](seeds["key_seed"], 29)
    assert dict(key, plaintext=text) == load(WORK / "inputs/EN_a.witness.json")
    packet = load(WORK / "inputs/EN_a.json")
    assert len(evaluate_witness(dict(key, plaintext=text), packet)) == 1027
    lengths = list(map(len, packet["ciphertext"]))
    parts = [divmod(5 * length, 8) for length in lengths]
    prefix = [quotient for quotient, _ in parts]
    for body in sorted(range(len(parts)), key=lambda i: (-parts[i][1], i))[:642-sum(prefix)]:
        prefix[body] += 1
    assert sum(prefix) == 642
    assert all(old_length <= new_length for old_length, new_length in zip(old.PREFIX, prefix, strict=True))
    return prefix_packet(packet, text, prefix), dict(
        source=body_pin, text_seed=seeds["text_seed"], key_seed=seeds["key_seed"],
        seed_receipt=pin(seals), counts=prefix, verified_same_original_text_key_and_ciphertext=True)


def prefix_packet(packet, text, counts):
    return dict(packet, crib=[[x if t < limit else -1 for t, x in enumerate(row)]
                              for row, limit in zip(text, counts, strict=True)])


def coverage():
    lexicons = {}
    for language in ("en", "fi"):
        with model_path(language).open() as stream:
            size, _ = map(int, next(stream).split())
            lexicons[language] = {next(stream).split()[0] for _ in range(size)}
    result = {}
    for case in CASES:
        packet = load(WORK / "inputs" / f"{case}.json")
        truth = load(WORK / "inputs" / f"{case}.witness.json")["plaintext"]
        hit, total = 0, 0
        for row, known in zip(truth, packet["crib"], strict=True):
            start = next(i for i, x in enumerate(known) if x < 0)
            body = "".join(ABC[x] for x in row)
            for token in re.finditer("[a-z]+", body):
                # A fully supplied spelling with only its separator hidden
                # still needs a word-end decision, but is not a hidden token.
                if token.end() > start:
                    total += 1
                    hit += token[0] in lexicons[packet["language"]]
        result[case] = dict(covered=hit, tokens=total, fraction=hit/total)
    return result


def toy():
    base, known_key, _, _ = old.toy()
    base["crib"] = [[row[0], *([-1] * (len(row)-1))] for row in base["crib"]]
    readers = [0, 3]
    cipher = base["ciphertext"]
    legal_keys = set()
    texts = set()
    tried = 0
    rows = list(old.all_toy_rows())
    for deck in permutations(range(7)):
        if deck[0]!=cipher[0][0] or deck[3]!=cipher[1][0]:
            continue
        for row in rows:
            tried += 1
            moves = [list(range(7)), list(row)]
            pulls = [[(x+1)%7 for x in move] for move in moves]
            decoded = []
            for ct in cipher:
                pos = deck
                body = []
                for card in ct:
                    reader = pos.index(card)
                    if reader not in readers:
                        break
                    x = readers.index(reader)
                    body.append(x)
                    pos = tuple(pos[i] for i in pulls[x])
                else:
                    decoded.append(bytes(body))
            if len(decoded) == len(cipher):
                legal_keys.add(old.flat_key(dict(q=deck, T=moves), 7))
                texts.add(b"".join(decoded))
    assert old.flat_key(known_key, 7) in legal_keys
    wrong = next(dict(q=known_key["q"], T=[known_key["T"][0], row])
                 for row in rows
                 if old.flat_key(dict(q=known_key["q"], T=[known_key["T"][0], row]), 7) not in legal_keys)
    return base, legal_keys, texts, tried, wrong
