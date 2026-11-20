"""Select two public editions against a single, scoped repository metadata index."""
from collections import defaultdict
from fnmatch import fnmatchcase
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import unicodedata

import ro1475_sources as audit

from ro30_1492_watch import WORK, pin

audit.WORK = WORK
audit.CATALOG = WORK / "sources/GUTINDEX.ALL"
audit.FI_ARCHIVE = WORK / "sources/nlfcl-fi-vrt.zip"
audit.FI_MARKER = WORK / "sources/nlfcl-fi-vrt.zip.md5"
PROTECTED = ("results/eagersuffix30_1487_20261120/GATE_*", "scripts/es1487_*")
SCOPE = ("notes metadata", "script source references", "README for reference texts",
         "step 1475 source and registration receipt patterns")


def canonical(text):
    raw = unicodedata.normalize("NFKD", text.casefold()).encode("ascii", errors="ignore")
    return re.sub(rb"[^a-z0-9]+", b" ", raw).strip()


def entitled(path):
    if any(fnmatchcase(path, pattern) for pattern in PROTECTED):
        return False
    if path == "data/reference_texts/README.md" or path == audit.STYLE_METADATA:
        return True
    parts = path.split("/")
    if parts[0] == "notes":
        return Path(path).suffix == ".md"
    if parts[0] == "scripts":
        return Path(path).suffix in {".py", ".cpp", ".h", ".js", ".cjs"}
    return (len(parts) == 3 and parts[0] == "results" and parts[1] != "styleen29_1468_20261119"
            and any(fnmatchcase(parts[2], stem + extension) for stem in audit.RESULT_RECEIPTS
                    for extension in (".json", ".md")))


def metadata_index(revision):
    from sc1409_replay_io import read, write

    cache = WORK / "cache" / f"source_index_{revision}"
    log = cache.with_suffix(".json")
    if cache.is_file() and log.is_file():
        index = cache.read_bytes()
        info = read(log)
        assert sha256(index).hexdigest() == info["normalized_index_sha256"]
        return index, cache, info
    rows = subprocess.check_output(["git", "ls-tree", "-rz", revision, "--",
                                   "notes", "scripts", "results", "data/reference_texts/README.md"],
                                  timeout=90).decode().split("\0")
    selected = {}
    for row in filter(None, rows):
        head, name = row.split("\t", 1)
        if entitled(name):
            _, kind, object_id = head.split()
            assert kind == "blob"
            selected.setdefault(object_id, name)
    objects = "\n".join(selected).encode() + b"\n"
    print("SCOPED_SOURCE_OBJECTS", len(selected), flush=True)
    batch = subprocess.run(["git", "cat-file", "--batch"], input=objects, capture_output=True,
                           check=True, timeout=420).stdout
    received = []
    offset = 0
    for object_id in selected:
        end = batch.index(b"\n", offset)
        name, kind, size = batch[offset:end].decode().split()
        assert name == object_id and kind == "blob"
        offset = end + 1
        body = batch[offset:offset + int(size)]
        assert batch[offset + int(size)] == 10
        offset += int(size) + 1
        received.append(canonical(body.decode(errors="replace")))
    assert offset == len(batch)
    index = b" " + b"\n".join(b" " + item + b" " for item in received) + b" "
    info = dict(objects=len(selected), bytes=len(index), normalized_index_sha256=sha256(index).hexdigest())
    cache.write_bytes(index)
    write(log, info)
    return index, cache, info


def aliases(row, grouped):
    names = audit.aliases(row, grouped)
    editions = [form.format(number) for number in names["ids"] for form in (
        "PG:{}", "pg{}", "/ebooks/{}", "/epub/{}/", "/files/{}/", "/{}-0.txt")]
    return dict(names, edition_ids=editions)


def checks(names, hashes=()):
    identifiers = [f"PG:{number}" for number in names["ids"]]
    return set(names["title"] + names["edition_ids"] + identifiers + list(hashes))


def hits(index, terms):
    return sorted(term for term in terms if b" " + canonical(term) + b" " in index)



