"""Generate synthetic cases and conditioned histogram and Euler controls."""

from collections import Counter, defaultdict

from protocol import (
    CALIBRATION, FRESH, KINDS, MOD, MUTABLE, PACKET_DRAWS, PALETTES, PAYLOAD,
    SHUFFLE_DRAWS, SOURCE_DRAWS, frame, hamming, repeats, rng_for, validate,
)
from work.W273.samples import EulerSampler, Exhausted, draw_window, encrypt, load_books, train


def make_plant(runes, numbers, key, rng, used):
    chosen, plaintext, ciphertext, proposals = [], [], [], []
    for body_number, length in enumerate(PAYLOAD, 1):
        for attempt in range(1, SOURCE_DRAWS + 1):
            window, body = draw_window(runes, numbers, length, used + chosen, rng)
            cipher = frame(encrypt(body, key))
            if not repeats(cipher):
                break
        else:
            raise Exhausted(f"256 source proposals exhausted at body {body_number}")
        chosen.append(window)
        plaintext.append(list(body))
        ciphertext.append(cipher)
        proposals.append(attempt)
    validate(ciphertext)
    used.extend(chosen)
    return {"key": key, "windows": chosen, "text": plaintext,
            "cipher": ciphertext, "source_proposals": proposals}


def histogram_draw(body, rng):
    prefix, suffix = body[:24], body[24:]
    for attempt in range(1, SHUFFLE_DRAWS + 1):
        rng.shuffle(suffix)
        trial = prefix + suffix
        if not repeats(trial):
            return trial, attempt
    raise Exhausted("Histogram no-double draw cap")


def reachable_undirected(edges, start, end):
    """The residual degrees are inherited after choosing the next edge."""
    adjacency = defaultdict(set)
    for (left, right), count in edges.items():
        if count:
            adjacency[left].add(right)
            adjacency[right].add(left)
    if not adjacency:
        return start == end
    if start not in adjacency:
        return False
    stack, seen = [start], {start}
    while stack:
        for next_rank in adjacency[stack.pop()] - seen:
            seen.add(next_rank)
            stack.append(next_rank)
    return len(seen) == len(adjacency)


def alternative_exists(trail):
    remaining = Counter(zip(trail, trail[1:]))
    destinations = defaultdict(set)
    for left, right in remaining:
        destinations[left].add(right)
    for left, actual in zip(trail, trail[1:]):
        for alternate in destinations[left] - {actual}:
            edge = (left, alternate)
            if remaining[edge]:
                remaining[edge] -= 1
                if reachable_undirected(remaining, alternate, trail[-1]):
                    return True
                remaining[edge] += 1
        remaining[left, actual] -= 1
    return False


def make_null(ciphers, kind, rng):
    if kind == "euler24":
        samplers = [EulerSampler(body[24:]) for body in ciphers]
    elif kind == "euler48tail12":
        samplers = [EulerSampler(body[47:-11]) for body in ciphers]
        eligible = [alternative_exists(sampler.seq) for sampler in samplers]
    proposals = 0
    for attempt in range(1, PACKET_DRAWS + 1):
        if kind == "histogram":
            draws = [histogram_draw(body, rng) for body in ciphers]
            trial = [body for body, _ in draws]
            proposals += sum(count for _, count in draws)
        elif kind == "euler24":
            trial = [body[:24] + sampler.draw(rng) for body, sampler in zip(ciphers, samplers)]
            proposals += len(trial)
        else:
            assert kind == "euler48tail12"
            trial = [body[:47] + sampler.draw(rng) + body[-11:]
                     for body, sampler in zip(ciphers, samplers)]
            proposals += len(trial)
            if any(can_change and old == new for can_change, old, new in zip(eligible, ciphers, trial)):
                continue
        distance = hamming(ciphers, trial)
        if distance and 4 * distance >= MUTABLE[kind]:
            validate(trial)
            return {"cipher": trial, "packet_draws": attempt, "body_proposals": proposals,
                    "changed": distance, "mutable": MUTABLE[kind]}
    raise Exhausted(f"{kind} joint eligibility or distance cap after {PACKET_DRAWS} draws")


def make_cohort(books, phase, salt=None):
    if phase == "development":
        groups = [(language, CALIBRATION, index) for language in PALETTES for index in range(1, 7)]
        label = "D"
    else:
        assert phase == "fresh" and salt is not None
        groups = [(language, band, index) for language in PALETTES for index, band in enumerate(FRESH, 1)]
        label = "P"
    ids = [f"{label}{index:02d}" for index in range(1, len(groups) * len(KINDS) + 1)]
    rng_for(phase, salt, "ticket-order").shuffle(ids)
    used = {language: [] for language in PALETTES}
    tickets = {}
    for language, band, index in groups:
        seed = (phase, salt, language, index)
        key_rng = rng_for(*seed, "key")
        key = [key_rng.randrange(1, MOD), key_rng.randrange(1, MOD)]
        try:
            plant = make_plant(books[language], band, key, rng_for(*seed, "windows"), used[language])
        except Exhausted as exc:
            plant = {"cipher": None, "key": key, "error": str(exc)}
        for kind in KINDS:
            if kind == "plant" or plant["cipher"] is None:
                case = plant
            else:
                try:
                    case = make_null(plant["cipher"], kind, rng_for(*seed, kind))
                except RuntimeError as exc:
                    case = {"cipher": None, "error": str(exc)}
            tickets[ids.pop()] = {"kind": kind, "language": language, "group": index,
                                  "runes": band, **case}
    return tickets
