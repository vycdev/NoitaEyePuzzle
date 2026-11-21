"""Reserve unused prose from the earlier practice gates' public source cache."""
from collections import defaultdict
from fnmatch import fnmatchcase
from io import BytesIO
import json
import os
from pathlib import Path
from random import Random
import re
import subprocess

from fg1389_sources import IDENTIFIER, evidence_record, norm
from fg1412_sources import source_inventory
from gt1542_sources import edition_metadata
from hy3025_fresh import METADATA_NAMES, TABLES
from pf1474_panel import aliases as same_work
import ro1475_sources as cache
from sc1409_replay_io import pin, read, verify, write

TASK_WORK = Path("generated/eg1547")
TASK_OUT = Path("results/eyegate360_1547_20261121")
REPLACEMENT = os.environ.get("EG1547_COHORT") == "replacement"
WORK = TASK_WORK / "replacement" if REPLACEMENT else TASK_WORK
OUT = TASK_OUT / "replacement" if REPLACEMENT else TASK_OUT
RESERVATION = OUT / "SOURCE_RESERVATION.json"
COPY = "results/copyrung_1413_20261118/PROTOCOL.json"
DEVELOPMENT = "results/eyegeom_1279_20261110/SOURCES.json"
GATE391 = "results/gate391_1542_20261121/SOURCE_RESERVATION.json"
CACHE = Path("../NoitaEyePuzzle-lane3/generated/ro1475/sources")
ORDER_SEED = 154736029
PLANTS = ("en0", "en1", "fi0", "fi1")
NAMES = set(METADATA_NAMES) | {"CALIBRATION_SOURCES.json", "FRESH_RESERVATION.json",
    "FRESH_SOURCE_SELECTION.json", "RESERVATIONS.json", "LONGJOB_RESERVATIONS.json",
    "PUBLIC_SOURCES.json", "SOURCES_MANIFEST.json", "BOOKS.json"}
EXTRAS = {COPY, DEVELOPMENT, GATE391, "results/pinsolve25rw_1521_20261120/FRESH_SOURCES.json",
          "results/known391_1525_20261120/SOURCE_RESERVATION.json",
          "results/eagersuffix30_1487_20261120/GATE_FREEZE.json",
          "results/deckstep30_1484_20261119/INPUTS.json",
          "results/w4ladder_1473_20261119/FREEZE.json",
          "results/tcladder_1283_20261110/v2/SOURCES.json", *map(str, TABLES)}
AUDIT_PATHS = cache.PATHS + (":(exclude,glob)results/gate391_*/*",
                            ":(exclude,glob)results/longjob*/*",
                            f":(exclude,glob){OUT}/*")
if REPLACEMENT:
    EXTRAS.add(str(TASK_OUT / "SOURCE_RESERVATION.json"))
FINNISH_VERSE_OR_PLAY = re.compile(r"\b(?:runo\w*|lauluja|säkeitä|näytelm\w*|komedia\w*|kokoelma)\b", re.I)


def git(*args):
    return subprocess.check_output(["git", *args], timeout=90)


def descriptors(value):
    """Include National Library IDs in the same audit as Gutenberg editions."""
    if isinstance(value, dict):
        identity = value.get("id")
        if isinstance(identity, str) and (IDENTIFIER.fullmatch(identity) or identity.startswith("URN:")):
            yield value
        for name, child in value.items():
            if name not in {"answer", "answers", "answer_seal", "plaintext", "ciphertext", "crib", "key",
                            "raw", "attempts", "errors", "failed", "fetch_attempts"}:
                yield from descriptors(child)
    elif isinstance(value, list):
        for child in value:
            yield from descriptors(child)


def metadata_paths(revision):
    def allowed(path):
        parts = Path(path).parts
        return (len(parts) == 3 and "generated" not in parts
                and (REPLACEMENT or parts[1] != OUT.name)
                and not parts[1].startswith(("gate391_", "longjob"))
                and (parts[-1] in NAMES or any(fnmatchcase(parts[-1], pattern)
                                              for pattern in ("*SOURCES*.json", "*RESERVATION*.json"))))

    tracked = {}
    for line in git("ls-tree", "-r", "--format=%(objectname) %(path)", revision, "--", "results").decode().splitlines():
        blob, path = line.split(" ", 1)
        if path in EXTRAS or allowed(path):
            tracked[path] = blob
    assert EXTRAS <= tracked.keys()
    return tracked


