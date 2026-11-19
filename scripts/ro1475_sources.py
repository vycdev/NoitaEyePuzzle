"""Select four unused public Project Gutenberg prose works from the origin snapshot."""
from collections import defaultdict
from hashlib import file_digest, sha256
from html import unescape
from pathlib import Path
from random import Random
import re
import subprocess
from urllib.request import Request, urlopen
from zipfile import ZipFile

from fg1389_sources import norm, normalized_body
from ro1475_runtime import ROOT, WORK, git, pin

CATALOG_URL = "https://mirrors.xmission.com/gutenberg/GUTINDEX.ALL"
CATALOG = WORK / "sources/GUTINDEX.ALL"
SOURCE_SEED = 14750129
FI_URL = "https://www.kielipankki.fi/download/nlfcl/fi/vrt/nlfcl-fi-vrt.zip"
FI_ARCHIVE = WORK / "sources/nlfcl-fi-vrt.zip"
FI_MEMBER = "nlfcl-fi-vrt/vrt/nlfcl_fi.vrt"
FI_MARKER = WORK / "sources/nlfcl-fi-vrt.zip.md5"
ATTRIBUTE = re.compile(r'([a-z][a-z0-9_]*)="([^"]*)"')
ENTRY = re.compile(r"^([^\n \[].+?)[ \t]{2,}(\d{4,5})(?:[A-Z])?[ \t]*$", re.M)
NO_TITLE = re.compile(r"\b(vol(?:ume)?|anthology|poems?|letters|tales|stories|history|memoirs|runot|runoja|kokoelma)\b")
# The results allowlist names source/registration receipts independently of
# task prefix, so it includes new reservations and sealed input manifests.
# Historical puzzle packets and answer/source bodies are outside the search.
RESULT_RECEIPTS = (
    "*PROTOCOL*", "*FREEZE*", "*SOURCE*", "*RESERV*", "*CHOICE*", "*GENERATION*",
    "*INPUT*SEAL*", "*SEALED*INPUT*", "*PANEL*INPUT*", "*PANEL*PLAN*", "*USED*WORK*",
    "*PROVENANCE*", "*INTAKE*", "*FRESH*", "*INPUTS", "*REPRODUCE", "*MANIFEST*",
)
PATHS = ("notes", "scripts", "data/reference_texts/README.md",
         *(f":(glob)results/*/{name}.{extension}" for name in RESULT_RECEIPTS
           for extension in ("json", "md")),
         ":(exclude,glob)results/styleen29_1468_20261119/*")
STYLE_METADATA = "results/styleen29_1468_20261119/SOURCE_RESERVATION.json"


def fetch(url, limit, seconds=25):
    request = Request(url, headers={"User-Agent": "Public prose puzzle research"})
    with urlopen(request, timeout=seconds) as response:
        raw = response.read(limit + 1)
    if not 1000 < len(raw) <= limit:
        raise ValueError(f"Unexpected public edition size from {url}")
    return raw


def catalog():
    if not CATALOG.exists():
        CATALOG.parent.mkdir(parents=True, exist_ok=True)
        CATALOG.write_bytes(fetch(CATALOG_URL, 12_000_000))
    raw = CATALOG.read_text(encoding="utf-8-sig")
    matches = list(ENTRY.finditer(raw))
    entries = {}
    for i, match in enumerate(matches[:-1]):
        name, identity = match.group(1, 2)
        if ", by " not in name:
            continue
        title, author = name.rsplit(", by ", 1)
        metadata = raw[match.end():matches[i+1].start()].split("\n\n", 1)[0]
        language = re.search(r"\[Language: ([^\]]+)\]", metadata)
        language = language[1].lower() if language else "english"
        subtitle = re.search(r"\[Subtitle: ([^\]]+)\]", metadata)
        entries[int(identity)] = dict(id=int(identity), title=title.strip(), author=author.strip(),
                                      language=language, subtitle=subtitle[1] if subtitle else "")
    return entries


def terms(value):
    forms = {value, norm(value)}
    return [r"(^|[^[:alnum:]])" + "[^[:alnum:]]+".join(
        map(re.escape, re.findall(r"[^\W_]+", form))) + r"([^[:alnum:]]|$)"
        for form in sorted(forms) if form]


def aliases(row, grouped):
    reverse = " ".join((row["author"].split()[-1], *row["author"].split()[:-1]))
    siblings = grouped[norm(row["title"])]
    return dict(ids=sorted(siblings), author=[row["author"], reverse],
                title=list(dict.fromkeys([row["title"], row["title"] + ": " + row["subtitle"]]
                                         if row["subtitle"] else [row["title"]])))


