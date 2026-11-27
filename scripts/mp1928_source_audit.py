"""Bound planted letter agreement from the published synthetic source recipe.

The original offset seed is in the archived answer vault. Independently
relax its prose draws to all offsets and split edits to arbitrary letters;
a singleton even in that larger space certifies the planted letter.
This evaluator does not export clues to a solver.
"""
from collections import defaultdict
from hashlib import sha256
from itertools import permutations
from time import process_time
import sys

from jp1746_model import Components
from ls1748_data import encode
from mp1928_intake import (
    CASES, SEALED, awake, checkpoint, environment, external, read, read_spec, receipt, WORK,
)
from nj1775_run import parse_body


def provenance(frame):
    lengths = frame["lengths"]
    width = max(lengths)
    next_draw = len(lengths)
    rows = [[(m, t) for t in range(width)] for m in range(len(lengths))]
    for depth, children in frame["opening_tree"]:
        parent = rows[children[0][0]][:depth]
        for child in children:
            # The split letter may be replaced by the generator. Leaving it
            # unconstrained preserves every possible original draw.
            row = parent + [(-1 - next_draw, depth)] + [(next_draw, t) for t in range(depth + 1, width)]
            for message in child:
                rows[message] = row
            next_draw += 1
    original = [row[:length] for row, length in zip(rows, lengths, strict=True)]
    projected = [row.copy() for row in original]
    components = Components()
    for i, s, j, t, length in frame["planted_windows"]:
        for k in range(length):
            components.join((i, s+k), (j, t+k))
    for group in components.groups():
        source, at = min(group)
        for message, pos in group:
            projected[message][pos] = original[source][at]
    return projected


