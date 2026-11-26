"""Pin public editions and cut natural, locally printed unit boundaries."""

from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import re
from string import ascii_lowercase
import tarfile
import unicodedata
from zipfile import ZipFile

from bs4 import BeautifulSoup

from ts1875_liturgy import prayer_blocks
from ts1875_stage0 import WORK, pin


NORMALIZATIONS = ("letters", "spaces", "folded_letters", "folded_spaces")
ALPHABET = " " + ascii_lowercase + "åäö"
FOLD = str.maketrans("åäö", "aao")
HELFI_REV = "534d29f870869027d87680c7586540aed20ae8d4"
PRAYER = (
    "daily/morning", "daily/evening", "daily/litany", "daily/prayers", "daily/thanksgivings",
    "communion/xmas", "communion/lent", "communion/easter", "communion/trinity",
    "communion/saints",
)


@dataclass
class Pool:
    edition: str
    lang: str
    kind: str
    segmentation: str
    units: list


def digest(value):
    return sha256(json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()


@lru_cache(maxsize=2048)
def normalized_char(char):
    if char not in "åäö":
        char = unicodedata.normalize("NFKD", char)[0]
    return char if char in ALPHABET else " "


ASCII_FILTER = {i: normalized_char(chr(i)) for i in range(128) if chr(i) not in ALPHABET}


def normalize(text, mode):
    text = unicodedata.normalize("NFC", text.lower())
    text = re.sub(r"(?<=\w)[’'](?=\w)", "", text)
    translation = ASCII_FILTER
    if not text.isascii():
        translation = ASCII_FILTER | {ord(c): normalized_char(c) for c in set(text) if ord(c) > 127}
    result = " ".join(text.translate(translation).split())
    if mode.startswith("folded"):
        result = result.translate(FOLD)
    if mode.endswith("letters"):
        result = result.replace(" ", "")
    return result


def normalized(pool):
    seen = set()
    for mode in NORMALIZATIONS:
        texts = [normalize(text, mode) for _, text in pool.units]
        signature = digest(texts)
        if signature not in seen:
            seen.add(signature)
            yield mode, texts, signature


def source(path, url, sources):
    path = Path(path)
    sources[str(path)] = dict(pin(path), url=url)
    return path


def public_asset(name, url, sources):
    return source(WORK / f"ts1875_{name}", url, sources)


def pg_path(number, sources):
    local = {5186: "english_pg5186", 7000: "finnish_pg7000"}
    if number in local:
        return source(f"data/reference_texts/kalevala_{local[number]}.txt",
                      f"https://www.gutenberg.org/ebooks/{number}", sources)
    return public_asset(f"pg{number}.txt", (WORK / f"ts1875_pg{number}.url").read_text().strip(),
                        sources)


def read_pg(number, sources):
    path = pg_path(number, sources)
    raw = path.read_bytes()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("iso-8859-1")
    lines = text.splitlines()
    start = next(i for i, text in enumerate(lines) if re.match(r"\*\*\* START OF ", text))
    end = next((i for i, text in enumerate(lines) if re.match(r"\*\*\* END OF ", text)),
               len(lines))
    assert start < end
    return [(i + 1, lines[i]) for i in range(start + 1, end)]


def records(lines, heading):
    active = None
    for line_no, line in lines:
        match = heading.fullmatch(line)
        if match:
            if active is not None:
                yield active
            active = (f"{match[1]}@{line_no}", [])
        elif active is not None:
            active[1].append((line_no, line))
    if active is not None:
        yield active


def blocks(lines, accept, *, boundary=lambda line: False):
    pending = []
    for line_no, line in lines:
        text = accept(line)
        if text:
            pending.append((line_no, text))
        if pending and (not text or boundary(text)):
            yield pending
            pending = []
    if pending:
        yield pending


def joined(lines):
    return " ".join(text.strip() for _, text in lines if text.strip())


def after(lines, predicate):
    start = next(i for i, (_, line) in enumerate(lines) if predicate(line))
    return lines[start:]


def poetry(number, lines, lang, accepts):
    for kind, boundary in (("stanza", lambda _: False),
                           ("verse sentence", lambda s: bool(re.search(r"[.!?][”\"'\])—-]*$", s)))):
        units = [(f"L{group[0][0]}", joined(group))
                 for group in blocks(lines, accepts, boundary=boundary) if len(group) >= 2]
        yield Pool(f"PG{number}", lang, "poetry and refrains", kind, units)


def poetry_line(line, indentation=0, numbered=False):
    if numbered:
        line = re.sub(r"^\s+\d+\s+", " " * indentation, line)
    text = line.strip()
    if (len(line) - len(line.lstrip()) >= indentation and 5 <= len(text) <= 72
            and len(text.split()) >= 2 and not text.isupper() and not re.match(r"[\d\[*]", text)):
        return text
    return ""


def watts(lines):
    end = next(i for i, (_, line) in enumerate(lines) if line.strip() == "AN INDEX")
    stanza, hymn = [], []
    for label, lines in records(lines[:end], re.compile(r"Hymn (\d+:\d+)\..*")):
        groups = list(blocks(lines, str.strip))
        verse = [(f"L{g[0][0]}", re.sub(r"^\d+\s+", "", joined(g)))
                 for g in groups if re.match(r"^\s*\d+\s+\D", g[0][1])]
        if verse:
            stanza.extend((f"{label}/{loc}", line) for loc, line in verse)
            hymn.append((label, " ".join(line for _, line in verse)))
    return [Pool("PG13341", "en", "poetry and refrains", kind, units)
            for kind, units in (("numbered hymn stanza", stanza), ("whole hymn", hymn))]


def letter_units(lines, heading, salutation=None):
    output = []
    for label, chunk in records(lines, heading):
        if salutation:
            starts = [i for i, (_, line) in enumerate(chunk) if salutation.match(line)]
            if not starts:
                continue
            chunk = chunk[starts[0]:]
        output.append((label, joined(chunk)))
    return output


def finlex(path):
    """Use the archived table of contents' first subsection preview of each section."""
    for script in re.findall(r"<script>(.*?)</script>", path.read_text(), re.S):
        if script.startswith("self.__next_f.push(") and '\\"headings\\":[' in script:
            frame = json.loads(script[len("self.__next_f.push("):-1])[1]
            line = next(line for line in frame.splitlines() if '"documentToCs"' in line)
            headings = json.loads(line.split(":", 1)[1])[3]["children"][3]["documentToCs"]["fin"][3]["headings"]
            break
    else:
        raise ValueError(f"No Finlex section structure in {path}")

    def nodes(node):
        if not isinstance(node, dict):
            return
        yield node
        for child in node.get("children", []):
            if isinstance(child, dict):
                yield from nodes(child)

    units = []
    for chapter_index, chapter in enumerate(headings):
        for section_index, heading in enumerate(chapter.get("subHeadings", [])):
            number, content = heading.get("element") or {}, heading.get("nextElement") or {}
            label = "".join(n.get("text", "") for n in nodes(number))
            if "§" not in label:
                continue
            paragraphs = [n for n in nodes(content) if n.get("tagName") == "p"]
            if not paragraphs:
                continue
            text = " ".join("".join(n.get("text", "") for n in nodes(p)) for p in paragraphs)
            units.append((f'{heading.get("headingId", f"{chapter_index}.{section_index}")} {label}', text))
    assert len(units) >= 50, (path, len(units))
    return units


def bibles(sources):
    dra = public_asset("dra.zip", "https://ebible.org/Scriptures/engDRA_vpl.zip", sources)
    helfi = public_asset("helfi.tar.gz",
                         f"https://codeload.github.com/amikael/HELFI/tar.gz/{HELFI_REV}", sources)
    with ZipFile(dra) as archive:
        english = archive.read("engDRA_vpl.txt").decode("utf-8-sig").splitlines()
    with tarfile.open(helfi) as archive:
        directory = f"HELFI-{HELFI_REV}/Finnish1938/fi-FABC-2020m3/"
        names = sorted(n for n in archive.getnames() if n.startswith(directory) and re.fullmatch(r"\d{2}-.+\.txt", n[len(directory):]))
        assert len(names) == 66
        finnish = [line.replace("␣", " ") for name in names
                   for line in archive.extractfile(name).read().decode("utf-8-sig").splitlines()]
    for edition, lang, lines in (("Douay–Rheims 1899", "en", english),
                                 ("Finnish 1933/38 HELFI", "fi", finnish)):
        verses = {}
        for line in lines:
            match = re.fullmatch(r"\s*(\S+\s+\d+:\d+(?:[-–]\d+)?)\s+(.+?)\s*", line)
            if match and match[2].strip(" -—"):
                verses.setdefault(match[1], []).append(match[2])
        units = [(loc, " ".join(parts)) for loc, parts in verses.items()]
        assert len(units) > 28000, (edition, len(units))
        yield Pool(edition, lang, "scripture", "numbered verse", units)


def main_pools(sources):
    yield from bibles(sources)
    for number, lang in [(5186, "en"), (7000, "fi"), (7078, "fi"), (48751, "fi")]:
        lines = read_pg(number, sources)
        if number == 5186:
            lines = after(lines, lambda line: line == "RUNE I.")
        elif number == 7078:
            lines = after(lines, lambda line: line.strip() == "1. Kreivin sylissä istunut.")
        elif number == 48751:
            lines = after(lines, lambda line: line == "1. Loitsian perustussanoja.")
        indentation = {5186: 0, 7000: 2, 7078: 8, 48751: 8}[number]
        yield from poetry(number, lines, lang, lambda line: poetry_line(line, indentation, number == 48751))
    yield from watts(read_pg(13341, sources))

    for number, lang, pattern, salutation in (
        (3361, "en", r"LETTER ([IVXLCDM]+)\s*", r"^\s*(?:MY )?DEAR\b"),
        (45500, "fi", r" {4}(.{0,80}?(?:185[3-9]|1860)\.)\s*", None),
        (18, "en", r"No\. ([IVXLCDM]+)\.\s*", r"^To the People of the State of New York:"),
    ):
        lines = read_pg(number, sources)
        units = letter_units(lines, re.compile(pattern), re.compile(salutation, re.I) if salutation else None)
        yield Pool(f"PG{number}", lang, "letters and addresses", "whole address from salutation or after dateline", units)
        if salutation:
            stripped = []
            for loc, text in units:
                prefix, separator, rest = text.partition(":")
                stripped.append((loc, rest.strip() if separator and len(prefix) < 65 else text))
            yield Pool(f"PG{number}", lang, "letters and addresses", "address body after initial salutation", stripped)

    lines = read_pg(18269, sources)
    lines = after(lines, lambda line: line.strip() == "SECTION I")
    fragments = [(label, joined(rows)) for label, rows in records(lines, re.compile(r"(\d{1,3})\s*"))]
    yield Pool("PG18269", "en", "numbered entries", "numbered Pensées fragment", fragments)

    lines = read_pg(65851, sources)
    lines = after(lines, lambda line: line.strip() == "Aamu on iltaa wiisaampi.")
    proverbs = [(f"L{n}", line.strip()) for n, line in lines
                if line.startswith("    ") and re.search(r"[.!?]$", line.strip())
                and len(line.strip()) <= 120]
    yield Pool("PG65851", "fi", "numbered entries", "punctuation-terminated proverb lines", proverbs)

    for name, label, url in (
        ("fi1919", "Finlex 94-001/1919", "https://www.finlex.fi/fi/lainsaadanto/saadoskokoelma/1919/94-001"),
        ("fi1889", "Finlex 39-001/1889", "https://www.finlex.fi/fi/lainsaadanto/saadoskokoelma/1889/39-001"),
    ):
        path = public_asset(f"{name}.html", url, sources)
        yield Pool(label, "fi", "law", "first subsection preview by numbered section", finlex(path))

    path = public_asset("uslaw.html", "https://www.archives.gov/founding-docs/constitution-transcript", sources)
    section = BeautifulSoup(path.read_bytes(), "html.parser").select_one("#block-system-main")
    clauses = [p.get_text(" ", strip=True) for p in section.find_all("p")]
    start = next(i for i, p in enumerate(clauses) if p.startswith("We the People"))
    stop = next(i for i, p in enumerate(clauses) if p.lower().startswith("done in convention"))
    yield Pool("US Constitution, Archives", "en", "law", "body clause paragraph",
               [(f"P{i + 1}", clauses[i]) for i in range(start, stop)])

    prayer = []
    for part in PRAYER:
        name = part.replace("/", "_")
        path = public_asset(f"prayer_{name}.html", f"https://thefpec.org/prayer-book/{part}/", sources)
        prayer.extend((f"{part}/B{i}", body)
                      for i, body in enumerate(prayer_blocks(path.read_bytes()), 1))
    yield Pool("Book of Common Prayer 1662, FPEC", "en", "liturgy", "non-rubric prayer and lection blocks", prayer)


def heldout_pools(sources):
    for number, lang in ((19, "en"), (3152, "en"), (45985, "fi"), (49600, "fi")):
        lines = read_pg(number, sources)
        if number == 19:
            lines = after(lines, lambda line: line.strip().startswith("Should you ask me"))
        units = [(f"L{group[0][0]}", joined(group))
                 for group in blocks(lines, str.strip) if len(joined(group)) >= 45]
        yield Pool(f"PG{number}", lang, "practice", "ordinary blank-delimited source blocks", units)


def audit(pools):
    result = []
    for pool in pools:
        assert len(pool.units) >= 9, (pool.edition, pool.segmentation, len(pool.units))
        assert len({location for location, _ in pool.units}) == len(pool.units)
        result.append(dict(edition=pool.edition, language=pool.lang, source_type=pool.kind,
                           segmentation=pool.segmentation, unit_count=len(pool.units),
                           raw_units_sha256=digest(pool.units),
                           normalizations=[dict(mode=mode, sha256=signature,
                                                nonempty=sum(bool(word) for word in texts),
                                                at_least_25=sum(len(word) >= 25 for word in texts))
                                           for mode, texts, signature in normalized(pool)]))
    return result
