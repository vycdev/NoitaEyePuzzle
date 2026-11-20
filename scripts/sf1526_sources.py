"""Reserve independent public works against the repository's source registries."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import re
import subprocess
from xml.etree import ElementTree

from fg1389_sources import descriptors, evidence_record, norm
from hy3025_fresh import inventory, METADATA_NAMES, TABLES
import pf1474_panel as public
import ro1475_sources as catalog

from sf1526_archive import C1_ASSETS, READER, ROOT, WORK, checked, receipt

SEED = 1526001
NAMES = set(METADATA_NAMES) | {
    "CALIBRATION_SOURCES.json", "CORPORA.json", "FRESH_SOURCE_SELECTION.json",
    "GATE_FREEZE.json", "SOURCE_REGISTRY.json", "S_FREEZE.json",
    "FRESH_RESERVATION.json", "RESERVATIONS.json",
}
LEGACY_METADATA = re.compile(
    r"(?:[A-Z_]*SOURCES(?:_[A-Z_]+)?|SOURCE_AUDIT|MODEL|CORPORA|USED_WORKS|"
    r"SOURCE_REGISTRY)\d{3,5}\.json"
)
RDF = {
    "pg": "http://www.gutenberg.org/2009/pgterms/",
    "dct": "http://purl.org/dc/terms/",
    "rdf": "http://www.w3.org/1999/02/22-rdf-syntax-ns#",
}


def git(*args):
    return subprocess.check_output(["git", "-c", "pack.threads=1", *args], cwd=ROOT,
                                   text=True, timeout=90)


def historical_metadata(path):
    name = Path(path).name
    return (name in NAMES or LEGACY_METADATA.fullmatch(name)) and not re.search(
        r"(?:/[^/]*long.?job|/generated/)", path, re.I)


def numeric_source_records(value):
    """Read older source receipts that recorded Gutenberg IDs as integers."""
    if isinstance(value, dict):
        key = next((value.get(field) for field in ("book", "id", "pg", "gutenberg_id")
                    if type(value.get(field)) is int), None)
        if (key and value.get("title") and (value.get("body") or value.get("raw")
                                           or value.get("normalized") or value.get("url"))):
            yield dict(value, id=f"PG:{key}")
        for name, child in value.items():
            if name not in {"attempts", "errors", "rejected", "failed", "raw", "body", "normalized",
                            "plaintext", "answer", "answers", "crib", "ciphertext", "key"}:
                yield from numeric_source_records(child)
    elif isinstance(value, list):
        for entry in value:
            yield from numeric_source_records(entry)


def records(revision):
    assets = [public.pin(C1_ASSETS / f"{prefix}_{lang}.bin")
              for lang in ("en", "fi") for prefix in ("lm", "S")]
    prior, reserved, inherited = inventory(assets)
    paths = [
        name for name in git("ls-tree", "-r", "--name-only", revision, "--", "results").splitlines()
        if historical_metadata(name)
    ]
    known = {row["path"] for row in inherited}
    for name in sorted(set(paths) - known):
        data = git("show", f"{revision}:{name}").encode()
        document = json.loads(data)
        prior.extend(evidence_record(row) for row in descriptors(document))
        if LEGACY_METADATA.fullmatch(Path(name).name):
            prior.extend(evidence_record(row) | {"registry_path": name}
                         for row in numeric_source_records(document))
        inherited.append(dict(path=name, bytes=len(data), sha256=sha256(data).hexdigest()))
    assert all(name.is_file() for name in TABLES)
    for row in prior:
        reserved.update(row["ids"])
    return prior, reserved, inherited, paths


def edition(row, aliases, language):
    pg = row["id"]
    url = f"https://gutenberg.pglaf.org/cache/epub/{pg}/pg{pg}.rdf"
    raw = catalog.fetch(url, 250_000, seconds=12)
    entry = ElementTree.fromstring(raw).find("pg:ebook", RDF)
    assert entry is not None and entry.get(f"{{{RDF['rdf']}}}about") == f"ebooks/{pg}"
    assert entry.findtext("dct:language/rdf:Description/rdf:value", namespaces=RDF) == language
    rights = entry.findtext("dct:rights", namespaces=RDF, default="")
    assert rights.rstrip(".") == "Public domain in the USA"
    for field, names in (("title", ("dct:title", "dct:alternative")),
                         ("author", ("dct:creator/pg:agent/pg:name", "dct:creator/pg:agent/pg:alias"))):
        for name in names:
            for element in entry.findall(name, RDF):
                if not element.text:
                    continue
                alias = re.sub(r"\$[a-z] ", "", element.text).strip()
                aliases[field].append(alias)
                if field == "author" and ", " in alias:
                    aliases[field].append(" ".join(reversed(alias.split(", ", 1))))
        aliases[field] = list(dict.fromkeys(aliases[field]))
    return url, rights, raw


def search_aliases(revision, names, pathspec, hashes=()):
    patterns = [
        rf"(?:PG[:_/-]?|/epub/|/ebooks/){identifier}(?:\D|$)"
        for identifier in names["ids"]
    ]
    patterns.extend(pattern for value in names["author"] + names["title"]
                    if len(norm(value)) >= 6 for pattern in catalog.terms(value))
    patterns.extend(hashes)
    if not patterns:
        return []
    cmd = ["git", "grep", "--threads=1", "-I", "-i", "-l", "-P", "-e", "|".join(patterns),
           revision, "--", *pathspec]
    result = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True, timeout=60)
    if result.returncode not in (0, 1):
        raise RuntimeError(result.stderr)
    return result.stdout.splitlines()


def reserve(checkpoint, previous=()):
    git("fetch", "origin", "main")
    revision = git("rev-parse", "origin/main").strip()
    prior, reserved, registry, paths = records(revision)
    pathspec = ("notes", "scripts", "data/reference_texts/README.md", *paths)
    source = checked(receipt(READER, "FRESH_SOURCES")["catalog"])
    catalog.CATALOG = source
    items = catalog.catalog()
    grouped = defaultdict(set)
    for pg, row in items.items():
        grouped[norm(row["title"])].add(pg)
    public.PANEL = WORK / "heldout"
    rng = Random(SEED)
    books, failures, replaced = [], [], []
    reusable = {}
    for book in previous:
        names = dict(ids=book["PG_aliases"], author=book["author_aliases"], title=book["title_aliases"])
        identity = evidence_record(book)
        hits = [row for row in prior if public.aliases(identity, row)]
        text_hits = search_aliases(revision, names, pathspec, identity["hashes"])
        if hits or text_hits or identity["ids"] & reserved:
            replaced.append(dict(case=book["case"], id=book["id"], prior_count=len(hits),
                                 legacy_files=sorted({row["registry_path"] for row in hits
                                                      if "registry_path" in row}), text_hits=text_hits))
        else:
            checked(book["body"])
            checked(book["rights_record"])
            reusable[book["case"]] = book
            prior.append(identity)
            reserved.update(identity["ids"])
    for language, name in (("en", "english"), ("fi", "finnish")):
        eligible = [
            row for pg, row in items.items()
            if 60_000 <= pg <= 78_500 and row["language"] == name and f"PG:{pg}" not in reserved
            and len(norm(row["title"]).split()) >= 2 and len(row["author"].split()) >= 2
            and not catalog.NO_TITLE.search(norm(row["title"]))
            and not re.search(r"[0-9;]|\b(?:an update|with links)\b", row["title"], re.I)
            and not re.search(r",| and | ja | et al\.", row["author"], re.I)
        ]
        rng.shuffle(eligible)
        positions = [f"{language}{i}" for i in range(8)]
        missing = [label for label in positions if label not in reusable]
        selections = dict(reusable)
        for row in eligible[:180]:
            if not missing:
                break
            checkpoint()
            pg = row["id"]
            names = catalog.aliases(row, grouped)
            display = public.book_metadata(missing[0], (
                pg, row["title"], row["author"], names["author"], names["title"], names["ids"]))
            audit = evidence_record(display)
            if audit["ids"] & reserved or any(public.aliases(audit, old) for old in prior):
                failures.append(dict(id=pg, reason="registered identity or alias"))
                continue
            try:
                hits = search_aliases(revision, names, pathspec)
                if hits:
                    raise ValueError(f"catalog alias in {hits[0]}")
                url, rights, rdf = edition(row, names, language)
                display.update(author_aliases=names["author"], title_aliases=names["title"])
                audit = evidence_record(display)
                hits = search_aliases(revision, names, pathspec)
                if hits or any(public.aliases(audit, old) for old in prior):
                    raise ValueError("registered edition alias")
                book = public.fetch(display)
                audit = evidence_record(book)
                if any(public.aliases(audit, old) for old in prior):
                    raise ValueError("registered normalized body")
                if search_aliases(revision, dict(ids=[], author=[], title=[]), pathspec, audit["hashes"]):
                    raise ValueError("registered body digest")
            except (OSError, ValueError, AssertionError, RuntimeError, ElementTree.ParseError) as exc:
                failures.append(dict(id=pg, reason=str(exc) or "RDF identity, rights or language mismatch"))
                continue
            path = public.PANEL / "sources" / f"pg{pg}.rdf"
            path.write_bytes(rdf)
            book.update(rights=rights, rights_url=url, rights_record=public.pin(path))
            prior.append(audit)
            reserved.update(audit["ids"])
            selections[missing.pop(0)] = book
            print("SOURCE", language, book["id"], book["title"], flush=True)
        assert not missing, (language, missing, failures)
        books.extend(selections[label] for label in positions)
    return dict(seed=SEED, registry_revision=revision, inherited_source_records=len(prior) - len(books),
                catalog=public.pin(source), registry=registry, books=books, rejected=failures, replaced=replaced)
