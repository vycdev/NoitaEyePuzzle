"""Reuse the 1547 public prose builder with a complete source-receipt inventory."""
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import re
import subprocess

import eg1547_sources as history
from cg1551_runtime import OUT, ROOT, WORK, setup, stage
from sc1409_replay_io import pin, read, write

RESERVATION = OUT / "SOURCE_RESERVATION.json"
SOURCE_SEED = 155136029
CACHE = WORK.parent / "ro1475/sources"
LANE1 = ROOT.with_name("NoitaEyePuzzle")
EARLIER = "results/eyegate360_1547_20261121"
EXCLUDED = ("results/coregate360_1551_20261121/", "results/tiewall360",
            "notes/TIEWALL360", "scripts/tw1550_", "notes/pending/step1550_")
RECEIPT_WORDS = ("source", "reserv", "used_work", "fresh_choice")
PRIOR_RECORDS = history.prior_records
FINNISH_CATALOG = history.cache.finnish_catalog
ORIGINAL_CONTENT = history.cache.content


def receipt(path):
    return any(word in path.stem.lower() for word in RECEIPT_WORDS)


def metadata_paths(revision):
    listing = history.git("ls-tree", "-r", "--format=%(objectname) %(path)", revision, "--", "results")
    selected = {}
    for line in listing.decode().splitlines():
        blob, name = line.split(" ", 1)
        path = Path(name)
        if name.startswith((*EXCLUDED, EARLIER)) or "generated" in path.parts:
            continue
        if name in history.EXTRAS or (path.suffix.lower() == ".json" and receipt(path)):
            selected[name] = blob
    assert history.EXTRAS <= selected.keys()
    return selected


def prior_records(revision, assets):
    prior, used, inherited, receipts, paths = PRIOR_RECORDS(revision, assets)
    listing = history.git("ls-tree", "-r", "--format=%(objectname) %(path)", revision, "--", EARLIER)
    for line in listing.decode().splitlines():
        blob, name = line.split(" ", 1)
        path = Path(name)
        if path.suffix.lower() != ".json" or not receipt(path) or "generated" in path.parts:
            continue
        source = LANE1 / path
        assert history.git("hash-object", str(source)).decode().strip() == blob
        records = [history.evidence_record(r) for r in history.descriptors(read(source))]
        prior.extend(records)
        used.update(i.casefold() for record in records for i in record["ids"])
        receipts[name] = dict(git_blob=blob, count=len(records), read_from="lane 1")
    assert f"{EARLIER}/SOURCE_RESERVATION.json" in receipts
    assert f"{EARLIER}/replacement/SOURCE_RESERVATION.json" in receipts
    print(f"Audited {len(receipts)} receipt files and {len(prior)} work records", flush=True)
    return prior, used, inherited, receipts, paths


@lru_cache(maxsize=1)
def exact_audit_paths(revision):
    listing = history.git("ls-tree", "-r", "--name-only", revision, "--", "results").decode().splitlines()
    return [name for name in listing
            if not name.startswith((*EXCLUDED, EARLIER))
            and "generated" not in (path := Path(name)).parts
            and path.suffix.lower() in {".json", ".md", ".csv", ".tsv"}
            and (receipt(path) or name in history.EXTRAS)]


@lru_cache(maxsize=1024)
def scan(revision, pattern):
    notes = ("notes", "scripts", "data/reference_texts/README.md",
             *(f":(exclude,glob){item}**" for item in EXCLUDED if not item.startswith("results/")))
    results = exact_audit_paths(revision)
    for paths in (notes, *(results[i:i+700] for i in range(0, len(results), 700))):
        found = subprocess.run(["git", "grep", "--threads=1", "-I", "-i", "-l", "-P", "-e", pattern,
                                revision, "--", *paths], capture_output=True, text=True, timeout=30)
        if found.returncode not in (0, 1):
            raise RuntimeError(found.stderr)
        if found.stdout:
            return tuple(found.stdout.splitlines())
    return ()


