"""Independent parsing, literal rescoring, and named-key forward checks."""

from collections import Counter, defaultdict, deque
from itertools import accumulate
from math import fsum, log1p
import re
import unicodedata

from protocol import ALPHABET, FRAME, LENGTHS, OFFSETS, SUFFIXES, METHODS, rng, w380
from common import TOL
from replay import Literal, naming_menu


def normalize(text):
    letters = frozenset(ALPHABET[:-1])
    upper = unicodedata.normalize("NFC", text).upper()
    return " ".join("".join(c if c in letters else " " for c in upper).split())


def parse_books():
    verse = w380.KALEVALA.read_text(encoding="utf-8-sig").partition("*** END OF THE PROJECT GUTENBERG")[0]
    verses = re.split(r"(?m)^[ \t]+[^\W\d_]+ runo[ \t]*$", verse)[1:]
    prose = w380.PROSE.read_text(encoding="utf-8-sig").partition("\nEnd of Project Gutenberg's ")[0]
    pieces = re.split(r"(?m)^([0-9]+)\.[ \t]*$", prose)[1:]
    assert pieces[::2] == list(map(str, range(1, 51)))
    stories = [re.split(r"\n[ \t]*\n", part.strip(), maxsplit=1)[1] for part in pieces[1::2]]
    assert len(verses) == len(stories) == 50
    return dict(verse=list(map(normalize, verses)), prose=list(map(normalize, stories)))


def parse_lexicon(stories):
    forms = Counter()
    for story in stories:
        forms.update(re.findall(r"[^ ]+", story))
    cases = defaultdict(list)
    for case, endings in enumerate(SUFFIXES):
        for ending in endings:
            for stem in {word[:-len(ending)] for word in forms if word[-len(ending):] == ending}:
                if len(stem) >= 4 and case not in cases[stem]:
                    cases[stem].append(case)
    return forms, {stem: ids for stem, ids in cases.items() if len(ids) >= 2}


def literal_slots(sections, positions):
    result = []
    for (number, start, width), base in zip(positions, OFFSETS):
        cursor = 0
        words = []
        for word in sections[number - 1].split():
            end = cursor + len(word)
            if start <= cursor and end <= start + width:
                words.append(list(range(base + cursor - start, base + end - start)))
            cursor = end + 1
        result.append(words)
    return result


def replay_controls(raws, slots, genre, packet, shift):
    orders = {}
    shifted = []
    for body, words in enumerate(slots, 1):
        mixer = rng("shuffle", genre, packet, body)
        for word in words:
            rearranged = word[:]
            mixer.shuffle(rearranged)
            orders.update(zip(word, rearranged))
        if shift:
            ends = list(accumulate((len(word) for word in words), initial=0))
            lengths = [hi - lo for lo, hi in zip(ends, ends[1:])]
            candidates = [i for i in range(1, len(ends) - 1) if 0 < abs(lengths[i] - lengths[i-1]) <= 2]
            rng("shift", genre, packet, body).shuffle(candidates)
            used = set()
            altered = ends[:]
            for index in candidates:
                if len(used) == (len(candidates) + 1) // 2:
                    break
                if all(adjacent not in used for adjacent in (index - 1, index, index + 1)):
                    used.add(index)
                    altered[index] = ends[index - 1] + lengths[index]
            cells = sum(words, [])
            shifted.append([cells[a:b] for a, b in zip(altered, altered[1:])])
            assert Counter(map(len, shifted[-1])) == Counter(lengths)
            assert sum(shifted[-1], []) == cells
    shuffle = [bytes(raw[orders.get(i, i)] for i in range(len(raw))) for raw in raws]
    for raw, twin in zip(raws, shuffle):
        assert all(Counter(raw[i] for i in word) == Counter(twin[i] for i in word)
                   for body in slots for word in body)
        assert all(old == new for i, (old, new) in enumerate(zip(raw, twin)) if i not in orders)
    return shuffle, shifted


def independent_select(rows):
    result = {}
    for mode, column in enumerate((2, None, 4)):
        if column is None:
            kept = rows
        else:
            top = max(row[column] for row in rows)
            kept = [row for row in rows if top - row[column] <= (0 if mode == 0 else TOL)]
        best = max(row[3] for row in kept)
        result[METHODS[mode]] = dict(tetragram=best, winners=[[i, j] for i, j, m, t, f in kept if best - t <= TOL])
        if column is not None:
            result[METHODS[mode]]["lexical"] = top
    return result


