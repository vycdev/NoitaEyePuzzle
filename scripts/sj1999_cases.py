"""Use eight held-out public editions with the archived practice recipe."""
from hashlib import sha256
from urllib.request import urlopen
from unittest.mock import patch

from cz1760_packets import practice_recipe
from ft1578_runtime import ROOT, pin, read, verify, write
from nj1775_run import parse_body
from ra1941_model import A
from ra1941_practice import tokens
import ws1993_cases

BOOKS = {
    "EN1": (2081, "The Blithedale Romance", "Nathaniel Hawthorne", "", "utf-8-sig"),
    "EN2": (34219, "The Enchanted Castle", "E. Nesbit", "-0", "utf-8-sig"),
    "EN3": (619, "The Warden", "Anthony Trollope", "-8", "latin1"),
    "EN4": (144, "The Voyage Out", "Virginia Woolf", "-0", "utf-8-sig"),
    "FI1": (43000, "Mennyt", "Santeri Alkio", "-0", "utf-8-sig"),
    "FI2": (11879, "Vaaralla", "Teuvo Pakkala", "-0", "utf-8-sig"),
    "FI3": (79289, "Sirkus ja pyhimys", "Joel Lehtonen", "-0", "utf-8-sig"),
    "FI4": (21265, "Pohjavirtoja", "Marja Salmela", "-8", "latin1"),
}
CONTROL_SOURCES = ("EN1", "FI1")


def get_book(path, url):
    if not path.exists():
        with urlopen(url, timeout=30) as response:
            data = response.read(4_000_001)
        assert 1_000 < len(data) <= 4_000_000
        path.write_bytes(data)


def book_plan(directory):
    directory.mkdir(parents=True, exist_ok=True)
    books = {}
    for tag, (eid, title, author, suffix, encoding) in BOOKS.items():
        path = directory / f"pg{eid}.txt"
        digits = "/".join(str(eid)[:-1])
        url = f"https://mirrors.xmission.com/gutenberg/{digits}/{eid}/{eid}{suffix}.txt"
        get_book(path, url)
        raw = path.read_text(encoding=encoding)
        header, prose = parse_body(raw)
        language = "English" if tag.startswith("EN") else "Finnish"
        if "Language:" in header:
            assert f"Language: {language}" in header
        else:
            assert f"EBOOK {eid} ***" in raw[:800]
        assert len(prose) >= 25_000
        books[tag] = dict(id=eid, title=title, author=author, language=language, encoding=encoding,
                          catalog=f"https://www.gutenberg.org/ebooks/{eid}", fetch_url=url,
                          raw=pin(path), normalized_chars=len(prose),
                          normalized_sha256=sha256(prose.encode()).hexdigest())
    assert len({spec["normalized_sha256"] for spec in books.values()}) == len(books)
    return books


def prepared_source(plan):
    frame = read(ROOT / plan["frame"]["path"])["framing"]
    openings = [tuple(pair) for pair in frame["opening_pairs"]]
    recipe = practice_recipe(openings, frame["opening_tree"])
    recipe["A"] = A
    corpora = {}
    for edition, book in plan["books"].items():
        path = ROOT / book["raw"]["path"]
        get_book(path, book["fetch_url"])
        verify(book["raw"])
        body = parse_body(path.read_text(encoding=book["encoding"]))[1]
        assert sha256(body.encode()).hexdigest() == book["normalized_sha256"]
        corpora[edition] = tokens(body[len(body) // 4:3 * len(body) // 4])
    return frame["lengths"], openings, recipe, corpora


def generate(plan, directory):
    with patch.object(ws1993_cases, "prepared_source", prepared_source):
        paths, evaluator, draws = ws1993_cases.generate(plan, plan["plants"], directory, plan["k"])
    packets = {}
    for tag, path in paths.items():
        data = read(path)
        assert data["width"] == [16, 16]
        data["width"] = 16
        write(path, data)
        packets[tag] = data
    return paths, evaluator, draws, packets
