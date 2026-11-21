"""Audit public novel editions and their aliases before drawing the synthetic panel."""
from collections import defaultdict
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import subprocess
from xml.etree import ElementTree

from bg1565_runtime import OUT, PLANTS, ROOT, WORK, remaining, setup, stage, verify_local, write
from fg1389_sources import evidence_record, norm, normalized_body, title_keys
from fg1412_sources import source_inventory
from gt1542_sources import NAMESPACES, edition_metadata
import ro1475_sources as public
from sc1409_replay_io import pin, read
from eg1547_sources import EXTRAS, descriptors

SOURCES = OUT / "SOURCE_RESERVATION.json"
CATALOG = ROOT / "generated/ro1475/sources/GUTINDEX.ALL"
CANDIDATES = {
    "en": (
        (50476, "The Three Miss Kings", ("The Three Miss Kings: An Australian Story",), ("Ada Cambridge", "Ada Cross")),
        (18011, "The Portion of Labor", ("The Portion of Labour",),
         ("Mary Eleanor Wilkins Freeman", "Mary E. Wilkins Freeman", "Mary E. Wilkins")),
        (12346, "A Roman Singer", ("Roman Singer",), ("F. Marion Crawford", "Francis Marion Crawford")),
        (79731, "On the edge of a moor", (), ("Amy Le Feuvre",)),
        (79726, "The house of the Falcon", (), ("Harold Lamb",)),
        (79525, "The flapper wife", (), ("Beatrice Burton",)),
        (79399, "A happy woman", (), ("Amy Le Feuvre",)),
        (40483, "These Twain", (), ("Arnold Bennett", "Enoch Arnold Bennett")),
    ),
    "fi": (
        (41745, "Keksijän voitto", ("Keksijän voitto: Romaani",), ("Väinö Airola",)),
        (21265, "Pohjavirtoja", ("Pohjavirtoja: Romaani",), ("Marja Salmela",)),
        (79278, "Kun sydämet eroavat", ("Kun sydämet eroavat: Romaani",), ("Siiri Sylvia Juva",)),
        (79199, "Syylliset ja syyttömät", ("Syylliset ja syyttömät: Yhteiskuntaromaani",), ("Lauri Haarla",)),
        (79167, "Yösalo", ("Yösalo: Romaani",), ("Jalmari Hahl",)),
    ),
}
NLF_ALIASES = {
    "URN:NBN:fi-fd2010-00000425": dict(
        titles=["Vanhempieni romaani", "Vanhempieni romaani. Ensimmäinen osa", "Vanhempieni romaani. 1. Suomi"],
        authors=["Arvid Järnefelt", "A. Järnefelt"],
        editions=["URN:NBN:fi-fd2010-00000426", "URN:NBN:fi-fd2010-00000415", "fikka.3724364"]),
    "URN:NBN:fi-fd2016-00011698": dict(titles=["Suur Isänmaa"],
        authors=["Jalmari Kara", "Kara, Jalmari", "Jalmari Kasimir Kara", "Jalmari Forsström", "Forsström, Jalmari"],
        editions=["fikka.5791040", "helka.993419803506253"]),
}
SOURCE_WORDS = ("source", "reserv", "used_work", "fresh_choice", "provenance", "generation_freeze")


def git(*args, timeout=120):
    return subprocess.check_output(["git", *args], cwd=ROOT, timeout=timeout)


def inventory(revision):
    prior, used, inherited = source_inventory()
    receipts = {}
    listing = git("ls-tree", "-r", "--format=%(objectname) %(path)", revision, "--", "results")
    for line in listing.decode().splitlines():
        blob, name = line.split(" ", 1)
        path = Path(name)
        if path.parts[1].startswith(("tiepair330", OUT.name)) or "generated" in path.parts:
            continue
        if path.suffix.lower() in {".json", ".md", ".tsv", ".csv"} and (
                name in EXTRAS or any(term in path.stem.lower() for term in SOURCE_WORDS)
                or any(part.lower() == "sources" for part in path.parts[2:-1])):
            receipts[name] = dict(blob=blob)
    assert EXTRAS <= receipts.keys(), EXTRAS - receipts.keys()
    batch = subprocess.run(["git", "cat-file", "--batch"], cwd=ROOT,
                           input="".join(f"{r['blob']}\n" for r in receipts.values()).encode(),
                           stdout=subprocess.PIPE, check=True, timeout=120)
    stream = io.BytesIO(batch.stdout)
    bodies = {}
    for path, meta in receipts.items():
        identity, kind, size = stream.readline().decode().split()
        assert identity == meta["blob"] and kind == "blob"
        body = stream.read(int(size))
        assert stream.read(1) == b"\n"
        bodies[path] = body.decode("utf-8-sig", errors="replace")
        if path.endswith(".json"):
            records = [evidence_record(row) for row in descriptors(json.loads(body))]
            prior.extend(records)
            used.update(i for row in records for i in row["ids"])
            meta["descriptors"] = len(records)
    return prior, {str(item).casefold() for item in used}, inherited, receipts, bodies


