"""Audit four fresh public editions for the opened separator practice panel."""

from hashlib import sha256
import re
from unittest.mock import patch

from ft1578_runtime import ROOT, environment, pin, read, verify
from ra1941_intake import checkpoint, check_clock
from ra1941_run import git
from ra1941_sources import OUT, WORK
import sj1902_intake as origins
import sw1791_floor as public

CATALOGUE = ROOT.with_name("NoitaEyePuzzle") / "generated/sealff600_1934/sources/GUTINDEX.ALL"
RESERVE_PATHS = (
    "results/sealff600b_1938_20261127/SOURCES.json",
    "results/sealff600b_1938_20261127/PANEL_DESIGN.json",
    "results/prefixfresh_1937_20261127/SOURCES.json",
    "results/prefixfresh_1937_20261127/SOURCE_EDITION_SCREEN.json",
)
PROSE_EXCLUDES = re.compile(
    r"\(\d+/\d+\)|näytelmä|runous|runoelma|farssi|lyriikka|poem|poet|verse|sermons?|"
    r"speeches|periodical|journal|magazine|catalog|manual|dictionary|hymn|bible|\bplay\b|"
    r"\btranslator:", re.I
)


def notes(path):
    text = git("show", f"origin/main:{path}")
    return text.casefold()


def candidates(excluded):
    by_language = {"English": [], "Finnish": []}
    for section in CATALOGUE.read_text(encoding="utf-8-sig").split("\n\n"):
        lines = section.strip().splitlines()
        if not lines:
            continue
        match = re.fullmatch(r"(.+), by (.+?)\s{2,}(\d+)", lines[0])
        if not match or PROSE_EXCLUDES.search(section):
            continue
        title, author, identifier = match[1], match[2].strip(), int(match[3])
        if not (70_000 <= identifier < 80_000) or identifier in excluded:
            continue
        if len(title.split()) < 2 or len(title) > 100:
            continue
        explicit = re.search(r"\[Language:\s*([^\]]+)\]", section)
        language = explicit[1].strip() if explicit else "English"
        if language not in by_language:
            continue
        by_language[language].append(dict(id=identifier, title=title, author=author,
                                          language=language, raw={"sha256": f"unfetched-raw-{identifier}"},
                                          normalized_sha256=f"unfetched-body-{identifier}"))
    chosen = {}
    for rows in by_language.values():
        rows.sort(key=lambda b: sha256(f"1941/fresh-public-prose/{b['id']}".encode()).digest())
        for row in rows[:24]:
            chosen[row["id"]] = row
    return chosen


def explicit_hit(candidate, reservation_text):
    number = candidate["id"]
    tokens = (candidate["title"].casefold(), candidate["raw"]["sha256"],
              candidate["normalized_sha256"])
    return any(re.search(rf"(?<!\d){number}(?!\d)", text)
               or any(term in text for term in tokens) for text in reservation_text)


def select():
    stage = read(OUT / "STAGE2.json")
    assert stage["status"] == "PASSER" and "Separator16" in stage["passing_settings"]
    if not (OUT / "STAGE3_START.json").is_file():
        checkpoint("STAGE3_START", status="RUNNING", setting="Separator16",
                   selection="Highest grid-penalized score among passing settings")
    environment(WORK)
    (WORK / "tmp").mkdir(exist_ok=True)
    (WORK / "sources").mkdir(exist_ok=True)
    git("fetch", "--no-tags", "origin", "main")
    revision = git("rev-parse", "origin/main")
    archived = read(ROOT / RESERVE_PATHS[2])
    verify(archived["catalogue"], CATALOGUE)
    prior = [notes(path) for path in RESERVE_PATHS]
    reserved = set()
    for path in (RESERVE_PATHS[0], RESERVE_PATHS[2]):
        reserved.update(row["id"] for row in read(ROOT / path)["selected"].values())
    reserved.update(read(ROOT / RESERVE_PATHS[3])["excluded_lane1_editions"])
    menu = candidates(reserved)
    paths = sorted(set(origins.source_paths(revision)) | set(RESERVE_PATHS))
    # Provenance-only names. Exclude any historical answer or evaluator paths.
    required = set(RESERVE_PATHS)
    assert required <= set(paths)
    paths = [p for p in paths if not p.startswith(str(OUT.relative_to(ROOT)) + "/")]
    used = set(read(ROOT / origins.panel.USAGE_1083)["used_ids"])
    allowed = lambda matches: set(matches) <= {origins.RESERVATION}
    with patch.object(origins, "WORK", WORK):
        initial = origins.compare(revision, paths, menu)
        selected, rejected, downloaded, digest_hits, authors = {}, {}, {}, {}, set()
        with patch.object(public, "WORK", WORK):
            for number, row in menu.items():
                check_clock()
                tag = row["language"][:2].lower()
                count = sum(b["language"] == row["language"] for b in selected.values())
                if count == 2:
                    continue
                if number in used or not allowed(initial[number]) or explicit_hit(row, prior):
                    rejected[number] = initial[number] or "explicit reservation or historical usage"
                    continue
                if row["author"].casefold() in authors:
                    continue
                try:
                    fetched = public.fetch_book((number, row["title"], row["author"], row["language"]))
                except (OSError, RuntimeError) as error:
                    rejected[number] = str(error)[:400]
                    continue
                downloaded[number] = fetched
                hit = origins.compare(revision, paths, {number: fetched})[number]
                digest_hits[number] = hit
                if not allowed(hit) or explicit_hit(fetched, prior):
                    rejected[number] = hit or "digest/title available in explicit reservation"
                    continue
                selected[f"{tag.upper()}{count + 1}"] = fetched
                authors.add(row["author"].casefold())
    assert set(selected) == {"EN1", "EN2", "FI1", "FI2"}, (selected, rejected)
    assert len({b["normalized_sha256"] for b in selected.values()}) == 4
    checkpoint("PRACTICE_SOURCES", status="PASS", selected=selected, downloaded=downloaded,
               origin_revision=revision, exact_named_reservations=RESERVE_PATHS,
               explicit_reservation_pins=[pin(ROOT / p) for p in RESERVE_PATHS],
               permitted_catalogue_reference=origins.RESERVATION, actual_historical_uses_excluded=len(used),
               path_count=len(paths), path_list_sha256=sha256("\n".join(paths).encode()).hexdigest(),
               compared=["edition ID", "casefolded title", "raw SHA-256", "normalized SHA-256"],
               candidate_count=len(menu), selected_prior_hits={b["id"]: initial[b["id"]]
                                                               for b in selected.values()},
               digest_hits=digest_hits, rejected=rejected, catalogue=pin(CATALOGUE),
               name_order="Two English and two Finnish non-verse works; deterministic catalogue hash order.")


if __name__ == "__main__":
    select()
