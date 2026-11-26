"""Choose unused public book editions from explicit recorded-source metadata."""
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import unicodedata
from urllib.request import urlopen

from ew1864_runtime import ROOT, WORK
from ft1578_runtime import pin, verify
from nj1775_run import mirror, parse_body

BOOKS = {
    "en": (
        (27629, "Captain Desmond, V.C.", "Maud Diver"),
        (43069, "The Hundredth Chance", "Ethel M. Dell"),
        (20238, "The Great Amulet", "Maud Diver"),
        (13553, "The Tidal Wave and Other Stories", "Ethel M. Dell"),
        (14076, "The Elephant God", "Gordon Casserly"),
        (53372, "Star of India", "Alice Perrin"),
        (78836, "Awakening", "Maud Diver"),
    ),
    "fi": (
        (44207, "Juho Vesainen", "Santeri Ivalo"),
        (61546, "Suuteita", "Juho Heikki Reijonen"),
        (41416, "Aikansa lapsipuoli", "Santeri Ivalo"),
        (54853, "Pietari Särkilahti", "Santeri Ivalo"),
        (62510, "Vanhan partiomiehen unelma", "Santeri Ivalo"),
        (26141, "Iltapuhteeksi", "Santeri Ivalo"),
        (41780, "Hellaassa", "Santeri Ivalo"),
        (42054, "Vanhan pastorin muistelmia", "K. J. Gummerus"),
        (54956, "Viipurin pamaus", "Santeri Ivalo"),
        (61617, "Kuningas Suomessa", "Santeri Ivalo"),
        (43941, "Erämaan taistelu", "Santeri Ivalo"),
    ),
}
BLOCKED_PATH = re.compile(r"(?:^|[/_.-])(?:raw|truth|private|answer|evaluator|generated)(?:[/_.-]|$)", re.I)
SOURCE_RECORD = re.compile(
    r"(?i)^(?:.*(?:sources?|books?|editions?|corpus|corpora|provenance|source_audit).*|"
    r"(?:(?:[A-Z0-9]+_)*(?:PROTOCOL|FREEZE|INTAKE|SEALED_INPUTS|OPENED_INPUTS|INPUTS|PINS|STAGE0|REPRODUCE)"
    r"(?:_[A-Z0-9]+)*))\.(?:json|toml|md|tsv|csv)$")


def prior_index():
    paths = subprocess.check_output(["git", "ls-files", "-z", "--", "notes", "results", "data/reference_texts",
                                     "README.md", "REPORT.md"], cwd=ROOT).decode().split("\0")
    def is_public(name):
        path = Path(name)
        if not name or BLOCKED_PATH.search(name):
            return False
        return (name in ("README.md", "REPORT.md") or
                (name.startswith("notes/") and path.suffix == ".md") or bool(SOURCE_RECORD.fullmatch(path.name)) or
                (name.startswith("data/reference_texts/") and path.suffix == ".txt"))

    remote = subprocess.check_output(["git", "rev-parse", "origin/main"], cwd=ROOT, text=True).strip()
    since = subprocess.check_output(["git", "diff", "--name-only", "--diff-filter=AM", "-z", "HEAD", remote,
                                     "--", "notes", "results"], cwd=ROOT).decode().split("\0")
    return remote, [(None, p) for p in paths if is_public(p)] + [(remote, p) for p in since if is_public(p)]


def normalize(text):
    return unicodedata.normalize("NFC", text).casefold()


def search(tests, paths):
    patterns = {n: (normalize(title), digests) for n, title, *digests in tests}
    edition = re.compile(r'(?:(?<![a-z0-9])pg|/ebooks/|/epub/|/files/|gutenberg[: #]+|'
                         r'"(?:id|book|book_id|gutenberg_id|edition)"\s*:\s*"?)(\d+)\b')
    matched = {n: [] for n in patterns}
    for revision, path in paths:
        if revision:
            value = subprocess.check_output(["git", "show", f"{revision}:{path}"], cwd=ROOT).decode(errors="replace")
        elif (ROOT / path).is_file():
            value = (ROOT / path).read_text(errors="replace")
        else:
            continue
        body = normalize(Path(path).name + "\n" + value)
        seen_ids = set(edition.findall(body))
        for number, (title, digests) in patterns.items():
            if (str(number) in seen_ids or any(digest in body for digest in digests) or
                    title in body and re.search(rf"(?<!\w){re.escape(title)}(?!\w)", body)):
                matched[number].append(f"{revision}:{path}" if revision else path)
    return matched