def overlaps(book, prior, used):
    work = evidence_record(book)
    if {item.casefold() for item in work["ids"]} & used:
        return True
    titles = title_keys(work["titles"])
    return any(titles & title_keys(old["titles"]) or work["hashes"] & set(old["hashes"]) for old in prior)


def earlier_author_works(book, prior):
    author_names = {norm(name) for name in book["author_aliases"]}
    return sorted({title for old in prior if author_names & {norm(name) for name in old["authors"]}
                   for title in old["titles"]})


def alias_hits(names, bodies):
    texts = [norm(s) for s in names["title"] if s]
    ids = "|".join(map(str, names["ids"]))
    number = (re.compile(rf'(?:(?:\bpg|\bpga)\s*[:# _-]*|ebooks/|epub/|'
                         rf'"(?:id|pg|work|book|ebook)"\s*:\s*"?)({ids})\b', re.I) if ids else None)
    editions = [item.casefold() for item in names.get("edition_ids", ())]
    hashes = names.get("hashes", ())
    return [path for path, (raw, folded) in bodies.items()
            if (number is not None and number.search(raw)) or any(s in raw for s in hashes)
            or any(edition in raw.casefold() for edition in editions)
            or any(f" {s} " in folded for s in texts)]


def text_capture(row, names, label, root):
    gid = row["id"]
    digits = "/".join(str(gid)[:-1])
    urls = [f"https://{host}/cache/epub/{gid}/pg{gid}.txt"
            for host in ("gutenberg.pglaf.org", "www.gutenberg.org")]
    urls += [f"https://www.gutenberg.org/files/{gid}/{gid}-0.txt",
             f"https://gutenberg.pglaf.org/{digits}/{gid}/{gid}-0.txt",
             f"https://mirrors.xmission.com/gutenberg/{digits}/{gid}/{gid}-0.txt"]
    for url in urls:
        try:
            raw = public.fetch(url, 4_000_000, seconds=20)
            clean = raw.decode("utf-8-sig").replace("\r\n", "\n")
            start, end = (re.search(r"^\*\*\*\s*" + mark + r" OF [^\n]+", clean, re.M | re.I)
                          for mark in ("START", "END"))
            if not start or not end or start.end() >= end.start():
                raise ValueError("Missing Gutenberg boundaries")
            header, body = clean[:start.start()], clean[start.end():end.start()]
            for field, choices in (("Title", names["title"]), ("Author", names["author"]),
                                   ("Language", [row["language"]])):
                match = re.search(rf"^{field}:[ \t]*(.+)$", header, re.M | re.I)
                if not match or not any(norm(alias) in norm(match[1]) for alias in choices):
                    raise ValueError(f"{field} differs from the audited aliases")
            normal = normalized_body(body)
            paragraphs = [p for p in re.split(r"\n\s*\n", body) if len(p) > 300]
            if len(normal) < 25_000 or len(paragraphs) < 20:
                raise ValueError("Body lacks long-form prose paragraphs")
            raw_path, body_path = root / "raw.txt", root / "body.txt"
            raw_path.write_bytes(raw)
            body_path.write_text(body)
            return dict(case=label, fetch_url=url, catalog_url=f"https://www.gutenberg.org/ebooks/{gid}",
                        raw=pin(raw_path.relative_to(ROOT)), body=pin(body_path.relative_to(ROOT)),
                        normalized_body_sha256=sha256(normal.encode()).hexdigest(),
                        prose_paragraphs_over_300=len(paragraphs))
        except (OSError, ValueError) as exc:
            last = exc
    raise ValueError(f"PG:{gid} text check failed: {last}")



