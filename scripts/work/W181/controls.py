"""Generate paired Finnish tracts with independent charts for W181."""

import re
from collections import Counter
from dataclasses import dataclass

from audit import independent_score, kernel, no_double
from scan import CUT, HOLD, NAMES, WIDTH, score, summarize

VOWELS = "aeiouyäö"
RUNE = re.compile(r"(?m)^ {2,5}[A-ZÄÖ][a-zäö]+ runo\s*$")
WORD = re.compile(r"[a-zäöå]+(?:['’][a-zäöå]+)*")
ALPHABET = "abcdefghijklmnopqrstuvwxyzäöå"
LENGTHS = dict(zip(NAMES, (98, 102, 117, 101, 136, 123, 118, 119, 113)))
SHARED = {"E3": 47, "E4": 56, "W4": 59, "E5": 57}
SHARED_WIDTH = 51
SHARED_CORE = (15, 43)
CAP = 10_000


@dataclass(frozen=True)
class Excerpt:
    plant: str
    marks: tuple
    origin: tuple

    def decoy(self, rng, edited=(4, 5)):
        rendered = list(self.plant)
        for start in self.marks:
            for at in edited:
                absolute = start + at
                forbidden = {self.plant[absolute], rendered[absolute - 1]}
                # Respect the repeated first vowel even if two original
                # insertions shared one boundary cell after double collapse.
                if at == 5:
                    forbidden.add(rendered[start])
                if absolute + 1 < len(rendered):
                    forbidden.add(rendered[absolute + 1])
                rendered[absolute] = rng.choice([v for v in VOWELS if v not in forbidden])
        result = "".join(rendered)
        for start in self.marks:
            if 4 in edited:
                assert result[start + 2] != result[start + 4]
            if 5 in edited:
                assert result[start] != result[start + 5]
        assert no_double(result)
        return result


def normalized_runes(path):
    text = path.read_text(encoding="utf-8-sig")
    begins = list(RUNE.finditer(text))
    assert len(begins) == 50
    ends = [match.start() for match in begins[1:]]
    ends.append(text.index("*** END OF THE PROJECT GUTENBERG EBOOK"))
    runes = []
    for begin, end in zip(begins, ends):
        verse = "\n".join(line for line in text[begin.end():end].splitlines()
                          if line.startswith("  ") and not line.startswith("   "))
        words = [token.replace("'", "").replace("’", "") for token in WORD.findall(verse.lower())]
        runes.append(insert(words))
    return runes


def insert(words):
    text = []
    marks = []
    for word in words:
        nucleus = next((i for i, char in enumerate(word) if char in VOWELS), None)
        first = word[nucleus:nucleus + 1] if nucleus is not None else ""
        following = word[nucleus + 1:nucleus + 2] if nucleus is not None else ""
        enabled = first and first != "i" and (not following or following not in VOWELS)
        edited = word[:nucleus + 1] + "tivi" + word[nucleus:] if enabled else word
        place = None
        for offset, char in enumerate(edited):
            if not text or char != text[-1]:
                text.append(char)
            if enabled and offset == nucleus:
                place = len(text) - 1
        if place is not None:
            remembered = text[place:place + WIDTH]
            assert remembered == list(first + "tivi" + first)
            marks.append(place)
    return "".join(text), tuple(marks)


def crop(runes, length, rng, required=None):
    if length == 0:
        return Excerpt("", (), (0, 0, 0))
    for _ in range(CAP):
        rune = rng.randrange(len(runes))
        text, positions = runes[rune]
        lo = rng.randrange(len(text) - length + 1)
        hi = lo + length
        starts = tuple(at - lo for at in positions if lo <= at <= hi - WIDTH)
        if required is None or any(required[0] <= at <= required[1] - WIDTH for at in starts):
            return Excerpt(text[lo:hi], starts, (rune + 1, lo, hi))
    raise RuntimeError("Finnish crop cap")


def chart(rng):
    return dict(zip(ALPHABET, rng.sample(range(83), len(ALPHABET))))


