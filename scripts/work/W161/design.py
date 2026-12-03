"""Reproduce the W161 source, edit and observation menus."""

import sys
from itertools import combinations, product
from pathlib import Path

HERE161 = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE161.parent / "W137"))

from common import (CORE, CORPORA, EXCESSES, ROOT, SOURCE_WIDTH, STARTS, WARM,
                    load, no_doubles, record, save, utc)
from generate import SourceDraws, draw_carrier, read_book
from model import chart, tagged
from source_certificates import source_menu

WORK = ROOT / "generated/work_W161"
RESULTS = ROOT / "results/work/W161"
NOTE = ROOT / "notes/work/WORK_W161.md"
SOURCE_SEED = 1610301
DESIGN_SEED = 1610302
BOUNDARY = WARM + CORE
OBSERVED = 16
SITES = tuple(range(4))
TYPES = ("substitution", "insertion", "deletion")
ARMS = (*TYPES, "two_edits", "none")
BODY_WIDTH = SOURCE_WIDTH + 16
STAGES = ("AB", "Ccore", "C16", "C24")


def operations(letter, alphabet):
    yield "deletion", None, ""
    for new in alphabet:
        yield "insertion", new, new + letter
        if new != letter:
            yield "substitution", new, new


def substitute(text, edit, boundary=BOUNDARY):
    """Apply one operation at its original source cell."""
    at, kind, letter = edit
    j = boundary + at
    middle = "" if kind == "deletion" else letter
    if kind == "insertion":
        middle += text[j]
    return text[:j] + middle + text[j + 1:]


def apply(text, edits):
    for edit in sorted(edits, reverse=True):
        text = substitute(text, edit)
    return text


def candidates(text, alphabet, boundary=BOUNDARY, sites=SITES):
    """Map distinct source strings to their minimum eligible edit class."""
    menu = {text: "none"}
    if boundary == BOUNDARY and sites == SITES:
        for kind, at, _, changed in source_menu(text, alphabet):
            if at in sites:
                menu.setdefault(changed, kind)
    else:
        for site in sites:
            i = boundary + site
            for kind, _, middle in operations(text[i], alphabet):
                menu.setdefault(text[:i] + middle + text[i + 1:], kind)
    for first, last in combinations(sites, 2):
        i, j = boundary + first, boundary + last
        gap = text[i + 1:j]
        for left, right in product(operations(text[i], alphabet), operations(text[j], alphabet)):
            changed = text[:i] + left[2] + gap + right[2] + text[j + 1:]
            menu.setdefault(changed, "two_edits")
    return menu


def script_count(alphabet, sites=SITES):
    options = 2 * len(alphabet)
    return 1 + len(sites) * options + len(sites) * (len(sites) - 1) // 2 * options ** 2


def observed(bodies, starts):
    offsets = [start - WARM for start in starts]
    limits = (BOUNDARY + OBSERVED, BOUNDARY + OBSERVED, SOURCE_WIDTH)
    return [body[at:at + width] for body, at, width in zip(bodies, offsets, limits)]
