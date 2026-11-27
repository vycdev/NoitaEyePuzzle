"""Select four fresh public prose editions using the step 1937 identity audit."""

from hashlib import sha256
from pathlib import Path
import re
from unittest.mock import patch

import pf1937_inputs
import ra1941_books
import sw1791_floor
from nj1775_run import parse_body
from se1944_runtime import ROOT, OUT, WORK, checkpoint, git, pin, read, setup, tick

CATALOGUE = WORK / "GUTINDEX.ALL"
RESERVATIONS = (
    "results/prefixfresh_1937_20261127/SOURCES.json",
    "results/sealff600b_1938_20261127/SOURCES.json",
    "results/recoverafter_1941_20261127/PRACTICE_SOURCES.json",
)
METADATA = re.compile(r"source|book|corpus|provenance|reserv|catalogue|usage|panel_design", re.I)


def catalog_menu(excluded):
    buckets = {"English": [], "Finnish": []}
    for entry in CATALOGUE.read_text(encoding="utf-8-sig").split("\n\n"):
        if not entry.strip() or ra1941_books.PROSE_EXCLUDES.search(entry):
            continue
        match = re.fullmatch(r"(.+), by (.+?)\s{2,}(\d+)", entry.strip().splitlines()[0])
        if not match:
            continue
        title, author, number = match.groups()
        if not (72000 <= int(number) < 80000) or number in excluded:
            continue
        if len(title.split()) < 2 or len(title) > 100:
            continue
        declared = re.search(r"\[Language:\s*([^\]]+)\]", entry)
        language = declared[1].strip() if declared else "English"
        if language in buckets:
            buckets[language].append(dict(id=number, title=title, author=author, language=language,
                                          raw={"sha256": f"unfetched-raw-{number}"},
                                          normalized_sha256=f"unfetched-body-{number}"))
    return {r["id"]: r for rows in buckets.values()
            for r in sorted(rows, key=lambda v: sha256(f"1944/source/{v['id']}".encode()).digest())[:32]}


def selected_sources(end):
    saved = read(OUT / "SOURCES.json")
    if saved:
        return saved["selected"]
    revision = git("rev-parse", "origin/main").decode().strip()
    names = git("ls-tree", "-r", "--name-only", revision, "--",
                "notes", "scripts", "results", "data/reference_texts").decode().splitlines()
    forbidden = pf1937_inputs.recipe.FORBIDDEN
    allowed = sorted(path for path in names
                     if not forbidden.search(path)
                     and Path(path).suffix in (".md", ".py", ".json", ".txt", ".tsv", ".csv")
                     and (path.startswith(("notes/", "scripts/", "data/reference_texts/"))
                          or METADATA.search(Path(path).name)))
    excluded = {str(book["id"]) for path in RESERVATIONS
                for book in read(ROOT / path)["selected"].values()}
    usage_path = pf1937_inputs.recipe.panel.USAGE_1083
    excluded.update(map(str, read(ROOT / usage_path)["used_ids"]))
    assert set(RESERVATIONS) <= set(allowed)
    menu = catalog_menu(excluded)
    assert len(menu) == 64
    (WORK / "sources").mkdir(exist_ok=True)
    with patch.object(pf1937_inputs, "folder", lambda _: WORK / "tmp"):
        initial = pf1937_inputs.compare(revision, allowed, menu, ())
        prior = [git("show", f"{revision}:{path}").decode().casefold() for path in RESERVATIONS]
        books, rejected, fetched = {}, {}, {}
        number = next_candidate(books, menu, initial, prior, rejected)
        while number is not None:
            tick(end)
            item = menu[number]
            with patch.object(sw1791_floor, "WORK", WORK):
                try:
                    candidate = sw1791_floor.fetch_book((number, item["title"], item["author"],
                                                         item["language"]))
                except OSError as error:
                    rejected[number] = str(error)[:500]
                    number = next_candidate(books, menu, initial, prior, rejected)
                    continue
            fetched[number] = candidate
            hits = pf1937_inputs.compare(revision, allowed, {number: candidate}, ())[number]
            if set(hits) - {pf1937_inputs.recipe.RESERVATION} or ra1941_books.explicit_hit(candidate, prior):
                rejected[number] = hits or ["Explicit reservation"]
            else:
                count = sum(row["language"] == item["language"] for row in books.values())
                books[f"{item['language'][:2].upper()}{count + 1}"] = candidate
            number = next_candidate(books, menu, initial, prior, rejected)
    assert set(books) == {"EN1", "EN2", "FI1", "FI2"}, rejected
    assert len({b["normalized_sha256"] for b in books.values()}) == 4
    checkpoint("SOURCES", status="AUDITED", selected=books, origin_revision=revision,
               candidate_count=len(menu), provenance_paths=len(allowed),
               path_manifest_sha256=sha256("\n".join(allowed).encode()).hexdigest(),
               compared=["edition ID", "casefolded title", "raw SHA-256", "normalized SHA-256"],
               exact_reservations=RESERVATIONS, earlier_editions_excluded=len(excluded),
               catalogue=pin(CATALOGUE), catalogue_url=(WORK / "catalogue-url.txt").read_text().strip(),
               selected_identity_hits={i: initial[i] for i in (b["id"] for b in books.values())},
               rejected_downloads_or_identities=rejected, downloaded=len(fetched))
    return books


def next_candidate(books, menu, hits, prior, rejected):
    selected = list(books.values())
    for number, row in menu.items():
        if (number not in rejected
                and sum(b["language"] == row["language"] for b in selected) < 2
                and not any(b["author"].casefold() == row["author"].casefold() for b in selected)
                and not set(hits[number]) - {pf1937_inputs.recipe.RESERVATION}
                and not ra1941_books.explicit_hit(row, prior)):
            return number
    return None


def bodies(books):
    result = {}
    for spec in books.values():
        path = ROOT / spec["raw"]["path"]
        if not path.is_file():
            with patch.object(sw1791_floor, "WORK", WORK):
                (WORK / "sources").mkdir(exist_ok=True)
                sw1791_floor.fetch_book((spec["id"], spec["title"], spec["author"], spec["language"]))
        assert pin(path) == spec["raw"]
        text = parse_body(path.read_text(encoding="utf-8-sig"))[1]
        assert len(text) == spec["normalized_chars"]
        assert sha256(text.encode()).hexdigest() == spec["normalized_sha256"]
        result[spec["id"]] = text
    return result


if __name__ == "__main__":
    setup()
    selected_sources(read(OUT / "STAGE0_START.json")["deadline_awake_seconds"])
