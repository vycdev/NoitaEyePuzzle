"""Reserve public prose outside the earlier source catalogues and selections."""
from hashlib import sha256
from html import unescape
from pathlib import Path
from urllib.parse import quote, urljoin, urlsplit
from zipfile import ZipFile
import re

from bs4 import BeautifulSoup
from ro1475_sources import ATTRIBUTE, FI_MEMBER, fetch
from tt1554_sources import contains, normalize, paragraphs

from cr1558_common import CONSTRUCTION, OUT, TRIMMED, WORK, pin, read, verify, write

RESERVATIONS = (
    Path("results/gate391_1542_20261121/SOURCE_RESERVATION.json"),
    Path("results/eyegate360_1547_20261121/SOURCE_RESERVATION.json"),
    Path("results/eyegate360_1547_20261121/replacement/SOURCE_RESERVATION.json"),
    TRIMMED / "SOURCE_RESERVATION.json",
)
PUBLIC_1551 = Path("notes/COREGATE360_20261121.md")
HISTORY = (
    Path("results/eyegeom_1279_20261110/SOURCES.json"),
    CONSTRUCTION,
    Path("results/tiecore360_1549_20261121/PINS.json"),
    Path("notes/TIEBLIND360_20261121.md"),
    PUBLIC_1551,
    *RESERVATIONS,
)
EN = (
    ("The Golden South", "Kathleen Lambert", "2300951", ("Lyth",),
     ("The Golden South Memories of Australian Home Life from 1843 to 1888",
      "Memories of Australian Home Life from 1843 to 1888")),
    ("The League of Five", "Aidan de Brune", "1700951", ("Herbert Charles Cull", "Herbert Cull"), ()),
    ("The Secret of the Australian Desert", "Ernest Favenc", "2300221", (),
     ("The Burning Mountain of the Interior",)),
    ("Out There", "James Edward Muddock", "1500941", ("Dick Donovan", "Joyce Emmerson Preston Muddock"),
     ("Out There A Romance of Australia",)),
    ("Kirkham's Find", "Mary Gaunt", "0200581", ("Mary Eliza Bakewell Gaunt",), ()),
    ("The Coming of the British to Australia 1788 to 1829", "Ida Lee", "0900091",
     ("Mrs Charles Bruce Marriott", "Ida Louisa Lee"), ("The Coming of the British to Australia",)),
    ("Short Stories Volume 2", "John Arthur Barry", "1301631", ("John A Barry",),
     ("The Last Voyage of Martin Vallance", "Cleverly Caught", "Courtney's Diamond",
      "The Lady Macquarie", "Baleston's Secret Reef")),
)
FI = (
    ("Juhana Flemingin viimeinen päivä", "Jalmari Finne", ("Adolf Jalmari Finne",),
     ("Juhana Flemingin viimeinen paiva", "Helsingin Kaiku no 20 21 1913"), False),
    ("Urhot", "Kaarle Karikko", ("Kario", "Karikko Kaarle", "Carl Karikko"),
     ("Urhot historiallinen novelli Ison vihan ajoilta",), True),
    ("A. Ahlqwistin matkoilta III", "August Ahlqvist", ("August Engelbrekt Ahlqvist", "A Oksanen"),
     ("Ahlqwistin matkoilta", "Ahlqvistin matkoilta",
      "Muistelmia matkoilta Venäjällä", "Muistelmia matkoilta Wenäjällä"), False),
    ("Nuoruuteni muistoja", "Heikki Meriläinen", ("Heikki Merilainen",),
     ("Kuinka meistä tuli kirjailijoita", "Suomalaisten kirjailijoiden nuoruudenmuistelmia"), False),
    ("Lähtiessä ja palatessa", "Saima Grönstrand", ("Saima", "Grönstrand Saima"),
     ("Kerkkiä", "Kuvauksia ja pätkiä"), False),
    ("K. A. Gottlund ja hänen suomenkieliset sanomalehtensä", "anonyymi", (),
     ("Aitosuomalainen 4 4 1930", "Gottlund ja hänen suomenkieliset sanomalehtensä"), False),
    ("Emile Zola täyttänyt 50 vuotta", "Kasimir Leino", ("Kasimir Agathon Lönnbohm", "Leino Kasimir"),
     ("Émile Zola täyttänyt 50 vuotta", "Päivälehti 14 4 1890"), False),
    ("Suomen puolustuksesta suuren Pohjansodan aikana", "K. O. Lindeqvist",
     ("Kaarlo Oskar Lindeqvist", "Lindeqvist Kaarlo Oskar"),
     ("Historiallinen arkisto 28", "Esitelmä Historiallisen seuran vuosikokouksessa marraskuun 9 p 1917"), False),
    ("Kaunis-kirjallisuuden tilaisuus Suomessa", "Pietari Hannikainen", ("Petter Hannikainen",),
     ("Kauniskirjallisuuden tilaisuus Suomessa", "Kanawa 13 10 1847"), False),
)


def catalogues():
    snapshots = read(TRIMMED / "SOURCE_RESERVATION.json")["full_catalogues"]
    comparison = {Path(p["path"]).name: p["sha256"] for p in read(RESERVATIONS[1])["cache"]}
    for p in snapshots:
        assert p["sha256"] == comparison[Path(p["path"]).name]
        verify(p)
    pg, nlf = map(lambda p: Path(p["path"]), snapshots)
    titles = []
    with ZipFile(nlf) as archive, archive.open(FI_MEMBER) as stream:
        for line in stream:
            if line.startswith(b"<text "):
                entry = dict(ATTRIBUTE.findall(line.decode("utf-8")))
                if entry.get("title"):
                    titles.append(normalize(unescape(entry["title"])))
    return normalize(pg.read_text(encoding="utf-8-sig")), titles, snapshots


