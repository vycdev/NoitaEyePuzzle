"""Fetch public practice books and check recorded earlier provenance."""

import json
from pathlib import PurePosixPath
import re
import subprocess
import sys
import unicodedata
from unittest.mock import patch

from ft1578_runtime import ROOT, verify
import sw1791_floor as prior
from sn1801_panel import ARCHIVE, FREEZE, OUT, WORK, git, panel

BOOKS = {
    "pilot-en": (78660, "Knight-errant", "Edna Lyall", "English"),
    "pilot-fi": (49578, "Viimeiset luostarinasukkaat: Romaani", "Kyösti Wilkuna", "Finnish"),
    "sealed-en0": (78029, "The dangerous game", "William Le Queux", "English"),
    "sealed-en1": (78575, "The lost bride; vol. 1", "Lady Georgiana Chatterton", "English"),
    "sealed-fi0": (14569, "Lapsuuteni muistoja", "Teuvo Pakkala", "Finnish"),
    "sealed-fi1": (43398, "Erämaan lapset", "Kyösti Wilkuna", "Finnish"),
}
FALLBACK_BOOKS = {
    "sealed-fi0": (
        (26188, "Taistelu Heikkilän talosta", "Johannes Linnankoski", "Finnish"),
        (64784, "Velan kahleissa", "Gustaf af Geijerstam", "Finnish"),
    ),
    "sealed-fi1": (
        (74760, "Aurelia : Itämainen kuvaus Kristuksen ajoilta", "Hilda Huntuvuori", "Finnish"),
        (55615, "Murtoviivoja: Novelleja", "L. Onerva", "Finnish"),
    ),
}
ALIASES = {78660: ("Knight Errant",), 78029: ("Hidden Hands",),
           49578: ("Viimeiset luostarinasukkaat",), 78575: ("The lost bride",),
           55615: ("Murtoviivoja",)}
SOURCE_NAME = re.compile(r"book|corpus|source|provenance|protocol|freeze|reproduce|resource|registry"
                         r"|input.?pins|seed.?exclusion", re.I)
RESTRICTED = re.compile(r"(?:^|[/_.-])(?:private|scratch|truth|answers?|raw|generated|historical-answer)"
                        r"(?:[/_.-]|$)", re.I)
REQUIRED = set(prior.REQUIRED_RECORDS) | {
    "AGENTS.md", "notes/IDEAS.md", "notes/SEALW4NA2_20261125.md", "notes/W4LOW_20261125.md",
    "notes/ROWGEN_20261126.md", "notes/ROWREPAIR_20261126.md",
    "results/w4low_1796_20261125/OPENED_SOURCE_CORRECTION.json",
    "results/w4low_1796_20261125/OPENED_SOURCES.json",
    "scripts/wl1796_sources.py", "scripts/sw1791_floor.py",
    "notes/FINNISH_NATURAL_CRIBS_20261104.md", "notes/WIDTH83_20261125.md",
    "results/bracket83_1749_20261125/SESSION2_STAGE2.json",
    "results/portsym_1792_20261125/STAGE2.json",
    "results/portsym_1792_20261125/STAGE3_INPUTS.json",
    "results/sealw4na2_1791_20261125/FLOOR_SOURCES.json",
    str(FREEZE.relative_to(ROOT)), str((ARCHIVE / "FLOOR_PROTOCOL.json").relative_to(ROOT)),
}


def allowed(name):
    path = PurePosixPath(name)
    parts = path.parts
    if (RESTRICTED.search(name) or name.startswith(str(OUT.relative_to(ROOT)) + "/")
            or name.startswith("scripts/sn1801_")):
        return False
    if name in REQUIRED:
        return True
    if parts[0] == "notes":
        return (len(parts) == 2 or (len(parts) == 3 and parts[1] == "pending")) and path.suffix == ".md"
    if parts[0] == "results":
        return (len(parts) == 3 and bool(SOURCE_NAME.search(path.stem))
                and path.suffix.lower() in {".json", ".jsonl", ".md", ".py", ".cjs", ".tsv", ".csv"})
    if parts[0] == "scripts":
        return len(parts) == 2 and bool(SOURCE_NAME.search(path.stem)) and path.suffix in {".py", ".cjs"}
    return parts[:2] == ("data", "reference_texts") and path.suffix in {".md", ".json", ".tsv", ".csv"}


def digests(source):
    return (source["raw"]["sha256"], source["normalized_sha256"]) if "raw" in source else ()


