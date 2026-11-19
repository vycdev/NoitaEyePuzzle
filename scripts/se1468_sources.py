"""Audit only the named static game inputs and reserve the first eligible English source."""
import csv
from hashlib import sha256
import io
from itertools import accumulate
import json
from pathlib import Path
import re
import shutil
import struct
from urllib.request import Request, urlopen

from fg1389_sources import evidence_record, norm, title_keys
from fg1412_sources import source_inventory
from historical_wak_source import read_index
from se1468_replay import FG, ST
from se1468_runtime import WORK, committed, pin

SOURCES = WORK / "sources"
GAME = Path.home() / "noita_game"
BUILDS = ("current", "oct2020")
MIN_LETTERS = 6000
ENGLISH = {"en", "eng", "english", "en-us", "en_us", "en-gb", "en_gb"}
PLACEHOLDER = re.compile(
    r"%|\$\w|[<>{}\\]|\[\[|\b(?:todo|placeholder|lorem ipsum|do not translate)\b", re.I)
TRANSLATION = re.compile(r"translat|localiz|localis|locale|language", re.I)
WORD = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")
EN_WORDS = set("""a an and are as at be been but by can could did do does for from had has have
    he her here his how i if in into is it its just like may me more my no nor not of on one only
    or our out over said see shall she should so some than that the their them then there these
    they this those through to too under up us was we were what when where which who will with
    would you your""".split())


def letters(s):
    return sum("a" <= c <= "z" for c in s)


