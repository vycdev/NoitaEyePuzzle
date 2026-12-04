"""Independent forward-polynomial inverse and physical witness audit."""

import itertools
import math
from collections import Counter
from functools import lru_cache

from spec import KEYS, LENGTHS, MOD, PALETTES, PREFIX, TERMS, hamming

MAX_BODY = max(LENGTHS)
BINOMIAL = tuple(
    tuple(math.comb(n - j, j) * (-1) ** (n - j) for j in range(n // 2 + 1))
    for n in range(MAX_BODY + 1)
)


def forward(body, key, modulus=MOD):
    a, b = key
    return [(x + a * y + b * z) % modulus
            for x, y, z in zip(body, [0, *body], [0, 0, *body])]


def powers(value, modulus):
    return [pow(value, i, modulus) for i in range(MAX_BODY + 1)]


@lru_cache(maxsize=3)
def residues(modulus):
    return tuple(powers(i, modulus) for i in range(modulus))


def impulse(key, length, modulus=MOD):
    """Coefficients of (1 + a z + b z²)^(-1) by the binomial series."""
    a, b = key
    a_powers, b_powers = (residues(modulus)[value] for value in (a, b))
    return [
        sum(weight * a_powers[n - 2 * j] * b_powers[j]
            for j, weight in enumerate(BINOMIAL[n])) % modulus
        for n in range(length)
    ]


def convolution(cipher, weights, modulus=MOD):
    return [
        sum(value * weight for value, weight in zip(cipher[t::-1], weights)) % modulus
        for t in range(len(cipher))
    ]


@lru_cache(maxsize=len(KEYS))
def head_weights(key):
    return impulse(key, PREFIX)


def independent_census(ciphers):
    """Check all keys by convolution on one prefix, then every full body."""
    assert tuple(map(len, ciphers)) == LENGTHS
    results = {language: {} for language in PALETTES}
    largest = PALETTES["FI"]
    head = ciphers[0][:PREFIX]
    for key in KEYS:
        weights = head_weights(key)
        for t in range(PREFIX):
            rank = sum(value * weight for value, weight in zip(head[t::-1], weights)) % MOD
            if rank not in largest:
                break
        else:
            weights = impulse(key, MAX_BODY)
            bodies = []
            for cipher in ciphers:
                plain = convolution(cipher, weights)
                if any(rank not in largest for rank in plain):
                    break
                bodies.append(plain)
            else:
                for language, palette in PALETTES.items():
                    if all(rank in palette for body in bodies for rank in body):
                        results[language][key] = bodies
    return results


def check_scores(census, counts, cutoffs, offer):
    expected = []
    for row in census:
        language = row["language"]
        triples = Counter({(a, b, c): n for a, b, c, n in counts[language]})
        bins = Counter()
        for (a, b, _), n in triples.items():
            bins[a, b] += n
        size = len(PALETTES[language])
        terms = [
            math.log((1 + triples[body[t - 2], body[t - 1], body[t]])
                     / (size + bins[body[t - 2], body[t - 1]]))
            for body in row["text"] for t in range(2, len(body))
        ]
        assert len(terms) == TERMS
        assert math.fsum(terms) / len(terms) == row["score"]
        if cutoffs[language] is None or row["score"] >= cutoffs[language]:
            expected.append(row)
    expected.sort(key=lambda row: (-row["score"], *row["key"], row["language"]))
    assert offer == (expected[0] if expected else None)


def check_solved(ciphers, solved, counts, cutoffs):
    assert solved["status"] == "complete"
    verified = independent_census(ciphers)
    for language, actual in verified.items():
        claimed = {tuple(row["key"]): row["text"] for row in solved["census"]
                   if row["language"] == language}
        assert actual == claimed
        assert all([forward(body, key) for body in plain] == ciphers
                   for key, plain in actual.items())
    check_scores(solved["census"], counts, cutoffs, solved["offer"])
    return verified


def check_source(plant, books, used):
    language = plant["language"]
    key = plant["key"]
    assert key[0] in range(1, MOD) and key[1] in range(1, MOD)
    assert tuple(map(len, plant["text"])) == LENGTHS
    for (rune, start, end), plain, cipher in zip(plant["windows"], plant["text"], plant["cipher"]):
        assert rune in plant["runes"] and 0 <= start < end <= len(books[language][rune])
        assert all(rune != r or end <= lo or start >= hi for r, lo, hi in used[language])
        used[language].append((rune, start, end))
        assert list(books[language][rune][start:end]) == plain
        assert set(plain) <= PALETTES[language]
        assert cipher == forward(plain, key)


def edge_counts(body):
    return Counter((body[t - 1], body[t]) for t in range(1, len(body)))


def check_null(plant, trial, kind):
    assert hamming(plant, trial) > 0
    for source, null in zip(plant, trial):
        assert source[:PREFIX] == null[:PREFIX]
        assert Counter(source) == Counter(null)
        source_edges, null_edges = edge_counts(source), edge_counts(null)
        assert sum(count for (a, b), count in source_edges.items() if a == b) == sum(
            count for (a, b), count in null_edges.items() if a == b
        )
        if kind == "euler":
            assert (source[PREFIX], source[-1]) == (null[PREFIX], null[-1])
            assert source_edges == null_edges
    return hamming(plant, trial)


def exhaust_small_fields():
    from samples import encrypt
    from selector import decode, legal

    receipts = []
    for q in (3, 5):
        keys = tuple(itertools.product(range(1, q), repeat=2))
        words = [word for n in range(6) for word in itertools.product(range(q), repeat=n)]
        for key in keys:
            weights = impulse(key, 5, q)
            for word in words:
                cipher = encrypt(word, key, q)
                assert forward(word, key, q) == cipher
                assert decode(cipher, key, modulus=q) == list(word)
                plain = convolution(word, weights, q)
                assert forward(plain, key, q) == list(word)
                assert decode(word, key, modulus=q) == plain

        palette = set(range(q - 1))
        expected = {}
        for plaintext in itertools.product(palette, repeat=5):
            first, second = plaintext[:3], plaintext[3:]
            for key in keys:
                cipher = (tuple(forward(first, key, q)), tuple(forward(second, key, q)))
                expected.setdefault(cipher, {})[key] = [list(first), list(second)]
        ambiguous = 0
        for ciphertext in itertools.product(range(q), repeat=5):
            bodies = (ciphertext[:3], ciphertext[3:])
            verified = expected.get(bodies, {})
            assert legal(bodies, palette, keys, q) == verified
            distinct = {tuple(tuple(body) for body in row) for row in verified.values()}
            ambiguous += len(distinct) > 1
        receipts.append({
            "field": q, "words_times_keys_each_direction": len(words) * len(keys),
            "complete_two_body_censuses": q ** 5, "distinct_text_ambiguities": ambiguous,
        })
    return receipts
