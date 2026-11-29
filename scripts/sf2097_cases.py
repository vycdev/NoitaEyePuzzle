"""Draw practice sheets using the existing 30-cell Separator generator."""
from collections import Counter
from itertools import pairwise
from random import Random
from urllib.error import URLError
from urllib.request import urlopen
from unittest.mock import patch

import cd2089_run as plants
from cd2089_banks import GEOMETRY, digest, tree_ok
from wc2048_sheets import DRAW_LIMIT
from ft1578_runtime import ROOT, free_disk, pin, read, verify, write
from sf2097_run import OUT, RESERVE, SIZES, WORK, time_left
from wl2011_cases import source_parts

DEV_BOOKS = {"D1": (79804, "EN"), "D2": (79524, "FI"), "D3": (79855, "EN"), "D4": (79287, "FI")}
DEV_FALLBACKS = {"D2a": (79082, "FI"), "D2b": (77995, "FI"),
                 "D4a": (79953, "FI"), "D4b": (79949, "FI")}
SOURCE_TRIES = 8
GATE_BOOKS = {"A": (79738, "EN"), "B": (77995, "FI"), "C": (39217, "EN"), "D": (79082, "FI")}
HOLDOUT_PINS = (
    "results/cribdrag_2089_20261129/PILOT_PLAN.json",
    "results/panel30_2020_20261128/FREEZE.json",
    "results/seedjoin_1999_20261128/FREEZE.json",
    "results/joinlow_1966_20261128/FREEZE.json",
    "results/symbreak_2005_20261128/FREEZE.json",
    "results/windowmove_2068_20261129/INTAKE_BUILD.json",
)
DRAW_RULE = ("Two English and two Finnish books in the declared order. Draw four independent "
             "uniform sizes from 8–16. Reject the tuple unless it includes 16. No outcome selection.")


def check():
    if time_left() <= RESERVE:
        raise TimeoutError("Awake deadline reached with closeout reserve")


def draw_sizes(root, labels):
    rng = Random(plants.seed(root, "sizes"))
    for _ in range(1000):
        values = [rng.choice(SIZES) for _ in labels]
        if 16 in values:
            return dict(zip(labels, values, strict=True))
    raise RuntimeError("Size-16 condition not met in 1,000 draws")


def books(selected):
    directory = WORK / "books"
    directory.mkdir(exist_ok=True)
    records = {name: (ROOT / name).read_text() for name in HOLDOUT_PINS}
    chosen = {}
    for label, (book, lang) in selected.items():
        assert all(f'"id": {book}' not in record and f"pg{book}." not in record
                   for record in records.values())
        check()
        path = directory / f"pg{book}.txt"
        urls = [f"https://www.gutenberg.org/cache/epub/{book}/pg{book}.txt",
                f"https://mirrors.xmission.com/gutenberg/{'/'.join(str(book)[:-1])}/{book}/{book}-0.txt"]
        cache = path.with_suffix(".download.json")
        saved = read(cache)
        if saved is None:
            failures = []
            for url in urls:
                try:
                    free_disk()
                    with urlopen(url, timeout=25) as response:
                        data = response.read(2_000_001)
                    raw = data.decode("utf-8-sig")
                    if not (30_000 <= len(data) <= 2_000_000 and
                            "*** START OF THE PROJECT GUTENBERG EBOOK" in raw and
                            "*** END OF THE PROJECT GUTENBERG EBOOK" in raw):
                        raise ValueError("Unexpected text format")
                except (OSError, ValueError, URLError) as exc:
                    failures.append(f"{url}: {exc}")
                    continue
                path.write_bytes(data)
                saved = dict(file=pin(path), url=url)
                write(cache, saved)
                break
            if saved is None:
                raise RuntimeError("; ".join(failures))
        verify(saved["file"], path)
        chosen[label] = dict(saved, id=book, lex_limit=12 if lang == "EN" else 16,
                             language=lang, catalog=f"https://www.gutenberg.org/ebooks/{book}")
    return chosen


def draw(root, label, book, size, fallbacks=()):
    geometry = read(GEOMETRY)
    parts = source_parts(geometry)
    rejections = []
    with patch.object(plants, "check", check):
        for candidate in (book, *fallbacks):
            for attempt in range(SOURCE_TRIES):
                source_root = root if attempt == 0 else digest([root, label, "source-retry", attempt])
                try:
                    plain, detail = plants.draw_plain(candidate, source_root, label, geometry, parts)
                except RuntimeError as error:
                    if not str(error).startswith(f"{label} exhausted {DRAW_LIMIT} lexical draws"):
                        raise
                    rejections.append(dict(book=candidate["id"], attempt=attempt, reason=str(error)))
                    continue
                key, glyphs, retries = plants.draw_cipher(plain, root, label, size)
                assert tree_ok(glyphs, geometry) and tree_ok(plain, geometry)
                return dict(key=key, plaintext=plain, glyphs=glyphs, source=detail,
                            source_root_retry=attempt, source_rejections=rejections,
                            move_draws=retries, size=size)
    raise RuntimeError(f"Source generation exhausted for {label}: {rejections}")


def packet_at(path, glyphs, opening):
    path.parent.mkdir(exist_ok=True, parents=True)
    value = plants.packet(glyphs, opening)
    # Zero denotes absent size information in the portfolio manifest. Each
    # child receives its own complete fixed-size or range hypothesis.
    value["width"] = 0
    if path.exists():
        assert read(path) == value
    else:
        write(path, value)
    return pin(path)


def full_shuffle(glyphs, root, label):
    rng = Random(plants.seed(root, label))
    shuffled = []
    for body in glyphs:
        permitted = body[:]
        for _ in range(10_000):
            rng.shuffle(permitted)
            if all(a != b for a, b in pairwise(permitted)):
                break
        else:
            raise RuntimeError("No zero-double shuffle within draw limit")
        assert Counter(permitted) == Counter(body)
        shuffled.append(permitted)
    assert not tree_ok(shuffled, read(GEOMETRY))
    return shuffled


def practice_controls(root, answers):
    first, second, third = (answers[label] for label in DEV_BOOKS if label != "D4")
    geometry = read(GEOMETRY)
    first_pattern, second_pattern, third_pattern = (plants.pattern(case["plaintext"])
                                                   for case in (first, second, third))
    with patch.object(plants, "check", check):
        [miss] = plants.misses(third["plaintext"], geometry, root, "near", 1, {digest(third_pattern)})
    return {
        "full-shuffle": (full_shuffle(first["glyphs"], root, "full-shuffle"), first_pattern, None, {}),
        "tree-shuffle": (plants.shuffle(second["glyphs"], root, "tree-shuffle", geometry),
                         second_pattern, None, {}),
        "near": (third["glyphs"], miss[0], third, miss[1]),
    }
