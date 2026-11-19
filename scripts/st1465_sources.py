"""Audit and reserve the two requested source styles without using their scores."""
import csv
import hashlib
import io
from pathlib import Path
import re
import struct
import subprocess
from urllib.request import Request, urlopen

from st1465_runtime import WORK, committed, git, pin
from fg1412_sources import source_inventory
from fg1389_sources import evidence_record, norm, normalized_body, title_keys
from historical_wak_source import read_index
from st1465_replay import FG

WAK = Path.home() / "noita_game/current/data/data.wak"
MEMBER = "data/translations/common.csv"
FINNISH = dict(id="PG:13063", title="Kootut teokset 1: Runoelmia 1868-1885",
               title_aliases=["Runoelmia 1868-1885", "Erkon kootut teokset 1",
                              "Kootut teokset I: Edellinen osa"],
               author="J. H. Erkko", author_aliases=["Erkko, J. H.", "Juhana Heikki Erkko", "Juhana Erkko"],
               language="fi", style="Finnish verse",
               catalog_url="https://www.gutenberg.org/ebooks/13063",
               fetch_url="https://www.gutenberg.org/cache/epub/13063/pg13063.txt",
               catalog_rights="Public domain in the USA")
MIRROR_COMMIT = "e3b9ac1c13383d7693f63f9ff03558fe2abca57f"
MIRROR_SHA256 = "c7a531d118c4efb84012e63334c4850a8542c56883d8191055aa4f3c036cb005"
MIRROR_URL = ("https://raw.githubusercontent.com/GITenberg/"
              f"Kootut-teokset-I--Runoelmia-1868-1885_13063/{MIRROR_COMMIT}/13063-8.txt")
ENGLISH = dict(id="WAK:current:data/translations/common.csv:en",
               title="Noita in-game English translations",
               title_aliases=["Noita common.csv", "data/translations/common.csv"],
               language="en", style="Noita in-game English cells")
ALIASES_FROM = ("notes", "scripts", "data/reference_texts/README.md")


def game(normalize):
    raw_archive = pin(WAK)
    with WAK.open("rb") as stream:
        header = stream.read(16)
        _, count, _, _ = struct.unpack("<4I", header)
        stream.seek(0)
        first, index = read_index(stream, raw_archive["bytes"], count)
        names = [name for name in index if "transla" in name.lower() or name.lower().endswith(".csv")]
        details = dict(ENGLISH, archive=raw_archive, entries=count, index_bytes=first,
                       member=MEMBER, translation_or_csv_index_paths=names)
        if MEMBER not in index:
            return dict(details, status="BLOCKED",
                        reason="Exact translation member absent from the specified current WAK index",
                        member_bodies_read=0)
        entry = index[MEMBER]
        stream.seek(entry["offset"])
        raw = stream.read(entry["bytes"])
    assert len(raw) == entry["bytes"]
    reader = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
    header = [word.strip().lower() for word in next(reader)]
    col = next((header.index(name) for name in ("en", "english") if name in header), 1)
    assert len(header) > col and (header[col] in ("en", "english") or header[0] in ("", "id", "key"))
    records, texts = [], []
    offset = 0
    for row in reader:
        if len(row) <= col or not row[0].strip():
            continue
        cell = normalize(row[col])
        if sum(c != " " for c in cell) < 20:
            continue
        texts.append(cell)
        records.append(dict(id=row[0], csv_line_end=reader.line_num, normalized_offset=offset,
                            length=len(cell), normalized_sha256=hashlib.sha256(cell.encode()).hexdigest()))
        offset += len(cell) + 1
    body = "\n".join(texts)
    assert records and len(normalize(body)) == offset - 1
    raw_path, body_path = WORK / "sources" / "common.csv", WORK / "sources" / "game_en.txt"
    raw_path.write_bytes(raw)
    body_path.write_text(body, encoding="utf-8")
    return dict(details, status="READY", member_metadata=entry, member_bodies_read=1, raw=pin(raw_path),
                body=pin(body_path), normalized_body_sha256=hashlib.sha256(normalize(body).encode()).hexdigest(),
                english_header=header[col], selection="Nonempty ID and at least 20 normalized letters",
                retained_cells=records)


