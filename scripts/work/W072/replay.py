"""Independent word accumulation and direct homophonic witnesses for W072."""

import unicodedata
from collections import Counter, defaultdict
from itertools import groupby

ALPHABET = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ")
RUNE_SYMBOLS = frozenset("IVXL")


def words(line):
    return [
        "".join(run)
        for is_letter, run in groupby(line, key=ALPHABET.__contains__)
        if is_letter
    ]


def audit_book(language, path, widths):
    """Grow windows whole word by whole word, independently of letter offsets."""
    text = path.read_text(encoding="utf-8-sig")
    before_end = text.split("*** END OF THE PROJECT GUTENBERG EBOOK ", 1)[0]
    start_marker_tail = before_end.split("*** START OF THE PROJECT GUTENBERG EBOOK ", 1)[1].splitlines()[0]
    body = unicodedata.normalize("NFC", unicodedata.normalize("NFC", text).upper())
    lines = body.splitlines()
    rounded_marker = "*** START OF THE PROJECT GUTENBERG EBOOK " + start_marker_tail.upper()
    start = lines.index(rounded_marker) + 1

    flat = []
    boundaries = {}
    rune = 0
    in_epilogue = False
    skip_title = False
    for line_index in range(start, len(lines)):
        line = lines[line_index].rstrip()
        if line.startswith("*** END OF THE PROJECT GUTENBERG EBOOK "):
            break
        tokens = words(line)
        if language == "EN":
            heading = (
                len(tokens) == 2 and tokens[0] == "RUNE" and line.endswith(".")
                and set(tokens[1]) <= RUNE_SYMBOLS and line.startswith("RUNE ")
            )
        else:
            heading = (
                len(tokens) == 2 and tokens[1] == "RUNO"
                and line.lstrip(" ") == " ".join(tokens)
                and len(line) - len(line.lstrip(" ")) in (2, 4)
            )
        if heading:
            rune += 1
            skip_title = language == "EN"
        elif language == "EN" and line == "EPILOGUE":
            in_epilogue = True
        elif tokens and skip_title:
            skip_title = False
        elif tokens and rune >= 26 and not in_epilogue:
            boundaries[len(flat)] = rune, line_index + 1
        flat.extend((word, rune, in_epilogue) for word in tokens)
    assert rune == 50

    windows = {width: Counter() for width in widths}
    sources = {width: [] for width in widths}
    max_width = max(widths)
    for begin in range(len(flat)):
        candidate = ""
        for stop in range(begin, len(flat)):
            word, last_rune, past_runes = flat[stop]
            candidate += word
            length = len(candidate)
            if length > max_width:
                break
            if length in windows:
                windows[length][candidate] += 1
                if begin in boundaries and not past_runes and boundaries[begin][0] == last_rune:
                    sources[length].append((*boundaries[begin], candidate))
    return {"windows": windows, "sources": sources}


def reverse_capacity(text, cipher):
    """Count distinct glyphs assigned to each letter by a literal walk."""
    letter_to_glyphs = defaultdict(set)
    glyph_to_letter = {}
    for letter, glyph in zip(text, cipher):
        if glyph_to_letter.setdefault(glyph, letter) != letter:
            return False
        letter_to_glyphs[letter].add(glyph)
        if len(letter_to_glyphs[letter]) > 3:
            return False
    return True


def direct_matches(windows, cipher):
    """Use a repeated-position guard, then replay each survivor left to right."""
    repeats = [(cipher.index(label), pos) for pos, label in enumerate(cipher) if cipher.index(label) < pos]
    return {
        text: placements
        for text, placements in windows.items()
        if all(text[a] == text[b] for a, b in repeats) and reverse_capacity(text, cipher)
    }


def replay_plant(rng, text, width, alphabet, cap):
    glyph_pools = {
        letter: tuple(range(3 * i, 3 * i + 3)) for i, letter in enumerate(alphabet)
    }
    outcomes = Counter()
    for attempt in range(1, cap + 1):
        symbols = tuple(rng.choice(glyph_pools[letter]) for letter in text)
        if any(symbols[i] == symbols[i - 1] for i in range(1, len(symbols))):
            outcomes["adjacent_double"] += 1
            continue
        if len(Counter(symbols)) != width - 2:
            outcomes["wrong_richness"] += 1
            continue
        outcomes["accepted"] += 1
        return symbols, attempt, outcomes
    return None, cap, outcomes


def replay_shuffle(rng, cipher, cap):
    for attempt in range(1, cap + 1):
        labels = list(cipher)
        for last in range(len(labels) - 1, 0, -1):
            position = rng.randrange(last + 1)
            labels[last], labels[position] = labels[position], labels[last]
        if not any(labels[i - 1] == labels[i] for i in range(1, len(labels))):
            return tuple(labels), attempt
    raise RuntimeError("Independent null rejection cap reached")


def legal_witness(text, cipher, alphabet):
    if len(text) != len(cipher):
        return False
    tags = [symbol % 3 for symbol in cipher]
    decoded = "".join(alphabet[symbol // 3] for symbol in cipher)
    restored = tuple(3 * alphabet.index(letter) + tag for letter, tag in zip(text, tags))
    return decoded == text and restored == cipher and reverse_capacity(text, cipher)
