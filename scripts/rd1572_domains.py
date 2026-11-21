"""Translate known-text windows and move exclusions to and from the native filter."""
from array import array
from collections import defaultdict
from math import comb, log2
from pathlib import Path
import sys

from ds1484_packets import graph
from sc1409_replay_io import read
from sc1409_replay_sat import FALSE, TRUE


MAX_EMISSIONS = 9


def word_windows(case, edges):
    transitions = {(parent, x): child for parent, child, x in edges}
    words = {}
    occurrences = defaultdict(set)
    counts = defaultdict(int)
    for text, cipher in zip(case.crib, case.ciphertext, strict=True):
        nodes = [0]
        for x in text:
            nodes.append(transitions.get((nodes[-1], x), -1))
        for start in range(len(text)):
            for end in range(start + 3, min(len(text), start + MAX_EMISSIONS)):
                if None in text[start:end + 1]:
                    break
                word = tuple(text[start:end])
                reader = 1 << case.readers[text[end]]
                current = words.get(word, (1 << case.n) - 1)
                words[word] = current & (reader if cipher[start] == cipher[end] else ~reader)
                occurrences[word].add((cipher[start], *nodes[start:end + 1]))
                counts[len(word) + 1] += 1
    selected = []
    for word, sites in sorted(words.items(), key=lambda item: (len(item[0]), item[0])):
        walks = occurrences[word]
        # Keep all equal-endpoint groups and all groups with repeated evidence
        # (distinct walks or a repeated move in the word).
        if sites.bit_count() <= 1 or len(walks) > 1 or len(set(word)) < len(word):
            selected.append((word, sites, sorted(walks)))
    return counts, selected


def filter_input(case, root, destination):
    n, a = case.n, case.a
    states, edges, observations = graph(case.packet())
    rooted = root["root_domains"]
    if len(rooted) == 0 or not root.get("root_consistent", True):
        return None
    assert len(rooted) == (states + a) * n
    all_sites = (1 << n) - 1
    assert len(set(case.readers)) == a and root["status"] == "ROOT_COMPLETE"
    rows = [rooted[letter*n:(letter+1)*n] for letter in range(a)]
    for letter, row in case.moves.items():
        rows[letter] = [mask & (1 << ((old + 1) % n))
                        for mask, old in zip(rows[letter], row, strict=True)]
    positions = [[0]*n for _ in range(states)]
    for node in range(states):
        for site, glyphs in enumerate(rooted[(a+node)*n:(a+node+1)*n]):
            while glyphs:
                least = glyphs & -glyphs
                positions[node][least.bit_length() - 1] |= 1 << site
                glyphs ^= least
    for site, glyph in case.names.items():
        positions[0][glyph] &= 1 << site
    for node, site, glyph in observations:
        positions[node][glyph] &= 1 << site
        for other in range(n):
            if other != glyph:
                positions[node][other] &= all_sites ^ (1 << site)

    triples = defaultdict(lambda: [0, 0])
    windows = {2: len(edges), 3: 0}
    for text, cipher in zip(case.crib, case.ciphertext, strict=True):
        for i in range(len(text) - 2):
            x, y, z = text[i:i+3]
            if None not in (x, y, z):
                different = int(cipher[i] != cipher[i+2])
                triples[x, y][different] |= 1 << case.readers[z]
                windows[3] += 1
    word_counts, words = word_windows(case, edges)
    windows.update(word_counts)
    lines = [(n, a, states, len(edges), len(triples), len(words)), case.readers, *rows, *positions, *edges]
    lines.extend((x, y, *masks) for (x, y), masks in sorted(triples.items()))
    for word, sites, walks in words:
        lines.append((len(word), len(walks), sites, *word))
        lines.extend(walks)
    destination.write_text("".join(" ".join(map(str, row)) + "\n" for row in lines))
    return dict(graph_states=states, windows=windows, anchored_reads=len(observations),
                three_read_groups=len(triples), longer_word_groups=len(words))


def summarize(n, source):
    with Path(source).open() as stream:
        status, *header = stream.readline().split()
        if status == "EMPTY":
            return dict(status="EMPTY")
        assert status == "OK"
        passes, bank = map(int, header)
        assert bank == 1 + 2 * comb(n, 3) + 3 * comb(n, 4)
        rows = []
        for line in stream:
            legal, rooted, final, excluded = map(int, line.split())
            pull = list(map(int, stream.readline().split()))
            assert len(pull) == n and 1 <= final <= rooted <= legal <= bank
            rows.append(dict(letter=len(rows), legal=legal, after_root=rooted, surviving=final,
                             excluded_after_arc_units=excluded, pull=pull))
        bits = {key: sum(log2(row[key]) for row in rows) for key in ("legal", "after_root", "surviving")}
        return dict(status=status, passes=passes, unrestricted_bank=bank, rows=rows,
                    row_bits=bits, bit_reduction=1 - bits["surviving"] / bits["legal"],
                    rows_below_1000=sum(row["surviving"] < 1000 for row in rows),
                    unfixed_rows_below_1000=sum(row["letter"] != 0 and row["surviving"] < 1000
                                               for row in rows))


def codes(stream, count):
    result = array("I")
    assert result.itemsize == 4 and sys.byteorder == "little"
    result.fromfile(stream, count)
    return result


def expand(code, n):
    row = list(range(n))
    for shift in (0, 12):
        a, b = (code >> shift) & 63, (code >> (shift + 6)) & 63
        row[a], row[b] = row[b], row[a]
    return tuple(row)


def encode(row):
    moved = [i for i, old in enumerate(row) if i != old]
    if not moved:
        return 0
    earlier = list(row)
    d = moved[-1]
    c = earlier.index(d)
    earlier[c], earlier[d] = earlier[d], earlier[c]
    a, b = [i for i, old in enumerate(earlier) if i != old]
    return a | b << 6 | c << 12 | d << 18


def check_membership(domain, retained, key):
    assert domain["status"] == "OK"
    with Path(retained).open("rb") as stream:
        for stats, row in zip(domain["rows"], key["T"], strict=True):
            assert encode(row) in codes(stream, stats["surviving"]), stats
        assert not stream.read(1)


def add_domains(model, domain):
    """Block arc projections and any exact row still admitted by the projection."""
    formula, n = model.formula, model.n
    if model.names is None:
        return
    with formula.section("rowdom"):
        if domain["status"] == "EMPTY":
            formula.add()
            return
        with Path(domain["excluded_file"]).open("rb") as stream:
            for stats, move in zip(domain["rows"], model.moves, strict=True):
                for site, incoming in enumerate(move.inverse):
                    for old, literal in incoming.items():
                        if not stats["pull"][site] & (1 << old):
                            formula.add(-literal)
                for code in codes(stream, stats["excluded_after_arc_units"]):
                    row = expand(code, n)
                    affected = range(n) if code == 0 else [i for i, old in enumerate(row) if i != old]
                    selected = [move.inverse[site].get((row[site] + 1) % n, FALSE) for site in affected]
                    if FALSE not in selected:
                        formula.add(*(-literal for literal in selected if literal != TRUE))
            assert not stream.read(1)
