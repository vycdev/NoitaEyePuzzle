"""Capture and alias-check public prose for the TIETRIM360 practice cohort."""
from hashlib import sha256
from html import unescape
from pathlib import Path
from urllib.parse import quote
from zipfile import ZipFile
import re
import unicodedata

from bs4 import BeautifulSoup
from ro1475_sources import ATTRIBUTE, FI_MEMBER, fetch
from sc1409_replay_io import pin, read, verify, write

WORK = Path("generated/tt1554")
OUT = Path("results/tietrim360_1554_20261121")
CACHE = Path("generated/ro1475/sources")
PUBLIC_1551 = Path("notes/COREGATE360_20261121.md")
EXPORT_HISTORY = Path("results/copytie29_1544_20261121/INPUTS.json")
RESERVATIONS = (
    Path("results/gate391_1542_20261121/SOURCE_RESERVATION.json"),
    Path("results/eyegate360_1547_20261121/SOURCE_RESERVATION.json"),
    Path("results/eyegate360_1547_20261121/replacement/SOURCE_RESERVATION.json"),
)
HISTORY = (
    Path("results/eyegeom_1279_20261110/SOURCES.json"),
    EXPORT_HISTORY,
    Path("results/tiecore360_1549_20261121/PINS.json"),
    *RESERVATIONS,
    PUBLIC_1551,
)
EN = (
    ("The Romance of Runnibede", "Steele Rudd", "2400221",
     "https://gutenberg.net.au/ebooks24/2400221h.html", ("Arthur Hoey Davis",)),
    ("Three Years With Thunderbolt", "Ambrose Pratt", "1305801",
     "https://gutenberg.net.au/ebooks13/1305801h.html", ("William Monckton",)),
    ("The Genesis of Queensland", "Henry Stuart Russell", "1305181",
     "https://gutenberg.net.au/ebooks13/1305181h.html", ()),
)
FI = (
    ("Hildred", "Fredrika Runeberg", ("Fredrika Tengström",), ("Kuvauksia ja unelmia",)),
    ("Halla", "Ina Lange", ("Ina Forstén",), ("Erämaan ja saariston tarinoita", "Från ödemark och skärgård")),
    ("Gunnel", "Pelle Molin", ("Per Johan Molin",), ("Ådalens poesi",)),
    ("Kuoleva lapsi", "Minna Canth", ("Ulrika Wilhelmina Johnson",), ("Lyhyitä kertomuksia",)),
    ("Hirsalassa", "Ina Lange", ("Ina Forstén",), ("Erämaan ja saariston tarinoita", "Från ödemark och skärgård")),
    ("Juhana Flemingin viimeinen päivä", "Jalmari Finne", ("Adolf Jalmari Finne",), ()),
)


def normalize(value):
    return " ".join(re.findall(r"[a-z0-9]+", "".join(c for c in unicodedata.normalize(
        "NFKD", value.casefold()) if not unicodedata.combining(c))))


def contains(haystack, alias):
    return f" {normalize(alias)} " in f" {haystack} "


def catalogue_titles():
    # The two full cache snapshots were also the 1547/1551 candidate pools.
    snapshots = read(RESERVATIONS[1])["cache"]
    pg = CACHE / "GUTINDEX.ALL"
    fi = CACHE / "nlfcl-fi-vrt.zip"
    for path in (pg, fi):
        frozen = next(p for p in snapshots if Path(p["path"]).name == path.name)
        verify(dict(frozen, path=str(path)))
    items = []
    with ZipFile(fi) as archive, archive.open(FI_MEMBER) as stream:
        for line in stream:
            if line.startswith(b"<text "):
                row = dict(ATTRIBUTE.findall(line.decode("utf-8")))
                if row.get("title"):
                    items.append(normalize(unescape(row["title"])))
    return normalize(pg.read_text(encoding="utf-8-sig")), items, [
        dict(next(p for p in snapshots if Path(p["path"]).name == path.name), path=str(path))
        for path in (pg, fi)]


