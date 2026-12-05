"""Two spelling-based scans for the three prespecified Kalevala constraints."""

from dataclasses import dataclass
from functools import lru_cache
import re


ALPHABET = "abcdefghijklmnopqrstuvwxyzåäö"
VOWELS = frozenset("aeiouyäö")
LATER_I = frozenset("ai ei oi ui yi äi öi".split())
LATER_UY = frozenset("au eu ou iu ey iy äy öy".split())
INITIAL = LATER_I | LATER_UY | {"ie", "uo", "yö"}
PARSERS = ("older", "open")
SEPARATORS = frozenset("'-")
NUCLEUS = re.compile("[aeiouyäö]")


@dataclass(frozen=True)
class Syllable:
    text: str
    long: bool


def open_after(part, stop):
    """Would a nucleus ending just before stop have a coda?"""
    return (stop == len(part) or part[stop] in VOWELS
            or stop + 1 < len(part) and part[stop + 1] in VOWELS)


def component(part, parser):
    """Read nuclei and assign each intervening consonant run."""
    syllables = []
    start = 0
    while (nucleus := NUCLEUS.search(part, start)) is not None:
        vowel = nucleus.start()
        stop = vowel + 1
        pair = part[vowel:vowel + 2]
        same = len(pair) == 2 and pair[0] == pair[1]
        if not syllables:
            merge = pair in INITIAL and pair != "iy" and (
                pair != "ey" or part.startswith("leyh")
            )
        else:
            merge = pair in LATER_I or (
                parser == "open" and pair in LATER_UY and open_after(part, stop + 1)
            )
        stop += same or merge
        following = NUCLEUS.search(part, stop)
        if following is None:
            end = len(part)
        else:
            end = max(stop, following.start() - 1)
        syllables.append(Syllable(part[start:end], stop - vowel == 2 or end > stop))
        start = end
    return tuple(syllables)


@lru_cache(maxsize=16384)
def syllabify(token, parser):
    if parser not in PARSERS:
        raise ValueError(f"Unknown parser {parser}")
    parts = [component(part, parser) for part in re.split("['-]", token)]
    if not all(parts):
        return ()
    return tuple(syllable for part in parts for syllable in part)


def scan(words, parser, partial=False):
    """Return syllable count, failed constraints, and offending stress slots."""
    parses = [syllabify(word, parser) for word in words]
    stressed = {}
    count = 0
    for parsed in parses:
        if parsed:
            stressed[count] = parsed[0].long
            count += len(parsed)
    wrong = [
        slot + 1 for slot, long in stressed.items()
        if count - slot <= 6 and long != ((count - slot) % 2 == 0)
    ]
    failed = []
    if not 8 <= count <= 10 or not all(parses):
        failed.append("syllable_count")
    if wrong:
        failed.append("stress_quantity")
    if parses and len(parses[-1]) == 1:
        failed.append("final_monosyllable")
    if partial:
        failed.append("partial_word")
    return {"syllables": count, "failed": failed, "stress_slots": wrong}
