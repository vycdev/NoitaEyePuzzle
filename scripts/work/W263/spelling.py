"""Finite one-letter spelling neighborhood, with an independent edit-site replay."""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from itertools import product
from random import Random
from time import perf_counter

from . import replay, screen


LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
EDIT_TYPES = ("substitute", "insert", "delete")


def variants(words, spacing, alphabet):
    originals = tuple(words)
    yield screen.normalize(originals, spacing), ("unchanged",)
    for word_index, word in enumerate(words):
        before, after = originals[:word_index], originals[word_index + 1:]
        for i, original in enumerate(word):
            prefix, suffix = word[:i], word[i + 1:]
            for letter in alphabet:
                if letter != original:
                    changed = before + (prefix + letter + suffix,) + after
                    yield screen.normalize(changed, spacing), ("substitute", word_index, i, original, letter)
            if len(word) > 1:
                changed = before + (prefix + suffix,) + after
                yield screen.normalize(changed, spacing), ("delete", word_index, i, original, "")
        for i in range(len(word) + 1):
            for letter in alphabet:
                changed = before + (word[:i] + letter + word[i:],) + after
                yield screen.normalize(changed, spacing), ("insert", word_index, i, "", letter)


def index_variants(words, spacing, chart, alphabet=LETTERS):
    catalog = dict(variants(words, spacing, alphabet))
    index = defaultdict(dict)
    for text, edit in catalog.items():
        key = replay.signature(screen.tokens(text, chart))
        index[key][text] = edit
    return index


def independent_tokens(text, chart):
    return replay.decode_text((text,), "compact", chart)


def independent_sites(words, spacing, chart):
    separator = " " if spacing == "spaced" else ""
    text = separator.join(words)
    symbols = independent_tokens(text, chart)
    edits = defaultdict(list)
    begin = 0
    seen = set()
    for word in words:
        end = begin + len(word)
        for operation, stop, delta in [("substitute", end, 0), ("insert", end + 1, 1), ("delete", end, -1)]:
            if operation == "delete" and len(word) < 2:
                continue
            for site in range(begin, stop):
                if (operation, site) in seen:
                    continue
                seen.add((operation, site))
                # Cells at and immediately after an edit can have a new token.
                # For insertion only one original cell (the successor) is omitted.
                safe = [(j, j if j < site else j + delta) for j in range(len(text))
                        if j < site or j > site + (0 if operation == "insert" else 1)]
                expected = tuple(symbols[j] for j, _ in safe)
                pick = tuple(j for _, j in safe)
                edits[len(text) + delta].append((operation, site, expected, pick))
        begin = end + len(separator)
    return text, symbols, edits


def replay_window(recipe, glyphs, chart, alphabet=LETTERS):
    text, symbols, edits = recipe
    found = set()
    if len(symbols) == len(glyphs) and replay.first_inequality(symbols, glyphs) is None:
        found.add(text)
    for kind, i, expected, pick in edits[len(glyphs)]:
        observed = tuple(glyphs[j] for j in pick)
        if replay.first_inequality(expected, observed) is not None:
            continue
        if kind == "substitute":
            choices = (text[:i] + letter + text[i + 1:] for letter in alphabet if letter != text[i])
        elif kind == "insert":
            choices = (text[:i] + letter + text[i:] for letter in alphabet)
        else:
            choices = (text[:i] + text[i + 1:],)
        for candidate in choices:
            if replay.first_inequality(independent_tokens(candidate, chart), glyphs) is None:
                found.add(candidate)
    return found


def exhaustive_toy():
    checked, matches = 0, 0
    for n in range(2, 6):
        for letters in product("AB", repeat=n):
            text = "".join(letters)
            shapes = [(text,)] + [(text[:i], text[i:]) for i in range(1, n)]
            for words, spacing, chart in product(shapes, screen.SPACING, screen.CHARTS):
                primary = index_variants(words, spacing, chart, "AB")
                independent = independent_sites(words, spacing, chart)
                for width in sorted({len(key) for key in primary}):
                    for glyphs in product(range(2), repeat=width):
                        expected = set(primary.get(replay.signature(glyphs), {}))
                        actual = replay_window(independent, glyphs, chart, "AB")
                        if actual != expected:
                            raise ValueError(f"Toy edit replay disagreement on {words}/{spacing}/{chart}/{glyphs}")
                        checked += 1
                        matches += bool(actual)
    return checked, matches


