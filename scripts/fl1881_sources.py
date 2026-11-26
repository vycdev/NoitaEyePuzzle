"""Read the pinned public texts and retain one natural segmentation per edition."""

from collections import defaultdict
from dataclasses import dataclass
from itertools import groupby
from pathlib import Path
import re
from zipfile import ZipFile

import ts1875_sources as prior
from fl1881_clock import load, pin

TREE_MANIFEST = Path("results/treescan_1875_20261126/ts1875_sources_v2.json")
PASSAGE_MANIFEST = Path("results/phrasescan_1877_20261127/SOURCES.json")
KJV = "King James 1769 Psalms"
KJV_PATH = "generated/phrasescan_1877/ps1877_kjv.zip"
WINDOW_SIZE = 200
MIN_LETTERS = 30
SET_SIZE = 9
# Space-bearing modes become their corresponding letters-only mode after removing spaces.
MODES = ("letters", "folded_letters")
MODE_ALIASES = {"letters": "letters", "spaces": "letters",
                "folded_letters": "folded_letters", "folded_spaces": "folded_letters"}

# Explicit before any sampling. Related Bible editions, Kalevala translations,
# the Kanteletar material and the two Finlex archives stay together by family.
EDITION_PLAN = {
    "Douay–Rheims 1899": ("en", "formulaic", "train", "Bible", "numbered verse"),
    "Finnish 1933/38 HELFI": ("fi", "formulaic", "train", "Bible", "numbered verse"),
    KJV: ("en", "formulaic", "train", "Bible", "numbered verse"),
    "PG13341": ("en", "formulaic", "heldout", "Watts", "numbered hymn stanza"),
    "US Constitution, Archives": ("en", "formulaic", "train", "US Constitution", "body clause paragraph"),
    "Book of Common Prayer 1662, FPEC": (
        "en", "formulaic", "heldout", "Book of Common Prayer", "non-rubric prayer and lection blocks"),
    "PG48751": ("fi", "formulaic", "heldout", "Finnish incantations", "verse sentence"),
    "PG65851": ("fi", "formulaic", "heldout", "Finnish proverbs", "punctuation-terminated proverb lines"),
    "Finlex 94-001/1919": (
        "fi", "formulaic", "train", "Finlex", "first subsection preview by numbered section"),
    "Finlex 39-001/1889": (
        "fi", "formulaic", "train", "Finlex", "first subsection preview by numbered section"),
    "PG5186": ("en", "ordinary", "heldout", "Kalevala", "verse sentence"),
    "PG7000": ("fi", "ordinary", "heldout", "Kalevala", "verse sentence"),
    "PG7078": ("fi", "ordinary", "heldout", "Kanteletar", "verse sentence"),
    "PG45985": ("fi", "ordinary", "heldout", "Kanteletar", "ordinary blank-delimited source blocks"),
    "PG3361": ("en", "ordinary", "train", "Chesterfield", "whole address from salutation or after dateline"),
    "PG45500": ("fi", "ordinary", "train", "Finnish letters", "whole address from salutation or after dateline"),
    "PG18": ("en", "ordinary", "heldout", "Federalist", "whole address from salutation or after dateline"),
    "PG18269": ("en", "ordinary", "train", "Pascal", "numbered Pensées fragment"),
    "PG19": ("en", "ordinary", "train", "Hiawatha", "ordinary blank-delimited source blocks"),
    "PG3152": ("en", "ordinary", "heldout", "Junior Classics", "ordinary blank-delimited source blocks"),
    "PG49600": ("fi", "ordinary", "train", "Maamme kirja", "ordinary blank-delimited source blocks"),
}
EXCLUSIONS = {
    "1875 parallel segmentations": "Use exactly one segmentation per edition to avoid weighting repeated text.",
    "1877 Noita transcriptions": "Separate puzzle-related texts outside the public literary and legal sampling classes.",
    "1877 Newton transcriptions": "One unit per section, of which two are Latin.",
}


