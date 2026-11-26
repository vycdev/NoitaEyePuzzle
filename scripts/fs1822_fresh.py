"""Audit public books and hand off unopened 720-letter practice packets."""
import csv
from hashlib import sha256
import io
import re
import secrets
from urllib.request import Request, urlopen
from unittest.mock import patch

import fs1817_sources as audit
from fs1817_stages import commit, git, push
from fs1822_panel import grade_plant, save_packet, search_panel, seal_panel, shuffle, summarize, truncate
from fs1822_run import CUTS, OPENED_REV, OUT, PREV, WORK, checked, checkpoint, tracked
from ft1578_runtime import ROOT, pin, write

CATALOGS = (
    "https://gutenberg.pglaf.org/cache/epub/feeds/pg_catalog.csv",
    "https://www.gutenberg.org/cache/epub/feeds/pg_catalog.csv",
)
ROSTER_REV = "1c5a31d0b"
OPEN = ("fresh-en0", "fresh-fi0", "fresh-en1", "fresh-fi1")
SEALED = ("held-en0", "held-fi0", "held-en1", "held-fi1")


def catalog(h):
    path = WORK / "sources/fs1822-gutenberg-catalog.csv"
    url_file = path.with_suffix(".url")
    if not path.is_file():
        errors = []
        for url in CATALOGS:
            h.require_time()
            request = Request(url, headers={"User-Agent": "Synthetic puzzle practice source audit"})
            try:
                with urlopen(request, timeout=30) as response:
                    payload = response.read(80_000_001)
                if not payload.startswith(b"Text#,") or len(payload) >= 80_000_001:
                    raise ValueError("Unexpected catalog format or size")
            except (OSError, ValueError) as error:
                errors.append(f"{url} {error}")
                continue
            path.write_bytes(payload)
            url_file.write_text(url)
            break
        else:
            raise OSError(" | ".join(errors))
    rows = csv.DictReader(io.StringIO(path.read_text(encoding="utf-8-sig")))
    menus = {"en": [], "fi": []}
    for row in rows:
        language, number, title, author = (row[k] for k in ("Language", "Text#", "Title", "Authors"))
        if language not in menus or row["Type"] != "Text" or not number.isdecimal() or not 10 <= len(title) <= 58:
            continue
        if any(c in title for c in "\n:;") or not author or "," not in author or ";" in author:
            continue
        last_name = author.split(",", 1)[0].strip()
        if last_name and last_name != "Various":
            menus[language].append((int(number), title, last_name, {"en": "English", "fi": "Finnish"}[language]))
    return menus, pin(path) | {"url": url_file.read_text()}


def prior_rosters():
    before = tracked(PREV / "BOOKS.json", ROSTER_REV)
    opened = tracked(PREV / "OPENED_INPUTS.json", ROSTER_REV)
    candidates = tracked(PREV / "SOURCE_CANDIDATES.json", ROSTER_REV)
    assert opened["sources"] == pin(PREV / "BOOKS.json")
    roster = [*before["books"].values(), *tracked(PREV / "BOOKS.json", OPENED_REV)["books"].values()]
    ids = {book["id"] for book in roster} | {row[0] for rows in candidates.values() for row in rows}
    names = {book["title"].casefold() for book in roster} | {
        row[1].casefold() for rows in candidates.values() for row in rows}
    return ids, names, [pin(PREV / name) for name in ("BOOKS.json", "OPENED_INPUTS.json", "SOURCE_CANDIDATES.json")]


def books(h, label, tags, excluded=()):
    git("pull", "--rebase", "origin", "main")
    revision = git("rev-parse", "HEAD").stdout.strip()
    denied, titles, rosters = prior_rosters()
    denied.update(book["id"] for book in excluded)
    titles.update(book["title"].casefold() for book in excluded)
    menus, catalog_pin = catalog(h)
    menus = {lang: [row for row in sorted(menu, reverse=True)
                    if row[0] not in denied and row[1].casefold() not in titles][:64]
             for lang, menu in menus.items()}
    with patch.multiple(audit, WORK=WORK, OUT=OUT):
        scope = [p for p in audit.searchable_paths() if not p.startswith(
            str(PREV.relative_to(ROOT)) + "/")]
        seen, hashes = audit.source_index(h, scope, menus)
        paths = git("ls-files", "--", "data/reference_texts/pg*.txt",
                    "data/reference_texts/*_pg*.txt").stdout.splitlines()
        selected, rejected = {}, {}
        for tag in tags:
            language = tag.split("-")[1][:2]
            for number, title, author, name in menus[language]:
                h.require_time()
                if number in denied or number in rejected or title.casefold() in titles:
                    continue
                hits = seen[number] + [path for path in paths if re.search(rf"pg{number}(?!\d)", path, re.I)]
                if hits:
                    rejected[number] = dict(reason="prior title or Gutenberg ID", paths=hits[:10], total=len(hits))
                    continue
                try:
                    book = audit.public_book(h, number, title, author, name)
                except OSError as error:
                    rejected[number] = dict(reason="unavailable or mismatching public source", error=str(error))
                    continue
                hits = [path for digest in {book["raw"]["sha256"], book["wire_sha256"],
                                            book["normalized_sha256"]} for path in hashes[digest]]
                if hits or book["normalized_sha256"] in {
                        row["normalized_sha256"] for row in [*excluded, *selected.values()]}:
                    rejected[number] = dict(reason="matching source hash", paths=hits[:10], total=len(hits))
                    continue
                selected[tag] = book
                denied.add(number)
                titles.add(title.casefold())
                break
            else:
                raise OSError(f"No audited source for {tag} among {len(menus[language])} catalog candidates")
    return checkpoint(label, status="AUDITED_BEFORE_DRAW", books=selected, excluded_1817_rosters=rosters,
                      excluded_1817_candidate_and_book_ids=sorted(prior_rosters()[0]), catalog=catalog_pin,
                      revision=revision, reviewed_paths=len(scope), rejected=rejected,
                      scope_sha256=sha256("\n".join(scope).encode()).hexdigest())["books"]