def pattern(source):
    book = source["id"]
    titles = (source["title"], *ALIASES.get(book, ()))
    title_forms = [r"\b" + re.escape(title).replace(r"\ ", r"[\s-]+") + r"\b" for title in titles]
    fields = (rf"\bpg[-_]?{book}\b", rf"(?:ebooks|files|epub)/{book}(?!\d)",
              rf"""["'](?:id|ebook|book|book_id|gutenberg_id|work)["']\s*[:=]\s*["']?{book}(?!\d)""",
              rf"""\b{book}\s*,\s*["']""",
              *digests(source))
    return re.compile("|".join((*title_forms, *fields)), re.I)


def audit(sources, label, *, require_clear=True):
    git("fetch", "origin", "main")
    revision = git("rev-parse", "origin/main").stdout.decode().strip()
    # Git enumerates tracked names only. Open exact allowlisted provenance blobs.
    inventory = git("ls-tree", "-rz", "--name-only", revision,
                    "AGENTS.md", "notes", "results", "scripts", "data/reference_texts").stdout
    paths = sorted(name for raw in inventory.split(b"\0") if raw
                   and allowed(name := raw.decode("utf-8")))
    assert REQUIRED <= set(paths), sorted(REQUIRED - set(paths))
    matches = {tag: [] for tag in sources}
    patterns = {tag: pattern(source) for tag, source in sources.items()}
    needles = {tag: (str(source["id"]), *digests(source),
                     *[title.split()[0].split("-")[0].casefold()
                       for title in (source["title"], *ALIASES.get(source["id"], ()))])
               for tag, source in sources.items()}
    rows = []
    for start in range(0, len(paths), 150):
        batch_paths = paths[start:start + 150]
        payload = subprocess.run(["git", "cat-file", "--batch"], cwd=ROOT, check=True,
                                 input="".join(f"{revision}:{p}\n" for p in batch_paths).encode(),
                                 capture_output=True, timeout=60).stdout
        offset = 0
        for path in batch_paths:
            end = payload.index(b"\n", offset)
            oid, kind, length = payload[offset:end].decode().split()
            assert kind == "blob", path
            after = end + 1 + int(length)
            content = payload[end + 1:after].decode("utf-8", errors="replace")
            content = unicodedata.normalize("NFC", content)
            if path.endswith((".json", ".jsonl")):
                content = re.sub(r"\\u([0-9a-f]{4})", lambda m: chr(int(m[1], 16)), content,
                                 flags=re.I)
                content = unicodedata.normalize("NFC", content)
            folded = content.casefold()
            for tag, expression in patterns.items():
                if any(needle in folded for needle in needles[tag]):
                    if match := expression.search(content):
                        matches[tag].append({"path": path, "token": match[0]})
            rows.append({"path": path, "git_blob": oid})
            offset = after + 1
        assert offset == len(payload)
    path = WORK / "sources" / f"{label.lower()}-provenance.json"
    from ft1578_runtime import pin, write

    write(path, rows)
    panel.checkpoint(label + "_SOURCES", status="REUSE_FOUND" if any(matches.values()) else "DISJOINT",
                     origin_revision=revision, earlier_records=len(rows), allowlist=pin(path),
                     required_previous_records=sorted(REQUIRED), conflicts=matches,
                     comparison_fields=["edition ID", "title and aliases", "raw SHA-256", "normalized SHA-256"])
    if require_clear:
        assert not any(matches.values()), matches
    return matches


def fetch(tags):
    choices = {tag: (BOOKS[tag], *FALLBACK_BOOKS.get(tag, ())) for tag in tags}
    if len(tags) == 4:
        shortlist = {str(book[0]): dict(id=book[0], title=book[1]) for group in choices.values() for book in group}
        conflicts = audit(shortlist, "SEALED_CANDIDATES", require_clear=False)
        choices = {tag: tuple(book for book in group if not conflicts[str(book[0])])
                   for tag, group in choices.items()}
    if not all(choices.values()):
        raise ValueError(f"No provenance-clear source in {[tag for tag, group in choices.items() if not group]}")
    with patch.object(prior, "WORK", WORK):
        sources = {tag: prior.fetch_book(group[0]) for tag, group in choices.items()}
    assert len({source["normalized_sha256"] for source in sources.values()}) == len(tags)
    return sources


if __name__ == "__main__":
    from sn1801_panel import configure

    configure()
    label = sys.argv[1]
    sources = fetch([tag for tag in BOOKS if tag.startswith(label.lower() + "-")])
    audit(sources, label)
    for source in sources.values():
        verify(source["raw"])
    print(json.dumps(sources, ensure_ascii=False), flush=True)