@dataclass(frozen=True)
class Edition:
    name: str
    language: str
    kind: str
    split: str
    family: str
    segmentation: str
    raw_units: int
    windows: tuple

    @property
    def stratum(self):
        return f"{self.language}_{self.kind}"


def verify_asset(record):
    path = record["path"]
    assert pin(path) == {key: record[key] for key in ("path", "bytes", "sha256")}, path


def psalm_units():
    with ZipFile(KJV_PATH) as archive:
        lines = archive.read("eng-kjv_vpl.txt").decode("utf-8-sig").splitlines()
    units = []
    for line in lines:
        match = re.fullmatch(r"(PSA \d+:\d+) (.+)", line)
        if match:
            units.append(match.groups())
    assert len(units) > 2400
    return prior.Pool(KJV, "en", "scripture", "numbered verse", units)


def blocks(pool):
    # Bible book and prayer section seams are hard boundaries. Other editions
    # use successive 200-unit source windows in the audited segmentation order.
    def document(unit):
        if pool.kind == "scripture":
            return unit[0].split()[0]
        if pool.kind == "liturgy":
            return unit[0].rsplit("/", 1)[0]
        return pool.edition

    for _, group in groupby(pool.units, document):
        units = list(group)
        for start in range(0, len(units), WINDOW_SIZE):
            yield units[start:start + WINDOW_SIZE]


def make_edition(pool):
    language, kind, split, family, segmentation = EDITION_PLAN[pool.edition]
    assert pool.lang == language and pool.segmentation == segmentation
    windows = []
    for block in blocks(pool):
        words = [prior.normalize(raw, "letters") for _, raw in block]
        natural = [word for word in words if len(word) >= MIN_LETTERS]
        if len(natural) >= SET_SIZE:
            windows.append(tuple(natural))
    assert windows, f"{pool.edition} has no eligible sampling window"
    return Edition(pool.edition, language, kind, split, family, segmentation,
                   len(pool.units), tuple(windows))


def editions(audit=True):
    tree_manifest = load(TREE_MANIFEST)
    passage_manifest = load(PASSAGE_MANIFEST)
    kjv_asset, = (row for row in passage_manifest["assets"] if row["path"] == KJV_PATH)
    for row in [*tree_manifest["assets"], kjv_asset]:
        verify_asset(row)
    assets = {}
    main = list(prior.main_pools(assets))
    practice = list(prior.heldout_pools(assets))
    assert sorted(assets.values(), key=lambda row: row["path"]) == sorted(
        tree_manifest["assets"], key=lambda row: row["path"])
    if audit:
        assert prior.audit(main) == tree_manifest["scan"]
        assert prior.audit(practice) == tree_manifest["heldout"]
        kjv_manifest = [row for row in passage_manifest["cells"] if row["edition"] == KJV]
        assert all(row["chunks"] == 150 for row in kjv_manifest) and kjv_manifest
    pools = [pool for pool in [*main, *practice, psalm_units()]
             if pool.segmentation == EDITION_PLAN[pool.edition][4]]
    assert {pool.edition for pool in pools} == EDITION_PLAN.keys() and len(pools) == len(EDITION_PLAN)
    return tuple(make_edition(pool) for pool in pools)


def roster(sources):
    groups = defaultdict(list)
    for source in sources:
        groups[source.split, source.stratum].append(source)
    assert len(groups) == 8 and all(len(group) >= 2 for group in groups.values())
    assert not ({source.family for source in sources if source.split == "train"}
                & {source.family for source in sources if source.split == "heldout"})
    return groups


def describe(source):
    return {
        "edition": source.name, "language": source.language, "kind": source.kind,
        "split": source.split, "family": source.family, "segmentation": source.segmentation,
        "raw_units": source.raw_units, "windows": len(source.windows),
        "eligible_units": sum(map(len, source.windows)),
        "window_sizes": [len(window) for window in source.windows],
        "normalized_windows_sha256": prior.digest(source.windows),
    }