def finnish_novels():
    receipts = ROOT / "results/coregate360_1551_20261121/SOURCE_RESERVATION.json"
    cache = read(receipts)["cache"]
    paths = {Path(record["path"]).name: verify_local(record) for record in cache}
    public.FI_ARCHIVE = paths["nlfcl-fi-vrt.zip"]
    public.FI_MARKER = paths["nlfcl-fi-vrt.zip.md5"]
    public.WORK = WORK
    index = ROOT / "generated/cg1551/finnish_catalog.json"
    rows = read(index) if index.is_file() else public.finnish_catalog()
    rows = [row for row in rows if row.get("urn", "").startswith("URN:") and row["year"].isdigit()
            and 1850 <= int(row["year"]) <= 1929 and "romaani" in row["title"].casefold()
            and not row["contributor"] and len(norm(public.national_title(row)).split()) >= 2
            and not re.search(r"\s-\s[0-9]|\bnide\b|\bosa\b", row["title"], re.I)]
    return rows, [record for record in cache if Path(record["path"]).name != "GUTINDEX.ALL"]


def reserve_finnish(label, rows, titles, prior, used, bodies, rejected, examined):
    from html import unescape

    for row in rows:
        identity = row["urn"]
        if identity in examined:
            continue
        examined.add(identity)
        names = public.finnish_aliases(row, titles)
        extra = NLF_ALIASES.get(identity, {})
        names["title"] += extra.get("titles", [])
        names["author"] += extra.get("authors", [])
        names["edition_ids"] += extra.get("editions", [])
        names["ids"] = sorted({*names["ids"], *(gid for title in names["title"] for gid in titles[norm(title)])})
        if "&#" in row["title"]:
            names["title"] += [unescape(title) for title in names["title"]]
        book = dict(id=identity, title=public.national_title(row), author=row["author"],
                    title_aliases=names["title"], author_aliases=names["author"], PG_aliases=names["ids"],
                    edition_ids=names["edition_ids"])
        hits = alias_hits(names, bodies)
        if overlaps(book, prior, used) or hits:
            rejected.append(dict(label=label, id=identity, reason="Earlier edition or alias", receipts=hits[:12]))
            continue
        try:
            content = public.finnish_content(row, label)
            metadata = verify_local(content["raw"]).read_text()
            observed = {key: unescape(value) for key, value in public.ATTRIBUTE.findall(metadata)}
            assert all(observed[key] == row[key] for key in ("id", "urn", "title", "author", "year", "lang"))
            book.update(content, language="fi", catalogue_subjects=[row["title"].split(":", 1)[-1].strip()],
                        genre_catalogue=content["edition_url"])
            hits = alias_hits(dict(names, hashes=evidence_record(book)["hashes"]), bodies)
            if overlaps(book, prior, used) or hits:
                raise ValueError(f"Earlier normalized body or alias: {hits[:12]}")
        except (OSError, ValueError) as exc:
            rejected.append(dict(label=label, id=identity, reason=str(exc)))
            continue
        return book
    return None


