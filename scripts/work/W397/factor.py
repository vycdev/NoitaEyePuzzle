"""Exact factored census and pooled selection with W372's language tables."""

from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import product
from math import prod
import signal
from time import process_time

from common import model, w372_selector

Capped = w372_selector.Capped
expire = w372_selector.expire
mean_score = w372_selector.mean_score
tables_for = w372_selector.tables_for


@lru_cache(maxsize=None)
def allowed_heads(radix, size, multiplier):
    return tuple(sum(1 << head for head in range(size)
                     if (constant + multiplier * head) % radix < size)
                 for constant in range(radix))


def masks_by_step(radix, size, a, length):
    multiplier = 1
    result = []
    for _ in range(length):
        multiplier = (-a * multiplier) % radix
        result.append(allowed_heads(radix, size, multiplier))
    return result


def legal_panel(column, key, radix, size, masks):
    k, a, b = key
    previous = 0
    legal = (1 << size) - 1
    for (rank, lag), allowed in zip(column, masks):
        previous = (rank - k - a * previous - b * lag) % radix
        legal &= allowed[previous]
        if not legal:
            return ()
    result = []
    while legal:
        bit = legal & -legal
        legal ^= bit
        head = bit.bit_length() - 1
        result.append(bytes(model.decode(column, (*key, head), size, radix)))
    return tuple(result)


def base_rows(wire, radix, size, bases):
    columns = [model.decode_terms(body, radix) for body in wire]
    longest = max(map(len, columns))
    masks = {a: masks_by_step(radix, size, a, longest) for a in {base[1] for base in bases}}
    for base in bases:
        parts = tuple(legal_panel(column, base, radix, size, masks[base[1]]) for column in columns)
        yield base, parts


def rectangle_rows(wire, radix, size, bases):
    return [(base, parts) for base, parts in base_rows(wire, radix, size, bases) if all(parts)]


def key_count(rectangles, size):
    return sum(prod(sum(max(text) < size for text in panel) for panel in panels)
               for _, panels in rectangles)


def distinct_count(rectangles):
    if not rectangles:
        return 0
    possibilities = [Counter() for _ in rectangles[0][1]]
    for index, (_, panels) in enumerate(rectangles):
        for choices, panel in zip(possibilities, panels):
            for text in panel:
                choices[text] |= 1 << index
    # Distinct text values with equal key membership have identical suffix counts.
    memberships = sorted((Counter(panel.values()) for panel in possibilities), key=len)

    @lru_cache(maxsize=None)
    def count(index, eligible):
        if index == len(memberships):
            return 1
        return sum(multiplicity * count(index + 1, common)
                   for keys, multiplicity in memberships[index].items()
                   if (common := keys & eligible))

    return count(0, (1 << len(rectangles)) - 1)


def census_digest(rectangles):
    records = [[list(base), [[list(text) for text in panel] for panel in panels]]
               for base, panels in rectangles]
    return model.digest(model.dumps(records))


def make_body_scorer(counts, palettes=model.PALETTES):
    fractions = {}
    for language, size in palettes.items():
        four = {tuple(row[:4]): row[4] for row in counts[language]}
        three = Counter()
        for word, count in four.items():
            three[word[:3]] += count
        fractions[language] = four, three, size

    @lru_cache(maxsize=None)
    def score(language, body):
        four, three, size = fractions[language]
        numerator, denominator = 1, 1
        for word in zip(body, body[1:], body[2:], body[3:]):
            numerator *= four.get(word, 0) + 1
            denominator *= three[word[:3]] + size
        return Fraction(numerator, denominator)

    return score


def nominate(rectangles, score, palettes):
    peak, winners = None, []
    for base, panels in rectangles:
        for language, size in palettes.items():
            eligible = [tuple(text for text in panel if max(text) < size) for panel in panels]
            if not all(eligible):
                continue
            best, pools = Fraction(1), []
            for panel in eligible:
                values = [(score(language, text), text) for text in panel]
                largest = max(value for value, _ in values)
                pools.append(tuple(text for value, text in values if value == largest))
                best *= largest
            if peak is None or best > peak:
                peak, winners = best, []
            if best == peak:
                winners.append((base, language, tuple(pools)))
    return peak, winners


def representative(base, language, text):
    return (*base, *(body[0] for body in text)), language, text


def choose(winners):
    if not winners:
        return "empty", None
    references = [representative(base, language, tuple(pool[0] for pool in pools))
                  for base, language, pools in winners]
    first = references[0][2]
    distinct = any(row[2] != first for row in references)
    internal_tie = any(len(pool) > 1 for _, _, pools in winners for pool in pools)
    if distinct or internal_tie:
        return "tie", None
    return "selected", min(references)


def probability_record(value):
    if value is None:
        return None
    return [str(value.numerator), str(value.denominator)]


def solve(wire, counts, cpu_limit=model.CPU_LIMIT):
    start = process_time()
    searched = 0
    signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, cpu_limit)
    try:
        model.packet_shape(wire)
        rectangles = []
        for base, panels in base_rows(wire, model.RADIX, len(model.ALPHABET), model.BASE_KEYS):
            searched += 1
            if all(panels):
                rectangles.append((base, panels))
        score = make_body_scorer(counts)
        peak, winners = nominate(rectangles, score, model.PALETTES)
        decision, pick = choose(winners)
        offer = None
        if pick is not None:
            key, language, text = pick
            tables = tables_for(counts)
            scores = {name: mean_score(text, tables[name]) for name, size in model.PALETTES.items()
                      if all(max(body) < size for body in text)}
            offer = {"key": list(key), "language": language,
                     "text": [list(body) for body in text], "scores": scores}
        return {
            "decision": decision, "offer": offer, "searched": searched,
            "body_head_trials": searched * len(model.LENGTHS) * len(model.ALPHABET),
            "legal_bases": len(rectangles), "keys": key_count(rectangles, len(model.ALPHABET)),
            "classes": distinct_count(rectangles), "census_sha256": census_digest(rectangles),
            "peak_probability": probability_record(peak),
            "winning_rectangles": [[list(base), language, list(map(len, pools))]
                                   for base, language, pools in winners],
            "cpu_seconds": process_time() - start,
        }
    except Capped:
        return {"decision": "cap", "searched": searched, "offer": None,
                "cpu_seconds": process_time() - start}
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)


def base_menu(radix, taps):
    return tuple((offset, a, b) for offset, (a, b) in product(range(radix), taps))
