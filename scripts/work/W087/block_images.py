"""Enumerate the two four-card parity images over F101."""

from collections import Counter
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
from time import perf_counter


RESULTS = Path(__file__).resolve().parents[3] / "results/work/W087"
IDENTITY = (0, 1, 2, 3)


def parity(deck):
    # Inversion parity, as in scripts/linear_deck_range.py.
    return sum(
        deck[i] > deck[j]
        for j in range(len(deck))
        for i in range(j)
    ) % 2


def dot(coefficients, deck, prime):
    return sum(a * q for a, q in zip(coefficients, deck)) % prime


def parity_by_cycles(deck):
    unseen = set(range(len(deck)))
    cycles = 0
    while unseen:
        slot = min(unseen)
        cycles += 1
        while slot in unseen:
            unseen.remove(slot)
            slot = deck[slot]
    return (len(deck) - cycles) % 2


def generated_even():
    # The adjacent 3-cycles (0 1 2) and (1 2 3) generate A4.
    even = {IDENTITY}
    pending = [IDENTITY]
    while pending:
        a, b, c, d = pending.pop()
        for neighbor in ((b, c, a, d), (a, c, d, b)):
            if neighbor not in even:
                even.add(neighbor)
                pending.append(neighbor)
    return even


def inverted_groups():
    groups = ([], [])
    for deck in permutations(IDENTITY):
        groups[parity(deck)].append(deck)
    return groups


def literal_image(coefficients, decks, prime):
    return {dot(coefficients, deck, prime) for deck in decks}


def normalized_image(x, y, decks, prime):
    return {(b + x * c + y * d) % prime for _, b, c, d in decks}


def write_receipt(filename, receipt):
    (RESULTS / filename).write_text(json.dumps(receipt, indent=2) + "\n")


def main():
    start = perf_counter()
    prime = 101
    even, odd = inverted_groups()
    generated = generated_even()
    assert len(even) == len(odd) == len(generated) == 12
    assert set(even) == generated
    assert set(odd) == {(a, b, d, c) for a, b, c, d in generated}
    assert all(parity_by_cycles(deck) == parity(deck) for deck in even + odd)

    histograms = (Counter(), Counter())
    first_by_size = ({}, {})
    digest = sha256()
    checked = 0
    for x in range(2, prime):
        for y in range(2, prime):
            if x == y:
                continue
            if perf_counter() - start > 120:
                raise TimeoutError("UNKNOWN: block image budget exceeded")
            coefficients = (0, 1, x, y)
            images = tuple(literal_image(coefficients, group, prime) for group in (even, odd))
            replay = (
                normalized_image(x, y, generated, prime),
                normalized_image(y, x, generated, prime),
            )
            assert images == replay

            # Nonidentity affine transform of the coefficients, plus a card block shift.
            offset = (3 * x + 7 * y) % prime
            scale = (x + 2 * y) % (prime - 1) + 1
            base = 4 * ((x + y) % 20)
            raw = tuple((offset + scale * a) % prime for a in coefficients)
            recovered = tuple((a - raw[0]) * pow(raw[1] - raw[0], -1, prime) % prime for a in raw)
            assert recovered == coefficients
            shift = 6 * offset + base * sum(raw)
            for sign, (group, image) in enumerate(zip((even, odd), images)):
                translated = {
                    dot(raw, tuple(q + base for q in deck), prime)
                    for deck in group
                }
                assert translated == {(scale * value + shift) % prime for value in image}
                histograms[sign][len(image)] += 1
                first_by_size[sign].setdefault(
                    len(image), {"coefficients": coefficients, "image": sorted(image)}
                )
            digest.update(bytes((x, y, len(images[0]), *sorted(images[0]),
                                 len(images[1]), *sorted(images[1]))))
            checked += 1

    assert checked == 99 * 98
    assert histograms[0] == histograms[1]
    even_minimum = min(histograms[0])
    odd_minimum = min(histograms[1])
    constant_image = literal_image((0, 0, 0, 0), even, prime)
    small_field_image = literal_image(IDENTITY, even, 5)
    assert constant_image == {0}
    assert 0 < len(small_field_image) < 6
    receipt = {
        "field": prime,
        "quadruples": checked,
        "permutations_each_parity": len(even),
        "even_permutations": even,
        "odd_permutations": odd,
        "generators": [[0, 1, 2], [1, 2, 3]],
        "direct_and_independent_image_checks": 2 * checked,
        "affine_image_checks": 2 * checked,
        "image_digest_sha256": digest.hexdigest(),
        "image_size_histograms": [dict(sorted(hist.items())) for hist in histograms],
        "minimum_witnesses": [first_by_size[0][even_minimum], first_by_size[1][odd_minimum]],
        "threshold_controls": {
            "constant_over_F101": sorted(constant_image),
            "distinct_over_F5": sorted(small_field_image),
        },
        "all_even_images_at_least_six": even_minimum >= 6,
        "published_support_count": 83,
        "eye_corpus_accessed": False,
        "runtime_seconds": round(perf_counter() - start, 6),
    }
    write_receipt("block_images.json", receipt)
    print(json.dumps({key: receipt[key] for key in (
        "quadruples", "image_size_histograms", "minimum_witnesses",
        "all_even_images_at_least_six", "runtime_seconds",
    )}))


if __name__ == "__main__":
    main()
