"""Literal encoder and chart enumeration independent of the constraint solver."""

from itertools import combinations, product
from runpy import run_path

from setup_w266 import BOUNDARY, HERE, TYPES, chart_table, no_doubles

REPLAY = run_path(str(HERE.parent / "W137/replay.py"))
encrypt = REPLAY["literal_encrypt"]


def apply(text, edits, center=BOUNDARY):
    """Use original indices throughout, consuming a character at most once."""
    changes = {center + site: (kind, new) for site, kind, new in edits}
    out = []
    for i, original in enumerate(text):
        if i not in changes:
            out.append(original)
        else:
            kind, new = changes[i]
            if kind != "deletion":
                out.append(new)
            if kind == "insertion":
                out.append(original)
    return "".join(out)


def edit_menu(text, alphabet, center, sites, limit=2):
    yield (), text
    for count in range(1, limit + 1):
        for chosen in combinations(sites, count):
            candidates = [
                [(i, "deletion", None)]
                + [(i, "insertion", ch) for ch in alphabet]
                + [(i, "substitution", ch) for ch in alphabet if ch != text[center + i]]
                for i in chosen
            ]
            for edits in product(*candidates):
                yield edits, apply(text, edits, center)


def literal_swap(a, b, c, at_b, at_c, word, center, glyphs):
    """Enumerate the complete legal control menu without using a mismatch."""
    if at_b != at_c:
        return []
    fixed = set(c[:center] + c[at_c:at_c + len(word)])
    eligible = sorted(set(range(glyphs)) - fixed)
    answers = []
    for x, y in combinations(eligible, 2):
        test = [y if g == x else x if g == y else g for g in c[:len(b)]]
        if test == b and test != c[:len(b)]:
            answers.append([x, y])
    return answers


def matches(text, at, word):
    return at >= 0 and text[at:at + len(word)] == word


def witness(packet, row, count, length, center, sites, swap=None):
    """Verify all original registered coordinates with literal completed keys."""
    glyphs = packet["registered"][:count]
    text, variant = row["intact"], row["edited"]
    alphabet = packet["alphabet"]
    coords, word = packet["crib_cells"], packet["word"]
    known = [(actual - start, word) for actual, start in zip(coords, packet["offsets"])]
    a_chart, shared = (chart_table(row[key]) for key in ("a_chart", "shared_chart"))
    keys = {(ch, p) for ch in alphabet for p in range(3)}
    assert a_chart != shared and len(text) == length
    for table in (a_chart, shared):
        assert set(table) == keys and set(table.values()) == set(range(len(keys)))
    edits = row["edits"]
    assert all(site in sites and kind in TYPES for site, kind, _ in edits)
    assert len({site for site, _, _ in edits}) == len(edits)
    assert variant == apply(text, edits, center)
    assert all(kind != "substitution" or text[center + site] != new for site, kind, new in edits)
    if len(edits) > 1:
        assert all(candidate != variant for _, candidate in edit_menu(text, alphabet, center, sites, 1))
    b_chart = shared
    if swap is not None:
        x, y = swap
        b_chart = {key: y if g == x else x if g == y else g for key, g in shared.items()}
    encodings = [encrypt(text, a_chart), encrypt(variant, b_chart), encrypt(text, shared)]
    for seq, output, observed, (at, crib) in zip((text, variant, text), encodings, glyphs, known):
        assert no_doubles(output) and output[:len(observed)] == observed
        assert matches(seq, at, crib)
    return sum(map(len, glyphs))
