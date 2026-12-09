"""Applicability of the two-piece forecast rule on supplied right-action keys."""

import random
import re
import string
import unicodedata

import plants
import replay
import run
import screen
from class_xgak import decode, encode, make_key

SOURCE_PATHS = (run.ROOT / "data/reference_texts/kalevala_english_pg5186.txt",
                run.ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt")
CUT = 15


def load_passage(path):
    raw = path.read_text(encoding="utf-8-sig")
    start = re.search(r"(?im)^\*\*\* START OF .*?\*\*\*", raw)
    end = re.search(r"(?im)^\*\*\* END OF .*?\*\*\*", raw)
    assert start is not None and end is not None and start.end() < end.start()
    text = unicodedata.normalize("NFKD", raw[start.end():end.start()].upper())
    return [ord(c) - ord("A") for c in text if c in string.ascii_uppercase]


def inverse(permutation):
    items = [None] * len(permutation)
    for i, j in enumerate(permutation):
        items[j] = i
    return items


def inverse_locations(key, plaintext):
    """Replay with glyph-to-site positions, applying inverse shuffles."""
    resulting = []
    locations = inverse(key["deck"])
    moves = list(map(inverse, key["shuffles"]))
    for symbol in plaintext:
        resulting.append(locations.index(key["read"][symbol]))
        step = moves[key["classes"][symbol]]
        locations = [step[site] for site in locations]
    return resulting


def forecast_count(piece):
    training = set(piece[:-5])
    return sum(value in training for value in piece[-5:])


def verify_piece(reference, other, deck_reference, deck_other):
    mapping = dict(zip(deck_reference, deck_other))
    assert [mapping[g] for g in reference] == list(other)
    train = set(zip(reference[:-5], other[:-5]))
    assert len(train) == len(set(reference[:-5])) == len(set(other[:-5]))
    assert all(mapping[x] == y for x, y in train)
    again = [i for i in range(len(reference) - 5, len(reference)) if reference[i] in reference[:-5]]
    for i in again:
        assert (reference[i], other[i]) in train
    return len(again)


def draw_excerpt(tokens, rng, case):
    lo, hi = len(tokens) // 4, 3 * len(tokens) // 4
    a = lo + ((hi - lo) * case) // 12
    b = lo + ((hi - lo) * (case + 1)) // 12
    start = rng.randint(a, b - 30)
    return start, tokens[start:start + 30]


def sample_case(tokens, language, case):
    rng = random.Random(f"W441|right-action|{language}|{case}")
    excerpt_start, common = draw_excerpt(tokens, rng, case)
    key = make_key(83, [i % 3 for i in range(36)], rng.getrandbits(64))
    first = key["deck"][key["read"][0]]
    labels = list(range(83))
    labels[66], labels[first] = labels[first], labels[66]
    key["deck"] = [labels[g] for g in key["deck"]]
    starts = []
    pieces, entrances, body = [], [], []
    locations = []
    for n in screen.LENGTHS:
        width = rng.randrange(4)
        start = rng.randint(24, n - 30 - width)
        second = start + CUT + width
        before = [0, *(rng.randrange(36) for _ in range(start - 1))]
        gap = [rng.randrange(36) for _ in range(width)]
        tail = [rng.randrange(36) for _ in range(n - start - 30 - width)]
        source = before + common[:CUT] + gap + common[CUT:] + tail
        cipher, trace = encode(key, source, trace=True)
        assert len(cipher) == n and cipher[0] == 66 and plants.no_double(cipher)
        assert inverse_locations(key, source) == cipher and decode(key, cipher) == source
        physical = replay.physical_triangles(plants.pack([82, *cipher]))
        assert [row[-1] for row in physical[1:]] == cipher
        assert physical[0][-1] == 82
        locations.append([physical[at + 1][2] for at in (start, second)])
        starts.append((start, width))
        body.append(bytes(cipher))
        pieces.append([cipher[start:start + CUT], cipher[second:second + 30 - CUT]])
        entrances.append([trace[start], trace[second]])
    predictions = [forecast_count(piece) for piece in pieces[0]]
    incompatible = []
    for panel in range(1, len(pieces)):
        for half in range(2):
            count = verify_piece(pieces[0][half], pieces[panel][half], entrances[0][half], entrances[panel][half])
            assert count == predictions[half] == forecast_count(pieces[panel][half])
        left, right = sum(pieces[0], []), sum(pieces[panel], [])
        if replay.bits_by_label(left) != replay.bits_by_label(right):
            incompatible.append(panel)
    return {"language": language, "case": case, "excerpt_offset": excerpt_start,
            "forecast_counts": predictions, "min_two_each": min(predictions) >= 2,
            "full_opportunity": min(predictions) >= 2 and sum(predictions) >= 5,
            "incompatible_with_one_chart_vs_first": incompatible, "starts": starts,
            "physical_starts": locations, "body_sha256": run.packet_digest(body)}


def evaluate():
    start = run.tick()
    result = []
    for language, path in zip(("EN", "FI"), SOURCE_PATHS):
        tokens = load_passage(path)
        result.extend(sample_case(tokens, language, case) for case in range(12))
    return {"cases": result, "full_opportunity": sum(case["full_opportunity"] for case in result),
            "input_sha256": {str(path.relative_to(run.ROOT)): run.digest(path.read_bytes()) for path in SOURCE_PATHS},
            "runtime": run.elapsed(start)}
