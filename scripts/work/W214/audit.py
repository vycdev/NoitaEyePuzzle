"""Independent parsing, chart-first enumeration, and observed-coordinate replay."""

import itertools
import math
import unicodedata
from collections import Counter
from functools import lru_cache

from core import ALPHABET, MOD, PALETTES, SOURCES, no_doubles, rng_for


def roman_number(token):
    value = {"I": 1, "V": 5, "X": 10, "L": 50}
    digits = [value[c] for c in token]
    return sum(-v if n + 1 < len(digits) and v < digits[n+1] else v
               for n, v in enumerate(digits))


def audit_books():
    books = {}
    for language, path in SOURCES.items():
        chunks = []
        skip_subtitle = False
        for line in path.read_bytes().decode("utf-8-sig").splitlines():
            stripped = line.strip()
            if language == "EN":
                if chunks and stripped == "EPILOGUE":
                    break
                if line.startswith("RUNE ") and line.endswith("."):
                    number = roman_number(line.removeprefix("RUNE ").removesuffix("."))
                    assert number == len(chunks) + 1
                    chunks.append([])
                    skip_subtitle = True
                    continue
            else:
                if line.startswith("*** END OF THE PROJECT GUTENBERG"):
                    break
                parts = stripped.split()
                if (len(parts) == 2 and parts[0].isalpha() and parts[1] == "runo"
                        and len(line) - len(line.lstrip()) in (2, 4)):
                    chunks.append([])
                    continue
            if not chunks or not stripped:
                continue
            if skip_subtitle:
                skip_subtitle = False
                continue
            chunks[-1].append(stripped)
        assert len(chunks) == 50
        palette = PALETTES[language] - {29}
        books[language] = {}
        for number, lines in enumerate(chunks, 1):
            output = bytearray()
            pending_space = False
            for char in unicodedata.normalize("NFC", " ".join(lines)).upper():
                rank = ALPHABET.find(char)
                if rank in palette:
                    if pending_space and output:
                        output.append(29)
                    output.append(rank)
                    pending_space = False
                else:
                    pending_space = True
            books[language][number] = bytes(output)
    return books


def audit_models(books, numbers, expected):
    trained = {}
    for language in PALETTES:
        counts = Counter()
        for n in numbers:
            body = books[language][n]
            for t in range(2, len(body)):
                counts[tuple(body[t-2:t+1])] += 1
        assert counts == {(x, y, z): count for x, y, z, count in expected[language]}
        contexts = Counter()
        for triple in counts:
            contexts[triple[:2]] += counts[triple]
        trained[language] = counts, contexts
    return trained


def triples(body):
    return Counter(tuple(body[t-2:t+1]) for t in range(2, len(body)))


def audit_score(text, language, model):
    counts, contexts = model
    observed = Counter()
    for body in text:
        observed.update(triples(body))
    size = len(PALETTES[language])
    total = math.fsum(
        n * math.log((counts[triple] + 1) / (contexts[triple[:2]] + size))
        for triple, n in sorted(observed.items())
    )
    return round(total / sum(observed.values()), 12)


def forward_y(text, key):
    i, j, u, v, a, b = key
    result = []
    for t, p in enumerate(text):
        y = a * p + b
        if t >= i:
            y += u * (result[t-i] - b)
        if t >= j:
            y += v * (result[t-j] - b)
        result.append(y % MOD)
    return result


def direct_inverse(c, i, j, u, v, palette):
    text = []
    for t in range(len(c)):
        p = c[t]
        if t >= i:
            p -= u * c[t-i]
        if t >= j:
            p -= v * c[t-j]
        p %= MOD
        if p not in palette:
            return None
        text.append(p)
    return text


@lru_cache(maxsize=1)
def charts():
    tables = []
    outside_field = bytes(range(MOD, 256))
    for a in range(1, MOD):
        scale = pow(a, MOD - 2, MOD)
        for b in range(MOD):
            chart = bytes((cipher - b) * scale % MOD for cipher in range(MOD))
            tables.append((a, b, chart + outside_field))
    return tuple(tables)