def prior_records(revision, assets):
    prior, used, inherited = source_inventory()
    old4, old5 = (read(path) for path in TABLES)
    table_hashes = {row["native_table"]["sha256"] for row in old4["models"]}
    table_hashes.update(row["sha256"] for row in old5["tables"] if re.search(r"/S_(en|fi)\.bin$", row["path"]))
    assert table_hashes == {row["sha256"] for row in assets}
    used.update(work for row in old4["models"] for work in [*row["training"], row["heldout"]])
    used.update(row["id"] for row in old5["training"])
    receipts = {}
    paths = metadata_paths(revision)
    data = subprocess.run(["git", "cat-file", "--batch"],
                          input="".join(f"{blob}\n" for blob in paths.values()).encode(),
                          stdout=subprocess.PIPE, check=True, timeout=90).stdout
    stream = BytesIO(data)
    for path, blob in paths.items():
        identity, object_type, size = stream.readline().decode().split()
        assert identity == blob and object_type == "blob"
        records = [evidence_record(row) for row in descriptors(json.loads(stream.read(int(size))))]
        assert stream.read(1) == b"\n"
        receipts[path] = dict(git_blob=blob, count=len(records))
        prior.extend(records)
        used.update(identity for row in records for identity in row["ids"])

    reserved = read(GATE391)["books"].values()
    expected = {"PG:70950": "In memoriam", "PG:60133": "Young Visitor to Mars",
                "PG:51327": "Virran varrelta", "PG:55516": "Buuritytön tarina"}
    assert {book["id"]: book["title"] for book in reserved} == expected
    for record in prior:
        if "PG:60133" in record["ids"]:
            record["titles"] = sorted(set(record["titles"]) | {"A Young Visitor to Mars"})
    return prior, {identity.casefold() for identity in used}, inherited, receipts, AUDIT_PATHS


def pool_identity(label, row, names):
    pg = row["id"] if label.startswith("en") else None
    title = row["title"] if pg else cache.national_title(row)
    identity = f"PG:{pg}" if pg else row["urn"]
    return dict(id=identity, title=title, author=row["author"], language=label[:2],
                title_aliases=names["title"], author_aliases=names["author"], PG_aliases=names["ids"])


def overlaps(book, prior, used):
    identity = evidence_record(book)
    return bool({i.casefold() for i in identity["ids"]} & used
                or any(same_work(identity, record) for record in prior))


def audit(revision, names, hashes=()):
    """Limit the older exact alias regex to files containing a required literal."""
    literals = set(map(str, names["ids"])) | set(hashes) | set(names.get("edition_ids", ()))
    for value in names["author"] + names["title"]:
        for form in {value, norm(value)}:
            words = re.findall(r"[^\W_]+", form)
            if words:
                literals.add(max(words, key=len))
    if not literals:
        return []
    paths = (*AUDIT_PATHS, cache.STYLE_METADATA)
    result = subprocess.run(["git", "grep", "--threads=1", "-I", "-i", "-l", "-z", "-F",
                             *(value for term in sorted(literals) for value in ("-e", term)),
                             revision, "--", *paths], capture_output=True, timeout=90)
    if result.returncode not in (0, 1):
        raise RuntimeError(result.stderr.decode())
    if not result.stdout:
        return []
    shortlist = tuple(f":(literal){item.split(':', 1)[1]}"
                      for item in result.stdout.decode().rstrip("\0").split("\0"))
    for start in range(0, len(shortlist), 128):
        cache.PATHS = shortlist[start:start+128]
        matches = cache.audit(revision, names, hashes)
        if matches:
            return matches
    return []


def verify_new(books, revision, assets):
    prior, used, inherited, receipts, _ = prior_records(revision, assets)
    for book in books.values():
        assert not overlaps(book, prior, used), f"Source became reserved: {book['id']}"
        assert not audit(revision, dict(ids=book["PG_aliases"], author=book["author_aliases"],
                                        title=book["title_aliases"], edition_ids=book.get("edition_ids", [])),
                         evidence_record(book)["hashes"]), book["id"]
    return dict(revision=revision, historical_records=len(prior), inherited_receipts=inherited,
                metadata=receipts, metadata_files=len(receipts))


