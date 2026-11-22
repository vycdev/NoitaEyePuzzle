"""Recheck two reserved editions and audit one further public work per language."""
from collections import defaultdict
import json
from pathlib import Path
import re
import subprocess

from fg1605_runtime import OUT, ROOT, WORK, checkpoint, deadline, pin, require_freeze, setup
from fm1577_common import awake, read, write
from gp1581_runtime import same_bytes
import gp1581_sources as audit

OLD = ROOT.with_name("NoitaEyePuzzle-lane3") / "results/w4gatepack_1581_20261122"
PUBLIC = audit.public
PREFLIGHT_MANIFEST = "results/tcact_1245_20261110/GENERATED_MANIFEST1245_PART000.json"
PREFLIGHT_ROSTER = "results/tcact_1245_20261110/SOURCES1245.json"
CATALOG_RESERVATION = "results/starprop_1083_20261105/RESERVATIONS1083.json"
CATALOG_USAGE = "results/starprop_1083_20261105/SOURCE_USAGE1083.json"
RESERVATION_REFERENCES = {
    "notes/W4GATEPACK_20261122.md", "results/w4gatepack_1581_20261122/SOURCE_RESERVATION.json",
    "results/freshgate960_1605_20261122/PLAN.md",
}
AGGREGATE_REFERENCES = {
    "results/marathon112_1239_20261110/RESERVED_SET1239.json": "tokens",
    "results/marathon113_1243_20261110/RESERVATION_AUDIT1243.json": "ids",
    "results/marathon113_1243_20261110/RESERVATION_AUDIT1243_LATEST.json": "ids",
}


def source_snapshot(ref, stop):
    """Capture exact committed metadata paths, with no answer, packet or scratch paths."""
    rows = audit.git("ls-tree", "-rlz", ref, "--", "notes", "results", "scripts",
                     "data/reference_texts/README.md", "data/derived/source_audit.json",
                     timeout=stop-awake())
    paths, sizes = defaultdict(list), {}
    for line in filter(None, rows.split(b"\0")):
        metadata, name = line.split(b"\t", 1)
        mode, kind, digest, size = metadata.split()
        path = Path(name.decode())
        folded = str(path).lower()
        if kind != b"blob" or mode == b"120000" or "private" in folded:
            continue
        if set(part.lower() for part in path.parts[1:-1]) & audit.EXCLUDED_FOLDERS:
            continue
        if path.parts[0] == "results":
            stem = path.stem.lower()
            if path.suffix not in audit.RECEIPT_SUFFIXES or not re.search(
                    r"plan|protocol|source|reserv|provenance|intake|bibliograph|freeze|manifest", stem):
                continue
            if re.search(r"answer|plaintext|witness|longjob|cert_|historical", folded):
                continue
        elif path.parts[0] == "notes" and path.suffix != ".md":
            continue
        paths[digest].append(str(path))
        sizes[digest] = int(size)
    request = WORK / "tmp/source-audit-blobs.txt"
    archive = WORK / "tmp/source-audit-snapshot.txt"
    request.write_bytes(b"\n".join(paths) + b"\n")
    with request.open("rb") as src, archive.open("wb") as dst:
        subprocess.run(["git", "cat-file", "--batch"], cwd=ROOT, stdin=src, stdout=dst,
                       check=True, timeout=stop-awake())
    return archive, paths, sizes, pin(request)


def matching_paths(archive, paths, sizes, terms):
    patterns = [item.casefold().encode() for item in terms]
    hits = set()
    with archive.open("rb") as stream:
        for digest, names in paths.items():
            header = stream.readline().split()
            assert header == [digest, b"blob", str(sizes[digest]).encode()]
            payload = stream.read(sizes[digest]).decode(errors="replace").casefold().encode()
            if any(term in payload for term in patterns):
                hits.update(names)
            assert stream.read(1) == b"\n"
    return hits


