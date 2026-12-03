"""Independently replay corpus boundaries, bodies and chart-free matches."""

import unicodedata
from collections import deque

from model import OVERLAP, Placement, WIDTH, WINDOWS
from replay import words

RESIDUE = {
    **dict.fromkeys("ADGJMPSVYÄ", 0),
    **dict.fromkeys("BEHKNQTWZÖ", 1),
    **dict.fromkeys("CFILORUXÅ", 2),
}


def audit_menu(language, path):
    """Read each verse as words, growing every candidate forward from its start."""
    text = path.read_text(encoding="utf-8-sig")
    text = unicodedata.normalize("NFC", unicodedata.normalize("NFC", text).upper())
    runes = []
    inside = skip_title = False
    for line_no, line in enumerate(text.splitlines(), 1):
        if line.startswith("*** START OF THE PROJECT GUTENBERG EBOOK "):
            inside = True
            continue
        if not inside:
            continue
        if line.startswith("*** END OF THE PROJECT GUTENBERG EBOOK "):
            break
        raw = line.rstrip()
        tokens = words(raw)
        if language == "EN":
            if raw == "EPILOGUE":
                break
            heading = (len(tokens) == 2 and raw == f"RUNE {tokens[1]}."
                       and set(tokens[1]) <= set("IVXL"))
        else:
            leading = len(raw) - len(raw.lstrip(" "))
            heading = (leading in (2, 4) and len(tokens) == 2
                       and raw[leading:] == f"{tokens[0]} RUNO")
        if heading:
            runes.append([])
            skip_title = language == "EN"
        elif tokens and runes:
            if skip_title:
                skip_title = False
                continue
            runes[-1].extend((line_no, index, token) for index, token in enumerate(tokens))

    assert len(runes) == 50
    menu = []
    alphabet = set()
    for rune, entries in enumerate(runes, 1):
        offset = 0
        for first, (line, word_index, word) in enumerate(entries):
            alphabet.update(word)
            pieces = []
            remaining = WIDTH
            end = first
            while remaining > 0 and end < len(entries):
                piece = entries[end][2][:remaining]
                pieces.append(piece)
                remaining -= len(piece)
                end += 1
            if remaining == 0:
                menu.append(Placement(rune, line, word_index, offset, "".join(pieces)))
            offset += len(word)
    return menu, alphabet


def direct_types(source):
    history = deque((0, 0), maxlen=2)
    types = []
    for letter in source:
        types.append((letter, (history[-1] - history[0]) % 3))
        history.append(RESIDUE[letter])
    return tuple(types)


def audit_body(source, glyphs, chart, random_tags):
    inverse = {label: item for item, label in chart.items()}
    assert len(inverse) == len(chart)
    decoded = tuple(inverse[glyph] for glyph in glyphs)
    assert "".join(letter for letter, _ in decoded) == source
    expected = direct_types(source) if random_tags is None else tuple(zip(source, random_tags))
    assert decoded == expected
    assert tuple(chart[item] for item in expected) == glyphs


def induced_bijection(source, cipher):
    forward = {}
    reverse = {}
    for a, b in zip(source, cipher):
        if forward.setdefault(a, b) != b or reverse.setdefault(b, a) != a:
            return None
    return forward


def audit_overlap(windows, types):
    left, right = (window[span] for window, span in zip(windows, OVERLAP))
    direct = induced_bijection(left, right) is not None
    a, b = (window[span] for window, span in zip(types, OVERLAP))
    assert direct == (induced_bijection(a, b) is not None)
    assert direct == all(
        (left[i] == left[j]) == (right[i] == right[j])
        for j in range(len(left)) for i in range(j)
    )
    return direct


def brute_scan(strings, glyphs):
    """Test full source-to-glyph bijections with no canonical pattern table."""
    left = set()
    right = set()
    for source in strings:
        types = direct_types(source)
        if induced_bijection(types[WINDOWS[0]], glyphs[0]) is not None:
            left.add(source)
        if induced_bijection(types[WINDOWS[1]], glyphs[1]) is not None:
            right.add(source)
    return (left, right), left & right
