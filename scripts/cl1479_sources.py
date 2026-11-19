"""Reserve fresh public prose before drawing any CRIBL1249 pilot packet."""
from collections import Counter
from hashlib import sha256
from html import unescape
import re
import subprocess
import unicodedata
from urllib.parse import quote, unquote
from urllib.request import Request, urlopen

from cl1479_run import ROOT, OUT, WORK, clock, pin, read, write

HISTORY = "generated/eg1279/source_audit.json"
ENGLISH = (
    "Mammon and the Archer", "A Retrieved Reformation", "The Skylight Room",
    "The Green Door", "The Ransom of Red Chief", "The Cop and the Anthem",
    "Two Thanksgiving Day Gentlemen", "The Exact Science of Matrimony",
    "The Stolen White Elephant", "The Celebrated Jumping Frog of Calaveras County",
    "The Facts Concerning the Recent Carnival of Crime in Connecticut",
    "A Telephone Conversation", "The Private History of a Campaign That Failed",
    "The Real Thing", "The Pupil", "The Lesson of the Master", "The Aspern Papers",
    "A White Heron", "A New England Nun", "A Pair of Silk Stockings",
    "Désirée's Baby", "A Respectable Woman", "The Revolt of Mother",
)
TIMES = ("The Best American Humorous Short Stories/The Celebrated Jumping Frog of Calaveras County",
         "The Four Million/A Retrieved Reformation", "The Four Million/The Green Door",
         "The Four Million/The Skylight Room", "The Four Million/The Cop and the Anthem",
         "The Four Million/Mammon and the Archer", "Whirligigs/The Ransom of Red Chief",
         "A White Heron and Other Stories/A White Heron",
         "A New England Nun and Other Stories/A New England Nun")
FI_CATEGORIES = (
    "https://fi.wikisource.org/w/index.php?title=Luokka:Novellit&pagefrom=Oikeus",
    "https://fi.wikisource.org/wiki/Luokka:Romaanit",
    "https://fi.wikisource.org/wiki/Luokka:Kertomukset",
    "https://fi.wikisource.org/wiki/Luokka:Novellit",
)
PUBLIC_ID = re.compile(r"gutenberg.org/(?:etext/|ebooks/|files/|cache/epub/)(\d+)|\bPG[:_ -]?(\d+)", re.I)
SOURCE_PATHS = [
    ":(glob)results/*/SOURCE*.json", ":(glob)results/*/*_SOURCES.json",
    ":(glob)results/*/RESERVATION*.json", ":(glob)results/*/*_NOVELTY.json",
]


def norm(text):
    text = unicodedata.normalize("NFKD", unescape(unquote(str(text)))).casefold()
    return re.sub(r"[^a-z0-9]+", " ", text.encode("ascii", "ignore").decode()).strip()


def normalize_prose(text):
    from rm1478_core import forms

    return forms(text)[2]


def pg_ids(text):
    return {int(a or b) for a, b in PUBLIC_ID.findall(text)}


def archive():
    old = read(HISTORY)
    titles = set(old["titles"]) | set(old["strings"])
    ebooks = set(old["numeric"])
    current = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    paths = subprocess.check_output(
        ["git", "diff", "--name-only", old["revision"], current, "--", *SOURCE_PATHS],
        cwd=ROOT, text=True).splitlines()
    paths = [p for p in paths if "sealed" not in p.lower() and (ROOT / p).is_file()]
    for path in paths:
        # Scope is public source inventory and alias metadata only.
        def visit(item, field=""):
            if isinstance(item, dict):
                for key, value in item.items():
                    visit(value, key)
            elif isinstance(item, list):
                for value in item:
                    visit(value, field)
            elif isinstance(item, str):
                titles.add(norm(item))
                if item.startswith(("WS:", "WS:fi:", "WS:en:")):
                    titles.add(norm(item.split(":")[-1]))
                ebooks.update(pg_ids(item))
            elif type(item) is int and field in ("book_id", "PG_aliases", "gutenberg_id"):
                ebooks.add(item)
        visit(read(path))
    return titles, ebooks, current, paths


def fetch(url, directory, name):
    local = directory / name
    if not local.exists():
        req = Request(url, headers={"User-Agent": "CRIBL1249 public domain prose research"})
        with urlopen(req, timeout=10) as stream:
            local.write_bytes(stream.read())
    return local, local.read_text(encoding="utf-8-sig")


