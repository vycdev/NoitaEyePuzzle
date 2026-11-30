"""Fetch public books and extract 30-token editorial starts."""

from collections import Counter, defaultdict
from dataclasses import dataclass
import json
import re
import unicodedata
from urllib.error import URLError
from urllib.request import Request, urlopen
from zipfile import ZipFile

from ctr2129_protocol import ROOT, WORK, check, pin
from ctr2129_tree import DEPTH, TOKEN_MAP, Unit

LANGUAGES = ("EN", "FI", "DE", "FR", "ES")
MEGABYTE = 1_000_000
DOWNLOAD_BUDGET = 300 * MEGABYTE
LOCAL_BOOKS = {
    "opentree_2126": ((308, "EN"), (345, "EN"), (13445, "FI"), (13663, "FI")),
    "eyebank_2125": ((21137, "EN"), (44423, "FI")),
    "bankvariant_2128": ((139, "EN"), (16365, "FI"),
                         (95, "EN"), (14956, "FI"), (1695, "EN"), (13845, "FI")),
}
GUTENBERG = (
    (8230, "EN", "World English Bible: Leviticus"),
    (8231, "EN", "World English Bible: Numbers"),
    (21000, "DE", "Faust. Eine Tragödie"),
    (56327, "FR", "Fables de La Fontaine"),
    (66480, "FR", "Le Merveilleux voyage de Nils Holgersson à travers la Suède"),
    (2000, "ES", "Don Quijote"),
)
VERSE_BOOKS = (
    ("fraLSG", "FR", "Louis Segond 1910"),
    ("spaRV1909", "ES", "Reina-Valera 1909"),
    ("eng-web", "EN", "World English Bible Classic"),
    ("eng-rv", "EN", "Revised Version 1895"),
    ("deu1912", "DE", "Lutherbibel 1912"),
)
FINNISH_URL = "https://api.getbible.net/v2/finnish1776.json"
SUPPLEMENTAL_LOCAL = (
    ("near_class_recovery_gate_20261025", 1342, "EN"),
    ("near_class_replication_20261025", 11940, "FI"),
    ("near_class_recovery_gate_20261025", 13691, "FI"),
    ("near_class_recovery_gate_20261025", 13920, "FI"),
    ("near_class_recovery_gate_20261025", 36190, "FI"),
)

BORDER = re.compile(r"^\*\*\*[^\S\n]*(START|END) OF [^\n]+$", re.M | re.I)
PARAGRAPH = re.compile(r"\n[ \t]*\n(?:[ \t]*\n)*")
SENTENCE = re.compile(r"""[.!?…]+(?:["'”’»»)}\]]+)?(?=\s|$)""")
NON_ASCII_LETTERS = str.maketrans({"ß": "ss", "æ": "ae", "œ": "oe", "ø": "o",
                                  "ł": "l", "đ": "d", "ð": "d", "þ": "th"})
SEPARATORS = re.compile(r"[^a-z]+")


@dataclass
class Book:
    id: str
    language: str
    contents: str
    units: list[Unit]
    receipt: dict


def compact_tokens(text, *, strict=True):
    value = unicodedata.normalize("NFKD", text.lower().translate(NON_ASCII_LETTERS))
    bare = "".join(c for c in value if not unicodedata.combining(c))
    if strict and any(c.isalpha() and not "a" <= c <= "z" for c in bare):
        return None
    return SEPARATORS.sub(" ", bare).strip().encode("ascii").translate(TOKEN_MAP)


def sections(text, separators):
    start = 0
    for split in separators.finditer(text):
        yield start, text[start:split.start()]
        start = split.end()
    yield start, text[start:]


