"""KONTI literal-marker plants and paired block-transplant decoys."""

from collections import Counter
from itertools import combinations
from random import Random
import re
import unicodedata

from screen import CAP, LENGTHS, ROOT, TRAIN, grade, no_doubles, score_packet

CORPUS = ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt"
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
COUNTS = (2, 1, 2, 2, 2, 2, 2, 1, 1)
PLANTS = 16
SEED = 14220261203
DECOY_SEED = 14220261204
BODY_WORDS = 128
BACKGROUND_WORDS = 64
MARKER = "KONTI"


def verse_words():
    text = CORPUS.read_text(encoding="utf-8-sig")
    first = re.search(r"(?m)^\s*Ensimmäinen runo\s*$", text)
    assert first
    text = text[first.end():].split("*** END OF", 1)[0]
    text = re.sub(r"(?m)^ +[^\n]+ runo *$", "", text)
    text = unicodedata.normalize("NFC", text).upper().replace("’", "'")
    words = re.findall(r"[A-ZÅÄÖ]+(?:'[A-ZÅÄÖ]+)*", text)
    return tuple(word.replace("'", "") for word in words)


def chart_for(rng):
    slots = list(range(83))
    rng.shuffle(slots)
    heads, tails = tuple(slots[:2]), tuple(slots[2:5])
    chart = {letter: tuple(slots[5 + 2 * i:7 + 2 * i]) for i, letter in enumerate(ALPHABET)}
    return chart, heads, tails


def choose_layout(available_words, count, windows, rng):
    eligible = [(a, b, available_words[b - a - 2]) for a, b in windows
                if b - a - 2 in available_words]
    if count == 1:
        return (rng.choice(eligible),)
    layouts = [(x, y) for x, y in combinations(eligible, 2)
               if x[1] + 3 <= y[0] and len(x[2]) != len(y[2])]
    return rng.choice(layouts)


def render(values, chart, opener=()):
    encoded = list(opener)
    for value in values[len(opener):]:
        if isinstance(value, int):
            encoded.append(value)
        else:
            base, alias = chart[value]
            encoded.append(alias if encoded and encoded[-1] == base else base)
    assert no_doubles(encoded)
    return tuple(encoded)


def generate_packet(words, packet_id, windows, rng, marker_counts=COUNTS, chart_maker=chart_for):
    chart, head, tail = chart_maker(rng)
    planted = []
    records = []
    for i, (n, count, allowed) in enumerate(zip(LENGTHS, marker_counts, windows[3])):
        start = (packet_id * len(LENGTHS) + i) * BODY_WORDS
        block = words[start:start + BODY_WORDS]
        assert len(block) == BODY_WORDS
        letters = list("".join(block[:BACKGROUND_WORDS])[:n])
        assert len(letters) == n
        first = {}
        for word in block[BACKGROUND_WORDS:]:
            first.setdefault(len(word), word)
        available = {m: first[m] for m in range(4, 10) if m in first}
        layout = choose_layout(available, count, allowed, rng) if count else ()
        for a, b, word in layout:
            exchange = [*head, *word[2:], *word[:2], *tail]
            assert a + len(exchange) == b + 3
            letters[a:b + 3] = exchange
        opener = planted[0][:24] if planted else ()
        planted.append(render(letters, chart, opener))
        records.append(layout)
    return tuple(planted), tuple(records), (head, tail), chart


def intervals_overlap(a, width, b, other_width):
    return a < b + other_width and b < a + width


def decoy_packet(planted, records, marker, masks, rng):
    head, tail = marker
    values = []
    choices = []
    for body, layout, mask in zip(planted, records, masks):
        heads = [a for a, _, _ in layout]
        old_tails = [b for _, b, _ in layout]
        eligible = [
            d for d in range(24, len(body) - 2)
            if mask.isdisjoint(range(d, d + 3))
            and all(not intervals_overlap(d, 3, a, 2) and not 3 <= d - a <= 12 for a in heads)
            and all(not intervals_overlap(d, 3, b, 3) for b in old_tails)
        ]
        for attempt in range(1, CAP + 1):
            destinations = [rng.choice(eligible) for _ in old_tails]
            if any(intervals_overlap(x, 3, y, 3) for x, y in combinations(destinations, 2)):
                continue
            decoy = list(body)
            for b, d in zip(old_tails, destinations):
                decoy[b:b + 3], decoy[d:d + 3] = body[d:d + 3], body[b:b + 3]
            if no_doubles(decoy):
                break
        else:
            raise RuntimeError(f"No valid decoy in {CAP} attempts")
        assert Counter(decoy) == Counter(body) and len(decoy) == len(body)
        assert all(decoy[cell] == body[cell] for cell in mask)
        assert all(tuple(decoy[a:a + 2]) == head for a in heads)
        assert all(tuple(decoy[d:d + 3]) == tail for d in destinations)
        values.append(tuple(decoy))
        choices.append({"destinations": destinations, "attempts": attempt,
                        "eligible_destinations": len(eligible)})
    return tuple(values), choices


def true_call(result, records, marker):
    head, tail = marker
    for width, arm in result.items():
        found = arm["key"]
        if found[0] != head:
            continue
        shifts = [d for d in range(4 - width) if found[1] == tail[d:d + width]]
        if not shifts:
            continue
        shift = shifts[0]
        truth = tuple(tuple((a, b + shift) for a, b, _ in layout)
                      for layout in records[TRAIN:])
        observed = tuple(tuple(hit for hit in actual if hit in planted)
                         for actual, planted in zip(arm["hits"][TRAIN:], truth))
        if grade(observed, width)[0][0] >= 3:
            return True
    return False


def verify_plant(planted, chart, marker, records):
    aliases = {glyph: letter for letter, glyphs in chart.items() for glyph in glyphs}
    aliases.update(zip((*marker[0], *marker[1]), MARKER))
    checks = 0
    for body, layout in zip(planted, records):
        for a, b, word in layout:
            letters = "".join(aliases[glyph] for glyph in body[a:b + 3])
            assert letters[:2] + letters[-3:] == MARKER
            assert letters[-5:-3] + letters[2:-5] == word
            assert b - a == len(word) + 2
            checks += 1
    return checks


def run_plants(masks, windows):
    from replay import assert_replay

    words = verse_words()
    rng = Random(SEED)
    decoy_rng = Random(DECOY_SEED)
    pairs = []
    for packet_id in range(PLANTS):
        planted, records, marker, chart = generate_packet(words, packet_id, windows, rng)
        decoys, moves = decoy_packet(planted, records, marker, masks, decoy_rng)
        positive = score_packet(planted, windows)
        negative = score_packet(decoys, windows)
        assert_replay(planted, positive)
        assert_replay(decoys, negative)
        pairs.append({
            "packet": packet_id + 1, "plant": positive, "decoy": negative,
            "true_call": true_call(positive, records, marker),
            "positive_call": any(arm["score"][0] >= 3 for arm in positive.values()),
            "decoy_call": any(arm["score"][0] >= 3 for arm in negative.values()),
            "transforms_replayed": verify_plant(planted, chart, marker, records),
            "layout": records, "marker": marker, "chart": chart, "moves": moves,
        })
    return {
        "seed": SEED, "decoy_seed": DECOY_SEED, "plant_layout_counts": COUNTS,
        "counts": {key: sum(pair[key] for pair in pairs)
                   for key in ("true_call", "positive_call", "decoy_call", "transforms_replayed")},
        "pairs": pairs,
    }
