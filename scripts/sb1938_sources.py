"""Check the previously reserved Finnish editions against later provenance."""

from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

import sf1934_inputs as original
from sb1938_run import (
    LANE2, LANE3, OLD, OLD_WORK, ROOT, WORK, checkpoint, copy_verified, receipt, remaining,
)
from ft1578_runtime import pin, read, write
from se1731_panel import checked, git

wiring = original.wiring
LATER = (
    (LANE2, "sealen600_1935_20261127", ("SOURCES", "GENERATOR", "SOURCE_RULE", "REHEARSAL_INPUTS")),
    (LANE3, "prefixfresh_1937_20261127", ("SOURCES", "SOURCE_EDITION_SCREEN")),
)


def origin_paths(revision, baseline):
    full = set(wiring.source_paths(revision))
    changed = git("diff", "--name-only", "--diff-filter=AMR", baseline, revision,
                  "--", "notes", "results", "scripts", "data/reference_texts").stdout.decode().splitlines()
    excluded = OLD.relative_to(ROOT).as_posix() + "/"
    return [path for path in changed if path in full and not path.startswith(excluded)
            and not path.startswith("results/sealff600b_1938_20261127/")]


def local_sources():
    manifest = {}
    for lane, folder, names in LATER:
        for name in names:
            path = lane / "results" / folder / f"{name}.json"
            if path.is_file():
                manifest[path] = pin(path)
            elif name == "SOURCES":
                raise FileNotFoundError(path)
    return manifest


def compare_local(paths, books):
    import re

    matches = {number: [] for number in books}
    for path in paths:
        if path.stem == "SOURCE_EDITION_SCREEN":
            # This is lane 3's record of honoring the lane 1 reservations.
            assert "excluded_lane1_editions" in read(path)
            continue
        body = re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m[1], 16)),
                      path.read_text()).casefold()
        for number, book in books.items():
            terms = (book["title"].casefold(), book["raw"]["sha256"], book["normalized_sha256"])
            if re.search(rf"(?<!\d){number}(?!\d)", body) or any(term in body for term in terms):
                matches[number].append(str(path))
    return matches


def audit():
    old_sources = read(checked(read(OLD / "STAGE0.json")["sources"]))
    tags = ("S1", "S2", "S3", "S4")
    chosen = {tag: old_sources["selected"][tag] for tag in tags}
    revision = git("rev-parse", "origin/main").stdout.decode().strip()
    baseline = old_sources["origin_revision"]
    check_paths = origin_paths(revision, baseline)
    local = local_sources()
    previous = {book["id"] for book in old_sources["selected"].values()}
    historical = read(checked(old_sources["source_usage"]))
    used = set(historical["used_ids"]) | previous
    (WORK / "sources").mkdir(exist_ok=True)
    with patch.object(wiring, "WORK", WORK):
        books = {book["id"]: book for book in chosen.values()}
        committed = wiring.compare(revision, check_paths, books)
        exclusion_records = [path for path in check_paths if path.endswith("/SOURCE_EDITION_SCREEN.json")]
        for path in exclusion_records:
            import json

            exclusion = json.loads(git("show", f"{revision}:{path}").stdout)
            for number in exclusion.get("excluded_lane1_editions", []):
                if number in committed and path in committed[number]:
                    committed[number].remove(path)
        neighbor = compare_local(local, books)
        collisions = {tag: dict(edition=book["id"], committed=committed[book["id"]],
                                neighbor=neighbor[book["id"]])
                      for tag, book in chosen.items()
                      if committed[book["id"]] or neighbor[book["id"]]}
        if collisions:
            rejected = set()
            catalogue = checked(old_sources["public_catalogue"])
            with patch.object(original, "CATALOGUE", catalogue):
                candidates = original.source_candidates(used)
            full = wiring.source_paths(revision)
            possible = wiring.compare(revision, full, candidates)
            for tag in collisions:
                for number, candidate in candidates.items():
                    if remaining() < 300 or number in rejected:
                        continue
                    if set(possible[number]) - {wiring.RESERVATION}:
                        continue
                    rejected.add(number)
                    if candidate["author"] in {b["author"] for b in chosen.values()}:
                        continue
                    try:
                        with patch.object(original.sw1791_floor, "WORK", WORK):
                            book = original.sw1791_floor.fetch_book(
                                (number, candidate["title"], candidate["author"], candidate["language"]))
                    except (OSError, RuntimeError):
                        continue
                    duplicate = wiring.compare(revision, full, {number: book})[number]
                    if set(duplicate) - {wiring.RESERVATION} or compare_local(local, {number: book})[number]:
                        continue
                    chosen[tag] = book
                    break
                else:
                    raise RuntimeError(f"No eligible replacement for {tag}")
    for tag, book in chosen.items():
        raw = checked(book["raw"])
        if raw.is_relative_to(OLD_WORK):
            chosen[tag] = book | {"raw": copy_verified(book["raw"], raw, WORK / "sources" / raw.name)}
    return checkpoint("SOURCES", "RESERVED", baseline=baseline, origin_revision=revision,
                      later_provenance_paths=check_paths, neighbor_receipts=list(local.values()),
                      neighbor_explicit_exclusions={
                          str(path): read(path)["excluded_lane1_editions"] for path in local
                          if path.stem == "SOURCE_EDITION_SCREEN"},
                      origin_hits=committed, neighbor_hits=neighbor, replaced=collisions,
                      selected=chosen, prior_audit=read(OLD / "STAGE0.json")["sources"])


def make_panel():
    vault = WORK / "evaluator/sealed.json"
    with patch.multiple(original, WORK=WORK, VAULT=vault, receipt=receipt, remaining=remaining):
        return original.make_cases(("S1", "S2", "S3", "S4"), ("S1", "S2", "S3", "S4"), sealed=True)