def certify(case, packet):
    assert case in CASES
    source = read(SEALED / "SOURCES.json")["selected"][case]
    book = external(source["raw"])
    _, body = parse_body(book.read_text(encoding="utf-8-sig"))
    assert sha256(body.encode()).hexdigest() == source["normalized_sha256"]
    letters = packet["a"]
    corpus = list(encode(body, letters))
    corpus = corpus[len(corpus)//4:3*len(corpus)//4]
    frame = read_spec(read(SEALED / "PROTOCOL.json")["framing"])["framing"]
    rows = provenance(frame)
    needed = defaultdict(set)
    known = defaultdict(dict)
    positions = defaultdict(list)
    for line, crib in zip(rows, packet["crib"], strict=True):
        for (draw, offset), letter in zip(line, crib, strict=True):
            needed[draw].add(offset)
            if letter is not None:
                assert known[draw].setdefault(offset, letter) == letter
    for i, value in enumerate(corpus):
        positions[value].append(i)
    domain = {}
    count = {}
    bound = len(corpus) - max(frame["lengths"])
    for draw, used in sorted(needed.items()):
        constraints = known[draw]
        if draw < 0:
            domain.update({(draw, at): constraints.get(at) for at in used})
            continue
        unknown = sorted(used - constraints.keys())
        if constraints:
            offset, letter = min(constraints.items(), key=lambda x: len(positions[x[1]]))
            starts = (p - offset for p in positions[letter] if 0 <= p - offset < bound)
        else:
            starts = range(bound)
        values = {at: set() for at in unknown}
        offsets = 0
        for start in starts:
            if any(corpus[start + at] != value for at, value in constraints.items()):
                continue
            offsets += 1
            for at in unknown:
                values[at].add(corpus[start + at])
        assert offsets
        count[draw] = offsets
        domain.update({(draw, at): letter for at, letter in constraints.items()})
        domain.update({(draw, at): next(iter(options)) if len(options) == 1 else None
                       for at, options in values.items()})
    text = [[domain[item] for item in row] for row in rows]
    return text, dict(unknown_letters=sum(x is None for row in text for x in row),
                      retained_offsets_per_draw=count, source=source["raw"])


def trusted_segments(packet, text, uncertain, selected, trial, focus):
    """A candidate must fit each uninterrupted segment and the shared reset."""
    n = packet["n"]
    sites = packet["sites"]
    identity = list(range(n))
    initial_slots, initial_glyphs = [-1] * n, [-1] * n
    steps = [tuple((p, (q+1) % n) for p, q in enumerate(move) if p != q) for move in selected]
    steps[focus] = tuple((p, (q+1) % n) for p, q in trial)
    for word, ciphertext in zip(text, packet["ciphertext"], strict=True):
        slots, glyphs = initial_slots, initial_glyphs
        deck = identity
        for x, glyph in zip(word, ciphertext, strict=True):
            if x is not None:
                start = deck[sites[x]]
                if slots[start] not in (-1, glyph) or glyphs[glyph] not in (-1, start):
                    return False
                slots[start], glyphs[glyph] = glyph, start
                if x not in uncertain:
                    shifted = deck[1:] + deck[:1]
                    for p, q in steps[x]:
                        shifted[p] = deck[q]
                    deck = shifted
                    continue
            deck = identity
            slots, glyphs = [-1] * n, [-1] * n
    return True


def exact_rows(case, menu):
    audit = read(SEALED / "STAGE2.json")["decks"][case]["diagnostic"]
    grade = audit["selected_row_grade"]
    uncertain = set(grade["equivalent_letters"]) | set(grade["wrong_letters"])
    selected = [rows[0] for rows in read_spec(menu["menu"])]
    return uncertain, selected


def reset_anchors(case, packet, text):
    """Recover only the reset entries forced by a wholly certified prefix."""
    uncertain, selected = exact_rows(case, read(receipt(f"MENU_{case}")))
    n = packet["n"]
    result = {}
    for word, glyphs in zip(text, packet["ciphertext"], strict=True):
        deck = list(range(n))
        for x, glyph in zip(word, glyphs, strict=True):
            if x is None:
                break
            slot = deck[packet["sites"][x]]
            assert result.setdefault(slot, glyph) == glyph
            if x in uncertain:
                break
            deck = [deck[(source+1) % n] for source in selected[x]]
    assert len(set(result.values())) == len(result)
    # The last starting card, when alone, follows from bijectivity.
    if len(result) == n-1:
        slot, = set(range(n)) - result.keys()
        glyph, = set(range(n)) - set(result.values())
        result[slot] = glyph
    return result


def missing_support(case, packet, text, menu, deadline):
    """Rule out represented four-position sets without reading the answer vault."""
    audit = read(SEALED / "STAGE2.json")["decks"][case]["diagnostic"]
    uncertain, selected = exact_rows(case, menu)
    already_proved = set(menu["certified_uncovered_without_vault"])
    ambiguous = set(audit["planted_rows_missing_from_union"]) - already_proved
    choices = read_spec(menu["pool"])
    observations = {}
    for x in sorted(ambiguous):
        tested, compatible = 0, 0
        for moved in choices[x]:
            if len(moved) != 4:  # All planted mutable rows have width four.
                continue
            for perm in permutations(moved):
                if any(p == q for p, q in zip(moved, perm, strict=True)):
                    continue
                if awake() >= deadline:
                    return observations
                tested += 1
                if trusted_segments(packet, text, uncertain - {x}, selected,
                                    list(zip(moved, perm, strict=True)), x):
                    compatible += 1
        observations[x] = dict(complete=True, arrangements_tested=tested,
                               arrangements_consistent=compatible, certified_uncovered=compatible == 0)
    return observations


if __name__ == "__main__":
    environment(WORK / "tmp")
    stage, *cases = sys.argv[1:]
    deadline = read(receipt(f"STAGE{stage}_START"))["awake_deadline"]
    intake = read(receipt("INTAKE"))
    for case in cases:
        if awake() >= deadline:
            break
        start = process_time()
        packet = read_spec(intake["entries"][case]["packet"])
        text, result = certify(case, packet)
        menu = read(receipt(f"MENU_{case}"))
        rows = missing_support(case, packet, text, menu, deadline) if (
            menu and menu["status"] == "DIGEST_MATCH") else {}
        anchors = len(reset_anchors(case, packet, text)) if menu and "pool" in menu else None
        checkpoint(f"SOURCE_AUDIT_{case}", status="DIAGNOSTIC", **result,
                   further_row_tests=rows, certified_starting_cards=anchors,
                   cpu_seconds=round(process_time() - start, 6))