def candidates(language):
    if language == "en":
        for title, author, edition, authors, aliases in EN:
            folder = "ebooks" + edition[:2]
            yield dict(id=f"PGA:{edition}", title=title, author=author, title_aliases=(title, *aliases),
                       author_aliases=(author, *authors), language="en",
                       url=f"https://gutenberg.net.au/{folder}/{edition}h.html", chapters=False)
    else:
        for title, author, authors, aliases, chapters in FI:
            path = title.replace(" ", "_")
            yield dict(id=f"WS:fi:{path}", title=title, author=author, title_aliases=(title, *aliases),
                       author_aliases=(author, *authors), language="fi",
                       url="https://fi.wikisource.org/wiki/" + quote(path), chapters=chapters)


def wikisource_content(raw):
    doc = BeautifulSoup(raw, "html.parser")
    content = doc.select_one("#mw-content-text .mw-parser-output") or doc.select_one(".mw-parser-output")
    if content is None or content.select_one('a[href*="gutenberg.org/"]'):
        raise ValueError("Wikisource content missing or points to a Gutenberg edition")
    return content


def extract_edition(candidate, raw):
    title, author, language = (candidate[k] for k in ("title", "author", "language"))
    if language == "en":
        return paragraphs(raw, title, author, language), []
    content = wikisource_content(raw)
    header = normalize(content.get_text(" ", strip=True)[:5500])
    if not all(contains(header, item) for item in (title, author)):
        raise ValueError("Title or author absent from the public edition header")
    captures = []
    if candidate["chapters"]:
        base_path = urlsplit(candidate["url"]).path + "/"
        links = list(dict.fromkeys(urljoin(candidate["url"], node["href"]) for node in content.select("li a[href]")))
        links = [url for url in links if urlsplit(url).hostname == "fi.wikisource.org" and
                 urlsplit(url).path.startswith(base_path)]
        if len(links) < 3:
            raise ValueError("Too few chapter links in the checked parent edition")
        contents = []
        for url in links[:3]:
            chapter = fetch(url, 1_000_000, seconds=15)
            captures.append((url, chapter))
            contents.append(wikisource_content(chapter))
    else:
        contents = [content]
    body = []
    for section in contents:
        for block in section.select("table, script, style, .reflist, .mw-references-wrap, sup, .ws-noexport"):
            block.decompose()
        for node in section.select("p, pre, blockquote"):
            row = node.get_text(" ", strip=True)
            if re.match(r"^(?:Lähde:|http)", row, re.I):
                break
            if len(row.split()) >= 4 and not row.startswith(("Kirjoittanut", "Sisältyy kokoelmaan")):
                body.append(row)
    prose = "\n\n".join(body) + "\n"
    if len(normalize(prose)) <= 5000:
        raise ValueError("Public Finnish prose body too short")
    return prose, captures


def reserve(plant_order):
    output = OUT / "SOURCE_RESERVATION.json"
    if output.is_file():
        return read(output)["books"]
    pg, nlf, snapshots = catalogues()
    prior = {str(p): normalize(p.read_text()) for p in HISTORY}
    assert all(contains(prior[str(PUBLIC_1551)], phrase) for phrase in (
        "Orthodoxy Its Truths and Errors", "The Magic Speech Flower", "Hottentotit", "Suuri rikos"))
    rejected, books = [], {}
    for tag in plant_order:
        for candidate in candidates(tag[:2]):
            if any(candidate["author"] == book["author"] for book in books.values()):
                continue
            aliases = candidate["title_aliases"]
            identity = candidate["id"]
            hits = [path for path, data in prior.items() if any(
                contains(data, name) for name in (*aliases, *candidate["author_aliases"], identity))]
            if any(contains(pg, title) for title in aliases):
                hits.append("GUTINDEX.ALL title or parent alias")
            if any(any(contains(record, title) for title in aliases) for record in nlf):
                hits.append("NLF title or parent alias")
            if hits:
                rejected.append(dict(label=tag, id=identity, matches=hits))
                continue
            try:
                raw = fetch(candidate["url"], 3_000_000, seconds=20)
                prose, captures = extract_edition(candidate, raw)
            except (OSError, ValueError) as error:
                rejected.append(dict(label=tag, id=identity, error=str(error)))
                continue
            folder = WORK / "sources" / tag
            folder.mkdir(parents=True, exist_ok=True)
            original, body = folder / "capture.html", folder / "body.txt"
            original.write_bytes(raw)
            body.write_text(prose)
            chapters = []
            for i, (url, capture) in enumerate(captures):
                path = folder / f"chapter-{i + 1}.html"
                path.write_bytes(capture)
                chapters.append(dict(url=url, **pin(path)))
            digest = sha256(normalize(prose).encode()).hexdigest()
            assert all(digest != b["normalized_sha256"] for b in books.values())
            books[tag] = dict(candidate, raw=pin(original), body=pin(body),
                              normalized_sha256=digest, chapter_captures=chapters)
            print("Reserved", tag, identity, candidate["title"], flush=True)
            break
        else:
            raise RuntimeError(f"No eligible public work for {tag}: {rejected}")
    write(output, dict(books=books, rejected=rejected, checked_receipts=[pin(p) for p in HISTORY],
                       full_catalogues=snapshots, nlf_title_records=len(nlf),
                       earlier_1551_title_source=pin(PUBLIC_1551)))
    return books
