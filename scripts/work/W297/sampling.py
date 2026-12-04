"""Build the W297 natural windows, nulls, and clock variants."""

from protocol import (
    BASE, CALIBRATION, DOSE, FRESH, HALF, KINDS, LENGTHS, MOD, PALETTES,
    PERIOD, rng_for,
)
from samples import Exhausted, draw_window, load_books, make_null, train  # W273


def encode(body, second):
    return [
        (char + BASE[t % HALF] + (second.get(t % HALF, 0) if t % PERIOD >= HALF else 0)) % MOD
        for t, char in enumerate(body)
    ]


def sample_text(edition, numbers, used, rng):
    windows, texts = [], []
    for length in LENGTHS:
        window, body = draw_window(edition, numbers, length, used, rng)
        used.append(window)
        windows.append(list(window))
        texts.append(list(body))
    return {"text": texts, "windows": windows}


def sample_key(rng):
    phases = sorted(rng.sample(range(HALF), DOSE))
    return [rng.randrange(1, MOD), phases]


def cohort(books, stage, salt=None, used=None):
    if stage == "development":
        assert salt is None
        bands = (CALIBRATION, CALIBRATION)
        prefix = "D"
    else:
        assert stage == "fresh" and salt is not None
        bands = FRESH
        prefix = "P"
    ids = [f"{prefix}{number:02d}" for number in range(1, 13)]
    if stage == "fresh":
        rng_for(stage, salt, "ids").shuffle(ids)
    next_id = iter(ids)
    used = {language: [] for language in PALETTES} if used is None else used
    tickets = {}
    for language in PALETTES:
        for group, band in enumerate(bands, 1):
            seed = (stage, salt, language, group)
            key = sample_key(rng_for(*seed, "key"))
            delta, phases = key
            try:
                plant = sample_text(books[language], band, used[language], rng_for(*seed, "text"))
                plant |= {"key": key, "cipher": [encode(body, dict.fromkeys(phases, delta))
                                                for body in plant["text"]]}
            except Exhausted as exc:
                plant = {"cipher": None, "error": str(exc)}
            for kind in KINDS:
                if kind == "plant" or plant["cipher"] is None:
                    sample = plant if kind == "plant" else {"cipher": None, "error": plant["error"]}
                else:
                    try:
                        sample = make_null(plant["cipher"], kind, rng_for(*seed, kind))
                    except RuntimeError as exc:
                        sample = {"cipher": None, "error": str(exc)}
                tickets[next(next_id)] = {
                    "language": language, "group": group, "kind": kind, "runes": list(band), **sample,
                }
    return tickets


def alternatives(books, used):
    tickets = {}
    for language in PALETTES:
        for group in range(1, 5):
            seed = ("development-alternatives", language, group)
            plant = sample_text(books[language], CALIBRATION, used[language], rng_for(*seed, "text"))
            key_rng = rng_for(*seed, "key")
            phases = sorted(key_rng.sample(range(HALF), DOSE))
            shifts = key_rng.sample(range(1, MOD), DOSE)
            for kind, second in (
                ("exact-fold", {}),
                ("distinct-increments", dict(zip(phases, shifts))),
            ):
                tickets[f"{language}-{group}-{kind}"] = {
                    "language": language, "group": group, "kind": kind, "runes": list(CALIBRATION),
                    **plant, "second": sorted(second.items()),
                    "cipher": [encode(body, second) for body in plant["text"]],
                }
    return tickets