def match_menu(path, terms):
    """Use one literal pass to identify archived names across the candidate menu."""
    patterns = WORK / "cache/source_patterns.txt"
    keys = {canonical(term) for term in terms}
    assert b"" not in keys
    patterns.write_bytes(b"\n".join(sorted(keys)) + b"\n")
    result = subprocess.run(["rg", "--threads", "1", "--text", "--fixed-strings", "--only-matching",
                             "--word-regexp", "--no-filename", "--no-line-number", "--file", patterns, path],
                            capture_output=True, timeout=240)
    if result.returncode not in (0, 1):
        raise RuntimeError(result.stderr.decode())
    return {line.strip() for line in result.stdout.splitlines()}


def select_recent_gutenberg(labels):
    audit.git("fetch", "origin")
    origin = audit.git("rev-parse", "origin/main").decode().strip()
    index, path, scope = metadata_index(origin)
    entries = audit.catalog()
    grouped = defaultdict(set)
    for number, row in entries.items():
        grouped[audit.norm(row["title"])].add(number)
    finnish = [row for number, row in sorted(entries.items(), reverse=True)
               if number >= 72000 and row["language"] == "finnish"
               and len(row["title"].split()) >= 2 and len(row["author"].split()) >= 2
               and not any(word in row["author"] for word in (",", " and ", " ja "))
               and not any(char.isdigit() for char in row["title"])
               and not re.search(r"näytelmä|näytö|runo", row["subtitle"], flags=re.I)]
    library = [row for row in audit.finnish_catalog()
               if row.get("urn") and row.get("author") and row.get("title")
               and len(audit.national_title(row).split()) >= 2
               and re.fullmatch(r"\d{4}", row.get("year", ""))
               and not re.search(r"näytelmä|näytö|runo", row["title"], flags=re.I)]
    print("NATIONAL_LIBRARY_OPTIONS", len(library), flush=True)
    options = [(row, audit.finnish_aliases(row, grouped), audit.finnish_content) for row in library]
    options.extend((row, aliases(row, grouped), audit.content) for row in finnish)
    mentions = match_menu(path, {term for _, names, _ in options for term in checks(names)})
    def estimated_overlap(option):
        _, names, _ = option
        return any(canonical(term) in mentions for term in checks(names))
    options.sort(key=estimated_overlap)
    print("FINNISH_CANDIDATES", len(options), "no provisional alias", sum(not estimated_overlap(x) for x in options),
          flush=True)
    books, rejected = [], []
    english = entries[73788], aliases(entries[73788], grouped), audit.content
    menus = ([english], options)
    for label, candidates in zip(labels, menus, strict=True):
        for row, names, extract in candidates:
            work_terms = checks(names)
            normalization_hits = [term for term in work_terms if canonical(term) in mentions] if label == "fi0" else []
            matches = normalization_hits or hits(index, work_terms)
            if matches:
                rejected.append(dict(id=row["id"], matched_aliases=sorted(matches)))
                continue
            print("CHECK_PUBLIC_WORK", label, row["id"], flush=True)
            try:
                book = extract(row, label)
            except ValueError as error:
                rejected.append(dict(id=row["id"], reason=str(error)))
                continue
            hashes = [book["normalized_body_sha256"], book["raw"]["sha256"], book["body"]["sha256"]]
            if hits(index, hashes):
                rejected.append(dict(id=row["id"], reason="prior edition digest"))
                continue
            author_hits = hits(index, names["author"])
            books.append(dict(book, aliases=names, edition_hashes=hashes,
                              prior_author_mentions=author_hits, new_work_terms=sorted(work_terms)))
            print("SOURCE_VERIFIED", label, book["id"], flush=True)
            break
        else:
            raise ValueError(f"No unused public work found for {label}.")
    audit.git("fetch", "origin")
    latest = audit.git("rev-parse", "origin/main").decode().strip()
    if latest != origin:
        fresh, _, scope = metadata_index(latest)
        for book in books:
            assert not hits(fresh, book["new_work_terms"] + book["edition_hashes"]), book["id"]
    return dict(origin_before_choice=origin, origin_after_download=latest, index=scope,
                catalog=pin(audit.CATALOG), catalog_url=audit.CATALOG_URL, exact_scope=SCOPE,
                national_archive=pin(audit.FI_ARCHIVE), national_archive_url=audit.FI_URL,
                exclusions=PROTECTED, books=books, rejected=rejected,
                procedure="Read each allowed Git metadata blob once. Test canonical titles, author name orders, qualified catalogue IDs and edition hashes. Treat a prior author mention as distinct from use of the work and retain any such mention.")