def reserve(books, lang, titles, prior, ebooks, directory, attempts):
    for page in titles:
        if sum(b["language"] == lang for b in books) == 4:
            break
        title = page.rsplit("/", 1)[-1]
        alias = norm(title)
        if alias in prior:
            continue
        filename = f"{lang}_{sha256(page.encode()).hexdigest()[:12]}.html"
        url = f"https://{lang}.wikisource.org/wiki/" + quote(page.replace(" ", "_"))
        try:
            p, source = fetch(url, directory, filename)
            canonical = re.search(r'<link rel="canonical" href="([^"]+)"', source)
            canonical = unescape(canonical[1]) if canonical else url
            page_alias = norm(canonical.rsplit("/", 1)[-1])
            assert page_alias not in prior, "prior canonical title"
            aliases = pg_ids(source)
            assert not aliases & ebooks, "prior Gutenberg alias"
            links = sorted({unescape(v) for v in re.findall(r'href="([^"]+)"', source)
                            if "gutenberg.org" in v or "runeberg.org" in v})
            assert all(norm(link) not in prior for link in links), "prior provider link"
            article = re.sub(r"<(style|script)\b[^>]*>.*?</\1>", "", source, flags=re.S)
            article = re.sub(r'<span[^>]*class="[^"]*pagenum[^"]*"[^>]*>.*?</span>',
                             "", article, flags=re.S)
            paragraphs = [unescape(re.sub(r"<[^>]*>", "", x)).strip()
                          for x in re.findall(r"<p\b[^>]*>(.*?)</p>", article, re.S)]
            headings = ("This work was published", "Please see this document's talk page",
                        "This work is in the public domain", "Tämä teos on")
            paragraphs = [p for p in paragraphs if len(p) >= 95 and len(p.split()) >= 15
                          and not p.startswith(headings)]
            prose = normalize_prose(" ".join(paragraphs))
            counts = Counter(prose.split())
            assert len(prose) >= 5000, "short prose"
            if lang == "fi":
                assert counts["ja"] >= 12 and counts["ja"] >= 4*counts["och"], "Finnish check"
            else:
                assert counts["the"] >= 20 and counts["and"] >= 10, "English check"
            for book in books:
                previous = (ROOT/book["normalized"]["path"]).read_text()
                for a, b in ((prose, previous), (previous, prose)):
                    assert not any(a[i:i+128] in b for i in range(0, len(a)-128, 521)), "body alias"
            body = directory / f"{lang}{sum(b['language'] == lang for b in books)}.txt"
            body.write_text(prose)
            books.append(dict(title=title, page=page, language=lang, url=url, canonical=canonical,
                              PG_aliases=sorted(aliases), provider_links=links,
                              normalized=pin(body), raw=pin(p), paragraphs=len(paragraphs),
                              characters=len(prose)))
            prior.update([alias, page_alias, *map(norm, links)])
            ebooks.update(aliases)
            print("Reserved", lang, title, len(prose), flush=True)
        except (AssertionError, OSError, UnicodeError, ValueError) as exc:
            attempts.append(dict(language=lang, page=page, issue=str(exc)))
    return sum(b["language"] == lang for b in books)


def prepare():
    clock("source_reservation_before", raw_eye_reads=0)
    directory = WORK/"books"
    directory.mkdir(exist_ok=True)
    prior, ebooks, revision, paths = archive()
    menus, finnish = [], []
    for i, url in enumerate(FI_CATEGORIES):
        try:
            category_path, category = fetch(url, directory, f"fi_category_{i}.html")
        except OSError as exc:
            menus.append(dict(url=url, issue=str(exc)))
            continue
        menus.append(pin(category_path) | {"url": url})
        group = category.split('id="mw-pages"', 1)[-1]
        finnish.extend(unescape(unquote(p)).replace("_", " ")
                       for p in re.findall(r'href="/wiki/([^"#]+)"', group))
    finnish = list(dict.fromkeys(p for p in finnish if ":" not in p and
                                p[0].isalpha() and "/" not in p))
    books, attempts = [], []
    en = reserve(books, "en", (*ENGLISH, *TIMES), prior, ebooks, directory, attempts)
    fi = reserve(books, "fi", finnish, prior, ebooks, directory, attempts)
    write(OUT/"SOURCES.json", dict(books=books, attempts=attempts, history=pin(HISTORY),
          historical_revision=read(HISTORY)["revision"], incremental_revision=revision,
          incremental_metadata=paths, categories=menus, en=en, fi=fi,
          alias_scope="Archived title/provider audit, newer tracked public source metadata, "
                      "canonical URLs and outgoing Gutenberg/Runeberg aliases, and sampled "
                      "128-character overlap between all newly selected prose bodies."))
    clock("source_reservation_after", en=en, fi=fi)
    if en != 4 or fi != 4:
        raise ValueError(f"Source reservation ended with {en} English and {fi} Finnish works")