def units(book, text, *, verse_lines=False):
    by_start = defaultdict(set)
    counts = Counter()
    heads = {}

    def add(kind, start, unit):
        leading = len(unit) - len(unit.lstrip())
        start += leading
        unit = unit[leading:]
        counts[f"{kind}_seen"] += 1
        tokens = compact_tokens(unit)
        if tokens is None:
            counts[f"{kind}_unmapped"] += 1
        elif len(tokens) < DEPTH:
            counts[f"{kind}_short"] += 1
        else:
            # Merge co-located starts whose first 30 tokens agree. Keep both
            # variants if a sentence boundary changes the 30-token projection.
            key = start, tokens[:DEPTH]
            by_start[key].add(kind)
            heads[key] = tokens[:DEPTH]
            counts[f"{kind}_eligible"] += 1

    line_start = 0
    for line in text.splitlines(keepends=True):
        add("line", line_start, line)
        line_start += len(line)
    for start, paragraph in sections(text, PARAGRAPH):
        if not verse_lines:
            add("paragraph", start, paragraph)
        for relative, sentence in sections(paragraph, SENTENCE):
            add("sentence", start + relative, sentence)
    output = [Unit(book, k[0], tuple(sorted(tags)), heads[k])
              for k, tags in sorted(by_start.items())]
    return output, dict(counts)


def download(name, urls, stop):
    cache = WORK / "books"
    cache.mkdir(exist_ok=True)
    filename = cache / name
    where = filename.with_suffix(".url")
    if filename.exists() and where.exists():
        return filename, where.read_text().strip()
    errors = []
    for url in urls:
        check(stop)
        try:
            request = Request(url, headers={"User-Agent": "NoitaEyePuzzle public-domain corpus research"})
            with urlopen(request, timeout=25) as response:
                payload = response.read(20 * MEGABYTE + 1)
            if not 1000 < len(payload) <= 20 * MEGABYTE or payload.lstrip().startswith(b"<!DOCTYPE"):
                raise ValueError("Unexpected download body")
            size = sum(p.stat().st_size for p in cache.iterdir() if p.is_file())
            if size + len(payload) > DOWNLOAD_BUDGET:
                raise OSError("Corpus download budget exhausted")
            filename.write_bytes(payload)
            where.write_text(url + "\n")
            return filename, url
        except (OSError, URLError, ValueError) as exc:
            errors.append(f"{url}: {exc}")
    raise FileNotFoundError("; ".join(errors))


def pg_urls(number):
    digits = "/".join(str(number)[:-1])
    std = f"https://www.gutenberg.org/cache/epub/{number}/pg{number}.txt"
    mirror = f"https://mirrors.xmission.com/gutenberg/{digits}/{number}/{number}"
    return [std, mirror + "-0.txt", mirror + "-8.txt", mirror + ".txt"]


def pg_body(path):
    payload = path.read_bytes()
    try:
        encoding = "utf-8-sig"
        raw = payload.decode(encoding)
    except UnicodeDecodeError:
        encoding = "latin-1"
        raw = payload.decode(encoding)
    raw = raw.replace("\r\n", "\n").replace("\r", "\n")
    borders = list(BORDER.finditer(raw))
    if len(borders) < 2 or [g[1].upper() for g in borders[:2]] != ["START", "END"]:
        raise ValueError(f"Missing Gutenberg markers in {path.name}")
    title = re.search(r"^Title:\s*([^\n]+)", raw[:borders[0].start()], re.M)
    declared = re.search(r"^Language:\s*([^\n]+)", raw[:borders[0].start()], re.M)
    return (raw[borders[0].end():borders[1].start()], encoding,
            title[1].strip() if title else None, declared[1].strip() if declared else None)