def locked(path, value):
    assert not path.exists()
    write(path, value)
    spec = pin(path)
    path.chmod(0)
    return spec


def reveal(spec):
    path = ROOT / spec["path"]
    assert path.parent == WORK / "evaluator" and path.stat().st_mode & 0o777 == 0
    path.chmod(0o400)
    try:
        return checked(spec)
    finally:
        path.chmod(0)


def draw(h, label, tags, roster):
    from fs1795_reader import certify

    vault = WORK / "evaluator"
    vault.mkdir(mode=0o700, exist_ok=True)
    null = label.lower() + "-shuffle"
    seeds = {tag: secrets.randbits(128) for tag in (*tags, null)}
    seed_commit = locked(vault / f"fs1822-{label.lower()}-seeds.json", seeds)
    seed_path = OUT / f"{label}_SEEDS.json"
    checkpoint(seed_path.stem, status="SEALED_BEFORE_DRAW", seed_commitment=seed_commit)
    commit(f"Commit the step 1822 {label.lower()} draw seed hash", [seed_path])

    practice = h.plants.source_practice(roster)
    packets, answers = {}, {}
    for tag in tags:
        h.require_time()
        with patch.object(h.plants, "seed", lambda purpose: int.from_bytes(
                sha256(f"fs1822/{seeds[tag]}/{purpose}".encode()).digest()[:8], "big")):
            full, key, setup = h.plants.draw(practice, roster[tag], "L1249", "no-adjacent", tag)
        packet = truncate({k: v for k, v in full.items() if k != "sites"})
        key["sites"] = full["sites"]
        assert certify(packet, key)["letters"] == 1027
        packets[tag] = save_packet(tag, packet)
        answers[tag] = locked(vault / f"fs1822-{tag}.answer.json", dict(packet=full, key=key, draw=setup))
    packets[null] = save_packet(null, shuffle(checked(packets[tags[0]]), seeds[null]))
    path = OUT / f"{label}_INPUTS.json"
    intake = checkpoint(path.stem, status="SEALED_BEFORE_SEARCH", packets=packets, answers=answers,
                        seed_commitment=seed_commit, order=(null, *tags), cuts=CUTS,
                        matched_shuffle={null: tags[0]}, searches=0, answers_opened=0)
    commit(f"Publish step 1822 {label.lower()} practice packet hashes", [path])
    return intake, push()


def run_fresh(end, h, fit, old, freeze, rule):
    del end
    roster = books(h, "FRESH_BOOKS", OPEN)
    protocol = OUT / "FRESH_PROTOCOL.json"
    checkpoints = [OUT / "FRESH_BOOKS.json", protocol]
    sources = sorted((ROOT / "scripts").glob("fs1822_*.py"))
    checkpoint(protocol.stem, status="FROZEN_BEFORE_DRAW", cuts=CUTS, available=720,
               plants=4, languages={"en": 2, "fi": 2}, reader_cpu_ceiling=1500,
               model="Eye-like L1249, 83 cards, 27 sites withheld", reader=pin(PREV / "PANEL_FREEZE.json"),
               code=[pin(path) for path in sources],
               success=dict(reads=3, minimum_correct=1007, legal_replays=9, shuffle="PROVED_KEYLESS"),
               actual_eyes_authorized=False)
    commit("Freeze step 1822 fresh 720-letter practice criteria", [*checkpoints, *sources])
    intake, _ = draw(h, "FRESH", OPEN, roster)
    decisions, prep = search_panel(h, fit, freeze, rule, 3, intake)
    seal_panel(3, intake, decisions, prep)
    revision = push()
    grades = {}
    for tag, decision in decisions.items():
        if tag in intake["matched_shuffle"]:
            from fs1817_stages import grade
            grades[tag] = grade(old, decision)
        else:
            grades[tag] = grade_plant(old, tag, decision, reveal(intake["answers"][tag]))
    result = summarize(3, intake, decisions, grades, revision, 3)
    if result["status"] != "PASS":
        return result

    sealed_roster = books(h, "FOLLOWUP_BOOKS", SEALED, tuple(roster.values()))
    commit("Freeze the step 1822 held-out source audit", [OUT / "FOLLOWUP_BOOKS.json", OUT / "STAGE3.json"])
    handoff, revision = draw(h, "FOLLOWUP", SEALED, sealed_roster)
    path = OUT / "FOLLOWUP_PROTOCOL.json"
    checkpoint(path.stem, status="READY_UNSUBMITTED", packet_revision=revision,
               packet_commitment=pin(OUT / "FOLLOWUP_INPUTS.json"),
               sources=pin(OUT / "FOLLOWUP_BOOKS.json"), frozen_protocol=pin(protocol),
               reader_cpu_ceiling=1500, order=handoff["order"], searches=0, answers_opened=0,
               solver="Copy only the five masked packets and pinned frozen assets into the solver lane. "
                      "Use fs1822_panel.search_panel with the frozen 1817 configuration and CUTS. "
                      "Push the five decision hashes before any evaluator accesses the answers.",
               evaluator="Grade in the originating clone only after the decision seal is on origin. "
                         "Require 3 of 4 legal nine-message reads at 1007 of 1027 or higher, "
                         "with all residuals ciphertext-equivalent and the shuffle proved keyless.")
    commit("Document the unopened step 1822 follow-up panel", [path])
    push()
    return result
