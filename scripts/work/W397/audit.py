"""Independently recover the census from second letters and recount scores."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from math import prod

from common import forward, model, replay


def rectangles(wire, radix, size, bases, head, reemit=False):
    charts = replay.charts_for(radix)
    columns = [
        [(charts[previous].index(now) - pow(previous, 2, radix),
          body[t - 2] if t > 1 else 0)
         for t, (previous, now) in enumerate(zip(body, body[1:]), 1)]
        for body in wire
    ]
    inverses = {a: pow(a, -1, radix) for _, a, _ in bases}
    for base in bases:
        k, a, b = base
        pools = []
        for body, column in zip(wire, columns):
            pool = []
            for second in range(size):
                first = ((column[0][0] - k - second) * inverses[a]) % radix
                if first >= size:
                    continue
                text = [first, second]
                for rank, lag in column[1:]:
                    current = (rank - k - a * text[-1] - b * lag) % radix
                    if current >= size:
                        break
                    text.append(current)
                else:
                    if reemit:
                        assert replay.emit(text, (*base, first), radix, head, charts) == list(body)
                    pool.append(bytes(text))
            if not pool:
                break
            pools.append(tuple(sorted(pool)))
        else:
            yield base, tuple(pools)


def union_count(rows):
    if not rows:
        return 0
    active = Counter({frozenset(range(len(rows))): 1})
    for panel_index in reversed(range(len(rows[0][1]))):
        masks = defaultdict(set)
        for key_index, (_, parts) in enumerate(rows):
            for text in parts[panel_index]:
                masks[text].add(key_index)
        next_counts = Counter()
        for basis, frequency in active.items():
            for keys in masks.values():
                shared = basis.intersection(keys)
                if shared:
                    next_counts[shared] += frequency
        active = next_counts
    return sum(active.values())


def language_models(counts, palettes):
    return {language: (*replay.model_for({language: rows})[language], palettes[language])
            for language, rows in counts.items()}


def literal_probability(text, data):
    four, three, size = data
    counts = Counter(tuple(text[index:index + 4]) for index in range(len(text) - 3))
    return Fraction(prod((1 + four[word]) ** n for word, n in counts.items()),
                    prod((size + three[word[:3]]) ** n for word, n in counts.items()))


def maximizers(rows, counts, palettes):
    language_data = language_models(counts, palettes)
    offers = []
    for base, parts in rows:
        for language, data in language_data.items():
            sorted_pools = [sorted((literal_probability(body, data), body)
                                   for body in panel if max(body) < data[2])
                            for panel in parts]
            if any(not pool for pool in sorted_pools):
                continue
            maximum = prod(pool[-1][0] for pool in sorted_pools)
            tied = [sorted(body for value, body in pool if value == pool[-1][0])
                    for pool in sorted_pools]
            offers.append((maximum, base, language, tied))
    peak = max((row[0] for row in offers), default=None)
    winners = [row for row in offers if row[0] == peak]
    if not winners:
        return peak, winners, ("empty", None)
    if any(len(pool) != 1 for _, _, _, tied in winners for pool in tied):
        return peak, winners, ("tie", None)
    texts = {tuple(pool[0] for pool in tied) for _, _, _, tied in winners}
    if len(texts) != 1:
        return peak, winners, ("tie", None)
    text = texts.pop()
    key, language = min(((*base, *(body[0] for body in text)), name)
                        for _, base, name, _ in winners)
    return peak, winners, ("selected", (key, language, text))


def forward_index(lengths, radix, size, bases, head):
    index = defaultdict(dict)
    for base in bases:
        for length in sorted(set(lengths)):
            for body in product(range(size), repeat=length):
                tape = tuple(replay.emit(body, (*base, body[0]), radix, head))
                index[base, tape][body[0]] = bytes(body)
    return index


def brute(wire, bases, index, language_data, score):
    """Finite control via forward generation and explicit Cartesian packets."""
    legal = set()
    ranked = []
    for base in bases:
        parts = [index.get((base, tuple(body)), {}).values() for body in wire]
        for text in product(*parts):
            legal.add((base, text))
            for language, data in language_data.items():
                if all(all(letter < data[2] for letter in body) for body in text):
                    value = prod(score(language, body) for body in text)
                    full_key = (*base, *(body[0] for body in text))
                    ranked.append((value, full_key, language, text))
    if not ranked:
        return legal, None, ("empty", None)
    peak = max(row[0] for row in ranked)
    tied = [(key, language, text) for value, key, language, text in ranked if value == peak]
    decision = ("selected", min(tied)) if len({row[2] for row in tied}) == 1 else ("tie", None)
    return legal, peak, decision


def check(wire, output, counts, reemit=True):
    model.packet_shape(wire)
    assert output["decision"] != "cap" and output["searched"] == len(model.BASE_KEYS)
    assert output["body_head_trials"] == len(model.BASE_KEYS) * len(wire) * len(model.ALPHABET)
    rows = list(rectangles(wire, model.RADIX, len(model.ALPHABET), model.BASE_KEYS,
                           model.HEAD, reemit))
    assert output["legal_bases"] == len(rows)
    assert output["keys"] == sum(prod(map(len, parts)) for _, parts in rows)
    assert output["classes"] == union_count(rows)
    receipt = [[list(base), [[list(text) for text in panel] for panel in panels]]
               for base, panels in rows]
    assert output["census_sha256"] == model.digest(model.dumps(receipt))
    peak, winners, (decision, selected) = maximizers(rows, counts, model.PALETTES)
    ratio = None if peak is None else [str(peak.numerator), str(peak.denominator)]
    assert output["peak_probability"] == ratio
    assert output["winning_rectangles"] == [[list(base), language, list(map(len, pools))]
                                            for _, base, language, pools in winners]
    assert output["decision"] == decision
    if selected is None:
        assert output["offer"] is None
        return rows
    key, language, text = selected
    offer = output["offer"]
    assert offer["key"] == list(key) and offer["language"] == language
    assert tuple(map(bytes, offer["text"])) == text
    full = replay.model_for(counts)
    independent_scores = {
        name: replay.replay_score(text, full, name) for name, size in model.PALETTES.items()
        if all(max(body) < size for body in text)
    }
    assert offer["scores"] == independent_scores
    if reemit:
        forward(wire, offer["text"], key)
    return rows
