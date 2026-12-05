"""Load the two pinned public-domain Grimm inputs for two-sided transfer."""

from pathlib import Path
import re

from corpus import ROOT, digest, normalize, read_json
from run import BULK


EN_TALES = BULK / "pg2591.txt"
FI_TALES = ROOT / "data/raw/gutenberg_45046_finnish.txt"
FI_MANIFEST = ROOT / "data/raw/manifest.json"
TALES_FILES = {"TALES_EN": EN_TALES, "TALES_FI": FI_TALES}
TALES_EN_PIN = ("377ebb8ca06cd8bc0b1015ddb54766c44f50dece731c53bb030f1cc00f54092a", 560164)
HOW = re.compile(r"[123]\. HOW .+")
SUBHEADINGS = {"FIRST STORY", "SECOND STORY"}


def load_tales_bytes(source):
    raw = TALES_FILES[source].read_bytes()
    if source == "TALES_EN":
        expected = TALES_EN_PIN
    else:
        pin, = (row for row in read_json(FI_MANIFEST)["sources"]
                if row["file"] == FI_TALES.name)
        expected = (pin["sha256"], pin["bytes"])
    assert (digest(raw), len(raw)) == expected
    return raw


def english_tales(lines):
    toc = lines.index("CONTENTS:")
    opening = lines.index("THE GOLDEN BIRD", toc + 1)
    footer = next(i for i, line in enumerate(lines) if line.startswith("*** END OF THE PROJECT GUTENBERG"))
    headings = [line.strip() for line in lines[toc + 1:opening]
                if line.startswith("     ") and line.strip().isupper() and line.strip()[0].isalpha()
                and line.strip() not in SUBHEADINGS]
    assert len(headings) == len(set(headings)) == 62
    starts = [i for i in range(opening, footer) if lines[i] in headings]
    assert [lines[i] for i in starts] == headings
    return [normalize("\n".join(line for line in lines[lo+1:hi] if not HOW.fullmatch(line)
                                      and line not in SUBHEADINGS))
            for lo, hi in zip(starts, starts[1:] + [footer])]


def finnish_tales(lines):
    footer = next(i for i, line in enumerate(lines) if line.startswith("End of Project Gutenberg's "))
    starts = [i for i, line in enumerate(lines[:footer]) if re.fullmatch(r"[0-9]+\.", line)]
    assert [int(lines[i][:-1]) for i in starts] == list(range(1, 51))
    stories = []
    for lo, hi in zip(starts, starts[1:] + [footer]):
        title_start = next(i for i in range(lo + 1, hi) if lines[i].strip())
        title_end = next(i for i in range(title_start + 1, hi) if not lines[i].strip())
        stories.append(normalize("\n".join(lines[title_end:hi])))
    return stories


def load_tales():
    books, pins = {}, {}
    for source, parse in (("TALES_EN", english_tales), ("TALES_FI", finnish_tales)):
        raw = load_tales_bytes(source)
        stories = parse(raw.decode("utf-8-sig").splitlines())
        assert all(stories)
        books[source] = dict(enumerate(stories, 1))
        pins[source] = {"sha256": digest(raw), "bytes": len(raw)}
    return books, pins
