"""Audit public source works against committed metadata and the two named lanes."""
from collections import defaultdict
from hashlib import file_digest
from html import unescape
from itertools import chain
import json
from pathlib import Path
from random import Random
import re
import subprocess
import sys
from zipfile import ZipFile

from fm1577_common import awake, read, replay, write
from gp1581_runtime import OUT, ROOT, WORK, begin, checkpoint, pin, require_time, same_bytes, setup
import ro1475_sources as public
from fg1389_sources import norm, normalized_body

LABELS = ("EN0", "EN1", "ENdev", "ENreserve", "FI0", "FI1", "FIdev", "FIreserve")
SELECTION_SEED = 1581004
HISTORY = (
    ("lane1", ROOT.with_name("NoitaEyePuzzle"), "w4decode29_1579_20261122",
     ("W4DECODE29_20261122.md",), ("PLAN.md", "STAGE0.json", "STAGE1.json", "RESULT.json")),
    ("lane2", ROOT.with_name("NoitaEyePuzzle-lane2"), "w4readers29_1580_20261122",
     ("W4READERS29_20261122.md",), ("PLAN.md", "STAGE0.json", "STAGE1.json", "PLANTS.json", "RESULT.json")),
)
RECEIPT_SUFFIXES = {".md", ".json", ".jsonl", ".csv", ".tsv", ".txt", ".sha256"}
EXCLUDED_FOLDERS = {"generated", "scratch", "raw", "truth", "answers", "evaluator", "ft1578",
                    "fulltextlong_1578_20261122", "inputs", "packets"}


def git(*argv, cwd=ROOT, timeout=60):
    return subprocess.check_output(["git", *argv], cwd=cwd, timeout=timeout)


def sibling_receipts():
    files, bodies = {}, []
    for lane, clone, folder, notes, receipts in HISTORY:
        files[lane] = []
        for relative in chain((Path("notes") / name for name in notes),
                              (Path("results") / folder / name for name in receipts)):
            path = clone / relative
            if path.is_file():
                files[lane].append(pin(path))
                bodies.append(path.read_text())
    return files, "\n".join(bodies)


def literals(names):
    for alias in (*names["title"], *names["author"], *names.get("edition_ids", ())):
        for form in (alias, norm(alias)):
            yield form
            yield form.replace(" ", "_")
            yield form.replace(" ", "-")
            yield form.replace(" ", "%20")
            yield json.dumps(form, ensure_ascii=True)[1:-1]
    for identity in names["ids"]:
        yield from (f"{prefix}{identity}" for prefix in
                    ("PG:", "PG ", "PG#", "PG-", "ebooks/", "files/", "etext/", "epub/"))
        for field in ("id", "pg", "work", "book", "ebook"):
            yield from (f'"{field}":{gap}{quote}{identity}'
                        for gap in ("", " ") for quote in ("", '"'))


def receipt_snapshot(ref, deadline):
    """Open the exact committed blob list defined by the metadata pathspecs."""
    require_time(deadline)
    tree = git("ls-tree", "-rlz", ref, "--", "notes", "results", "scripts",
               "data/reference_texts/README.md", "data/derived/source_audit.json",
               timeout=deadline - awake())
    notes, scripts, receipts, blobs = 0, 0, 0, {}
    for line in tree.split(b"\0"):
        if not line:
            continue
        metadata, raw = line.split(b"\t", 1)
        mode, kind, blob, size = metadata.split()
        path = Path(raw.decode("utf-8"))
        folded = str(path).lower()
        if kind != b"blob" or mode == b"120000" or "private" in folded:
            continue
        if path.parts[0] == "results":
            if path.suffix.lower() not in RECEIPT_SUFFIXES:
                continue
            if set(part.lower() for part in path.parts[1:-1]) & EXCLUDED_FOLDERS:
                continue
            if any(tag in folded for tag in ("cert_", "witness", "answer", "plaintext", "longjob")):
                # Report and metadata filenames still count as receipts.
                if not path.name.startswith(("PLAN", "PROTOCOL", "RESULT", "STAGE",
                                             "SOURCES", "RETENTION", "SOURCE", "FREEZE")):
                    continue
            receipts += 1
        elif path.parts[0] == "notes":
            notes += 1
        elif path.parts[0] == "scripts":
            scripts += 1
        blobs[blob] = int(size)
    request = WORK / "tmp/receipt-blobs.txt"
    request.write_bytes(b"\n".join(blobs) + b"\n")
    archive = WORK / "tmp/receipt-scan.txt"
    with request.open("rb") as src, archive.open("wb") as dst:
        subprocess.run(["git", "cat-file", "--batch"], cwd=ROOT, stdin=src, stdout=dst,
                       check=True, timeout=deadline - awake())
    return archive, dict(committed_notes=notes, committed_scripts=scripts, committed_receipts=receipts,
                         unique_blobs=len(blobs), content_bytes=sum(blobs.values()),
                         exact_blob_list_sha256=pin(request)["sha256"])


