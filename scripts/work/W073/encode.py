"""Forward block encoder independent of the trial's position arithmetic."""

from itertools import chain, cycle, islice
from string import ascii_uppercase


def alphabet():
    extra = [chr(code) for code in range(ord("!"), ord("~") + 1)
             if chr(code) not in ascii_uppercase]
    return ascii_uppercase + "ÅÄÖ " + "".join(extra[:53])


def shifts(words):
    letters = alphabet()
    for word in cycle(words):
        yield from (letters.index(letter) for letter in islice(cycle(word), 5))


def encrypt(text, words, chart, clock=0):
    letters = alphabet()
    ring = tuple(chart) * 2
    keys = islice(shifts(words), clock, None)
    return [ring[letters.index(letter) + shift] for letter, shift in zip(text, keys)]


def encrypt_packet(texts, words, chart, continuous=False):
    if not continuous:
        return {name: encrypt(plain, words, chart) for name, plain in texts.items()}
    plain = "".join(texts.values())
    encoded = iter(encrypt(plain, words, chart))
    return {name: list(islice(encoded, len(body))) for name, body in texts.items()}