def audit(origin, spellings, hashes=()):
    identifiers = [rf"(^|[^[:alnum:]]){gid}([^[:alnum:]]|$)" for gid in spellings["ids"]]
    names = [pattern for value in spellings["author"] + spellings["title"] for pattern in terms(value)]
    names.extend(re.escape(item) for item in spellings.get("edition_ids", ()))
    regex = "|".join(identifiers + names + list(hashes))

    def run(paths):
        result = subprocess.run(["git", "grep", "--threads=1", "-I", "-i", "-l", "-P", "-e", regex, origin, "--", *paths],
                                cwd=ROOT, text=True, capture_output=True, timeout=60)
        if result.returncode not in (0, 1):
            raise RuntimeError(result.stderr)
        return result.stdout.splitlines()

    return run(PATHS) + run((STYLE_METADATA,))


def content(row, label):
    identity = row["id"]
    digits = "/".join(str(identity)[:-1])
    urls = [f"https://mirrors.xmission.com/gutenberg/{digits}/{identity}/{identity}-0.txt",
            f"https://www.mirrorservice.org/sites/ftp.ibiblio.org/pub/docs/books/gutenberg/{digits}/{identity}/{identity}-0.txt",
            f"https://www.gutenberg.org/cache/epub/{identity}/pg{identity}.txt"]
    failures = []
    for url in urls:
        try:
            raw = fetch(url, 4_000_000)
            clean = raw.decode("utf-8-sig").replace("\r\n", "\n")
            start, end = (re.search(r"^\*\*\*\s*" + mark + r" OF [^\n]+", clean, re.I | re.M)
                          for mark in ("START", "END"))
            if not start or not end or start.end() >= end.start():
                raise ValueError("Gutenberg boundary mismatch")
            marker = norm(start[0])
            if norm(row["title"]) not in marker and not marker.endswith(f"ebook {identity}"):
                raise ValueError("Gutenberg title marker differs")
            header, body = clean[:start.start()], clean[start.end():end.start()]
            for field in ("Title", "Author", "Language"):
                value = re.search(r"^" + field + r":\s*([^\n]+)", header, re.M | re.I)
                if value and norm(row[field.lower()]) not in norm(value[1]):
                    raise ValueError(f"Catalog {field.lower()} differs from edition")
            normalized = normalized_body(body)
            if len(normalized) < 25_000:
                raise ValueError("Prose body too short for independent draw windows")
            folder = WORK / "sources" / str(identity)
            folder.mkdir(exist_ok=True)
            (folder / "raw.txt").write_bytes(raw)
            (folder / "body.txt").write_text(body, encoding="utf-8")
            return dict(case=label, id=f"PG:{identity}", title=row["title"], author=row["author"],
                        language=row["language"], fetch_url=url, fetch_failures=failures,
                        catalog_url=f"https://www.gutenberg.org/ebooks/{identity}",
                        body=pin(folder / "body.txt"), raw=pin(folder / "raw.txt"),
                        normalized_body_sha256=sha256(normalized.encode()).hexdigest())
        except (OSError, ValueError) as exc:
            failures.append([url, str(exc)])
    raise ValueError(str(failures))


def named_gutenberg_numbers(origin):
    pattern = r"(?<![[:alnum:]])[78]\d{4}(?![[:alnum:]])"
    result = subprocess.run(["git", "grep", "--threads=1", "-I", "-h", "-o", "-P", "-e", pattern,
                             origin, "--", *PATHS], cwd=ROOT, text=True, capture_output=True, timeout=90)
    if result.returncode not in (0, 1):
        raise RuntimeError(result.stderr)
    return {int(item) for item in result.stdout.splitlines()}


def finnish_catalog():
    with FI_ARCHIVE.open("rb") as stream:
        observed = file_digest(stream, "md5").hexdigest()
    assert observed == FI_MARKER.read_text().split()[0], "National Library archive checksum differs"
    rows = []
    with ZipFile(FI_ARCHIVE) as archive, archive.open(FI_MEMBER) as stream:
        last = None
        for line in stream:
            if line.startswith(b"<text "):
                last = stream.tell()
                row = {key: unescape(value) for key, value in ATTRIBUTE.findall(line.decode("utf-8"))}
            elif line.startswith(b"</text>") and last is not None:
                if stream.tell()-last >= 650_000 and row.get("lang") == "fin" and row.get("author"):
                    rows.append(row)
                last = None
    return rows


def national_title(row):
    return row["title"].split(":", 1)[0].strip()


def finnish_aliases(row, grouped):
    ordered = row["author"].split(", ", 1)
    author = " ".join(reversed(ordered))
    title = national_title(row)
    # Keep both historical and updated v spellings in the edition comparison.
    variant = re.sub(r"(?i)w", "v", title)
    title_names = list(dict.fromkeys((title, row["title"], variant)))
    return dict(ids=sorted({gid for name in title_names for gid in grouped[norm(name)]}),
                author=list(dict.fromkeys((row["author"], author))),
                title=title_names, edition_ids=[row["urn"]])