def verse():
    raw_path, body_path = WORK / "sources" / "pg13063.txt", WORK / "sources" / "verse_fi.txt"
    requests = ((MIRROR_URL, "iso-8859-1"),
                (FINNISH["fetch_url"], "utf-8-sig"),
                ("https://www.gutenberg.org/ebooks/13063.txt.utf-8", "utf-8-sig"))
    errors = []
    titles = (FINNISH["title"], *FINNISH["title_aliases"])
    for url, encoding in requests:
        request = Request(url, headers={"User-Agent": "Public domain text for a synthetic puzzle benchmark"})
        try:
            if url == MIRROR_URL and raw_path.exists() and pin(raw_path)["sha256"] == MIRROR_SHA256:
                raw = raw_path.read_bytes()
            else:
                with urlopen(request, timeout=35) as response:
                    raw = response.read(4_000_001)
            assert url != MIRROR_URL or hashlib.sha256(raw).hexdigest() == MIRROR_SHA256
            if not 1000 < len(raw) <= 4_000_000:
                raise ValueError("Unexpected edition length")
            text = raw.decode(encoding).replace("\r\n", "\n")
            start, end = [re.search(r"\*\*\*\s*" + label + r" OF [^\n]*\*\*\*", text, re.I)
                          for label in ("START", "END")]
            assert start and end and start.end() < end.start()
            assert "13063" in start[0] or any(norm(title) in norm(start[0]) for title in titles)
            header, body = text[:start.start()], text[start.end():end.start()]
            assert all(norm(field) in norm(header) for field in ("J. H. Erkko", "Finnish", "13063"))
            assert any(norm(title) in norm(header) for title in titles)
            raw_path.write_bytes(raw)
            body_path.write_text(body, encoding="utf-8")
            return dict(FINNISH, status="READY", fetch_url=url, failed_fetches=errors, raw=pin(raw_path),
                        encoding=encoding, mirror_commit=MIRROR_COMMIT if url == MIRROR_URL else None,
                        body=pin(body_path), normalized_body_sha256=hashlib.sha256(
                            normalized_body(body).encode()).hexdigest(),
                        segmentation="Project Gutenberg START/END delimiters, then frozen 1412 normalization")
        except (OSError, UnicodeError, ValueError, AssertionError) as exc:
            errors.append(dict(url=url, reason=f"{type(exc).__name__}: {exc}"))
    return dict(FINNISH, status="BLOCKED", reason="Public edition fetch or edition validation failed",
                failures=errors)


def alias_match(row, old):
    return dict(ids=sorted(row["ids"] & set(old["ids"])),
                titles=sorted(title_keys(row["titles"]) & title_keys(old["titles"])),
                authors=sorted({norm(name) for name in row["authors"]} &
                               {norm(name) for name in old["authors"]}),
                hashes=sorted(row["hashes"] & set(old["hashes"])))


def aliases(sources):
    rows, excluded, pins = source_inventory()
    choice = committed("141d96d7f", FG / "FRESH_CHOICE.json")
    rows += [evidence_record(book) for book in choice["books"]]
    matches = {}
    for style, source in sources.items():
        proposed = evidence_record(source)
        hits = [hit for old in rows if any((hit := alias_match(proposed, old)).values())]
        ids = sorted(proposed["ids"] & excluded)
        matches[style] = dict(reserved_ids=ids, conflicting_work_aliases=hits,
                              archive_body_hash_checked=source["status"] == "READY")
        assert not (hits or ids), matches[style]
    terms = [FINNISH["title"], *FINNISH["title_aliases"], FINNISH["author"], *FINNISH["author_aliases"]]
    pattern = r"\bPG:13063\b|/(ebooks|files|etext|cache/epub)/13063([^0-9]|$)|" + "|".join(
        r"\b" + r"[\W_]+".join(map(re.escape, re.findall(r"[^\W_]+", term))) + r"\b" for term in terms)
    quick = subprocess.run(
        ["rg", "--threads", "1", "-ilF", "-g", "*.md", "-g", "*.py", "-g", "*.json",
         "-g", "!st1465_*", "-g", "!STYLETRANS29_20261119.md", "-g", "!step1465_IDEAS_ROWS.md",
         "-e", "Erkko", "-e", "13063", "-e", "Runoelmia", "-e", "teokset", *ALIASES_FROM],
        capture_output=True, text=True, timeout=25)
    assert quick.returncode in (0, 1), quick.stderr
    candidates = quick.stdout.splitlines()
    audit = re.compile(pattern, re.I)
    hits = [path for path in candidates if audit.search(Path(path).read_text(errors="replace"))]
    assert not hits, f"Previously recorded work alias: {hits}"
    return dict(matches=matches, reserved_works_checked=len(rows), excluded_ids_checked=len(excluded),
                inventory=pins + [pin(FG / "FRESH_CHOICE.json")],
                tracked_supplement=dict(revision=git("rev-parse", "HEAD").stdout.strip(),
                                        paths=list(ALIASES_FROM), candidate_files=len(candidates), hits=hits,
                                        work="PG:13063", pattern=pattern))


def collect(normalize):
    (WORK / "sources").mkdir(exist_ok=True)
    sources = {"G-EN": game(normalize), "V-FI": verse()}
    return sources, aliases(sources)