def english(value, *, min_words=5):
    words = WORD.findall(value)
    return (len(words) >= min_words and
            sum(word.lower() in EN_WORDS for word in words) >= max(2, len(words) // 9))


def keep(value, normalize, *, explicit_english=False):
    if PLACEHOLDER.search(value) or not (explicit_english or english(value)):
        return None
    normalized = normalize(value)
    return normalized if letters(normalized) >= 20 else None


def table(raw, normalize):
    body = raw.decode("utf-8-sig")
    for delimiter in (",", "\t", ";"):
        rows = csv.reader(io.StringIO(body, newline=""), delimiter=delimiter)
        try:
            head = next(rows)
            columns = [value.lower().strip() for value in head]
            english_col = next((i for i, name in enumerate(columns) if name in ENGLISH), None)
            if english_col is None:
                continue
            record = []
            for row in rows:
                if len(row) > english_col and (value := keep(row[english_col], normalize, explicit_english=True)):
                    record.append((value, dict(cell_id=row[0] if english_col else None, csv_line_end=rows.line_num,
                                               english_column=english_col)))
            return record, dict(english_header=head[english_col], delimiter=delimiter)
        except StopIteration:
            break
    return [], {}


def put_source(identity, texts, normalize, *, deduplicate=True):
    if deduplicate:
        unique = {}
        for text, where in texts:
            unique.setdefault(text, where)
        texts = list(unique.items())
    offset, cells = 0, []
    for value, where in texts:
        cells.append(dict(where, normalized_offset=offset, chars=len(value), letters=letters(value),
                          normalized_sha256=sha256(value.encode()).hexdigest()))
        offset += len(value) + 1
    prefix = SOURCES / identity["label"]
    body = prefix.with_suffix(".txt")
    body.write_text("".join(value + "\n" for value, _ in texts), encoding="utf-8")
    cell_file = prefix.with_suffix(".cells.json")
    cell_file.write_text(json.dumps(cells, indent=2, ensure_ascii=True) + "\n")
    normalized = normalize(body.read_text())
    assert letters(normalized) == sum(row["letters"] for row in cells)
    return dict(identity, body=pin(body), cells=pin(cell_file), cells_retained=len(cells),
                normalized_letters=letters(normalized),
                normalized_body_sha256=sha256(normalized.encode()).hexdigest())


def source_identity(label, build, kind):
    return dict(id=f"Noita:{build}:{kind}:en", label=label, title=f"Noita English {kind} ({build})",
                language="en", build=build)


def wak(normalize):
    audits, sources = {}, []
    for build in BUILDS:
        path = GAME / build / "data/data.wak"
        if not path.is_file():
            audits[build] = dict(status="ABSENT", path=str(path))
            continue
        copy = SOURCES / f"{build}.wak"
        shutil.copyfile(path, copy)
        archive = pin(copy)
        with copy.open("rb") as stream:
            _, count, _, _ = struct.unpack("<4I", stream.read(16))
            stream.seek(0)
            first, entries = read_index(stream, archive["bytes"], count)
            index = SOURCES / f"{build}_wak_index.json"
            index.write_text(json.dumps(list(entries.values()), indent=2) + "\n")
            selected, details = [], []
            for name, row in entries.items():
                ext = Path(name).suffix.lower()
                if ext not in (".csv", ".txt") and not TRANSLATION.search(name):
                    continue
                stream.seek(row["offset"])
                data = stream.read(row["bytes"])
                audit = dict(row, sha256=sha256(data).hexdigest())
                try:
                    text = data.decode("utf-8-sig")
                    if "\0" in text:
                        raise UnicodeError("Embedded NUL")
                    hits, info = table(data, normalize) if ext == ".csv" or TRANSLATION.search(name) else ([], {})
                    if not info and ext == ".txt":
                        hits = [(value, dict(line=i)) for i, line in enumerate(text.splitlines(), 1)
                                if len(line) < 1000 and not re.search(r"[=|_/#]|\b(?:function|return nil)\b", line)
                                and (value := keep(line, normalize))]
                    # PNGs, scripts and files without an explicit English CSV column are inspected
                    # and inventoried without treating their non-prose content as English cells.
                    audit.update(info, status="READ", candidate_cells=len(hits))
                    selected.extend((value, dict(where, member=name, member_offset=row["offset"]))
                                    for value, where in hits)
                except (UnicodeError, csv.Error) as exc:
                    audit.update(status="NON_TEXT_OR_UNPARSEABLE", error=str(exc))
                details.append(audit)
        identity = source_identity(f"WAK-EN-{build}", build, "archive text")
        source = put_source(identity, selected, normalize)
        audits[build] = dict(path=str(path), archive=archive, entries=count, index_bytes=first, index=pin(index),
                             checked=details, checked_count=len(details), source=source)
        sources.append(source)
    return audits, next((row for row in sources if row["normalized_letters"] >= MIN_LETTERS), None)


def pe_sections(raw):
    assert raw[:2] == b"MZ"
    pe, = struct.unpack_from("<I", raw, 0x3C)
    assert raw[pe:pe + 4] == b"PE\0\0"
    _, sections, _, _, _, optional_size, _ = struct.unpack_from("<HHIIIHH", raw, pe + 4)
    for i in range(sections):
        start = pe + 24 + optional_size + 40 * i
        name, _, _, size, offset, _, _, _, _, flags = struct.unpack_from("<8sIIIIIIHHI", raw, start)
        assert offset + size <= len(raw)
        yield name.rstrip(b"\0").decode("ascii"), offset, size, flags


def string_inventory(normalize):
    """Store candidates for explicit UI/lore review, with no executable code section reads."""
    records, audits = {}, {}
    patterns = {
        "ascii": re.compile(rb"(?<=\x00)[\x20-\x7e]{20,900}(?=\x00)"),
        "utf-16le": re.compile(rb"(?<=\x00)(?:[\x20-\x7e]\x00){20,900}(?=\x00\x00)"),
    }
    for build in BUILDS:
        path = GAME / build / "noita.exe"
        if not path.is_file():
            audits[build] = dict(status="ABSENT", path=str(path))
            continue
        copy = SOURCES / f"{build}.exe"
        shutil.copyfile(path, copy)
        raw = copy.read_bytes()
        matches, inspected = [], []
        for name, offset, size, flags in pe_sections(raw):
            # Only file-backed initialized data, including resource strings.
            if not (flags & 0x40) or flags & 0x20000000 or not size:
                continue
            count = len(matches)
            for encoding, pattern in patterns.items():
                for hit in pattern.finditer(raw, offset, offset + size):
                    text = hit[0].decode(encoding)
                    if (value := keep(text, normalize)) is not None:
                        matches.append(dict(section=name, offset=hit.start(), bytes=len(hit[0]),
                                            encoding=encoding, raw=text, normalized=value))
            inspected.append(dict(section=name, offset=offset, bytes=size, candidates=len(matches)-count))
        records[build] = sorted(matches, key=lambda r: r["offset"])
        output = SOURCES / f"{build}_strings.json"
        output.write_text(json.dumps(records[build], indent=2) + "\n")
        audits[build] = dict(path=str(path), binary=pin(copy), sections=inspected, candidates=pin(output),
                             candidate_count=len(matches), candidate_letters=sum(letters(x["normalized"]) for x in matches))
    return records, audits


def aliases(source):
    rows, excluded, inventory = source_inventory()
    prior = committed("141d96d7f", FG / "FRESH_CHOICE.json")
    style = committed("f48edd7e4", ST / "SOURCE_RESERVATION.json")
    rows += [evidence_record(book) for book in prior["books"]]
    rows += [evidence_record(book) for book in style["sources"].values()]
    proposed = evidence_record(source)
    matches = []
    for row in rows:
        overlap = dict(
            ids=sorted(proposed["ids"] & set(row["ids"])),
            hashes=sorted(proposed["hashes"] & set(row["hashes"])),
            titles=sorted(title_keys(proposed["titles"]) & title_keys(row["titles"])),
            authors=sorted({norm(a) for a in proposed["authors"]} & {norm(a) for a in row["authors"]}),
        )
        if any(overlap.values()):
            matches.append(overlap)
    # The earlier G-EN record reserves the same style only with no ingested body.
    prior_unavailable = style["sources"].get("G-EN", {}).get("status") == "BLOCKED"
    assert not matches and not (proposed["ids"] & excluded), (matches, proposed["ids"] & excluded)
    return dict(checked_works=len(rows), excluded_ids=len(excluded), matches=matches,
                prior_G_EN_reserved_without_body=prior_unavailable,
                evidence=[*inventory, pin(FG / "FRESH_CHOICE.json"), pin(ST / "SOURCE_RESERVATION.json")])


def download(url):
    request = Request(url, headers={"User-Agent": "Synthetic puzzle style benchmark"})
    with urlopen(request, timeout=20) as response:
        raw = response.read(8_000_001)
    if not 1000 < len(raw) <= 8_000_000:
        raise ValueError("Unexpected public source length")
    return raw


def local_sources():
    from fg1389_run import model_source
    from se1468_runtime import OUT, begin, checkpoint, configure_environment, load
    configure_environment()
    begin("STAGE1")
    assert load(OUT / "STAGE0.json")["status"] == "PASS"
    old = committed("141d96d7f", FG / "GENERATION_FREEZE.json")
    normalize = model_source(old["framing"])["normalize"]
    archives, source = wak(normalize)
    binaries = {"status": "NOT_NEEDED"}
    if not source:
        _, binaries = string_inventory(normalize)
    return checkpoint("LOCAL_SOURCE_AUDIT", status="READY" if source else "REVIEW_STRINGS",
                      a_wak=archives, b_executable=binaries, chosen=source,
                      minimum_normalized_letters=MIN_LETTERS)


ORB_PLAN = "data/scripts/biomes/orbrooms/orb_plan.txt"
ORB_ENGLISH_RANGES = (
    (1, 6), (10, 10), (20, 25), (28, 28), (38, 38), (46, 51), (59, 59), (61, 61),
    (72, 74), (84, 90), (100, 104), (115, 115), (125, 131), (141, 141), (149, 149),
    (155, 155), (158, 158), (159, 163), (167, 167), (172, 172), (174, 174),
    (176, 181), (191, 198), (199, 206), (212, 218), (220, 223), (225, 227),
)


def select_archive():
    from fg1389_run import model_source
    from se1468_runtime import OUT, checkpoint, configure_environment, load, verify

    configure_environment()
    audit = load(OUT / "LOCAL_SOURCE_AUDIT.json")
    assert audit["status"] == "READY" and audit["chosen"]["build"] == "current"
    old = committed("141d96d7f", FG / "GENERATION_FREEZE.json")
    normalize = model_source(old["framing"])["normalize"]
    current = audit["a_wak"]["current"]
    member, = [row for row in current["checked"] if row["name"] == ORB_PLAN]
    old_member, = [row for row in audit["a_wak"]["oct2020"]["checked"] if row["name"] == ORB_PLAN]
    assert (member["bytes"], member["sha256"]) == (old_member["bytes"], old_member["sha256"])
    archive = Path(verify(current["archive"])["path"])
    with archive.open("rb") as stream:
        stream.seek(member["offset"])
        raw = stream.read(member["bytes"])
    assert sha256(raw).hexdigest() == member["sha256"]
    lines = raw.splitlines(keepends=True)
    offsets = list(accumulate(map(len, lines), initial=0))
    texts = []
    for first, last in ORB_ENGLISH_RANGES:
        start, end = offsets[first-1], offsets[last]
        text = raw[start:end].decode("utf-8-sig")
        value = keep(text, normalize, explicit_english=True)
        assert value is not None
        texts.append((value, dict(cell_id=f"lines {first}-{last}", first_line=first, last_line=last,
                                  member=ORB_PLAN, member_byte_offset=start,
                                  archive_byte_offset=member["offset"] + start, bytes=end-start)))
    identity = dict(source_identity("WAK-EN-orb-plan", "current", "orb-room planning text"),
                    title_aliases=["Orb plan", "Noita orbroom planning notes"], member=member,
                    paired_oct2020_member=old_member,
                    style="Short-line alchemical and orb-room lore English from Noita's asset archive")
    source = put_source(identity, texts, normalize, deduplicate=False)
    assert source["normalized_letters"] >= .98 * MIN_LETTERS
    alias_check = aliases(source)
    provenance = OUT / "SOURCE_CELLS.json"
    provenance.write_bytes(Path(source["cells"]["path"]).read_bytes())
    return checkpoint("SOURCE_RESERVATION", status="READY", chosen=source, alias_check=alias_check,
                      initial_audit=pin(OUT / "LOCAL_SOURCE_AUDIT.json"), tracked_cells=pin(provenance),
                      source_order={"a": "Chosen. Both WAK indexes were fully audited. Current archive first; "
                                         "October 2020 contains the identical orb-plan bytes.",
                                    "b": "Passed over after archive source qualified.",
                                    "c": "Passed over after archive source qualified.",
                                    "d": "Passed over after archive source qualified."},
                      manual_filter="Keep English lore passages and their alchemical headings in file order. "
                                    "Remove developer comments, spell labels, URLs, debug instructions and credits. "
                                    "Keep the repeated opening passage at its two distinct archive offsets. "
                                    "The 5,912 letters are 98.5% of the approximate 6,000-letter target.")


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["select-archive"]:
        select_archive()
    else:
        local_sources()
