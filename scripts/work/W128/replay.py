"""Rebuild source joins and synthetic chart predictions through independent routes."""

from collections import Counter, defaultdict
from itertools import combinations
import re
import random
import time
import unicodedata

from screen import BOOK, BOOK_SHA, BULK, RESULTS, digest, read, utc, write


ALPHABET = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ")
VOCALIC = frozenset("AEIOUYÄÖ")
BACK = frozenset("AOU")
FRONT = frozenset("ÄÖY")
SUFFIX = {
    "back": {0: "N", 1: "A", 2: "SSA", 3: "STA"},
    "front": {0: "N", 1: "Ä", 2: "SSÄ", 3: "STÄ"},
}
EXPANSIONS = {"K": "KK", "P": "PP", "T": "TT", "NN": "NT", "MM": "MP",
              "LL": "LT", "RR": "RT"}


def physical_tokens():
    lines = unicodedata.normalize("NFC", BOOK.read_bytes().decode("utf-8-sig")).splitlines()
    rune = None
    records = []
    verse = {}
    for physical, line in enumerate(lines, start=1):
        if line.startswith("*** END"):
            break
        words = line.split()
        if (len(words) == 2 and words[1] == "runo" and words[0].istitle()
                and len(line) - len(line.lstrip()) in {2, 4}):
            rune = (rune or 0) + 1
            continue
        if rune is None or not words:
            continue
        upper = line.upper()
        verse[physical] = upper
        cursor = 0
        while cursor < len(upper):
            if not upper[cursor].isalpha():
                cursor += 1
                continue
            start = cursor
            while cursor < len(upper):
                if upper[cursor].isalpha():
                    cursor += 1
                elif (upper[cursor] in "-'’‐‑" and cursor + 1 < len(upper)
                      and upper[cursor + 1].isalpha()):
                    cursor += 2
                else:
                    break
            word = upper[start:cursor]
            if set(word) <= ALPHABET:
                records.append((rune, physical, start, cursor, word))
    assert rune == 50 and digest(BOOK) == BOOK_SHA
    return verse, records


def split(word):
    if word[-3:] in {"SSA", "SSÄ", "STA", "STÄ"}:
        stem, end = word[:-3], word[-3:]
    else:
        stem, end = word[:-1], word[-1]
    if not stem or stem[-1] not in VOCALIC:
        return None
    if BACK & set(stem):
        if FRONT & set(stem):
            return None
        side = "back"
    else:
        side = "front"
    for role, suffix in SUFFIX[side].items():
        if suffix == end:
            return stem, side, role
    return None


def inverse_edges(stems):
    edges = {}
    vowel_letters = "".join(sorted(VOCALIC))
    regexp = re.compile(rf"(?<=[{vowel_letters}])(NN|MM|LL|RR|K|P|T)(?=[{vowel_letters}])")
    for weak in stems:
        for match in regexp.finditer(weak):
            small = match.group()
            heavy = EXPANSIONS[small]
            left, right = weak[:match.start()], weak[match.end():]
            strong = left + heavy + right
            if strong in stems:
                edges[strong, weak] = (left, heavy, small, right)
    return edges


def get_join(relations, edges, sides):
    grouped = defaultdict(set)
    for strong, weak in edges:
        if 1 not in relations.get(strong, ()):
            continue
        available = (relations.get(weak, set()) - {1}) | {1}
        for a, b in combinations(sorted(available), 2):
            grouped[sides[strong], a, b].add((strong, weak))
    return grouped


