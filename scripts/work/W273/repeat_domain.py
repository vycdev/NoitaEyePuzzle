"""Exact key-space restrictions imposed by repeat-free ciphertext."""

import time
from functools import lru_cache

from samples import draw_window, load_books
from spec import KEYS, LENGTHS, MOD, OUT, PALETTES, PREFIX, TRAIN, rng_for, utc, write

WIDTH = MOD - 1
ALL_KEYS = (1 << len(KEYS)) - 1


@lru_cache(maxsize=32_768)
def forbidden(intercept, slope_a, slope_b):
    """Bit mask of key pairs causing one adjacent ciphertext equality."""
    if slope_b:
        inverse = pow(slope_b, -1, MOD)
        mask = 0
        for a in range(1, MOD):
            b = (-intercept - slope_a * a) * inverse % MOD
            if b:
                mask |= 1 << ((a - 1) * WIDTH + b - 1)
        return mask
    if slope_a:
        a = -intercept * pow(slope_a, -1, MOD) % MOD
        return ((1 << WIDTH) - 1) << ((a - 1) * WIDTH) if a else 0
    return ALL_KEYS if intercept == 0 else 0


def exclusion_law(plain):
    delta = [0, plain[0], *(y - x for x, y in zip(plain, plain[1:]))]
    for t in range(2, len(delta)):
        yield forbidden(delta[t] % MOD, delta[t - 1] % MOD, delta[t - 2] % MOD)


def affine_census(plain):
    tests = []
    remaining = ALL_KEYS
    sequence = []
    universal = 0
    for body in plain:
        constraints = list(exclusion_law(body))
        universal += constraints.count(ALL_KEYS)
        for mask in constraints:
            remaining &= ~mask
        tests.append(remaining)
        sequence.append(bin(remaining).count("1"))
    return tests, sequence, universal


def body_passes(body, a, b):
    older = earlier = 0
    previous_cipher = None
    for rank in body:
        encoded = (rank + a * earlier + b * older) % MOD
        if encoded == previous_cipher:
            return False
        previous_cipher = encoded
        older, earlier = earlier, rank
    return True


def physical_census(plain):
    candidates = list(range(len(KEYS)))
    masks = []
    for body in plain:
        candidates = [i for i in candidates if body_passes(body, *KEYS[i])]
        masks.append(sum(1 << index for index in candidates))
    return masks


def data(runes, language, ordinal):
    rand = rng_for("repeat-domain", language, ordinal)
    used = []
    bodies = []
    for length in (*LENGTHS, PREFIX):
        window, fragment = draw_window(runes, TRAIN, length, used, rand)
        used.append(window)
        bodies.append(list(fragment))
    *natural, prefix = bodies
    return {"natural": natural, "shared": [prefix + body[PREFIX:] for body in natural]}


def run():
    started = utc()
    cpu_start = time.process_time()
    books = load_books()
    packets = []
    for language in PALETTES:
        for ordinal in range(1, 49):
            for arm, bodies in data(books[language], language, ordinal).items():
                masks, survivors, universal = affine_census(bodies)
                assert masks == physical_census(bodies), (language, ordinal, arm)
                packets.append({
                    "language": language, "ordinal": ordinal, "arm": arm,
                    "remaining_by_body": survivors, "universal_repeats": universal,
                })
    write(OUT / "repeat_domain.json", {
        "started": started, "finished": utc(), "cpu_seconds": time.process_time() - cpu_start,
        "key_menu": len(KEYS), "packets": packets,
    })
    for language in PALETTES:
        for arm in ("natural", "shared"):
            side = [row for row in packets if row["language"] == language and row["arm"] == arm]
            print(language, arm, "with any repeat-free key",
                  sum(row["remaining_by_body"][-1] > 0 for row in side), "/", len(side))


if __name__ == "__main__":
    run()