def paragraphs(raw, title, author, language):
    doc = BeautifulSoup(raw, "html.parser")
    content = doc.select_one("#mw-content-text .mw-parser-output") if language == "fi" else doc.body
    if content is None and language == "fi":
        content = doc.select_one(".mw-parser-output")
    if content is None:
        raise ValueError("Body not found")
    header = normalize(content.get_text(" ", strip=True)[:5500])
    if not all(contains(header, phrase) for phrase in (title, author)):
        raise ValueError("Title or author absent from the public edition header")
    if language == "fi" and content.select_one('a[href*="gutenberg.org/"]'):
        raise ValueError("Wikisource edition points to a Project Gutenberg source")
    for block in content.select("table, script, style, .reflist, .mw-references-wrap, sup, .ws-noexport"):
        block.decompose()
    first_chapter = (next((node for node in content.select("h2, h3, h4, h5")
                           if re.match(r"^chapter (?:i|1)\b", normalize(node.get_text(" ", strip=True)))), None)
                     if language == "en" else None)
    nodes = first_chapter.find_all_next("p") if first_chapter is not None else content.select("p")
    rows = [node.get_text(" ", strip=True) for node in nodes]
    whole = []
    for row in rows:
        if re.match(r"^(?:Lähde:|This eBook was|Project Gutenberg Australia|End of (?:the|this))", row, re.I):
            if whole:
                break
            continue
        if len(row.split()) >= 4 and not row.startswith(("Kirjoittanut", "Sisältyy kokoelmaan")):
            whole.append(row)
    body = "\n\n".join(whole) + "\n"
    if len(normalize(body)) <= (5000 if language == "fi" else 25000):
        raise ValueError("Public prose body too short")
    return body


def reserve(plant_order):
    assert not (OUT / "SOURCE_RESERVATION.json").exists()
    pg, nlf, snapshots = catalogue_titles()
    history = {path: normalize(path.read_text()) for path in HISTORY}
    # Exclude all four publicly reported 1551 titles and identities, without
    # accessing the long job, its checkout or its packet and source directory.
    assert all(contains(history[PUBLIC_1551], phrase) for phrase in (
        "Orthodoxy Its Truths and Errors", "The Magic Speech Flower", "Hottentotit", "Suuri rikos"))
    rejected, books = [], {}
    for label in plant_order:
        language = label[:2]
        candidates = EN if language == "en" else FI
        for item in candidates:
            title, author = item[:2]
            if language == "en":
                edition, url, authors = item[2:]
                identity = f"PGA:{edition}"
                aliases = (title,)
            else:
                authors, collections = item[2:]
                edition = title.replace(" ", "_")
                url = "https://fi.wikisource.org/wiki/" + quote(edition)
                identity = f"WS:fi:{edition}"
                aliases = (title, *collections)
            if any(author == b["author"] for b in books.values()):
                continue
            candidate = dict(id=identity, title=title, author=author, title_aliases=aliases,
                             author_aliases=(author,*authors), language=language, url=url)
            hits = [str(path) for path, data in history.items()
                    if any(contains(data, alias) for alias in (*aliases, author, *authors, identity))]
            if any(contains(pg, alias) for alias in aliases):
                hits.append("GUTINDEX.ALL title or series alias")
            if any(any(contains(line, alias) for alias in aliases) for line in nlf):
                hits.append("NLF title or collection alias")
            if hits:
                rejected.append(dict(label=label, id=identity, matches=hits))
                continue
            try:
                raw = fetch(url, 3_000_000, seconds=20)
                body = paragraphs(raw, title, author, language)
            except (ValueError, OSError) as error:
                rejected.append(dict(label=label, id=identity, error=str(error)))
                continue
            directory = WORK / "sources" / label
            directory.mkdir(parents=True, exist_ok=True)
            original, cleaned = directory / "capture.html", directory / "body.txt"
            original.write_bytes(raw)
            cleaned.write_text(body, encoding="utf-8")
            candidate.update(raw=pin(original), body=pin(cleaned),
                             normalized_sha256=sha256(normalize(body).encode()).hexdigest())
            assert all(candidate["normalized_sha256"] != b["normalized_sha256"] for b in books.values())
            books[label] = candidate
            print("Reserved", label, identity, title, flush=True)
            break
        else:
            raise RuntimeError(f"No verified fresh source for {label}: {rejected}")
    write(OUT / "SOURCE_RESERVATION.json", dict(books=books, rejected=rejected,
                                              prior_receipts=[pin(path) for path in HISTORY],
                                              full_catalogues=snapshots, nlf_title_records=len(nlf)))