class LiteralScores:
    def __init__(self, corpora):
        self.frequency, self.stems = parse_lexicon(corpora["prose"][:16])
        self.character = Literal(corpora["verse"][:16])
        self.word_cache = {}

    def word(self, word):
        if word not in self.word_cache:
            ending_match = any(word.endswith(suffix) and word[:-len(suffix)] in self.stems
                               for group in SUFFIXES for suffix in group)
            self.word_cache[word] = int(ending_match), log1p(self.frequency[word])
        return self.word_cache[word]

    def audit(self, view, sealed):
        charts = naming_menu(view)[1]
        tables = []
        for chart in charts:
            table = bytearray(b"?" * 256)
            for site, name in chart.items():
                table[site] = ord(ALPHABET[name])
            tables.append(bytes(table))
        slots = [slot for row in view["slots"] for slot in row]
        comparisons = 0
        max_error = 0
        literal_rows = []
        assert len(view["vectors"]) == len(sealed["grid"])
        for i, (hex_row, prior) in enumerate(zip(view["vectors"], sealed["grid"])):
            raw = bytes.fromhex(hex_row)
            assert len(prior) == len(tables) == 120
            for j, (table, given) in enumerate(zip(tables, prior)):
                text = raw.translate(table).decode("latin-1")
                spans = (text[lo:hi] for lo, hi in zip(OFFSETS, OFFSETS[1:]))
                char_score = fsum(self.character.weight(body[k:k + 4])
                                  for body in spans for k in range(len(body) - 3)) / 1000
                lexical = [self.word("".join(text[k] for k in slot)) for slot in slots]
                morphology = sum(m for m, f in lexical)
                frequency = fsum(f for m, f in lexical)
                assert morphology == given[0], (i, j)
                error = max(abs(char_score - given[1]), abs(frequency - given[2]))
                assert error < TOL, (i, j, given, char_score, frequency)
                max_error = max(max_error, error)
                comparisons += 3
                literal_rows.append((i, j, morphology, char_score, frequency))
        decisions = independent_select(literal_rows)
        for method, expected in decisions.items():
            found = sealed["selections"][method]
            assert expected["winners"] == found["winners"]
            for field in set(expected) - {"winners"}:
                assert abs(expected[field] - found[field]) < TOL
        return comparisons, max_error, decisions


def ring_replay(answer, view, finalists, witnesses):
    ring, key = answer["ring"], answer["key"]
    expected = [[FRAME, *body] for body in answer["cipher"]]
    charts = naming_menu(view)[1]
    initial = [glyph for glyph, site in sorted(enumerate(ring["phi"]), key=lambda item: item[1])]
    old_site = ring["lambda_"]
    banks = frozenset(view["sites"])
    glyph_to_slot = {site: glyph for glyph, site in enumerate(ring["phi"])}
    assert sorted(initial) == list(range(83)) and all((site + 1) % 83 not in banks for site in banks)
    all_pairs = 0
    for v, (hex_row, witness) in enumerate(zip(view["vectors"], witnesses)):
        vector = bytes.fromhex(hex_row)
        moves = list(zip(ring["x"], ring["y"]))
        if witness is not None:
            site, a, b = witness
            assert moves[site] != (a, b)
            moves[site] = (a, b)
        for site in banks:
            a, b = moves[site]
            assert (a, b) == (-1, -1) or 0 <= a < b < 83
            step = (site + 1) % 83
            assert (b if step == a else a if step == b else step) not in banks
        for j, chart in enumerate(charts):
            records = sorted((name, site, moves[site]) for site, name in chart.items())
            assert [name for name, _, _ in records] == list(range(len(ALPHABET)))
            read = [site for _, site, _ in records]
            swaps = [pair for _, _, pair in records]
            table = bytes(chart.get(site, 255) for site in range(256))
            names = vector.translate(table)
            output = []
            for lo, hi in zip(OFFSETS, OFFSETS[1:]):
                deck = deque(initial)
                row = [FRAME]
                for name in names[lo:hi]:
                    row.append(deck[read[name]])
                    deck.rotate(1)
                    a, b = swaps[name]
                    if a >= 0:
                        deck[a], deck[b] = deck[b], deck[a]
                output.append(row)
            assert output == expected
            all_pairs += 1
            if (v, j) in finalists:
                # W380's separate absolute-slot implementation replaces the witness
                # after it checks the renamed seed key.
                named_key = dict(key, read=[key["read"][old_site[site]] for site in read],
                                 transpositions=[key["transpositions"][old_site[site]] for site in read])
                named_ring = dict(ring, lambda_=[chart.get(site, -1) for site in range(83)])
                assert w380.physical(named_key, named_ring, vector, witness) == expected
                assert [glyph_to_slot[site] for site in read] == named_key["read"]
    return all_pairs