def audit(revision, names, hashes=()):
    # Search full aliases and typed catalogue references. Bare integers also
    # occur in ciphertext receipts and carry no work-identity information.
    terms = [term for alias in names["title"] + names["author"] for term in history.cache.terms(alias)]
    terms += [re.escape(identity) for identity in names.get("edition_ids", ())]
    terms += list(hashes)
    for gid in names["ids"]:
        terms.append(rf'(?:\bpg[: #_-]*|\bebooks/|\bepub/|\bgutenberg[.a-z/ :#-]*|'
                     rf'"(?:id|pg|work|book|ebook)"\s*:\s*"?){gid}\b')
    matches = scan(revision, "|".join(dict.fromkeys(terms))) if terms else ()
    print("Source audit", names["title"][0], "matched earlier reference" if matches else "clear",
          flush=True)
    return matches


def cached_finnish_catalog():
    path = WORK / "finnish_catalog.json"
    if not path.exists():
        print("Indexing the checked Finnish public archive", flush=True)
        write(path, FINNISH_CATALOG())
    return read(path)


def public_body(row, label):
    # The main Gutenberg host and several old -0.txt mirror paths returned
    # 503/404. Its public catalogue mirror has the complete standard edition.
    gid = row["id"]
    url = f"https://gutenberg.pglaf.org/cache/epub/{gid}/pg{gid}.txt"
    try:
        raw = history.cache.fetch(url, 4_000_000, seconds=10)
    except OSError:
        return ORIGINAL_CONTENT(row, label)
    text = raw.decode("utf-8-sig").replace("\r\n", "\n")
    start, end = (re.search(r"^\*\*\*\s*" + mark + r" OF [^\n]+", text, re.I | re.M)
                  for mark in ("START", "END"))
    if not start or not end or start.end() >= end.start():
        raise ValueError("Gutenberg boundary mismatch")
    marker = history.norm(start[0])
    if history.norm(row["title"]) not in marker and not marker.endswith(f"ebook {gid}"):
        raise ValueError("Gutenberg title marker differs")
    header, body = text[:start.start()], text[start.end():end.start()]
    for field in ("Title", "Author", "Language"):
        value = re.search(r"^" + field + r":\s*([^\n]+)", header, re.M | re.I)
        if value and history.norm(row[field.lower()]) not in history.norm(value[1]):
            raise ValueError(f"Catalog {field.lower()} differs from edition")
    normalized = history.cache.normalized_body(body)
    if len(normalized) < 25_000:
        raise ValueError("Prose body too short for the independent draw windows")
    folder = WORK / "sources" / str(gid)
    folder.mkdir(parents=True, exist_ok=True)
    raw_path, body_path = folder / "raw.txt", folder / "body.txt"
    raw_path.write_bytes(raw)
    body_path.write_text(body, encoding="utf-8")
    return dict(case=label, fetch_url=url, catalog_url=f"https://www.gutenberg.org/ebooks/{gid}",
                raw=pin(raw_path), body=pin(body_path),
                normalized_body_sha256=sha256(normalized.encode()).hexdigest())


def reserve(assets, check_time):
    history.WORK, history.OUT, history.CACHE = WORK, OUT, CACHE
    history.RESERVATION, history.ORDER_SEED = RESERVATION, SOURCE_SEED
    history.metadata_paths, history.prior_records, history.audit = metadata_paths, prior_records, audit
    history.cache.finnish_catalog, history.cache.content = cached_finnish_catalog, public_body
    history.cache.NO_TITLE = re.compile(history.cache.NO_TITLE.pattern + r"|\b(cookery|curry dishes|scientific studies)\b")
    return history.reserve(assets, check_time)


if __name__ == "__main__":
    from cg1551_runtime import free_disk, remaining

    setup()
    assert read(OUT / "STAGE0.json")["status"] == "PASS"

    def check_time():
        assert remaining() > 2400
        free_disk()

    books = reserve(read(OUT / "PINS.json")["assets"], check_time)
    stage("SOURCE_AUDIT", status="PASS", works=[book["id"] for book in books.values()])
