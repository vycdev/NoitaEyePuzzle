"""Independent forward replay using selector notches and a rotating display."""

from collections import deque
from string import ascii_uppercase


def components(glyphs, seeds):
    base = ascii_uppercase + "ÅÄÖ " + "".join(
        chr(codepoint) for codepoint in range(33, 127) if chr(codepoint) not in ascii_uppercase
    )[:53]

    def ordered(seed):
        seed_order = {char: seed.index(char) for char in seed}
        return sorted(base, key=lambda char: seed_order.get(char, len(seed) + base.index(char)))

    plain_seed, display_seed = seeds
    return ordered(plain_seed), [glyphs[base.index(char)] for char in ordered(display_seed)]


def stops(occupied, first):
    """Traverse the physical 52-notch ring, one active stop per advance."""
    occupied = set(occupied)
    notch = first
    while True:
        walked = []
        while not walked or notch not in occupied:
            walked.append(notch)
            notch = notch % 52 + 1
        yield walked, notch


def encode(body, frame, setting, glyphs, seeds, screws, notch_weights=None, skip_after=None,
           align_to=None):
    phase_rule, sign, timing = setting
    plain, display = components(glyphs, seeds)
    wheel = deque(display)
    if align_to is not None:
        wheel.rotate(plain.index(align_to) - display.index(frame))
    order = stops(screws, screws[frame % len(screws)] if phase_rule == "frame" else screws[0])
    weights = (1,) * 52 if notch_weights is None else notch_weights

    def advance():
        walked, _ = next(order)
        for notch in walked:
            wheel.rotate(-sign * weights[notch - 1])

    # The interrupted form omits a stop in the interval after the trigger.
    assert skip_after is None or timing == "after"
    raw = [frame]
    for char in body:
        if timing == "before":
            advance()
        raw.append(wheel[plain.index(char)])
        if timing == "after":
            advance()
            if char == skip_after:
                advance()
    return raw


def trace(length, first, sign, timing, screws, width=83, notch_weights=None):
    order = stops(screws, first)
    wheel = deque(range(width))
    weights = (1,) * 52 if notch_weights is None else notch_weights

    def advance():
        walked, notch = next(order)
        for cell in walked:
            wheel.rotate(-sign * weights[cell - 1])
        return notch

    state = first
    for _ in range(length):
        if timing == "before":
            state = advance()
        yield state, wheel[0]
        if timing == "after":
            state = advance()