def assemble(runes, rng, decoy_rng, edited=(4, 5)):
    core = crop(runes, SHARED_WIDTH, rng, required=SHARED_CORE)
    core_decoy = core.decoy(decoy_rng, edited)
    charts = {"E1": chart(rng), **{name: chart(rng) for name in HOLD}}
    charts.update({name: charts["E1"] for name in NAMES[1:6]})
    plant, decoy = {}, {}
    planted, origins, changes = {}, {}, {}

    for name in NAMES:
        size = LENGTHS[name]
        if name in SHARED:
            start = SHARED[name]
            for _ in range(CAP):
                left = crop(runes, start, rng)
                right = crop(runes, size - start - SHARED_WIDTH, rng)
                a = left.plant + core.plant + right.plant
                b = left.decoy(decoy_rng, edited) + core_decoy + right.decoy(decoy_rng, edited)
                if no_double(a) and no_double(b):
                    parts = ((left, 0), (core, start), (right, start + SHARED_WIDTH))
                    break
            else:
                raise RuntimeError("Finnish background join cap")
        else:
            excerpt = crop(runes, size, rng)
            a, b = excerpt.plant, excerpt.decoy(decoy_rng, edited)
            parts = ((excerpt, 0),)
        planted[name] = {offset + at for part, offset in parts for at in part.marks}
        origins[name] = [part.origin for part, _ in parts]
        changes[name] = [at for at, (x, y) in enumerate(zip(a, b)) if x != y]
        assert set(changes[name]) == {at + edit for at in planted[name] for edit in edited}
        assert len(a) == len(b) == size
        chart_ = charts[name]
        inverse = {x: letter for letter, x in chart_.items()}
        assert len(inverse) == len(ALPHABET)
        plant[name], decoy[name] = ([chart_[c] for c in wire] for wire in (a, b))
        assert "".join(inverse[x] for x in plant[name]) == a
        assert "".join(inverse[x] for x in decoy[name]) == b
    return plant, decoy, planted, origins, changes


def check_packet(plant, decoy, planted, atlas, edited):
    same_a = []
    same_b = []
    for pid, a, lo, b, hi, size in atlas:
        if kernel(plant[a][lo:lo + size]) == kernel(plant[b][hi:hi + size]):
            same_a.append(pid)
        if kernel(decoy[a][lo:lo + size]) == kernel(decoy[b][hi:hi + size]):
            same_b.append(pid)
    transplant = [f"P{i:02}" for i in range(6, 18)]
    assert set(transplant) <= set(same_a) & set(same_b)

    edited_counts = Counter()
    for name in NAMES:
        assert no_double(plant[name]) and no_double(decoy[name])
        for at in planted[name]:
            a, b = plant[name][at:at + WIDTH], decoy[name][at:at + WIDTH]
            assert kernel(a) == {(0, 5), (2, 4)}
            if 4 in edited:
                assert b[2] != b[4]
            if 5 in edited:
                assert b[0] != b[5]
            edited_counts["body_motifs"] += 1
            edited_counts["postcut_motifs"] += at >= CUT
    a, b = score(plant, atlas), score(decoy, atlas)
    assert a == independent_score(plant, atlas)
    assert b == independent_score(decoy, atlas)
    for result, label in ((a, "plant"), (b, "decoy")):
        edited_counts[f"{label}_accidental_hits"] = sum(
            len(set(result.hits[name]) - planted[name]) for name in NAMES
        )
    return a, b, same_a, same_b, edited_counts


def controls(runes, atlas, rng, decoy_rng, count):
    packets = []
    for packet in range(count):
        plant, decoy, planted, origins, changes = assemble(runes, rng, decoy_rng)
        a, b, same_a, same_b, edits = check_packet(plant, decoy, planted, atlas, (4, 5))
        packets.append({
            "packet": packet + 1, "origins": origins, "changed_cells": sum(map(len, changes.values())),
            "plant": summarize(a), "decoy": summarize(b), "verified": edits,
            "exact_chart_rows": {"plant": same_a, "decoy": same_b},
            "first_plant_witness": min(a.replay, default=None),
            "first_decoy_witness": min(b.replay, default=None),
        })
    return packets
