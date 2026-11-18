"""Reserve and verify public prose editions for GUARD38."""
import hashlib
import re
import subprocess
import sys
import unicodedata
from urllib.request import Request, urlopen

from gd1404_clock import GEN, OUT, ROOT, clock, load, pin, write

RESULTS = ROOT / "results"
CALIBRATION = (
    (78201, "en", "Daphne Bruno", "Ernest Raymond", "1926", ()),
    (77472, "en", "Pan's garden", "Algernon Blackwood", "1912",
     ("Pan's garden: A volume of nature stories",)),
    (77589, "fi", "Karrin lapset", "Aino Salo", "1923", ()),
    (78058, "fi", "Lintukoto", "Joel Lehtonen", "1929", ("Lintukoto: Muutamia päiväkirjan lehtiä",)),
)
INVENTORIES = (
    "freshgate716_1389_20261117/USED_WORKS.json",
    "freshgate716_1389_20261117/FRESH_CHOICE.json",
    "freshgate716b_1398_20261118/FRESH_CHOICE.json",
    "confsel_1356_20261117/FRESH_SOURCES.json",
    "bank2_1358_20261117/FRESH_SOURCE_SELECTION.json",
    "rowgate_1351_20261117/SOURCES.json",
    "tctime_1298_20261111/PROTOCOL.json",
    "rung716_1346_20261117/PROTOCOL.json",
    "tcladder_1283_20261110/SOURCES.json",
    "lmbest_1370_20261117/S_FREEZE.json",
)


def normalize(s):
    s = unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode()
    return " ".join(re.sub("[^a-z]+", " ", s).split())


def audit_candidate(pg, titles, reference, stage):
    pattern = "|".join([rf"\b{pg}\b"] + [
        r"\b" + r"[[:punct:][:space:]]+".join(re.escape(w) for w in re.findall(r"\w+", t)) + r"\b"
        for t in titles
    ])
    clock(f"Audit aliases for PG:{pg}", stage)
    scan = subprocess.run(
        ["git", "grep", "-il", "-E", pattern, reference, "--", "notes", "scripts",
         "data/reference_texts/README.md", ":(exclude)notes/*1402*", ":(exclude)notes/*1401*",
         ":(exclude)notes/*1394*", ":(exclude)scripts/st1402*", ":(exclude)scripts/mv1401*",
         ":(exclude)scripts/lb1394*", ":(exclude)scripts/gd1404_*"],
        cwd=ROOT, text=True, capture_output=True, timeout=60)
    if scan.returncode != 1:
        raise ValueError(f"Public-work metadata scan PG:{pg}: {scan.stdout or scan.stderr}")


def audited_edition(book, registry, reference, stage):
    pg, language, title, author, year, aliases = book
    titles = (title, *aliases)
    normalized_titles = {normalize(t) for t in titles}
    id_pattern = re.compile(rf"(?<![0-9a-f]){pg}(?![0-9a-f])", re.I)
    for path, text in registry.items():
        normalized = f" {normalize(text)} "
        if id_pattern.search(text) or any(f" {t} " in normalized for t in normalized_titles):
            raise ValueError(f"Source reuse PG:{pg} in {path}")
    audit_candidate(pg, titles, reference, stage)
    folder = GEN / "books"
    folder.mkdir(exist_ok=True)
    destination = folder / f"pg{pg}.txt"
    routes = (
        f"https://gutenberg.pglaf.org/{'/'.join(str(pg)[:-1])}/{pg}/{pg}-0.txt",
        f"https://www.gutenberg.org/cache/epub/{pg}/pg{pg}.txt",
        f"https://www.gutenberg.org/ebooks/{pg}.txt.utf-8",
    )
    failures = []
    url = None
    if destination.exists():
        raw = destination.read_bytes()
        url = (folder / f"pg{pg}.url").read_text().strip()
    else:
        for url in routes:
            clock(f"Fetch public edition PG:{pg}", stage)
            try:
                with urlopen(Request(url, headers={"User-Agent": "Public prose puzzle research"}),
                             timeout=40) as response:
                    raw = response.read(4_000_001)
                if not 10_000 < len(raw) <= 4_000_000:
                    raise ValueError(f"Unexpected edition size {len(raw)}")
                raw.decode("utf-8-sig")
                break
            except (TimeoutError, OSError, ValueError) as error:
                failures.append(f"{url} {error}")
        else:
            raise OSError(f"No public edition for PG:{pg}: {failures}")
    source = raw.decode("utf-8-sig")
    markers = [re.search(r"^\*\*\*\s*" + edge + r" OF .*?\*\*\*", source, re.M | re.I)
               for edge in ("START", "END")]
    assert all(markers) and markers[0].end() < markers[1].start(), pg
    marker = markers[0].group()
    metadata = source[:markers[0].start()]
    assert str(pg) in marker or normalize(title) in normalize(marker), (pg, marker)
    for field, expected in (("Title", title), ("Author", author),
                            ("Language", "English" if language == "en" else "Finnish"),
                            ("Original publication", year)):
        match = re.search(rf"^{field}:\s*([^\r\n]+)", metadata, re.M | re.I)
        if match:
            assert normalize(expected) in normalize(match.group(1)), (pg, field, match.group(1))
    body = source[markers[0].end():markers[1].start()]
    normalized = normalize(body)
    assert len(normalized) > 25_000, pg
    body_path = folder / f"pg{pg}_body.txt"
    body_path.write_text(body, encoding="utf-8")
    destination.write_bytes(raw)
    (folder / f"pg{pg}.url").write_text(url + "\n")
    raw_pin, body_pin = pin(destination), pin(body_path)
    digest = hashlib.sha256(normalized.encode()).hexdigest()
    for path, text in registry.items():
        if any(sha in text for sha in (raw_pin["sha256"], body_pin["sha256"], digest)):
            raise ValueError(f"Duplicate public edition digest PG:{pg} in {path}")
    return dict(id=f"PG:{pg}", language=language, title=title, author=author, year=year,
                aliases=aliases, catalog_url=f"https://www.gutenberg.org/ebooks/{pg}",
                fetch_url=url, fetch_failures=failures, edition=raw_pin, body=body_pin,
                normalized_sha256=digest, normalized_characters=len(normalized))


def reserve(books, stage, filename, extra_inventories=()):
    clock("Freeze public source audit", stage)
    paths = [RESULTS / name for name in INVENTORIES] + list(extra_inventories)
    registry = {path: path.read_text() for path in paths}
    reference = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                        text=True, timeout=20).strip()
    rows = [audited_edition(book, registry, reference, stage) for book in books]
    assert len({r["normalized_sha256"] for r in rows}) == len(rows)
    write(OUT / filename, dict(
        books=rows, audit_commit=reference, inventory_pins=[pin(path) for path in paths],
        checks="Official edition metadata and known title aliases, catalog IDs, raw/body/normalized "
               "SHA-256, named model/source/gate inventories, and tracked notes/scripts "
               "candidate-identifier or title search. No saved text used.",
        **clock("Source reservation checkpoint", stage)))


if __name__ == "__main__":
    assert sys.argv[1:] == ["calibration"]
    assert load(OUT / "STAGE0.json")["status"] == "PASS"
    clock("Stage 1 begin", 1, begin=True)
    reserve(CALIBRATION, 1, "CALIBRATION_SOURCES.json")
