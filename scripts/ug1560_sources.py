"""Reserve new public prose using edition, author, work and body alias checks."""
import ast
from pathlib import Path
import re
from unittest.mock import patch

import eg1547_sources as history
from fg1389_sources import evidence_record
from ug1560_runtime import LANES, OUT, WORK, awake, pin, read, verify

OLD = Path("results/tietrim360_1554_20261121")
PUBLIC_1551 = Path("notes/COREGATE360_20261121.md")
EARLIER_1547 = Path("results/eyegate360_1547_20261121")
FIRST_RESERVATION = OUT / "source-preflight/SOURCE_RESERVATION.json"
FROZEN_1551 = (
    ("PG:29054", "Orthodoxy: Its Truths and Errors", "James Freeman Clarke"),
    ("PG:15367", "The Magic Speech Flower", "Melvin Hix"),
    ("URN:NBN:fi-fd2016-00011280", "Hottentotit", "Jalmari Kara"),
    ("URN:NBN:fi-fd2010-00000046", "Suuri rikos", "Kössi Kaatra"),
)


def reserved_candidates(step):
    path = Path(f"scripts/{step}_sources.py")
    constants = {node.targets[0].id: ast.literal_eval(node.value)
                 for node in ast.parse(path.read_text()).body if isinstance(node, ast.Assign)
                 and isinstance(node.targets[0], ast.Name) and node.targets[0].id in ("EN", "FI")}
    assert set(constants) == {"EN", "FI"}
    for title, author, edition, *rest in constants["EN"]:
        if step == "tt1554":
            _, aliases = rest
            titles = (title,)
        else:
            aliases, other_titles = rest
            titles = (title, *other_titles)
        yield dict(id=f"PGA:{edition}", title_aliases=list(titles), author_aliases=[author, *aliases])
    for row in constants["FI"]:
        title, author, aliases, other_titles = row[:4]
        yield dict(id=f"WS:fi:{title.replace(' ', '_')}", title_aliases=[title, *other_titles],
                   author_aliases=[author, *aliases])


def published_1551():
    with PUBLIC_1551.open() as stream:
        rows = [line for line in stream if line.startswith(("| EN0 |", "| EN1 |", "| FI0 |", "| FI1 |"))]
    for identity, title, author in FROZEN_1551:
        assert any(title in line and author in line and identity.replace("PG:", "PG ") in line for line in rows)
        yield dict(id=identity, title=title, author=author)


def reserve(deadline):
    cache = WORK / "sources"
    archive = LANES[3] / "generated/ro1475/sources"
    for spec in read(OLD / "SOURCE_RESERVATION.json")["full_catalogues"]:
        name = Path(spec["path"]).name
        verify(dict(spec, path=str(archive / name)))
    original_paths = history.metadata_paths
    original_prior = history.prior_records
    original_edition = history.edition_metadata
    original_finnish = history.cache.finnish_catalog

    def english_prose(cache, row, aliases, language):
        data, url, rights = original_edition(cache, row, aliases, language)
        subjects = re.findall(rb"<rdf:value>([^<]+)</rdf:value>", data, re.I)
        if not any(re.search(rb"\bfiction\b", v, re.I) for v in subjects) or any(
                re.search(rb"\b(drama|plays|verse|poetry|proverbs)\b", v, re.I) for v in subjects):
            raise ValueError("Gutenberg subjects do not identify narrative prose")
        return data, url, rights

    def finnish_prose():
        # Keep prose editions identified as a novel, story or novella in the
        # full National Library title. Restrict to post-1850 prose orthography.
        return [row for row in original_finnish()
                if row.get("year", "").isdigit() and int(row["year"]) >= 1850
                and re.search(r"\b(romaani|novelli|kertomus|kertomuksia|jutelma)\b",
                              row["title"], re.I)]

    def paths(revision):
        return {name: blob for name, blob in original_paths(revision).items()
                if not name.startswith(("results/coregate360_1551_20261121/", "results/longjob",
                                        str(OUT) + "/"))}

    def prior_records(revision, tables):
        prior, used, inherited, receipts, audit_paths = original_prior(revision, tables)
        explicit = [
            Path("results/copytie29_1544_20261121/INPUTS.json"),
            EARLIER_1547 / "SOURCE_RESERVATION.json",
            EARLIER_1547 / "replacement/SOURCE_RESERVATION.json",
            OLD / "SOURCE_RESERVATION.json",
            FIRST_RESERVATION,
        ]
        added = [book for path in explicit for book in history.descriptors(read(path))]
        # The 1553 blind practice inputs reuse the 1544 source works.
        for row in read(explicit[0])["plants"].values():
            added.append(dict(id=row["book"], title=row["title"], body=row["body"]))
        added.extend(published_1551())
        for step in ("tt1554", "cr1558"):
            added.extend(reserved_candidates(step))
        for book in added:
            record = evidence_record(book)
            prior.append(record)
            used.update(i.casefold() for i in record["ids"])
        return prior, used, [*inherited, *(pin(p) for p in explicit)], receipts, audit_paths

    def check_time():
        if awake() + 90 > deadline:
            raise TimeoutError("Source reservation deadline")

    exclusions = (":(exclude,glob)results/coregate360_1551_20261121/**",
                  ":(exclude,glob)results/longjob*/**",
                  f":(exclude,glob){OUT}/**", f":(exclude){PUBLIC_1551}")
    table_pins = list(read(OUT / "PINS.json")["assets"].values())
    with (patch.object(history, "CACHE", archive),
          patch.object(history, "WORK", WORK),
          patch.object(history, "RESERVATION", OUT / "SOURCE_RESERVATION.json"),
          patch.object(history, "ORDER_SEED", 156033030),
          patch.object(history, "edition_metadata", english_prose),
          patch.object(history.cache, "finnish_catalog", finnish_prose),
          patch.object(history, "metadata_paths", paths),
          patch.object(history, "prior_records", prior_records),
          patch.object(history, "AUDIT_PATHS", history.AUDIT_PATHS + exclusions),
          patch.object(history.cache, "WORK", cache.parent),
          patch.object(history.cache, "PATHS", history.cache.PATHS + exclusions)):
        return history.reserve(table_pins, check_time)


if __name__ == "__main__":
    import sys
    reserve(float(sys.argv[1]))
