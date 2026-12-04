"""Finite pupil-coordinate Morse/Playfair trial for W227."""

import argparse
import csv
import hashlib
import itertools
import json
import random
import string
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W227"
sys.path.insert(0, str(ROOT / "scripts"))
from tier1_morse import LETTERS

PANEL_NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
KEYWORDS = ("MAGICK", "KOLMISILMÄ")
PLANT_SEED = 227120401
NULL_SEED = 227120402
NULL_COUNT = 39
PREFIX = 24
MARKS = ".-/"
MAPS = tuple("".join(p) for p in itertools.product(MARKS, repeat=5) if len(set(p)) == 3)
PROJECTIONS = tuple(itertools.product(range(3), MAPS))
ALPHABET = string.ascii_uppercase.replace("J", "")
TO_MORSE = {letter.upper(): code for letter, code in LETTERS.items()}
FROM_MORSE = {code: letter for letter, code in TO_MORSE.items()}
DIGITS = tuple(itertools.product(range(5), repeat=3))


def dump(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")


def compact_sha(data):
    encoded = json.dumps(data, separators=(",", ":")).encode("ascii")
    return hashlib.sha256(encoded).hexdigest()


def letters(text):
    return "".join(c for c in unicodedata.normalize("NFKD", text.upper()) if c in string.ascii_uppercase).replace("J", "I")


def square(keyword):
    return "".join(dict.fromkeys(letters(keyword) + ALPHABET))


def prepare(source):
    raw = letters(source)
    output, padding = [], []
    at = 0
    while at < len(raw):
        first = raw[at]
        second = raw[at + 1:at + 2]
        if second and first != second:
            output.extend((first, second))
            at += 2
        else:
            padding.append(len(output) + 1)
            output.extend((first, "Q" if first == "X" else "X"))
            at += 1
    return "".join(output), padding


def playfair(text, grid, step):
    text = text.replace("J", "I")
    if len(text) % 2:
        return None
    positions = {c: divmod(i, 5) for i, c in enumerate(grid)}
    out = []
    for a, b in zip(text[::2], text[1::2]):
        if a == b:
            return None
        ra, ca = positions[a]
        rb, cb = positions[b]
        if ra == rb:
            ca, cb = (ca + step) % 5, (cb + step) % 5
        elif ca == cb:
            ra, rb = (ra + step) % 5, (rb + step) % 5
        else:
            ca, cb = cb, ca
        out.extend((grid[5 * ra + ca], grid[5 * rb + cb]))
    return "".join(out)


def morse_stream(text):
    return "".join(TO_MORSE[c] + "/" for c in text)


def plain_morse(wire):
    if not wire.endswith("/"):
        return None
    tokens = wire[:-1].split("/")
    if not all(token in FROM_MORSE for token in tokens):
        return None
    return "".join(FROM_MORSE[token] for token in tokens)


def aliases(table):
    return {role: tuple(glyph for glyph in range(125) if table[glyph] == ord(role)) for role in MARKS}


def replay(body, cipher_letters, table):
    banks = aliases(table)
    indices = [banks[chr(table[glyph])].index(glyph) for glyph in body]
    new_wire = morse_stream(cipher_letters)
    if len(new_wire) != len(body):
        return False
    for glyph, role, index in zip(body, new_wire, indices):
        bank = banks[role]
        if index >= len(bank) or bank[index] != glyph:
            return False
    return True


def no_double(seq):
    return all(a != b for a, b in zip(seq, seq[1:]))


def eye_input():
    panels = {name: [] for name in PANEL_NAMES}
    orientations = {name: [] for name in PANEL_NAMES}
    with (ROOT / "data/derived/trigrams.csv").open(newline="", encoding="utf-8") as handle:
        for record in csv.DictReader(handle):
            panel = record["message"]
            glyph = int(record["value"])
            assert int(record["index"]) == len(panels[panel])
            assert tuple(map(int, record["digits_base5"])) == DIGITS[glyph]
            assert record["type"] in ("up", "down")
            panels[panel].append(glyph)
            orientations[panel].append(record["type"] == "down")
    values = tuple(bytes(panels[name]) for name in PANEL_NAMES)
    assert tuple(map(len, values)) == tuple(n + 1 for n in LENGTHS)
    assert all(seq[1] == 66 and no_double(seq) for seq in values)
    return tuple(seq[1:] for seq in values), tuple(orientations[name][1:] for name in PANEL_NAMES)


def restricted_shuffle(body, rng, pools=None):
    if pools is None:
        pools = (tuple(range(PREFIX, len(body))),)
    initial = [list(body[i] for i in pool) for pool in pools]
    for draw in range(1, 10001):
        candidate = bytearray(body)
        for pool, values in zip(pools, initial):
            rng.shuffle(values)
            for i, value in zip(pool, values):
                candidate[i] = value
        if no_double(candidate):
            assert candidate[:PREFIX] == body[:PREFIX]
            assert all(Counter(candidate[i] for i in pool) == Counter(body[i] for i in pool) for pool in pools)
            return bytes(candidate), draw
    raise RuntimeError("UNKNOWN: rejection cap for no-double shuffle")


def shuffles(bodies, seed, count, orientations=None):
    rng = random.Random(seed)
    for _ in range(count):
        drawn = []
        for i, body in enumerate(bodies):
            pools = None
            if orientations is not None:
                pools = tuple(tuple(j for j in range(PREFIX, len(body)) if orientations[i][j] == down)
                              for down in (False, True))
            drawn.append(restricted_shuffle(body, rng, pools))
        yield tuple(body for body, _ in drawn), [draws for _, draws in drawn]


def translation(coordinate, mapping):
    table = "".join(mapping[digits[coordinate]] for digits in DIGITS)
    return bytes.maketrans(bytes(range(125)), table.encode("ascii"))


TRANSLATIONS = tuple(translation(*projection) for projection in PROJECTIONS)


def body_letters(body, table):
    return plain_morse(body.translate(table).decode("ascii"))


def try_charts(bodies, inner, role_table):
    role_banks = aliases(role_table)
    for source, body in zip(inner, bodies):
        assert len(source) % 2 == 0 and replay(body, source, role_table)
    trials = []
    for keyword in KEYWORDS:
        grid = square(keyword)
        texts = [playfair(seq, grid, -1) for seq in inner]
        replay_checks = [bool(text is not None and
                              replay(body, playfair(text, grid, 1), role_table))
                         for body, text in zip(bodies, texts)]
        trials.append({"keyword": keyword, "square": grid, "padded_plaintext": texts,
                       "exact_by_body": replay_checks,
                       "role_bank_sizes": {role: len(bank) for role, bank in role_banks.items()}})
    return trials


def scan(bodies, capture=False):
    lengths = []
    complete_plain, complete_even, survivors = [], [], []
    for setting, table in enumerate(TRANSLATIONS):
        inner = [body_letters(body, table) for body in bodies]
        row = tuple(len(text) if text is not None else 0 for text in inner)
        lengths.append(row)
        if all(row):
            complete_plain.append(setting)
            even = all(n % 2 == 0 for n in row)
            if even:
                complete_even.append(setting)
            if capture:
                packed = {"setting": setting, "projection": PROJECTIONS[setting], "plain_morse": inner,
                          "plain_exact_by_body": [replay(body, text, table) for body, text in zip(bodies, inner)]}
                if even:
                    packed["inner_charts"] = try_charts(bodies, inner, table)
                survivors.append(packed)
    return census(lengths, complete_plain, complete_even) | ({"survivors": survivors} if capture else {})


def census(lengths, complete_plain, complete_even):
    plain_scores = Counter(sum(n > 0 for n in row) for row in lengths)
    even_scores = Counter(sum(n > 0 and n % 2 == 0 for n in row) for row in lengths)
    return {"menu": len(lengths), "plain_by_body": [sum(n > 0 for n in col) for col in zip(*lengths)],
            "even_by_body": [sum(n > 0 and n % 2 == 0 for n in col) for col in zip(*lengths)],
            "plain_scores": dict(plain_scores), "even_scores": dict(even_scores),
            "complete_plain_settings": complete_plain, "complete_even_settings": complete_even,
            "token_matrix_sha256": compact_sha(lengths)}


def assess(bodies, seed, count, orientations=None):
    target = scan(bodies, capture=True)
    controls = []
    for packet, draws in shuffles(bodies, seed, count, orientations):
        controls.append({"draws": draws, "packet_sha256": compact_sha([list(body) for body in packet]),
                         "scan": scan(packet)})
    return {"target": target, "nulls": controls, "tails": tails(target, controls)}


def tails(target, controls):
    result = {}
    for kind in ("plain", "even"):
        field = f"{kind}_scores"
        observed = max(map(int, target[field]))
        count = sum(max(map(int, case["scan"][field])) >= observed for case in controls)
        result[kind] = {"observed": observed, "numerator": 1 + count, "denominator": 1 + len(controls)}
    return result


def source_sentences(language):
    if language == "EN":
        adjectives = ("", "small", "old", "quiet", "wooden", "empty", "stone")
        things = ("boat", "bridge", "house", "tower", "gate", "bench", "post", "path", "barn", "mill")
        predicates = ("stood near", "lay beyond", "was seen from", "was far from", "was near", "was by")
        places = ("the river", "the road", "the shore", "the garden", "the mill", "the harbor", "home")
        times = ("", "at dusk", "before noon", "in the morning", "after sunset", "during the storm",
                 "in the fog", "on Monday", "in August", "that night", "all winter")
        states = ("open", "shut", "visible", "empty", "quiet", "dark", "lit")
        for phrase in itertools.chain(itertools.product(("The",), adjectives, things, predicates, places, times),
                                      itertools.product(("The",), adjectives, things, ("was",), states, times)):
            yield " ".join(filter(None, phrase)) + "."
    else:
        adjectives = ("", "vanha", "uusi", "tyhjä", "punainen", "pieni", "valkea", "matala", "harmaa")
        things = ("silta", "vene", "talo", "tupa", "mökki", "torni", "aita", "vaja")
        predicates = ("näkyi", "erottui", "oli", "seisoi")
        places = ("joen varrella", "tien päässä", "lähellä rantaa", "puiston laidalla", "metsän takana",
                  "rannalla", "pihalla", "tiellä", "mäellä", "niemessä")
        times = ("", "illalla", "aamulla", "päivällä", "talvella", "kesällä", "elokuussa",
                 "syksyllä", "tänä yönä", "sateessa", "sumussa")
        states = ("avoin", "kiinni", "näkyvissä", "tyhjä", "hiljainen", "pimeä", "valaistu")
        for phrase in itertools.chain(itertools.product(adjectives, things, predicates, places, times),
                                      itertools.product(adjectives, things, ("oli",), states, times)):
            yield " ".join(filter(None, phrase)).capitalize() + "."


def encode_aliases(wire, table, rng):
    banks = aliases(table)
    previous = 66
    body = []
    for role in wire:
        previous = rng.choice([glyph for glyph in banks[role] if glyph != previous])
        body.append(previous)
    return body


def mutation_options(cipher):
    terms = [TO_MORSE[c] for c in cipher]
    offsets = []
    offset = 0
    for term in terms:
        offsets.append(offset)
        offset += len(term) + 1
    split = [offset + 1 for offset, term in zip(offsets, terms) if len(term) >= 3]
    merge = [offsets[i] + len(left) for i, (left, right) in enumerate(zip(terms, terms[1:]))
             if len(left) + 1 + len(right) >= 5]
    return split, merge


def source_catalog(keyword, language):
    grid = square(keyword)
    buckets = defaultdict(list)
    for source in source_sentences(language):
        padded, pads = prepare(source)
        cipher = playfair(padded, grid, 1)
        wire = morse_stream(cipher)
        if len(wire) in LENGTHS and all(mutation_options(cipher)):
            buckets[len(wire)].append({"source": source, "padded": padded, "pads": pads, "inner": cipher})
    return buckets


def change(case, body_index, index, role, table, rng):
    body = case[body_index]
    neighbors = list(body[max(0, index - 1):index]) + list(body[index + 1:index + 2])
    if index == 0:
        neighbors.append(66)
    choices = [glyph for glyph in range(125) if table[glyph] == ord(role) and glyph not in neighbors]
    new = rng.choice(choices)
    mutated = list(case)
    mutated[body_index] = body[:index] + bytes([new]) + body[index + 1:]
    assert no_double(bytes([66]) + mutated[body_index])
    return mutated, {"body": body_index, "index": index, "old": body[index], "new": new}


def qualify():
    rng = random.Random(PLANT_SEED)
    witnesses = []
    seen = set()
    catalogs = {(keyword, language): source_catalog(keyword, language)
                for keyword, language in itertools.product(KEYWORDS, ("EN", "FI"))}
    for coordinate, keyword, language, rep in itertools.product(range(3), KEYWORDS, ("EN", "FI"), range(2)):
        setting = coordinate * len(MAPS) + rng.randrange(len(MAPS))
        table = TRANSLATIONS[setting]
        records = []
        for size in LENGTHS:
            choices = [record for record in catalogs[keyword, language][size] if record["source"] not in seen]
            if not choices:
                raise RuntimeError(f"qualification failed: empty catalog for {language}, {keyword}, {size}")
            record = rng.choice(choices)
            seen.add(record["source"])
            records.append(record | {"source_options": len(choices)})
        packet = [bytes(encode_aliases(morse_stream(record["inner"]), table, rng)) for record in records]
        edit_body = len(witnesses) % len(LENGTHS)
        split, merge = mutation_options(records[edit_body]["inner"])
        odd, odd_edit = change(packet, edit_body, split[0], "/", table, rng)
        malformed, malformed_edit = change(packet, edit_body, merge[0], ".", table, rng)
        plant_scan, odd_scan, malformed_scan = scan(packet), scan(odd), scan(malformed)
        assert setting in plant_scan["complete_even_settings"]
        assert setting in odd_scan["complete_plain_settings"] and setting not in odd_scan["complete_even_settings"]
        assert setting not in malformed_scan["complete_plain_settings"]
        inner = [body_letters(body, table) for body in packet]
        trials = {trial["keyword"]: trial for trial in try_charts(packet, inner, table)}
        chosen = trials[keyword]
        assert chosen["padded_plaintext"] == [record["padded"] for record in records]
        assert all(chosen["exact_by_body"])
        witnesses.append({"case": len(witnesses), "rep": rep, "language": language, "keyword": keyword,
                          "setting": setting, "records": records, "packet": [list(body) for body in packet],
                          "edits": {"odd": odd_edit, "malformed": malformed_edit},
                          "scans": {"plant": plant_scan, "odd": odd_scan, "malformed": malformed_scan}})
    return witnesses


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("qualify", "eyes"))
    args = parser.parse_args()
    start = perf_counter()
    if args.stage == "qualify":
        assert len(PROJECTIONS) == 450
        vector = "HIDETHEGOLDINTHETREXESTUMP"
        assert playfair(vector, square("PLAYFAIR EXAMPLE"), 1) == "BMODZBXDNABEKUDMUIXMMOUVIF"
        report = {"seed": PLANT_SEED, "cases": qualify()}
    else:
        witnesses = json.loads((RESULTS / "qualification.json").read_text(encoding="utf-8"))
        assert len(witnesses["cases"]) == 24
        bodies, _ = eye_input()
        report = {"seed": NULL_SEED, "null_count": NULL_COUNT,
                  "distinct_effective_projections": len({bytes(sorted(set().union(*bodies))).translate(table)
                                                        for table in TRANSLATIONS})}
        report.update(assess(bodies, NULL_SEED, NULL_COUNT))
    report["seconds"] = perf_counter() - start
    dump(RESULTS / ("qualification.json" if args.stage == "qualify" else "primary.json"), report)
    print(f"{args.stage}: {report['seconds']:.3f}s")
    if args.stage == "eyes":
        print(json.dumps({key: report[key] for key in ("distinct_effective_projections", "target", "tails")}))


if __name__ == "__main__":
    main()