def grid_total(grouped):
    return sum(len(members) * (len(members) - 1) // 2 for members in grouped.values())


def check_witness(item, tokens, verse):
    coord = item["rune"], item["line"], item["start"], item["stop"], item["word"]
    assert coord in tokens
    assert verse[item["line"]] == item["verse"]
    assert verse[item["line"]][item["start"]:item["stop"]] == item["word"]


def source_audit():
    verse, records = physical_tokens()
    token_set = set(records)
    result = read(RESULTS / "corpus.json")
    assert len(verse) == result["verse_lines"] and len(records) == result["tokens"]
    usable = [(token, *parsed) for token in records if (parsed := split(token[-1]))]
    sides = {stem: side for _, stem, side, _ in usable}
    edges = inverse_edges(sides)
    assert len(edges) == result["possible_rows"]
    checks = Counter()
    for name, result_scope in result["observed"].items():
        half = {"half1": 0, "half2": 1}.get(name)
        relations = defaultdict(set)
        first = {}
        for token, stem, _, role in usable:
            if half is None or (token[0] - 1) // 25 == half:
                relations[stem].add(role)
                first.setdefault((stem, role), token)
        grouped = get_join(relations, edges, sides)
        assert grid_total(grouped) == result_scope["grids"]
        expected = set().union(*(value for value in grouped.values() if len(value) > 1))
        assert expected == {tuple(entry["row"][:2]) for entry in result_scope["rows"]}
        for entry in result_scope["rows"]:
            strong, weak, side, *args = entry["row"]
            assert tuple(args) == edges[strong, weak]
            expected_roles = (relations[weak] - {1}) | {1}
            assert set(map(int, entry["witnesses"])) == expected_roles
            for role, item in entry["witnesses"].items():
                role = int(role)
                surface = strong if role == 1 else weak
                assert item["word"] == surface + SUFFIX[side][role]
                check_witness(item, token_set, verse)
                assert first[surface, role] == (
                    item["rune"], item["line"], item["start"], item["stop"], item["word"]
                )
                checks["physical_grade_witnesses"] += 1
            checks["grade_rows"] += 1
        seen_stems = set()
        seen_words = set()
        for row_one, row_two, a, b in result_scope["disjoint_grids"]:
            stems = {*row_one[:2], *row_two[:2]}
            words = {row[0 if role == 1 else 1] + SUFFIX[row[2]][role]
                     for row in (row_one, row_two) for role in (a, b)}
            assert set(map(lambda row: tuple(row[:2]), (row_one, row_two))) <= grouped[row_one[2], a, b]
            assert len(stems) == len(words) == 4 and not stems & seen_stems and not words & seen_words
            seen_stems.update(stems)
            seen_words.update(words)
            checks["disjoint_grids"] += 1
        checks["complete_grids"] += grid_total(grouped)

    buckets = defaultdict(list)
    for token, stem, side, role in usable:
        buckets[(token[0] - 1) // 25, len(token[-1]), len(SUFFIX[side][role]), side].append((stem, role))
    assert len(buckets) == result["null_strata"]
    rng = random.Random(1280101)
    possible = {stem for edge in edges for stem in edge}
    for expected in result["null_counts"]:
        shuffled = defaultdict(set)
        for bucket in buckets.values():
            roles = [role for _, role in bucket]
            rng.shuffle(roles)
            for (stem, _), role in zip(bucket, roles):
                if stem in possible:
                    shuffled[stem].add(role)
        assert grid_total(get_join(shuffled, edges, sides)) == expected
        checks["randomized_counts"] += 1
    return checks


def legal_map(relation):
    forward = defaultdict(set)
    inverse = defaultdict(set)
    for a, b in relation:
        forward[a].add(b)
        inverse[b].add(a)
    valid = all(len(outputs) == 1 for outputs in (*forward.values(), *inverse.values()))
    return {key: next(iter(outputs)) for key, outputs in forward.items()} if valid else None


def synthetic_audit():
    verse, physical = physical_tokens()
    tokens = set(physical)
    inputs = read(BULK / "inputs.json")
    packet = read(BULK / "answers.json")
    sealed = read(BULK / "predictions.json")
    grade = read(RESULTS / "synthetic.json")
    assert grade["seal"]["predictions_sha256"] == digest(BULK / "predictions.json")
    assert grade["seal"]["inputs_sha256"] == digest(BULK / "inputs.json")
    assert grade["answers_sha256"] == digest(BULK / "answers.json")
    ordinary, suffix = packet["charts"]
    assert all(set(chart) == ALPHABET and len(set(chart.values())) == len(ALPHABET)
               and all(0 <= glyph < 82 for glyph in chart.values()) for chart in (ordinary, suffix))
    ordinary_inverse = {glyph: char for char, glyph in ordinary.items()}
    suffix_inverse = {glyph: char for char, glyph in suffix.items()}
    pair_map = dict(zip(("back", "front"), (SUFFIX["back"], SUFFIX["front"])))
    role_pair = tuple(combinations(range(4), 2))
    relations = {arm: [set(), set()] for arm in sealed}
    carriers = set()
    anchors = set()
    hidden = {}
    counts = Counter()
    for request, answer in zip(inputs, packet["cells"]):
        assert request["id"] == answer["id"]
        half, grid, coord = answer["id"].split(":")
        role = role_pair[(int(grid) - 1) % len(role_pair)][int(coord[-1])]
        assert request["ending_role"] == answer["role"] == role
        assert request["side"] == ("front" if int(grid) % 4 == 0 else "back")
        strong, weak, side, left, heavy, light, right = answer["row"]
        assert (left, heavy, light, right) == tuple(request["recipe"])
        assert strong == left + heavy + right and weak == left + light + right
        assert left[-1] in VOCALIC and right[0] in VOCALIC and EXPANSIONS[light] == heavy
        anchor, carrier = answer["anchor"], answer["carrier"]
        for item in (anchor, carrier):
            check_witness(item, tokens, verse)
            assert (item["rune"] - 1) // 25 + 1 == int(half)
        anchors.add(anchor["line"])
        assert split(anchor["word"]) == (strong, side, 1)
        assert carrier["line"] not in carriers
        carriers.add(carrier["line"])
        data = answer["printed"]
        begin, end = (i for i, glyph in enumerate(data) if glyph == 82)
        assert data[begin + 1:end] == answer["glyphs"]
        ending = pair_map[side][role]
        stem = strong if role == 1 else weak
        assert "".join(ordinary_inverse[glyph] for glyph in data[begin + 1:end - len(ending)]) == stem
        assert "".join(suffix_inverse[glyph] for glyph in data[end - len(ending):end]) == ending
        physical_line = verse[carrier["line"]]
        prefix = "".join(filter(ALPHABET.__contains__, physical_line[:carrier["start"]]))
        postfix = "".join(filter(ALPHABET.__contains__, physical_line[carrier["stop"]:]))
        assert "".join(ordinary_inverse[glyph] for glyph in data[:begin]) == prefix
        assert "".join(ordinary_inverse[glyph] for glyph in data[end + 1:]) == postfix
        assert answer["spelling"] == stem + ending
        counts["printed_cells"] += len(data)
        if "shown" not in request:
            assert half == "2" or coord == "11"
            hidden[answer["id"]] = stem, ending, data[begin + 1:end]
            continue
        assert half == "1" and coord != "11"
        train = request["shown"]
        assert train["glyphs"] == answer["glyphs"] and (train["stem"], train["ending"]) == (stem, ending)
        for arm, relations_for_arm in relations.items():
            if arm == "unsplit":
                relations_for_arm[0].add((stem + ending, tuple(train["glyphs"])))
            else:
                splitpoint = len(stem) - (arm == "earlier-split")
                for position, (letter, glyph) in enumerate(zip(stem + ending, train["glyphs"])):
                    relations_for_arm[position >= splitpoint].add((letter, glyph))
        counts["shown_tokens"] += 1
    assert len(packet["cells"]) == len(inputs) == 128 and len(hidden) == 80
    assert not anchors & carriers
    rng = random.Random(1280202)
    for arm, observed in sealed.items():
        charts = [legal_map(support) for support in relations[arm]]
        consistent = all(chart is not None for chart in charts)
        assert consistent == (observed["conflicts"] == 0)
        for label, (stem, ending, cipher) in hidden.items():
            proposed = observed["predictions"][label]
            assert proposed["spelling"] == stem + ending
            if not consistent:
                alternatives = None
                status = "conflict"
            elif arm == "unsplit":
                value = charts[0].get(stem + ending)
                alternatives = None if value is None else list(value)
                status = "unseen-token" if alternatives is None else ("exact" if alternatives == cipher else "wrong")
            else:
                cut = len(stem) - (arm == "earlier-split")
                alternatives = [charts[pos >= cut].get(char) for pos, char in enumerate(stem + ending)]
                if arm == "suffix-shuffled":
                    names = rng.sample(range(82), 82)
                    for pos in range(cut, len(alternatives)):
                        if alternatives[pos] is not None:
                            alternatives[pos] = names[alternatives[pos]]
                status = "uncovered" if None in alternatives else ("exact" if alternatives == cipher else "wrong")
            assert alternatives == proposed["glyphs"]
            assert status == grade["results"][arm]["cells"][label]
            counts["forecast_checks"] += 1
    return counts


if __name__ == "__main__":
    started = utc()
    start = time.monotonic()
    corpus = source_audit()
    synthetic = synthetic_audit()
    result = {"corpus": corpus, "synthetic": synthetic, "started_utc": started,
              "finished_utc": utc(), "seconds": time.monotonic() - start}
    write(RESULTS / "replay.json", result)
    print(result)