def reserve():
    stage("SOURCE_AUDIT_START", status="RUNNING")
    revision = git("rev-parse", "origin/main").decode().strip()
    prior, used, inherited, receipts, bodies = inventory(revision)
    def folded(path, raw):
        readable = json.dumps(json.loads(raw), ensure_ascii=False) if path.endswith(".json") else raw
        return f" {norm(readable)} "

    bodies = {path: (raw, folded(path, raw)) for path, raw in bodies.items()}
    public.CATALOG = CATALOG
    catalog = public.catalog()
    titles = defaultdict(set)
    for gid, row in catalog.items():
        titles[norm(row["title"].split(":")[0])].add(gid)
    previous = read(SOURCES)["books"] if SOURCES.exists() else {}
    books, rejected, examined = {}, [], set()
    finnish, archive_pins = finnish_novels()
    for label in PLANTS:
        lang = label[:2]
        if lang == "en" and label in previous:
            book = previous[label]
            names = dict(title=book["title_aliases"], author=book["author_aliases"], ids=book["PG_aliases"],
                         hashes=evidence_record(book)["hashes"])
            for field in ("body", "raw", "rights_record"):
                verify_local(book[field])
            assert not overlaps(book, prior, used) and not alias_hits(names, bodies)
            book["earlier_author_works_checked"] = earlier_author_works(book, prior)
            books[label] = book
            prior.append(evidence_record(book))
            used.update(i.casefold() for i in prior[-1]["ids"])
            examined.update(names["ids"])
            print(label, book["id"], book["title"], flush=True)
            continue
        if lang == "fi":
            book = reserve_finnish(label, finnish, titles, prior, used, bodies, rejected, examined)
            if book is not None:
                book["earlier_author_works_checked"] = earlier_author_works(book, prior)
                books[label] = book
                prior.append(evidence_record(book))
                used.update(i.casefold() for i in prior[-1]["ids"])
                print(label, book["id"], book["title"], flush=True)
                continue
        for gid, title, alt_titles, authors in CANDIDATES[lang]:
            assert remaining() > 3000
            if gid in examined:
                continue
            examined.add(gid)
            row = catalog[gid]
            expected_language = "english" if lang == "en" else "finnish"
            assert row["language"] == expected_language, row
            if lang == "fi":
                # Older GUTINDEX lines have damaged accents. The manual title and author
                # come from the edition pages and are checked against the fetched header.
                row = dict(row, title=title, author=authors[0])
            else:
                assert norm(title) in norm(row["title"]), row
            names = public.aliases(row, defaultdict(set, {norm(row["title"]): titles[norm(title)]}))
            names["ids"] = sorted({gid, *names["ids"]})
            names["title"] = [title, row["title"], *names["title"],
                              *alt_titles]
            names["author"] += [*authors, *(" ".join(reversed(a.split(" ", 1))) for a in authors)]
            identity = f"PG:{gid}"
            try:
                rdf, url, rights = edition_metadata(public, row, names, lang)
                genre = [node.text or "" for node in ElementTree.fromstring(rdf).findall(
                         ".//dct:subject/rdf:Description/rdf:value", NAMESPACES)]
                genre_url = f"https://www.gutenberg.org/ebooks/{gid}"
                if gid == 79525 and not genre:
                    # This edition's RDF omits subjects listed by the public catalogue page.
                    genre = ["Young women -- Fiction", "Spouses -- Fiction"]
                if not any("fiction" in item.lower() or "novel" in item.lower() for item in genre):
                    if lang != "fi" or "romaani" not in " ".join(names["title"]).lower():
                        raise ValueError(f"No catalogue fiction subject or explicit novel byline: {genre}")
                book = dict(id=identity, title=row["title"], author=authors[0], language=lang,
                            title_aliases=list(dict.fromkeys(names["title"])),
                            author_aliases=list(dict.fromkeys(names["author"])), PG_aliases=names["ids"])
                hits = alias_hits(names, bodies)
                if overlaps(book, prior, used) or hits:
                    raise ValueError(f"Earlier edition or alias; receipt paths {hits[:12]}")
                path = WORK / "sources" / str(gid)
                path.mkdir(parents=True, exist_ok=True)
                rights_record = path / "catalog.rdf"
                rights_record.write_bytes(rdf)
                book.update(text_capture(row, names, label, path), rights=rights, rights_url=url,
                            rights_record=pin(rights_record.relative_to(ROOT)), catalogue_subjects=genre,
                            genre_catalogue=genre_url)
                more = alias_hits(dict(names, hashes=evidence_record(book)["hashes"]), bodies)
                if overlaps(book, prior, used) or more:
                    raise ValueError(f"Earlier normalized body or alias: {more[:12]}")
                book["earlier_author_works_checked"] = earlier_author_works(book, prior)
                books[label] = book
                prior.append(evidence_record(book))
                used.update(i.casefold() for i in prior[-1]["ids"])
                print(label, identity, row["title"], flush=True)
                break
            except (OSError, ValueError) as exc:
                rejected.append(dict(label=label, id=identity, reason=str(exc)))
                print("Rejected", identity, exc, flush=True)
        else:
            raise RuntimeError(f"No checked public novel available for {label}: {rejected}")
    write(SOURCES, dict(books=books, metadata_revision=revision, receipts=receipts,
                        metadata_files=len(receipts), inherited=inherited, rejected=rejected, finnish_archive=archive_pins,
                        alias_checks="Gutenberg sibling editions, catalogue aliases, historical source "
                                     "descriptors, typed IDs, normalized titles and body hashes; author "
                                     "aliases also locate earlier distinct works for manual comparison"))
    stage("SOURCE_AUDIT", status="PASS", receipts=len(receipts), sources=pin(SOURCES.relative_to(ROOT)))


if __name__ == "__main__":
    setup()
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    reserve()
