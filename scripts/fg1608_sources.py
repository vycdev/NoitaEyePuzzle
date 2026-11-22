"""Apply the step 1605 fresh-work audit to two new sources per language."""
from collections import Counter

import fg1605_sources as previous
import gp1581_sources as audit
from fg1608_runtime import OLD, ORDER, OUT, ROOT, WORK, begin, checkpoint, deadline, pin, require_freeze, setup
from fm1577_common import read, write
from gp1581_runtime import same_bytes

SOURCE_SEED = 1608004
PUBLIC = audit.public


def source_audit():
    begin("STAGE1")
    require_freeze()
    stop = deadline()
    previous.WORK = audit.WORK = PUBLIC.WORK = WORK
    source_dir = WORK / "sources"
    source_dir.mkdir(exist_ok=True)
    settings = ("CATALOG", "FI_ARCHIVE", "FI_MARKER")
    catalogues = read(OLD / "SOURCES.json")["catalogues"]
    for attribute, spec in zip(settings, catalogues, strict=True):
        original = ROOT / spec["path"]
        assert same_bytes(pin(original), spec)
        # Reuse the verified public captures without copying the 332 MiB archive.
        setattr(PUBLIC, attribute, original)
    ref = audit.git("rev-parse", "origin/main").decode().strip()
    archive, paths, sizes, request = previous.source_snapshot(ref, stop)
    audit.SELECTION_SEED = SOURCE_SEED
    candidates = audit.catalogue_choices()
    terms = {str(row.get("urn", row["id"])): previous.identities(aliases)
             for group in candidates.values() for row, aliases in group}
    all_terms = set().union(*terms.values())
    matches = {line.casefold() for line in audit.scan(archive, all_terms, stop).splitlines()}
    books, rejected, alias_paths = {}, {}, {}
    for label in ORDER:
        language = label[:2].lower()
        capture = PUBLIC.content if language == "en" else PUBLIC.finnish_content
        for row, aliases in candidates[language]:
            audit.require_time(stop)
            identity = str(row.get("urn", row["id"]))
            candidate_terms = {t.casefold() for t in terms[identity]}
            if identity in rejected or any(book["id"] == identity or book["id"] == f"PG:{identity}"
                                           for book in books.values()):
                continue
            found = candidate_terms & matches
            intersects = any(
                set(map(audit.norm, aliases[field])) & set(map(audit.norm, book["aliases"][field]))
                for field in ("title", "author") for book in books.values())
            if found or intersects:
                rejected[identity] = "prior or overlapping edition, title, or author alias"
                continue
            try:
                book = capture(row, label)
            except (ValueError, OSError) as error:
                rejected[identity] = f"public capture rejected ({type(error).__name__})"
                continue
            edition_terms = previous.edition_terms(book)
            fingerprints = previous.digests(book)
            if audit.scan(archive, edition_terms | fingerprints, stop) or any(
                    fingerprints & previous.digests(old) for old in books.values()):
                rejected[identity] = "edition variant or body match"
                continue
            # Confirm the selected edition's literal spellings and fingerprints
            # against the exact metadata paths scanned by step 1605.
            hits = previous.matching_paths(archive, paths, sizes, terms[identity] | edition_terms | fingerprints)
            if hits:
                alias_paths[identity] = hits
                rejected[identity] = "committed alias or body match"
                continue
            books[label] = book | dict(aliases=aliases, verified_edition_aliases=sorted(edition_terms))
            break
        else:
            raise ValueError(f"No clean public work for {label} after the frozen catalogue scan")
    assert Counter(book["language"] for book in books.values()) == {"english": 2, "finnish": 2}
    destination = OUT / "SOURCES.json"
    write(destination, dict(origin_commit=ref, selection_seed=SOURCE_SEED, catalogues=catalogues, books=books,
          candidates={lang: len(rows) for lang, rows in candidates.items()}, rejected=rejected,
          rejected_alias_paths=alias_paths, selected_alias_hits={label: [] for label in books},
          inventory=dict(paths=sum(map(len, paths.values())), unique_blobs=len(paths),
                         bytes=sum(sizes.values()), request=request),
          method="1605 committed metadata snapshot, catalogue/title/author/edition aliases, edition headers and body hashes",
          historical_metadata=list(map(pin, (OLD / "SOURCES.json", OLD / "SOURCE_ALIAS_CHECK.json",
              ROOT / "results/w4gatepack_1581_20261122/SOURCE_RESERVATION.json",
              ROOT / "results/w4gate960b_1601_20261122/PLAN.md")))))
    archive.unlink()
    checkpoint("STAGE1_SOURCES", status="PASS", works=len(books), sources=pin(destination))


if __name__ == "__main__":
    setup()
    try:
        source_audit()
    except (OSError, ValueError) as error:
        checkpoint("STAGE1_SOURCES", status="INCOMPLETE-SOURCES", reason=str(error))
        raise