def identities(names):
    return {form for form in {*audit.literals(names), *(f"PG{i}" for i in names["ids"])} if form}


def digests(book):
    return {book["raw"]["sha256"], book["body"]["sha256"], book["normalized_body_sha256"]}


def edition_terms(book):
    if not book["id"].startswith("PG:"):
        return set()
    raw = (ROOT / book["raw"]["path"]).read_text(encoding="utf-8-sig")
    header = raw.split("*** START OF", 1)[0]
    aliases = re.findall(r"^(?:Alternate title|Alternative title|Other title|Subtitle):\s*(.+)$", header, re.I | re.M)
    return identities(dict(ids=[], title=aliases, author=[]))


def verify_reserve_hits(ref, archive, paths, sizes, label, book, extra):
    hits = matching_paths(archive, paths, sizes, identities(book["aliases"]) | digests(book) | extra)
    unexpected = hits - RESERVATION_REFERENCES
    if label == "EN0" and PREFLIGHT_MANIFEST in unexpected:
        # Step 1245 retained a candidate capture. Its source worker reads
        # only SOURCES1245's selected books, which exclude this edition.
        old = json.loads(audit.git("show", f"{ref}:{PREFLIGHT_ROSTER}"))
        assert 75438 not in {record["book"] for record in old["books"]}
        unexpected.remove(PREFLIGHT_MANIFEST)
    if label == "FI0":
        if CATALOG_RESERVATION in unexpected:
            catalogue = json.loads(audit.git("show", f"{ref}:{CATALOG_RESERVATION}"))
            usage = json.loads(audit.git("show", f"{ref}:{CATALOG_USAGE}"))
            assert 16395 in catalogue["finnish_reserved_ids"] and 16395 not in usage["used_ids"]
            unexpected.remove(CATALOG_RESERVATION)
        for name in sorted(unexpected & AGGREGATE_REFERENCES.keys()):
            record = audit.git("show", f"{ref}:{name}").decode()
            entry = json.loads(record)
            tokens = entry.pop(AGGREGATE_REFERENCES[name])
            # The earlier scripts add arbitrary administrative integers to these
            # token lists. The alias appears only in the aggregate index here.
            assert "PG:16395" in tokens
            remaining = json.dumps(entry, ensure_ascii=False).casefold()
            if not any(term.casefold() in remaining for term in extra | identities(book["aliases"])):
                unexpected.remove(name)
    if unexpected:
        raise ValueError(f"{label} reserve has a prior edition/alias reference outside reservations: {sorted(unexpected)}")
    return sorted(hits)


def reserves(ref, archive, paths, sizes):
    receipt = OLD / "SOURCE_RESERVATION.json"
    previous = read(receipt)["books"]
    entries = PUBLIC.catalog()
    en = PUBLIC.content(entries[75438], "EN0")
    fi = PUBLIC.finnish_content(dict(id="403", urn="URN:NBN:fi-fd2015-00009455",
                                     title="Kaarlo Kramsun runoelmia", author="Kramsu, Kaarlo", year="1887"), "FI0")
    en["aliases"] = previous["ENreserve"]["aliases"]
    fi["aliases"] = previous["FIreserve"]["aliases"]
    references = {}
    for label, key, record, extra in (
            ("EN0", "ENreserve", en, edition_terms(en)),
            ("FI0", "FIreserve", fi, identities(dict(ids=[16395], author=[], title=[],
                 edition_ids=["URN:NBN:fi-fd2015-00009439", "fd2015-00009439", "fd2015-00009455"]))),
    ):
        prior = previous[key]
        assert record["id"] == prior["id"] and record["normalized_body_sha256"] == prior["normalized_body_sha256"]
        assert same_bytes(record["body"], prior["body"]) and same_bytes(record["raw"], prior["raw"])
        references[label] = verify_reserve_hits(ref, archive, paths, sizes, label, record, extra)
        record["verified_edition_aliases"] = sorted(extra)
    return {"EN0": en, "FI0": fi}, references


