"""Reserve distinct public works against the scoped 1492 metadata audit."""
from collections import defaultdict
from random import Random
from shutil import disk_usage
import re
import subprocess

import ro30b_1496_common as run

SEED = 1496301120
sources = run.sources
audit = sources.audit
OUT = run.OUT
PROTECTED = (*sources.PROTECTED, "results/eagersuffix30_1487_20261120/*PACKET*")
VOLUME = re.compile(r"[. :–-]+(?:\d+\.?\s*(?:jakso|osa|sarja|nide|kirja)\b|"
                    r"(?:jakso|osa|sarja|nide|kirja)\s+\d+\b)", re.I)
IN_COLLECTION = re.compile(r"\s+(?:y\.\s*m\.|ynnä muita|ja muita)\s+", re.I)


def finnish_aliases(row, grouped, entries):
    names = audit.finnish_aliases(row, grouped)
    titles = set(names["title"])
    for title in names["title"]:
        for marker in (VOLUME, IN_COLLECTION):
            match = marker.search(title)
            if match:
                titles.add(title[:match.start()].strip())
    ids = set(names["ids"]) | {number for title in titles for number in grouped[audit.norm(title)]}
    titles.update(entries[number]["title"] for number in ids)
    editions = [form.format(number) for number in ids for form in
                ("PG:{}", "pg{}", "/ebooks/{}", "/epub/{}/", "/files/{}/", "/{}-0.txt")]
    return dict(names, title=sorted(titles), ids=sorted(ids), edition_ids=sorted(set(names["edition_ids"] + editions)))


def candidates():
    entries = audit.catalog()
    grouped = defaultdict(set)
    for number, row in entries.items():
        grouped[audit.norm(row["title"])].add(number)
    english = [(row, sources.aliases(row, grouped), audit.content) for number, row in sorted(entries.items())
               if 72000 <= number and row["language"] == "english"
               and len(audit.norm(row["title"]).split()) >= 2 and len(row["author"].split()) >= 2
               and not audit.NO_TITLE.search(audit.norm(row["title"]))
               and not re.search(r"[0-9;]", row["title"])
               and not re.search(r",| and | ja | et al\.", row["author"], re.I)]
    finnish = [(row, finnish_aliases(row, grouped, entries), audit.finnish_content)
               for row in audit.finnish_catalog()
               if row.get("urn") and row.get("author") and re.fullmatch(r"\d{4}", row.get("year", ""))
               and int(row["year"]) > 1870 and len(audit.norm(audit.national_title(row)).split()) >= 2
               and not audit.NO_TITLE.search(audit.norm(audit.national_title(row)))
               and not re.search(r"runoelma|näytelm|näytö|komedia|ooppera|tragedia|"
                                 r"kootut teokset|valitut teokset", row["title"], re.I)]
    return dict(en=english, fi=finnish)


def current_index():
    assert disk_usage(run.WORK).free >= 6 * run.GIB
    assert run.remaining() > 180
    subprocess.run(["git", "fetch", "origin", "main"], check=True, timeout=90)
    revision = run.git("rev-parse", "origin/main")
    sources.PROTECTED = PROTECTED
    index, index_path, scope = sources.metadata_index(revision)
    return revision, index, index_path, scope


def reserve():
    assert run.read(OUT / "STAGE0_CHECKS.json")["status"] == "PASS"
    run.checkpoint("SOURCE_START", status="AUDITING_PUBLIC_WORKS")
    revision, index, index_path, scope = current_index()
    menus = candidates()
    mentions = sources.match_menu(index_path, {term for menu in menus.values()
                                               for _, names, _ in menu for term in sources.checks(names)})
    rng = Random(SEED)
    previous_paths = sorted((run.WORK / "outputs").glob("preliminary_sources*.json"))
    cached = {book["id"]: book for path in previous_paths
              for cohort in run.read(path)["books"].values() for book in cohort}
    reserved, rejected, used_titles, used_authors, used_hashes = {}, [], set(), set(), set()
    for cohort in ("dev", "fresh"):
        reserved[cohort] = []
        for label in run.LABELS:
            lang = label[:2]
            menu = menus[lang]
            for row, aliases, extract in rng.sample(menu, len(menu)):
                titles = set(map(sources.canonical, aliases["title"]))
                authors = set(map(sources.canonical, aliases["author"]))
                terms = sources.checks(aliases)
                number = row.get("urn", row["id"])
                if titles & used_titles or authors & used_authors:
                    continue
                if any(sources.canonical(term) in mentions for term in terms):
                    if number in cached or f"PG:{number}" in cached:
                        rejected.append(dict(id=number, reason="Existing title or edition alias in prior metadata",
                                             matched=sorted(term for term in terms
                                                            if sources.canonical(term) in mentions)))
                    continue
                if sources.hits(index, terms):
                    continue
                if run.remaining() < 240 or disk_usage(run.WORK).free < 6 * run.GIB:
                    raise RuntimeError("Insufficient awake time or free disk to reserve sources")
                try:
                    previous_book = cached.get(number) or cached.get(f"PG:{number}")
                    if previous_book is None:
                        book = extract(row, label)
                    else:
                        for field in ("body", "raw"):
                            run.pipe.checked(previous_book[field])
                        book = dict(previous_book, case=label)
                except ValueError as error:
                    rejected.append(dict(id=number, reason=str(error)))
                    continue
                hashes = {book["normalized_body_sha256"], book["raw"]["sha256"], book["body"]["sha256"]}
                if used_hashes & hashes or sources.hits(index, hashes):
                    rejected.append(dict(id=number, reason="Prior or reserved edition digest"))
                    continue
                used_titles.update(titles)
                used_authors.update(authors)
                used_hashes.update(hashes)
                reserved[cohort].append(dict(book, aliases=aliases, work_terms=sorted(terms),
                                             edition_hashes=sorted(hashes),
                                             prior_author_mentions=sources.hits(index, aliases["author"])))
                print("RESERVED", cohort, label, book["id"], book["title"], book.get("year", ""), flush=True)
                break
            else:
                raise RuntimeError(f"No unused, eligible public work for {cohort} {label}")
    revision_after, latest, _, scope_after = current_index()
    if revision_after != revision:
        for book in [book for cohort in reserved.values() for book in cohort]:
            assert not sources.hits(latest, book["work_terms"] + book["edition_hashes"]), book["id"]
    run.checkpoint("SOURCES", status="RESERVED", metadata_revision=revision, metadata_scope=scope,
                   last_checked_revision=revision_after, last_scope=scope_after, excluded_paths=PROTECTED,
                   allowlist=sources.SCOPE, menu_seed=SEED, candidate_counts={k: len(v) for k, v in menus.items()},
                   former_catalog=run.pin(audit.CATALOG), fi_archive=run.pin(audit.FI_ARCHIVE),
                   rejected=rejected, books=reserved,
                   volume_aliases="Check the parent work of each numbered Finnish volume as well as its edition.",
                   anthology_filter="Collected works and Finnish play collections are excluded because individual "
                                    "work aliases could be obscured by the collection title.",
                   realism="Finnish editions printed after 1870 approximate modern orthography. English has no publication-date cutoff.")


if __name__ == "__main__":
    run.setup()
    reserve()