def qualify(lines, indexes, recipes):
    rng = Random(2631803)
    output = []
    for ordinal, (edit, spacing, chart, replicate) in enumerate(product(
            EDIT_TYPES, screen.SPACING, screen.CHARTS, range(2))):
        label = "ABC"[ordinal % 3]
        words = lines[label]
        word = 0 if replicate == 0 else len(words) - 1
        i = 0 if replicate == 0 else len(words[word]) - int(edit != "insert")
        choices = [(text, witness) for text, witness in variants(words, spacing, LETTERS)
                   if witness[:3] == (edit, word, i)]
        candidate, witness = rng.choice(choices)
        symbols = independent_tokens(candidate, chart)
        chart_tokens = tuple(dict.fromkeys(symbols))
        encoder = dict(zip(chart_tokens, rng.sample(range(83), len(chart_tokens))))
        glyphs = tuple(encoder[token] for token in symbols)
        if chart == "tagged":
            negative = glyphs[:1] + glyphs[:1] + glyphs[2:]
        else:
            negative = tuple(rng.sample(range(83), len(glyphs)))
        key = label, spacing, chart
        positive_fit = set(indexes[key].get(replay.signature(glyphs), {}))
        positive_replay = replay_window(recipes[key], glyphs, chart)
        if (candidate not in positive_fit or positive_fit != positive_replay
                or replay.signature(negative) in indexes[key]
                or replay_window(recipes[key], negative, chart)):
            raise RuntimeError(f"Spelling qualification failed for {key}/{witness}")
        output.append({"case": key, "edit": witness, "source": candidate, "positive": glyphs, "negative": negative,
                       "chart": [[*symbol, glyph] for symbol, glyph in encoder.items()],
                       "legal_variants_for_positive": len(positive_fit)})
    return output


def encrypt_witness(text, chart, glyphs):
    source = screen.tokens(text, chart)
    mapping = dict(zip(source, glyphs))
    if len(set(mapping.values())) != len(mapping) or tuple(mapping[token] for token in source) != tuple(glyphs):
        raise ValueError("Edited candidate failed exact re-encryption")
    return [[*token, glyph] for token, glyph in mapping.items()]


def main():
    start = perf_counter()
    lines = screen.load_lines()
    cells = tuple(product(lines, screen.SPACING, screen.CHARTS))
    indexes = {key: index_variants(lines[key[0]], *key[1:]) for key in cells}
    recipes = {key: independent_sites(lines[key[0]], *key[1:]) for key in cells}
    toy_count, toy_hits = exhaustive_toy()
    controls = qualify(lines, indexes, recipes)

    physical, _ = replay.physical_bodies()
    raw = screen.load_csv()
    csv = {label: raw[key][1:] for label, key in replay.PANELS.items()}
    counts = {chart: Counter() for chart in screen.CHARTS}
    catalogue = {}
    found = []
    for key in cells:
        label, spacing, chart = key
        index, recipe = indexes[key], recipes[key]
        variants_by_width = Counter()
        for fingerprint, spellings in index.items():
            variants_by_width[len(fingerprint)] += len(spellings)
        catalogue["/".join(key)] = {"spellings_by_length": variants_by_width,
                                    "equality_patterns": len(index)}
        for panel, width in product(physical, sorted(variants_by_width)):
            for begin in range(len(physical[panel]) - width + 1):
                eye_span = physical[panel][begin:begin + width]
                witnesses = index.get(replay.signature(eye_span), {})
                replayed = replay_window(recipe, csv[panel][begin:begin + width], chart)
                if replayed != witnesses.keys():
                    raise ValueError(f"Eye edit replay disagreement on {key}/{panel}/{begin}/{width}")
                counts[chart]["windows"] += 1
                counts[chart]["spelling_comparisons"] += variants_by_width[width]
                counts[chart]["fits"] += len(witnesses)
                for candidate, edit in witnesses.items():
                    found.append({"case": key, "panel": panel, "body_start": begin, "width": width,
                                  "text": candidate, "edit": edit, "glyphs": eye_span,
                                  "chart": encrypt_witness(candidate, chart, eye_span)})
    report = {"toy_comparisons": toy_count, "toy_compatible": toy_hits, "supplied_controls": controls,
              "catalogue": catalogue, "eye_counts": counts, "eye_fits": found,
              "wall_seconds": perf_counter() - start}
    screen.write_json("SPELLING.json", report)
    print(json.dumps({key: value for key, value in report.items() if key != "supplied_controls"}, indent=2))


if __name__ == "__main__":
    main()
