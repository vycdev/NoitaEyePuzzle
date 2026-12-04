"""Generate candidates and matched nulls on named public source windows."""

import sys

from spec import (
    CALIBRATION, FRESH, KINDS, LENGTHS, MOD, PACKET_DRAWS, PALETTES, PREFIX,
    ROOT, SHUFFLE_DRAWS, repeats, rng_for,
)

sys.path.insert(0, str(ROOT / "scripts/work/W214"))
from source import Exhausted, draw_window, load_books, train
from lag4_isomorph_precision import EulerSampler


def encrypt(body, key, modulus=MOD):
    a, b = key
    last, older = 0, 0
    cipher = []
    for current in body:
        cipher.append((current + a * last + b * older) % modulus)
        last, older = current, last
    return cipher


def make_plant(runes, numbers, key, random, used):
    windows, ciphers, texts = [], [], []
    for length in LENGTHS:
        interval, body = draw_window(runes, numbers, length, used, random)
        used.append(interval)
        windows.append(list(interval))
        texts.append(list(body))
        ciphers.append(encrypt(body, key))
    return {"key": list(key), "windows": windows, "text": texts, "cipher": ciphers}


def shuffled(body, random):
    head = body[:PREFIX]
    suffix = body[PREFIX:]
    target = repeats(body)
    for proposal in range(1, SHUFFLE_DRAWS + 1):
        random.shuffle(suffix)
        trial = head + suffix
        if repeats(trial) == target:
            return trial, proposal
    raise Exhausted("Histogram adjacent-repeat proposal cap")


def make_null(ciphers, kind, random):
    if kind == "euler":
        samplers = [EulerSampler(body[PREFIX:]) for body in ciphers]
    proposals = 0
    for attempt in range(1, PACKET_DRAWS + 1):
        if kind == "histogram":
            drawn = [shuffled(body, random) for body in ciphers]
            trial = [body for body, _ in drawn]
            proposals += sum(count for _, count in drawn)
        else:
            trial = [
                body[:PREFIX] + sampler.draw(random)
                for body, sampler in zip(ciphers, samplers)
            ]
            proposals += len(trial)
        if trial != ciphers:
            return {"cipher": trial, "packet_draws": attempt, "body_proposals": proposals}
    raise Exhausted("Null packet identity draw cap")


def make_cohort(books, phase, salt=None):
    if phase == "calibration":
        groups = [(language, CALIBRATION, ordinal)
                  for language in PALETTES for ordinal in range(1, 7)]
        ids = [f"D{index:02d}" for index in range(1, 37)]
    else:
        assert phase == "fresh" and salt is not None
        groups = [(language, band, ordinal)
                  for language in PALETTES for ordinal, band in enumerate(FRESH, 1)]
        ids = [f"P{index:02d}" for index in range(1, 13)]
    rng_for(phase, salt, "ticket-order").shuffle(ids)
    next_id = iter(ids)
    used = {language: [] for language in PALETTES}
    tickets = {}
    for language, numbers, ordinal in groups:
        seed = (phase, salt, language, ordinal)
        key_rng = rng_for(*seed, "key")
        key = [key_rng.randrange(1, MOD), key_rng.randrange(1, MOD)]
        try:
            plant = make_plant(books[language], numbers, key, rng_for(*seed, "window"), used[language])
        except Exhausted as exc:
            plant = {"cipher": None, "error": str(exc)}
        for kind in KINDS:
            if kind == "plant" or plant["cipher"] is None:
                sample = plant
            else:
                try:
                    sample = make_null(plant["cipher"], kind, rng_for(*seed, kind))
                except RuntimeError as exc:
                    sample = {"cipher": None, "error": str(exc)}
            ticket = next(next_id)
            tickets[ticket] = {
                "kind": kind, "language": language, "group": ordinal,
                "runes": list(numbers), **sample,
            }
    return tickets
