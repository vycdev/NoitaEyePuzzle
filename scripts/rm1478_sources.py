"""Extract the allowlisted game and reference text without executing game code."""
from collections import Counter
import csv
from hashlib import sha256
from html.parser import HTMLParser
from html import unescape
from io import StringIO
import json
from pathlib import Path
import re
import struct
import xml.etree.ElementTree as ET

from historical_wak_source import read_index
from rm1478_core import ROOT, OUT, WORK, read, write, pin, words

GAME = Path.home() / "noita_game"
CAT = "results/runeart_1433_20261118"
LETTER = "generated/os1341/candidates/seeker_comment_verbatim.txt"
REFS = {
    "kalevala_english_pg5186.txt": ("kalevala", "en"),
    "kalevala_finnish_pg7000.txt": ("kalevala", "fi"),
    "newton_ms28_english_tablet.txt": ("tablet", "en"),
    "newton_ms28_latin_tablet.txt": ("tablet", "la"),
    "newton_ms28_latin_commentarium.txt": ("tablet", "la"),
}
HIST_CSV = ("results/historical_runtime_translations_20261016/generated/"
            "payload-2326595580679356504-retry3/data/translations/common_new.csv")
HIST_META = "results/historical_runtime_translations_20261016/LOCAL_DOWNLOAD_RECEIPT_RETRY3.json"
TEXT = {".txt", ".csv", ".xml", ".lua", ".json", ".html", ".md", ".ini", ".cfg",
        ".frag", ".vert", ".bat"}
BOUNDARY = re.compile(r"(?<=[.!?…！？。])(?:[\s\"”’»）)]+|(?=[^\x00-\x7f]))")
QUOTED = re.compile(r"""--\[(=*)\[(.*?)\]\1\]|\[(=*)\[(.*?)\]\3\]|--([^\n]*)|"((?:[^"\\]|\\.)*)"|'((?:[^'\\]|\\.)*)'""", re.S)
RICK = re.compile(r"never\s+gonna\s+(?:give\s+you\s+up|let\s+you\s+down)", re.I)


def split_units(body):
    for number, line in enumerate(body.replace(r"\n", "\n").splitlines(), 1):
        for part, fragment in enumerate(BOUNDARY.split(line), 1):
            tokens = words(fragment)
            if tokens:
                yield number, part, fragment.strip(), tokens


def decode(raw):
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        return raw.decode("utf-16")
    if b"\0" in raw:
        raise UnicodeError("NUL-bearing non-text member")
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("cp1252")


class Article(HTMLParser):
    """Visible article text separated at paragraph, table-cell and line breaks."""
    VOID = set("area base br col embed hr img input link meta param source track wbr".split())
    SKIP = set("aside script style sup nav".split())
    BLOCK = set("h2 h3 h4 p div li br tr td th blockquote dd dt".split())

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.parts = []
        self.started = False
        self.article = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        root = tag == "div" and "mw-parser-output" in attrs.get("class", "").split()
        if root:
            self.started = True
        if not self.started:
            return
        inherited = self.stack[-1][1] if self.stack else False
        suppress = bool(inherited or tag in self.SKIP or "navbox" in attrs.get("class", "")
                        or attrs.get("id") == "toc")
        if tag not in self.VOID:
            self.stack.append((tag, suppress, root))
        if not suppress and tag in self.BLOCK:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                _, suppressed, root = self.stack[i]
                del self.stack[i:]
                if tag in self.BLOCK and not suppressed:
                    self.parts.append("\n")
                if root:
                    self.started = False
                    self.article = True
                break

    def handle_data(self, data):
        if self.started and self.stack and not self.stack[-1][1]:
            self.parts.append(data.replace("\n", " "))


def save_raw(relative, raw):
    path = WORK / "sources" / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)


def csv_values(body):
    reader = csv.reader(StringIO(body, newline=""))
    rows = list(reader)
    if not rows:
        return
    # Locale headers belong to translation files, other game CSVs have cells.
    first = [cell.strip().lower() for cell in rows[0]]
    localized = any(x in first for x in ("en", "english"))
    for i, row in enumerate(rows[1:] if localized else rows, 2 if localized else 1):
        for j, cell in enumerate(row):
            if localized and j == 0:
                continue
            language = first[j] if localized and j < len(first) else "und"
            yield f"row{i}:col{j}", language or "und", cell