def reserve(assets, check_time, earlier=None):
    revision = git("rev-parse", "origin/main").decode().strip()
    prior, used, inherited, receipts, _ = prior_records(revision, assets)
    historical_count = len(prior)
    cache.WORK = WORK
    cache.CATALOG = CACHE / "GUTINDEX.ALL"
    cache.FI_ARCHIVE = CACHE / "nlfcl-fi-vrt.zip"
    cache.FI_MARKER = CACHE / "nlfcl-fi-vrt.zip.md5"
    assert all(path.is_file() for path in (cache.CATALOG, cache.FI_ARCHIVE, cache.FI_MARKER)), (
        "Missing earlier gate's public source cache")
    catalog = cache.catalog()
    grouped = defaultdict(set)
    for gid, row in catalog.items():
        grouped[norm(row["title"])].add(gid)
    en = [row for gid, row in catalog.items()
          if gid >= 3000 and row["language"] == "english" and f"pg:{gid}" not in used
          and not cache.NO_TITLE.search(norm(row["title"]))
          and not re.search(r"\d|;", row["title"]) and len(row["author"].split()) >= 2
          and not re.search(r" and | et al\.", row["author"], re.I)]
    fi = [row for row in cache.finnish_catalog()
          if "urn" in row and row.get("year", "").isdigit() and int(row["year"]) < 1930
          and not cache.NO_TITLE.search(norm(row["title"]))
          and not FINNISH_VERSE_OR_PLAY.search(row["title"])]
    rng = Random(ORDER_SEED)
    rng.shuffle(en)
    rng.shuffle(fi)
    books, rejected = {}, []
    if earlier:
        rejected.extend(earlier["rejected"])
        for label, book in earlier["books"].items():
            if label.startswith("fi") and FINNISH_VERSE_OR_PLAY.search(book["title"]):
                rejected.append(dict(case=label, id=book["id"], reason="Verse title, excluded before any draw"))
                continue
            verify(book["body"])
            assert not overlaps(book, prior, used)
            books[label] = book
            prior.append(evidence_record(book))
            used.update(i.casefold() for i in prior[-1]["ids"])
    for label in PLANTS:
        if label in books:
            continue
        english = label.startswith("en")
        for row in en if english else fi:
            check_time()
            names = cache.aliases(row, grouped) if english else cache.finnish_aliases(row, grouped)
            book = pool_identity(label, row, names)
            if overlaps(book, prior, used) or audit(revision, names):
                rejected.append(dict(case=label, id=book["id"], reason="Earlier work, title, edition or author"))
                continue
            try:
                if english:
                    # The earlier gate cached the full catalogue. Fetch the missing body by its catalogue ID.
                    rdf, url, rights = edition_metadata(cache, row, names, "en")
                    if overlaps(pool_identity(label, row, names), prior, used) or audit(revision, names):
                        raise ValueError("Earlier Gutenberg edition alias")
                    content = cache.content(row, label)
                    rights_path = WORK / "sources" / str(row["id"]) / "catalog.rdf"
                    rights_path.write_bytes(rdf)
                    content.update(rights=rights, rights_url=url, rights_record=pin(rights_path),
                                   capture="Public body restored from earlier gate's cached Gutenberg catalogue")
                else:
                    content = cache.finnish_content(row, label)
                    content["capture"] = "Earlier gate's cached National Library corpus"
                    content["edition_ids"] = names["edition_ids"]
                book = dict(content, **pool_identity(label, row, names))
                if overlaps(book, prior, used) or audit(revision, names, evidence_record(book)["hashes"]):
                    raise ValueError("Earlier body or edition")
                verify(book["body"])
            except (ValueError, OSError) as error:
                rejected.append(dict(case=label, id=book["id"], reason=str(error)))
                continue
            books[label] = book
            prior.append(evidence_record(book))
            used.update(i.casefold() for i in prior[-1]["ids"])
            print("Source identity verified", label, book["id"], flush=True)
            break
        else:
            raise RuntimeError(f"No unused public work in the local source catalogue for {label}")
    write(RESERVATION, dict(books=books, historical_records=historical_count,
                            metadata_revision=revision, inherited_receipts=inherited, metadata=receipts,
                            excluded_catalogues=sorted(EXTRAS), source_order_seed=ORDER_SEED,
                            cache=[pin(path) for path in (cache.CATALOG, cache.FI_ARCHIVE, cache.FI_MARKER)],
                            rejected=rejected))
    return books
