"""First-occurrence trailer and endpoint reference distributions for the Noita puzzle."""

from fractions import Fraction

CARDS = 83
VARIANTS = {"zero-based": 1, "one-based": 2}


def trailer(payload, offset):
    """Exclude the predecessor glyph from the ordered list, wherever it first occurred."""
    first = {}
    total = 0
    for i, glyph in enumerate(payload):
        total += (i + offset) * (i - first.setdefault(glyph, i))
    choices = [glyph for glyph in first if glyph != payload[-1]]
    return (choices[total % len(choices)], len(choices)) if choices else (None, 0)


def reference_trailer(payload, offset):
    """Compute the same check without the running discovery table."""
    choices = sorted(set(payload[:-1]) - {payload[-1]}, key=payload.index)
    if not choices:
        return None
    checksum = sum((i + offset) * (i - payload.index(glyph))
                   for i, glyph in enumerate(payload))
    return choices[checksum % len(choices)]


def from_ranks(ranks, order):
    payload = []
    for rank in ranks:
        menu = [glyph for glyph in order if not payload or glyph != payload[-1]]
        payload.append(menu[rank])
    return payload


def to_ranks(payload, order):
    positions = {glyph: index for index, glyph in enumerate(order)}
    previous = len(order)
    ranks = []
    for glyph in payload:
        index = positions[glyph]
        assert index != previous
        ranks.append(index - (index > previous))
        previous = index
    return ranks


def encode(ranks, order, offset):
    payload = from_ranks(ranks, order)
    glyph = reference_trailer(payload, offset)
    assert glyph is not None
    return payload + [glyph]


def decode(body, order, offset):
    prediction, _ = trailer(body[:-1], offset)
    return to_ranks(body[:-1], order) if prediction == body[-1] else None


def score(panel):
    predictions = {}
    for label, offset in VARIANTS.items():
        choices = [trailer(body[:-1], offset) for body in panel]
        predictions[label] = [dict(predicted=glyph, list_length=size, observed=body[-1],
                                   match=glyph == body[-1])
                              for body, (glyph, size) in zip(panel, choices, strict=True)]
    return predictions


def terminal_domain(body, spans):
    """Preserve the endpoint's equality to every earlier cell in protected spans."""
    last = len(body) - 1
    pinned = {i for start, stop in spans if start <= last < stop for i in range(start, last)}
    actual = body[-1]
    return [glyph for glyph in range(CARDS) if glyph != body[-2]
            and all((body[i] == glyph) == (body[i] == actual) for i in pinned)]


def tail(probabilities, minimum):
    """Exact Poisson-binomial inclusive upper tail."""
    counts = [Fraction(1)]
    for probability in probabilities:
        updated = [Fraction(0)] * (len(counts) + 1)
        for hits, weight in enumerate(counts):
            updated[hits] += weight * (1 - probability)
            updated[hits + 1] += weight * probability
        counts = updated
    return sum(counts[minimum:], Fraction(0))