def new_works(archive, books, stop):
    audit.SELECTION_SEED = 1605004
    candidates = audit.catalogue_choices()
    terms_by_id = {str(row.get("urn", row["id"])): identities(aliases)
                   for group in candidates.values() for row, aliases in group}
    matches = {line.casefold() for line in audit.scan(archive, set().union(*terms_by_id.values()), stop).splitlines()}
    rejected = {}
    for label in ("EN1", "FI1"):
        for row, aliases in candidates[label[:2].lower()]:
            audit.require_time(stop)
            identity = str(row.get("urn", row["id"]))
            used = {term.casefold() for term in terms_by_id[identity]} & matches
            overlaps = any(set(map(audit.norm, aliases[field])) & set(map(audit.norm, old["aliases"][field]))
                           for field in ("title", "author") for old in books.values())
            if used or overlaps:
                rejected[identity] = "prior or overlapping edition, title, or author alias"
                continue
            try:
                capture = PUBLIC.content if label.startswith("EN") else PUBLIC.finnish_content
                book = capture(row, label)
            except (ValueError, OSError) as exc:
                rejected[identity] = type(exc).__name__
                continue
            alternatives = edition_terms(book)
            fingerprints = digests(book)
            if audit.scan(archive, alternatives | fingerprints, stop) or any(
                    fingerprints & digests(old) for old in books.values()):
                rejected[identity] = "edition variant or body match"
                continue
            books[label] = book | dict(aliases=aliases, verified_edition_aliases=sorted(alternatives))
            break
        else:
            raise ValueError(f"No clean public work for {label}")
    return {lang: len(rows) for lang, rows in candidates.items()}, rejected


def main():
    setup()
    require_freeze()
    stop = deadline(960)
    audit.WORK = PUBLIC.WORK = WORK
    sources = WORK / "sources"
    PUBLIC.CATALOG = sources / "GUTINDEX.ALL"
    PUBLIC.FI_ARCHIVE = sources / "nlfcl-fi-vrt.zip"
    PUBLIC.FI_MARKER = sources / "nlfcl-fi-vrt.zip.md5"
    for name in ("PLAN.md", "SOURCE_RESERVATION.json"):
        assert same_bytes(pin(OLD / name), pin(ROOT / "results/w4gatepack_1581_20261122" / name))
    ref = audit.git("rev-parse", "origin/main").decode().strip()
    snapshot, paths, sizes, request_pin = source_snapshot(ref, stop)
    books, references = reserves(ref, snapshot, paths, sizes)
    candidates, rejected = new_works(snapshot, books, stop)
    source_record = OUT / "SOURCES.json"
    write(source_record, dict(origin_commit=ref, method="1581 alias and public edition checks on exact committed metadata paths",
          inventory=dict(paths=sum(map(len, paths.values())), blobs=len(paths), bytes=sum(sizes.values()), request=request_pin),
          catalogues=list(map(pin, (PUBLIC.CATALOG, PUBLIC.FI_ARCHIVE, PUBLIC.FI_MARKER))),
          prior_source_receipt=pin(OLD / "SOURCE_RESERVATION.json"), reserve_cross_references=references,
          reference_dispositions={PREFLIGHT_MANIFEST: "retained capture only; excluded from step 1245's selected source roster",
                                  CATALOG_RESERVATION: "catalogue candidate only; absent from the 66 used editions in SOURCE_USAGE1083",
                                  **dict.fromkeys(AGGREGATE_REFERENCES, "aggregate token list, without selected work or text")},
          candidates=candidates, rejected=rejected, books=books))
    snapshot.unlink()
    checkpoint("STAGE1_SOURCES", status="PASS", works=len(books), sources=pin(source_record))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, AssertionError) as error:
        checkpoint("STAGE1_SOURCES", status="INCOMPLETE-SOURCES", reason=str(error) or type(error).__name__)
        raise