def fetch(spec, country):
    number, title, author = spec
    lang = {"en": "English", "fi": "Finnish"}[country]
    catalogue = f"https://www.gutenberg.org/ebooks/{number}"
    path = WORK / "sources" / f"ew1864_pg{number}.txt"
    origin = path.with_suffix(".origin.txt")
    urls = (f"https://www.gutenberg.org/cache/epub/{number}/pg{number}.txt",
            f"{catalogue}.txt.utf-8", mirror(number),
            f"https://www.gutenberg.org/files/{number}/{number}-0.txt")
    failures = []
    for url in (origin.read_text().strip(),) if origin.is_file() else urls:
        try:
            if not path.exists():
                with urlopen(url, timeout=18) as stream:
                    raw = stream.read(4_000_001)
                assert 1000 < len(raw) <= 4_000_000
            else:
                raw = path.read_bytes()
            text = raw.decode("utf-8-sig")
            header, body = parse_body(text)
            declared = re.search(r"^Language:\s*(.+)$", header, re.M | re.I)
            assert declared is None or declared[1].strip().casefold() == lang.casefold()
            index = re.sub(r"[^\w]", "", normalize(title))
            actual = re.sub(r"[^\w]", "", normalize(text[:8192]))
            assert index in actual and len(body) >= 25000
            if not path.exists():
                path.write_bytes(raw)
                origin.write_text(url + "\n")
            return dict(id=number, title=title, author=author, language=lang, catalogue=catalogue,
                        fetch_url=url if origin.is_file() else None,
                        raw=pin(path), normalized_chars=len(body),
                        normalized_sha256=sha256(body.encode()).hexdigest())
        except (AssertionError, OSError, UnicodeError, ValueError) as error:
            failures.append(f"{url}: {error}")
    raise RuntimeError(f"Edition {number}: {failures}")


def audit():
    remote, paths = prior_index()
    candidates = [book for books in BOOKS.values() for book in books]
    first = search([(n, title) for n, title, _ in candidates], paths)
    fetched = {}
    errors = {}
    for country, books in BOOKS.items():
        for book in books:
            if not first[book[0]]:
                try:
                    fetched[book[0]] = fetch(book, country)
                except RuntimeError as error:
                    errors[book[0]] = str(error)
    digest_checks = search([(n, row["title"], row["raw"]["sha256"], row["normalized_sha256"])
                            for n, row in fetched.items()], paths)
    chosen = {country: [fetched[n] for n, _, _ in books if n in fetched and not digest_checks[n]][:4]
              for country, books in BOOKS.items()}
    assert all(len(books) == 4 for books in chosen.values()), (first, digest_checks, errors)
    assert len({row["normalized_sha256"] for rows in chosen.values() for row in rows}) == 8
    index = "\n".join(f"{revision}:{path}" if revision else path for revision, path in paths) + "\n"
    (WORK / "sources/ew1864_prior_records.txt").write_text(index)
    return dict(books=chosen, earlier_commit=subprocess.check_output(
                    ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                earlier_remote_commit=remote, records=len(paths),
                record_list=pin(WORK / "sources/ew1864_prior_records.txt"),
                title_or_id_hits={n: hits for n, hits in first.items() if hits},
                digest_hits={n: hits for n, hits in digest_checks.items() if hits}, fetch_errors=errors)


def practice(sources):
    from lw1780_data import practice as make

    return make({row["id"]: row for rows in sources["books"].values() for row in rows})