def load_books(stop):
    books, excluded = {}, []
    manifest = []

    def save(book, language, text, *, verse_lines=False, **meta):
        check(stop)
        harvested, sizes = units(book, text, verse_lines=verse_lines)
        assert harvested
        receipt = dict(id=book, language=language, units=len(harvested), unit_counts=sizes, **meta)
        manifest.append(receipt)
        books[book] = Book(book, language, text, harvested, receipt)

    def open_pg(number, language, path, url, title=None):
        text, encoding, header_title, declared = pg_body(path)
        expected = dict(EN="English", FI="Finnish", DE="German", FR="French", ES="Spanish")
        if declared and expected[language].lower() not in declared.lower():
            raise ValueError(f"Gutenberg {number} language {declared!r}")
        print(f"Source pg{number} {language}", flush=True)
        save(f"pg{number}", language, text, title=title or header_title,
             catalog=f"https://www.gutenberg.org/ebooks/{number}", url=url,
             format="Gutenberg plain text", encoding=encoding, file=pin(path))

    for step, menu in LOCAL_BOOKS.items():
        locations = ROOT / f"results/{step}_20261130/generated/books"
        for number, language in menu:
            path = locations / f"pg{number}.txt"
            if path.exists():
                where = path.with_suffix(".url")
                open_pg(number, language, path, where.read_text().strip() if where.exists() else None)
            else:
                excluded.append(dict(id=f"pg{number}", reason="Local book absent", path=str(path)))

    for number, language, title in GUTENBERG:
        try:
            path, url = download(f"pg{number}.txt", pg_urls(number), stop)
            open_pg(number, language, path, url, title)
        except (FileNotFoundError, ValueError) as exc:
            excluded.append(dict(id=f"pg{number}", reason=str(exc)))

    for directory, number, language in SUPPLEMENTAL_LOCAL:
        path = ROOT / f"results/{directory}/generated/sources/pg{number}.txt"
        if path.exists():
            open_pg(number, language, path, None)
        else:
            excluded.append(dict(id=f"pg{number}", reason="Local book absent", path=str(path)))

    def verses(book, language, rows, **meta):
        parts = []
        for i, (chapter, content) in enumerate(rows):
            if i and rows[i-1][0] != chapter:
                parts.append("")
            parts.append(content)
        save(book, language, "\n".join(parts), verse_lines=True, verses=len(rows), **meta)

    for edition, language, title in VERSE_BOOKS:
        try:
            url = f"https://ebible.org/Scriptures/{edition}_vpl.zip"
            path, _ = download(f"{edition}.zip", [url], stop)
            with ZipFile(path) as archive:
                member = next(name for name in archive.namelist() if name.endswith("_vpl.txt"))
                raw = archive.read(member).decode("utf-8-sig")
            lines = defaultdict(list)
            for line in raw.splitlines():
                match = re.match(r"^([A-Z0-9]{3})\s+(\d+):(\d+)\s+(.*)$", line)
                if match:
                    # Each verse is an editorial line, numbered metadata is excluded.
                    lines[match[1]].append((match[2], match[4]))
            if not lines:
                raise ValueError(f"No verse rows in {member}")
            source_file = pin(path)
            for canon, rows in lines.items():
                verses(f"{edition}-{canon}", language, rows, title=f"{title}: {canon}",
                       url=url, catalog=f"https://ebible.org/bible/details.php?id={edition}",
                       encoding="utf-8-sig", format="VPL line text; canonical chapter breaks",
                       member=member, file=source_file)
            print(f"Source {edition} {language}: {len(lines)} books", flush=True)
        except (FileNotFoundError, ValueError, StopIteration) as exc:
            excluded.append(dict(id=edition, reason=str(exc)))
    try:
        path, url = download("finnish1776.json", [FINNISH_URL], stop)
        data = json.loads(path.read_bytes())
        source_file = pin(path)
        for book in data["books"]:
            rows = [(chapter["chapter"], verse["text"])
                    for chapter in book["chapters"] for verse in chapter["verses"]]
            verses(f"finnish1776-{book['nr']}", "FI", rows, title=f"Biblia 1776: {book['name']}",
                   url=url, catalog="https://arc.dbs.org/data/scripture/FINOCB/index.html",
                   encoding="utf-8", format="GetBible JSON canonical book and verse", file=source_file)
        print(f"Source finnish1776 FI: {len(data['books'])} books", flush=True)
    except (FileNotFoundError, ValueError, KeyError, TypeError) as exc:
        excluded.append(dict(id="finnish1776", reason=str(exc)))
    assert {b.language for b in books.values()} == set(LANGUAGES), excluded
    return books, manifest, excluded