def game_values(name, body):
    suffix = Path(name).suffix.lower()
    if suffix == ".csv":
        yield from csv_values(body)
    elif suffix == ".xml":
        try:
            root = ET.fromstring(body)
        except ET.ParseError:
            # Several editable game files have multiple roots or template syntax.
            for i, match in enumerate(re.finditer(r"""=\s*["']([^"']+)["']|>([^<]+)<""", body)):
                yield f"field{i}", "und", unescape(match.group(1) or match.group(2))
        else:
            for i, node in enumerate(root.iter()):
                for key, value in node.attrib.items():
                    yield f"node{i}:{key}", "und", value
                if node.text:
                    yield f"node{i}:text", "und", node.text
                if node.tail:
                    yield f"node{i}:tail", "und", node.tail
    elif suffix == ".lua":
        for match in QUOTED.finditer(body):
            value = next((match[g] for g in (2, 4, 5, 6, 7) if match[g] is not None), "")
            yield f"string@{match.start()}", "und", value
    else:
        yield "body", "und", body


class Corpus:
    def __init__(self):
        self.docs = []
        self.aliases = {}
        self.files = []
        self.rick_mentions = []

    def add(self, family, source, locator, lang, body):
        if RICK.search(body):
            self.rick_mentions.append([source, locator])
        data = list(split_units(body))
        if not data:
            return
        alias_key = family, source.partition(":")[2] if source.startswith(("current:", "oct2020:")) else source, locator, lang, sha256(body.encode()).digest()
        if alias_key in self.aliases:
            self.docs[self.aliases[alias_key]]["aliases"].append(source)
            return
        self.aliases[alias_key] = len(self.docs)
        self.docs.append(dict(family=family, source=source, locator=locator, language=lang,
                              aliases=[], units=data))

    def game(self):
        builds = {}
        for build in ("current", "oct2020"):
            path = GAME / build / "data/data.wak"
            count_text = Counter()
            translations, skipped = [], []
            with path.open("rb") as stream:
                _, count, _, _ = struct.unpack("<4I", stream.read(16))
                stream.seek(0)
                index_bytes, index = read_index(stream, path.stat().st_size, count)
                for name, entry in sorted(index.items()):
                    suffix = Path(name).suffix.lower()
                    if "translations/" in name.lower():
                        translations.append(name)
                    if suffix not in TEXT and not (not suffix and entry["bytes"] <= 2_000_000):
                        continue
                    stream.seek(entry["offset"])
                    raw = stream.read(entry["bytes"])
                    try:
                        body = decode(raw)
                    except UnicodeError:
                        skipped.append(name)
                        continue
                    if not suffix and not all(c.isprintable() or c.isspace() for c in body):
                        skipped.append(name)
                        continue
                    count_text[suffix or "(none)"] += 1
                    save_raw(Path(build) / name, raw)
                    family = ("game_translations" if "translations/" in name.lower() else
                              "game_text" if suffix in {".txt", ""} else "game_structured")
                    for locator, lang, content in game_values(name, body):
                        self.add(family, f"{build}:{name}", locator, lang, content)
            loose = GAME / build / "data/translations"
            loose_paths = sorted(p for p in loose.glob("*") if p.is_file() and p.suffix.lower() in TEXT)
            if build == "oct2020" and not any(p.name == "common_new.csv" for p in loose_paths):
                expected = read(HIST_META)["files"][0]
                for clone in sorted(ROOT.parent.glob("NoitaEyePuzzle*")):
                    path = clone / HIST_CSV
                    if path.is_file() and pin(path)["sha256"] == expected["sha256"]:
                        loose_paths.append(path)
                        break
            for path in loose_paths:
                raw = path.read_bytes()
                save_raw(Path(build) / "loose" / path.name, raw)
                for locator, lang, body in game_values(path.name, decode(raw)):
                    self.add("game_translations", f"{build}:loose/{path.name}", locator, lang, body)
            builds[build] = dict(archive=pin(GAME / build / "data/data.wak"), entries=count,
                                 index_bytes=index_bytes, text_members=count_text,
                                 undecoded_members=skipped, translation_members=translations,
                                 loose_translation_files=[pin(p) for p in loose_paths])
        return builds

    def reference(self):
        for name, (family, lang) in REFS.items():
            path = ROOT / "data/reference_texts" / name
            raw = path.read_bytes()
            save_raw(Path("reference") / name, raw)
            self.files.append(pin(path))
            body = decode(raw)
            if family == "kalevala":
                start = re.search(r"(?im)^\*\*\*\s*START OF .*?\*\*\*\s*$", body)
                end = re.search(r"(?im)^\*\*\*\s*END OF .*?\*\*\*\s*$", body)
                assert start and end and start.end() < end.start()
                body = body[start.end():end.start()]
            self.add(family, name, "body", lang, body)
        path = ROOT / "data/raw/emerald_tablet_wiki.html"
        raw = path.read_bytes()
        save_raw(Path("reference") / path.name, raw)
        self.files.append(pin(path))
        article = Article()
        article.feed(decode(raw))
        assert article.article
        self.add("tablet", path.name, "article", "en", "".join(article.parts))
        # HTML text is the article, not executable markup or navigation.

    def inscriptions(self):
        meta = read(f"{CAT}/INSCRIPTIONS.json")
        full = Path(meta["complete_reads"]["path"])
        assert pin(full)["sha256"] == meta["complete_reads"]["sha256"]
        self.files.extend([pin(f"{CAT}/INSCRIPTIONS.json"), pin(full)])
        save_raw(Path("reference/INSCRIPTIONS_FULL.json"), (ROOT / full).read_bytes())
        rows = read(full)
        assert len(rows) == meta["catalogue_entries"] == len(meta["rows"])
        for row in rows:
            readings = [("text", row["language"]), ("wiki_text", row["language"]),
                         ("wiki_english", "en")]
            seen = set()
            for field, lang in readings:
                text = row.get(field)
                if not isinstance(text, str) or (lang, text) in seen:
                    continue
                seen.add((lang, text))
                self.add("inscriptions", row["id"], field, lang, text)
            for placement in row.get("placements", []):
                text = placement.get("raw_rune_read")
                if isinstance(text, str) and (row["language"], text) not in seen:
                    seen.add((row["language"], text))
                    build = placement["build"]
                    self.add("inscriptions", row["id"], f"raster:{build}", row["language"], text)

    def letter(self):
        manifest = read("results/outside_1341_20261116/candidate_manifest.json")
        expected = "f370ddaed1541f64d4c74f2d934b46091fb1d7acc3716375b94aee72d82467a4"
        assert expected in json.dumps(manifest)
        for path in [ROOT / LETTER, *(clone / LETTER for clone in sorted(ROOT.parent.glob("NoitaEyePuzzle*")))]:
            if path.is_file() and pin(path)["sha256"] == expected:
                raw = path.read_bytes()
                save_raw(Path("reference/release_letter.txt"), raw)
                self.add("release", "seeker_comment_verbatim.txt", "body", "en", decode(raw))
                self.files.append(pin(path))
                return "verified"
        return "missing"


def collect():
    corpus = Corpus()
    builds = corpus.game()
    corpus.reference()
    corpus.inscriptions()
    letter = corpus.letter()
    with (WORK / "corpus.jsonl").open("w", encoding="utf-8") as stream:
        for doc in corpus.docs:
            stream.write(json.dumps(doc, ensure_ascii=False, sort_keys=True) + "\n")
    counts = Counter(row["family"] for row in corpus.docs)
    write(OUT / "SOURCES.json", dict(builds=builds, references=corpus.files, release_letter=letter,
          rick_line_matching_locations=corpus.rick_mentions, families=counts,
          source_units=sum(len(doc["units"]) for doc in corpus.docs),
          exact_cross_build_aliases=sum(len(doc["aliases"]) for doc in corpus.docs),
          controls_scope="Exact expected loose localization tables unavailable unless listed above. Structured fields are corpus entries but reported separately.",
          corpus=pin(WORK / "corpus.jsonl")))
    return corpus.docs
