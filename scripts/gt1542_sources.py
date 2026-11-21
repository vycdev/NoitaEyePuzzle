"""Reserve unused Gutenberg prose with the 1525/1528 alias audit."""
from collections import defaultdict
import json
from pathlib import Path
from random import Random
import re
from xml.etree import ElementTree

from gt1542_runtime import OUT, PLANTS, PRIOR, WORK, free_disk, remaining, setup, stage
from kn25_1493_run import git
from sc1409_replay_io import pin, read, verify
from lb1394_common import write

SOURCES = OUT / "SOURCE_RESERVATION.json"
FRESH_WORK = WORK
SOURCE_SEED = 154239029
OLDER_CATALOG = Path("results/pinsolve25rw_1521_20261120/FRESH_SOURCES.json")
NAMESPACES = dict(pg="http://www.gutenberg.org/2009/pgterms/",
                  dct="http://purl.org/dc/terms/",
                  rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#")
ADDITIONAL_METADATA = ("CALIBRATION_SOURCES.json", "FRESH_RESERVATION.json", "FRESH_SOURCE_SELECTION.json",
                       "RESERVATIONS.json", "LONGJOB_RESERVATIONS.json")


def remote_inventory(origin, inventory, used, metadata_names):
    from fg1389_sources import descriptors, evidence_record

    paths = git("ls-tree", "-r", "--name-only", origin, "--", "results").decode().splitlines()
    paths = [path for path in paths if Path(path).name in metadata_names and "generated" not in Path(path).parts]
    records = []
    for path in paths:
        local = Path(path)
        blob = git("rev-parse", f"{origin}:{path}").decode().strip()
        if local.is_file() and git("hash-object", path).decode().strip() == blob:
            data = local.read_bytes()
        else:
            data = git("show", f"{origin}:{path}")
        rows = [evidence_record(row) for row in descriptors(json.loads(data))]
        if rows:
            records.append(dict(path=path, git_blob=blob, count=len(rows)))
            inventory.extend(rows)
            used.update(work for row in rows for work in row["ids"])
    return records


def edition_metadata(public, row, aliases, language):
    pg = row["id"]
    errors = []
    for host in ("gutenberg.pglaf.org", "www.gutenberg.org", "mirrors.xmission.com/gutenberg"):
        url = f"https://{host}/cache/epub/{pg}/pg{pg}.rdf"
        try:
            data = public.fetch(url, 200_000, seconds=12)
            ebook = ElementTree.fromstring(data).find("pg:ebook", NAMESPACES)
            if ebook is None or ebook.get(f"{{{NAMESPACES['rdf']}}}about") != f"ebooks/{pg}":
                raise ValueError("Gutenberg RDF edition identity differs")
            rights = ebook.findtext("dct:rights", default="", namespaces=NAMESPACES)
            lang = ebook.findtext("dct:language/rdf:Description/rdf:value", namespaces=NAMESPACES)
            if rights.rstrip(".") != "Public domain in the USA" or lang != language:
                raise ValueError("Gutenberg RDF rights or language differs")
            for field, paths in (("title", ("dct:title", "dct:alternative")),
                                 ("author", ("dct:creator/pg:agent/pg:name", "dct:creator/pg:agent/pg:alias"))):
                names = list(aliases[field])
                for path in paths:
                    for item in ebook.findall(path, NAMESPACES):
                        name = re.sub(r"\$[a-z] ", "", item.text or "").strip()
                        if name:
                            names.append(name)
                            if field == "author" and ", " in name:
                                names.append(" ".join(reversed(name.split(", ", 1))))
                aliases[field] = list(dict.fromkeys(names))
            return data, url, rights
        except (OSError, ValueError, ElementTree.ParseError) as error:
            errors.append(str(error))
    raise ValueError("; ".join(errors))


def reserve():
    from fg1389_sources import evidence_record, norm
    from hy3025_fresh import METADATA_NAMES, inventory
    from pf1474_panel import aliases as matches
    import ro1475_sources as public

    git("fetch", "origin", "main")
    origin = git("rev-parse", "origin/main").decode().strip()
    tables = [row["copied"] for row in read(PRIOR)["assets"].values()]
    history, used, receipts = inventory(tables)
    metadata_names = set(METADATA_NAMES + ADDITIONAL_METADATA)
    remote = remote_inventory(origin, history, used, metadata_names)
    direct = {
        "1514": "results/pinsolve30_25_1514_20261120/SOURCE_RESERVATION.json",
        "1520": "results/known718_1520_20261120/SOURCE_RESERVATION.json",
        "1521": str(OLDER_CATALOG),
        "1525/1528": "results/known391_1525_20261120/SOURCE_RESERVATION.json",
    }
    assert set(direct.values()) <= {item["path"] for item in remote}
    prior_count = len(history)
    public.WORK = FRESH_WORK
    public.PATHS = ("notes", "scripts", "data/reference_texts/README.md",
                    *(f":(glob)results/*/{name}" for name in sorted(metadata_names)),
                    *(item["path"] for item in remote))
    archive = read(OLDER_CATALOG)["catalog"]
    if Path(archive["path"]).is_file():
        public.CATALOG = Path(verify(archive)["path"])
    elif (WORK.parent / "ro1475/sources/GUTINDEX.ALL").is_file():
        public.CATALOG = Path(verify(dict(archive, path=str(WORK.parent / "ro1475/sources/GUTINDEX.ALL")))["path"])
    else:
        public.CATALOG = FRESH_WORK / "sources" / "GUTINDEX.ALL"
    catalog = public.catalog()
    grouped = defaultdict(set)
    for gid, row in catalog.items():
        grouped[norm(row["title"])].add(gid)

    books, evidence, rejected = {}, {}, []
    rng = Random(SOURCE_SEED)
    for tag in PLANTS:
        lang = tag[6:8]
        long_lang = {"en": "english", "fi": "finnish"}[lang]
        candidates = [row for gid, row in catalog.items()
                      if gid >= 3000 and row["language"] == long_lang and f"PG:{gid}" not in used
                      and not public.NO_TITLE.search(norm(row["title"]))
                      and not re.search(r"\d|;|näytelmä|runoelma|komedia", row["title"], re.I)
                      and len(row["author"].split()) >= 2
                      and not re.search(r" and | ja | et al\.", row["author"], re.I)]
        rng.shuffle(candidates)
        # One-word Finnish titles remain eligible, with title/author/edition validation.
        for row in candidates:
            if remaining() <= 1200:
                raise TimeoutError("Awake or disk floor reached during fresh public source reservation")
            free_disk()
            gid = row["id"]
            source_id = f"PG:{gid}"
            names = public.aliases(row, grouped)
            base = dict(id=source_id, title=row["title"], author=row["author"], language=lang)
            identity = evidence_record(dict(base, PG_aliases=list(map(str, names["ids"])),
                                            author_aliases=names["author"], title_aliases=names["title"]))
            if (identity["ids"] & used or any(matches(identity, prior) for prior in history)
                    or public.audit(origin, names)):
                rejected.append(dict(id=source_id, reason="Prior work, title or author"))
                continue
            try:
                rdf, url, rights = edition_metadata(public, row, names, lang)
                identity["titles"].update(names["title"])
                identity["authors"].update(names["author"])
                if any(matches(identity, prior) for prior in history) or public.audit(origin, names):
                    raise ValueError("Prior Gutenberg edition alias")
                book = public.content(row, tag)
                identity["hashes"].update(evidence_record(book)["hashes"])
                if (any(matches(identity, prior) for prior in history)
                        or public.audit(origin, dict(ids=[], author=[], title=[]), identity["hashes"])):
                    raise ValueError("Prior body digest")
            except (OSError, ValueError) as error:
                rejected.append(dict(id=source_id, reason=str(error)))
                continue
            rights_file = FRESH_WORK / "sources" / str(gid) / "catalog.rdf"
            rights_file.write_bytes(rdf)
            book.update(language=lang, rights=rights, rights_url=url, rights_record=pin(rights_file),
                        title_aliases=names["title"], author_aliases=names["author"],
                        PG_aliases=list(map(str, names["ids"])))
            books[tag], evidence[tag] = book, names
            history.append(identity)
            used.update(identity["ids"])
            print("Verified public source", tag, source_id, flush=True)
            break
        else:
            raise RuntimeError(f"No unused verified public-domain edition for {tag}")

    git("fetch", "origin", "main")
    latest = git("rev-parse", "origin/main").decode().strip()
    changed = git("diff", "--name-only", origin, latest, "--", "results").decode().splitlines()
    public.PATHS += tuple(path for path in changed if Path(path).name in metadata_names)
    for tag, book in books.items():
        assert not public.audit(latest, evidence[tag], evidence_record(book)["hashes"]), book["id"]
    write(SOURCES, dict(books=books, historical_records=prior_count, inherited_receipts=receipts,
                        remote_metadata=remote, required_history=direct, origin_before=origin, origin_after=latest,
                        catalog=pin(public.CATALOG), candidate_order_seed=SOURCE_SEED, rejected=rejected))
    return books


if __name__ == "__main__":
    setup()
    stage("STAGE1_START", status="RESERVING")
    reserve()
    stage("STAGE1_RESERVATION", status="PASS", reservation=pin(SOURCES.relative_to(Path.cwd())))
