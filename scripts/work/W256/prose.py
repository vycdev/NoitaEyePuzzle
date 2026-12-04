"""Build source-disjoint Finnish prose opening banks before drawing any key."""

import random
import re
import sys
import unicodedata
from functools import lru_cache
from math import prod
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W240"))
import source
from source import model

GRIMM = "data/raw/gutenberg_45046_finnish.txt"
KALEVALA = model.SOURCES["FI30"]
ALPHABET = model.ALPHABETS["FI30"]
WIDTH = model.CRIB
CLIPPED = (WIDTH,) * len(model.NAMES)


def stream(seed, role):
    return random.Random(f"W256:{seed}:{role}")


def leaves(node):
    if isinstance(node, int):
        yield node
    else:
        for child in node[1]:
            yield from leaves(child)


TREE_ORDER = tuple(leaves(model.TREE))


def normalize(paragraph):
    text = unicodedata.normalize("NFC", paragraph).upper()
    return " ".join("".join(ch if ch in ALPHABET else " " for ch in text).split())


def prose_paragraphs():
    raw = (ROOT / GRIMM).read_text(encoding="utf-8-sig")
    content = raw.split("*** START OF THE PROJECT GUTENBERG EBOOK", 1)[1]
    content = content.split("*** END OF THE PROJECT GUTENBERG EBOOK", 1)[0]
    content = content.split("\nEnd of Project Gutenberg's ", 1)[0]
    headings = list(re.finditer(r"(?m)^(\d+)\.[ \t]*$", content))
    assert [int(heading[1]) for heading in headings] == list(range(1, 51))
    paragraphs, locations = [], []
    ends = [heading.start() for heading in headings[1:]] + [len(content)]
    for heading, end in zip(headings, ends):
        number = int(heading[1])
        chapter = content[heading.end():end].strip()
        blocks = re.split(r"\n[ \t]*\n(?:[ \t]*\n)*", chapter)
        assert len(blocks) > 1 and len(blocks[0].splitlines()) <= 2
        for index, block in enumerate(blocks[1:], 1):
            if re.fullmatch(r"[IVXLCDM]+\.", block.strip()):
                continue
            text = normalize(block)
            if text:
                paragraphs.append(text)
                locations.append((number, index))
    return tuple(paragraphs), tuple(locations)


@lru_cache(maxsize=1)
def pools():
    paragraphs, locations = prose_paragraphs()
    total = sum(map(len, paragraphs))
    running = 0
    mass = []
    for row in paragraphs[:-1]:
        running += len(row)
        mass.append(running)
    cut = min(range(1, len(paragraphs)), key=lambda i: (abs(2 * mass[i - 1] - total), i))
    verse = source.runes("FI30")
    early, late = paragraphs[:cut], paragraphs[cut:]
    metadata = {
        "paragraphs": len(paragraphs),
        "early_paragraphs": cut,
        "late_paragraphs": len(paragraphs) - cut,
        "early_tokens": mass[cut - 1],
        "late_tokens": total - mass[cut - 1],
        "split_after": locations[cut - 1],
        "split_before": locations[cut],
        "verse_tokens": sum(map(len, verse)),
        "verse_runes": len(verse),
        "private_tree_order": [model.NAMES[i] for i in TREE_ORDER if model.FORKS[i] < WIDTH],
    }
    return (
        source.VerseHalf(early, 1),
        source.VerseHalf(late, cut + 1),
        source.VerseHalf(verse, 1),
        metadata,
    )


def first_libraries(early, truth):
    libraries = {row[0]: row for row in source.libraries(early, truth)}
    return [libraries[i] for i in TREE_ORDER if i in libraries][:2]


def replace(truth, branches, tails):
    rows = list(truth)
    for (panel, boundary, *_), tail in zip(branches, tails):
        rows[panel] = rows[panel][:boundary] + tail
    return tuple(rows)


def rival_trees(pool, kind, rng, seen):
    rivals = []
    for attempt in range(1, 65):
        rows, origins = source.tree(pool, rng, CLIPPED)
        if rows in seen:
            continue
        seen.add(rows)
        rivals.append((rows, kind, origins))
        if len(rivals) == 8:
            return rivals, attempt
    return [], 64


def draw_bank(seed):
    early, late, verse, _ = pools()
    source_rng = stream(seed, "late-tree")
    tail_rng = stream(seed, "joint-pairs")
    prose_rng = stream(seed, "early-prose-trees")
    verse_rng = stream(seed, "verse-trees")
    support = []
    for attempt in range(1, 129):
        bodies, origins = source.tree(late, source_rng, model.LENGTHS)
        truth = tuple(row[:WIDTH] for row in bodies)
        branches = first_libraries(early, truth)
        product = prod(len(branch[2]) for branch in branches)
        if len(branches) != 2 or product < 15:
            support.append([len(branches), product])
            continue

        left, right = (sorted(branch[2]) for branch in branches)
        members = [(truth, "truth", origins)]
        for ordinal in tail_rng.sample(range(product), 15):
            i, j = divmod(ordinal, len(right))
            pair = left[i], right[j]
            members.append((replace(truth, branches, pair), "joint", [
                branch[2][tail] for branch, tail in zip(branches, pair)
            ]))
        seen = {rows for rows, _, _ in members}
        prose, prose_attempts = rival_trees(early, "early_prose", prose_rng, seen)
        rivals, verse_attempts = rival_trees(verse, "verse", verse_rng, seen)
        if not prose or not rivals:
            support.append([len(branches), product, prose_attempts, verse_attempts])
            continue

        members += prose + rivals
        assert len(seen) == len(members) == 32
        stream(seed, "bank-order").shuffle(members)
        for rows, _, _ in members:
            model.check_tree(rows, clipped=True)
        return bodies, members, {
            "source_attempts": attempt,
            "unsupported_attempts": support,
            "rival_attempts": {"early_prose": prose_attempts, "verse": verse_attempts},
            "branches": [
                {"panel": panel, "boundary": boundary, "distinct": len(tails),
                 "context": width, "offsets": offsets}
                for panel, boundary, tails, width, offsets in branches
            ],
            "joint_population": product,
        }
    return None