def finnish_content(row, label):
    identity = row["id"]
    with ZipFile(FI_ARCHIVE) as archive, archive.open(FI_MEMBER) as stream:
        for line in stream:
            if line.startswith(f'<text id="{identity}" '.encode()):
                raw_header = line
                break
        else:
            raise ValueError(f"National Library text ID {identity} absent")
        surface = []
        for line in stream:
            if line.startswith(b"</text>"):
                break
            if not line.startswith(b"<") and b"\t" in line:
                surface.append(unescape(line.split(b"\t", 1)[0].decode("utf-8")))
    body = " ".join(surface) + "\n"
    normalized = normalized_body(body)
    if len(normalized) < 25_000:
        raise ValueError("National Library prose body too short")
    folder = WORK / "sources" / f"nlfcl_{identity}"
    folder.mkdir(exist_ok=True)
    (folder / "metadata.xml").write_bytes(raw_header)
    (folder / "body.txt").write_text(body, encoding="utf-8")
    return dict(case=label, id=row["urn"], title=national_title(row), author=row["author"],
                year=row["year"], language="finnish", corpus="NLF Classics Library via Kielipankki",
                license="CC BY 4.0", edition_url="https://urn.fi/" + row["urn"],
                fetch_url=FI_URL, archive_member=FI_MEMBER, archive_text_id=identity,
                body=pin(folder / "body.txt"), raw=pin(folder / "metadata.xml"),
                normalized_body_sha256=sha256(normalized.encode()).hexdigest(),
                extraction="VRT surface token column, HTML entities decoded, joined by spaces")


def select_sources(labels):
    # Fetch immediately before choosing source works.
    git("fetch", "origin")
    origin = git("rev-parse", "origin/main").decode().strip()
    entries = catalog()
    named = named_gutenberg_numbers(origin)
    grouped = defaultdict(set)
    for identity, row in entries.items():
        grouped[norm(row["title"])].add(identity)
    rng = Random(SOURCE_SEED)
    english = [row for identity, row in entries.items()
               if 70000 <= identity <= 78500 and identity not in named and row["language"] == "english"
               and len(norm(row["title"]).split()) >= 2 and len(row["author"].split()) >= 2
               and not NO_TITLE.search(norm(row["title"])) and not re.search(r"[0-9]|;", row["title"])
               and not re.search(r",| and | ja | et al\.", row["author"], re.I)]
    finnish = [row for row in finnish_catalog()
               if row.get("urn") and re.fullmatch(r"\d{4}", row.get("year", ""))
               and 1850 <= int(row["year"]) <= 1944 and "," in row["author"]
               and ";" not in row["author"] and len(norm(national_title(row)).split()) >= 2
               and not NO_TITLE.search(norm(row["title"]))
               and not re.search(r"runoelma|näytelmä|näytö|komedia|ooppera|tragedia", row["title"], re.I)]
    books, rejected = [], []
    for label in labels:
        native_finnish = label.startswith("fi")
        eligible = finnish if native_finnish else english
        names_of = finnish_aliases if native_finnish else aliases
        fetch_body = finnish_content if native_finnish else content
        for row in rng.sample(eligible, min(120, len(eligible))):
            names = names_of(row, grouped)
            if any(set(map(norm, names["author"])) & set(map(norm, old["aliases"]["author"]))
                   or set(map(norm, names["title"])) & set(map(norm, old["aliases"]["title"])) for old in books):
                continue
            identity = row.get("urn", row["id"])
            hits = audit(origin, names)
            if hits:
                rejected.append(dict(id=identity, reason="prior alias", examples=hits[:4]))
                continue
            try:
                book = fetch_body(row, label)
            except ValueError as exc:
                rejected.append(dict(id=identity, reason=str(exc)))
                continue
            hashes = [book["normalized_body_sha256"], book["raw"]["sha256"], book["body"]["sha256"]]
            if audit(origin, dict(ids=[], author=[], title=[]), hashes):
                rejected.append(dict(id=identity, reason="prior edition digest"))
                continue
            books.append(dict(book, aliases=names))
            print("SOURCE_VERIFIED", label, book["id"], flush=True)
            break
        else:
            raise RuntimeError(f"No verified unused public prose work found for {label}")
    # A concurrent source reservation may have landed during download.
    git("fetch", "origin")
    latest = git("rev-parse", "origin/main").decode().strip()
    if latest != origin:
        for book in books:
            hits = audit(latest, book["aliases"], [book["normalized_body_sha256"]])
            if hits:
                raise RuntimeError(f"Concurrent origin source reservation: {book['id']}, {hits}")
    return dict(origin_before_choice=origin, origin_after_download=latest, catalog=pin(CATALOG),
                catalog_url=CATALOG_URL, national_library_archive=pin(FI_ARCHIVE),
                national_library_archive_url=FI_URL, national_library_md5=pin(FI_MARKER),
                source_selection_seed=SOURCE_SEED, scan=list(PATHS),
                separately_checked=[STYLE_METADATA], books=books, rejected=rejected)