def scan(archive, patterns, deadline):
    require_time(deadline)
    pattern_file = WORK / "tmp/aliases.txt"
    pattern_file.write_text("\n".join(sorted(set(patterns))) + "\n")
    result = subprocess.run(["rg", "--threads", "1", "-F", "-a", "-i", "-I", "--no-line-number", "-o",
                             "-f", str(pattern_file), str(archive)],
                            cwd=ROOT, capture_output=True, timeout=deadline - awake())
    if result.returncode not in (0, 1):
        raise RuntimeError(result.stderr.decode())
    return result.stdout.decode("utf-8", errors="replace")


def finnish_records():
    with public.FI_ARCHIVE.open("rb") as stream:
        assert file_digest(stream, "md5").hexdigest() == public.FI_MARKER.read_text().split()[0]
    with ZipFile(public.FI_ARCHIVE) as archive, archive.open(public.FI_MEMBER) as source:
        row, start = None, 0
        for line in source:
            if line.startswith(b"<text "):
                row = {key: unescape(value) for key, value in public.ATTRIBUTE.findall(line.decode())}
                start = source.tell()
            elif row is not None and line.startswith(b"</text>"):
                yield row, source.tell() - start
                row = None


def catalogue_choices():
    entries = public.catalog()
    grouped = defaultdict(set)
    for identity, row in entries.items():
        grouped[norm(row["title"])].add(identity)
    rng = Random(SELECTION_SEED)
    english = [row for identity, row in entries.items()
               if 67000 <= identity <= 79750 and row["language"] == "english"
               and len(norm(row["title"]).split()) >= 3 and len(row["author"].split()) >= 2
               and not public.NO_TITLE.search(norm(row["title"]))
               and not re.search(r"[0-9]|;", row["title"])
               and not re.search(r",| and | et al\.", row["author"], re.I)]
    records = list(finnish_records())
    finnish = [row for row, length in records
               if row.get("lang") == "fin" and row.get("urn") and row.get("author") and length >= 170_000
               and re.fullmatch(r"\d{4}", row.get("year", ""))
               and 1850 <= int(row["year"]) <= 1944 and "," in row["author"]
               and ";" not in row["author"] and len(norm(public.national_title(row))) >= 9
               and not public.NO_TITLE.search(norm(row["title"]))
               and not re.search(r"runoelma|näytelmä|näytö|komedia|ooppera|tragedia|ja muita", row["title"], re.I)]
    related = defaultdict(list)
    for row, _ in records:
        if row.get("title") and row.get("urn"):
            related[norm(public.national_title(row)).replace("w", "v")].append(row["urn"])
    rows = {}
    for lang, choice, lookup in (("en", english, public.aliases), ("fi", finnish, public.finnish_aliases)):
        rows[lang] = []
        for row in rng.sample(choice, len(choice))[:(96 if lang == "en" else 480)]:
            names = lookup(row, grouped)
            if lang == "fi":
                names["edition_ids"] = sorted(set(related[norm(public.national_title(row)).replace("w", "v")]))
            canonical_title = row["title"].split(":", 1)[0].strip()
            names["title"] = sorted(set([*names["title"], canonical_title]))
            rows[lang].append((row, names))
    return rows


def reserve(deadline):
    ref = git("rev-parse", "origin/main").decode().strip()
    sibling, side_text = sibling_receipts()
    archive, inventory = receipt_snapshot(ref, deadline)
    print("Committed receipt inventory", inventory, flush=True)
    candidates = catalogue_choices()
    print("Catalog candidates", {lang: len(rows) for lang, rows in candidates.items()}, flush=True)
    literals_by_id = {str(row.get("urn", row["id"])): {term.casefold() for term in literals(names) if term}
                      for row, names in chain.from_iterable(candidates.values())}
    terms = set().union(*literals_by_id.values())
    matches = {line.casefold() for line in scan(archive, terms, deadline).splitlines()}
    match_spans = " " + " ".join(sorted(matches)) + " "
    folded = norm(side_text)
    side_matches = {" " + folded + " ", side_text.casefold()}
    # Redirect only the edition captures. The checked catalogs stay read-only.
    public.WORK = WORK
    (WORK / "sources").mkdir(exist_ok=True)
    books, rejected = {}, {}
    for label in LABELS:
        language = label[:2].lower()
        for row, names in candidates[language]:
            require_time(deadline)
            identity = str(row.get("urn", row["id"]))
            if identity in rejected or any(str(b["id"]).removeprefix("PG:") == identity for b in books.values()):
                continue
            prior = bool(literals_by_id[identity] & matches) or any(
                f" {term} " in match_spans for term in literals_by_id[identity])
            side_found = any(term in text for term in literals_by_id[identity] for text in side_matches)
            overlaps = any(set(map(norm, names[field])) & set(map(norm, b["aliases"][field]))
                           for field in ("title", "author") for b in books.values())
            if prior or side_found or overlaps:
                rejected[identity] = "prior or overlapping work, edition, or author alias"
                continue
            try:
                capture = public.content if language == "en" else public.finnish_content
                book = capture(row, label)
            except (ValueError, OSError) as exc:
                rejected[identity] = type(exc).__name__
                continue
            book["aliases"] = names
            books[label] = book
            print("Reserved", label, book["id"], book["title"], flush=True)
            break
        else:
            raise RuntimeError(f"No verified public work left for {label}")
    digests = [book[field] if field == "normalized_body_sha256" else book[field]["sha256"]
               for book in books.values() for field in ("raw", "body", "normalized_body_sha256")]
    assert len({b["normalized_body_sha256"] for b in books.values()}) == len(books)
    assert not scan(archive, digests, deadline) and not any(digest in side_text for digest in digests)
    archive.unlink()
    receipt = dict(origin_commit=ref, receipt_suffixes=sorted(RECEIPT_SUFFIXES),
                   excluded_folders=sorted(EXCLUDED_FOLDERS), inventory=inventory, sibling_receipts=sibling,
                   selection_seed=SELECTION_SEED,
                   compared_candidates={lang: len(rows) for lang, rows in candidates.items()},
                   source_catalogs=[pin(p) for p in (public.CATALOG, public.FI_ARCHIVE, public.FI_MARKER)],
                   checks="Title, subtitle, v/w, author, catalogue siblings, typed edition IDs, URL/JSON spellings and capture/body digests",
                   rejected=rejected, books=books)
    write(OUT / "SOURCE_RESERVATION.json", receipt)
    return receipt