def chart_candidates(packet, models):
    encoded = tuple(bytes(body) for body in packet)
    starts = set(body[0] for body in encoded)
    candidates = []
    big, small = PALETTES["FI"], PALETTES["EN"]
    for a, b, chart in charts():
        if any(chart[glyph] not in big for glyph in starts):
            continue
        uncharted = tuple(body.translate(chart) for body in encoded)
        for i in range(1, 8):
            if any(any(p not in big for p in body[:i]) for body in uncharted):
                break
            for j in range(i + 1, 9):
                for u, v in itertools.product((-2, -1, 1, 2), repeat=2):
                    text = []
                    for body in uncharted:
                        p = direct_inverse(body, i, j, u, v, big)
                        if p is None:
                            break
                        text.append(p)
                    else:
                        key = [i, j, u, v, a, b]
                        assert all(forward_y(p, key) == list(y) for p, y in zip(text, packet))
                        for language in ("EN", "FI"):
                            if language == "EN" and any(set(p) - small for p in text):
                                continue
                            candidates.append({"language": language, "key": key, "text": text,
                                               "score": audit_score(text, language, models[language])})
    return sorted(candidates, key=lambda row: (-row["score"], row["key"], row["language"]))


def tail_census(packet):
    counts = dict.fromkeys(PALETTES, 0)
    for i, j in itertools.combinations(range(1, 9), 2):
        for u, v in itertools.product((-2, -1, 1, 2), repeat=2):
            support = set()
            for body in packet:
                for t in range(j, len(body)):
                    support.add((body[t] - (u * body[t-i] + v * body[t-j])) % MOD)
                    if len(support) > 30:
                        break
                if len(support) > 30:
                    break
            for language in PALETTES:
                counts[language] += len(support) <= len(PALETTES[language])
    return counts


def audit_result(packet, models, result, cutoff, check_tail=True):
    assert result["status"] == "complete", "Capped search has no complete independent census"
    expected = chart_candidates(packet, models)
    assert len(expected) == len(result["candidates"]), "Different number of legal key/language cells"
    for reference, observed in zip(expected, result["candidates"]):
        for field in ("key", "text", "language"):
            assert reference[field] == observed[field], f"Census/ranking discrepancy at {field}"
        assert abs(reference["score"] - observed["score"]) <= 1e-12
    assert result["offered"] == bool(expected and expected[0]["score"] >= cutoff)
    if check_tail:
        assert tail_census(packet) == result["tail_survivors"]
    return len(expected)


def paired_null_checks(source, null, directed):
    assert len(source) == len(null)
    identity_bodies = changed = 0
    for body, alternative in zip(source, null):
        assert len(body) == len(alternative) and no_doubles(alternative)
        assert body[0] == alternative[0] and body[-1] == alternative[-1]
        assert Counter(body) == Counter(alternative)
        if directed:
            edges = lambda path: Counter((path[t-1], path[t]) for t in range(1, len(path)))
            assert edges(body) == edges(alternative)
        distance = sum(x != y for x, y in zip(body, alternative))
        identity_bodies += distance == 0
        changed += distance
    return {"unchanged_bodies": identity_bodies, "changed_cells": changed}


def exact_trails(body):
    counts = Counter(zip(body, body[1:]))
    neighbors = set(body)
    paths = set()

    def visit(path):
        if len(path) == len(body):
            if path[-1] == body[-1]:
                paths.add(tuple(path))
            return
        for neighbor in sorted(neighbors):
            edge = path[-1], neighbor
            if counts[edge]:
                counts[edge] -= 1
                visit([*path, neighbor])
                counts[edge] += 1

    visit([body[0]])
    return paths


def euler_preflight(sampler_class, tree_enumeration):
    source_strings = ("ABACABCB", "ABACBCA", "ABCACBA", "AABAAB", "ABCD")
    rng = rng_for("development", "tiny-euler")
    output = []
    for letters in source_strings:
        body = [ord(c) - ord("A") for c in letters]
        exact = exact_trails(body)
        trees, weights = tree_enumeration(body)
        assert set(weights) == exact and len(set(weights.values())) == 1
        sampler = sampler_class(body)
        observed = Counter(tuple(sampler.draw(rng)) for _ in range(4096))
        assert set(observed) == exact
        tv = sum(abs(observed[path]/4096 - 1/len(exact)) for path in exact) / 2
        assert tv <= 0.08
        output.append({"trails": len(exact), "trees": trees, "total_variation": tv})
    return output