def verify_edition_aliases(receipt, deadline):
    """Check additional aliases visible on the selected editions' title pages."""
    practical_aliases = {
        "EN0": ("The Treasure of Golden Peak", "Treasure of Golden Peak"),
        "EN1": ("Excerpts From Letters Written on a Western Journey",),
        "ENdev": ("The Moral Pirates", "William Livingston Alden"),
    }
    archive, inventory = receipt_snapshot(receipt["origin_commit"], deadline)
    assert inventory == receipt["inventory"]
    aliases = [alias for aliases in practical_aliases.values() for alias in aliases]
    checks = {form for alias in aliases for form in (alias, norm(alias), alias.replace(" ", "_"))}
    matches = {line.casefold() for line in scan(archive, checks, deadline).splitlines()}
    # The ordinary spelling of the dev work's title is already in the initial audit.
    assert not matches, matches
    _, side_text = sibling_receipts()
    assert not any(alias in side_text.casefold() for alias in map(str.casefold, checks))
    archive.unlink()
    receipt["additional_edition_aliases"] = practical_aliases
    books = receipt["books"]
    if re.search(r"\bruno", books["FIdev"]["title"], re.I):
        assert not re.search(r"\bruno", books["FIreserve"]["title"], re.I)
        books["FIdev"], books["FIreserve"] = books["FIreserve"], books["FIdev"]
        for label in ("FIdev", "FIreserve"):
            books[label]["case"] = label
        receipt["final_roles"] = "The Finnish development uses the prose work; the verse collection is held in reserve."
    return receipt


def replay_pin():
    old = ROOT / "results/freemove29_1577_20261122"
    freeze = read(old / "STAGE1.json")
    code = [item for item in freeze["files"] if item["path"].startswith("scripts/")]
    for item in code:
        assert same_bytes(pin(ROOT / item["path"]), item)
    cohort = read(old / "STAGE0.json")
    clone = ROOT.with_name("NoitaEyePuzzle")
    files = [next(r["local"] for r in cohort["pins"] if r["local"]["path"].endswith(end))
             for end in ("/inputs/W4-en-full.json", "/answers/W4-en.json")]
    paths = [clone / item["path"] for item in files]
    assert all(same_bytes(pin(p), item) for p, item in zip(paths, files, strict=True))
    cert_path = old / "CERT_W4-en-full.json"
    run = read(old / "RUN_W4-en-full.json")
    assert same_bytes(pin(cert_path), run["certificate"])
    packet, answer = map(read, paths)
    cert = read(cert_path)
    assert replay(packet, answer, "W4") == replay(packet, cert, "W4") == 9
    return dict(verified_code=code, packet=files[0], planted_key=files[1],
                committed_certificate=pin(cert_path), round_trip_messages=9,
                certificate_messages=9, characters=sum(map(len, packet["ciphertext"])))


def main():
    setup()
    deadline = begin(0)
    controls = replay_pin()
    write(OUT / "PIN1577.json", controls)
    books = reserve(deadline) if not (OUT / "SOURCE_RESERVATION.json").exists() else read(OUT / "SOURCE_RESERVATION.json")
    if "additional_edition_aliases" not in books:
        write(OUT / "SOURCE_RESERVATION.json", verify_edition_aliases(books, deadline))
    require_time(deadline)
    checkpoint("STAGE0", status="PASS", works=len(books["books"]), replay=pin(OUT / "PIN1577.json"),
               sources=pin(OUT / "SOURCE_RESERVATION.json"))


if __name__ == "__main__":
    main()
