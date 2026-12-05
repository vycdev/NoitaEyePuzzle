"""Extract the W423 public source blocks without opening the derived Eyes."""

import hashlib
import re
from html import unescape
from html.parser import HTMLParser
from json import loads
from pathlib import Path
from runpy import run_path


ROOT = Path(__file__).resolve().parents[3]
INPUT = ROOT / "generated/work_W423"
OUTPUT = ROOT / "results/work/W423"
PANEL_SIZES = {
    "east1": 297, "west1": 309, "east2": 354, "west2": 306, "east3": 411,
    "west3": 372, "east4": 357, "west4": 360, "east5": 342,
}
COMMIT = "1339bb57abf03f5ec88d58bdcc433aea6eac61e6"
SEQ_BLOB = "6d9c396c10540731e8aee2f4b7028843f0f33248"
LOG_BLOB = "c06aeaf92837c4a18567c8dac2e09667bb35ad1d"
TITLE = "【Noita探秘】彩蛋3-神秘眼睛密码（未破解前持续更新）"
NUMBERING = "中=0 上=1 右=2 下=3 左=4"
PATTERN = r"模式([1-9])\s+一共(\d+)(?:个数字)?"
COLUMN_START = "编码在线共享文档链接"
COLUMN_END = "破译分析"
EXAMPLE = r"以模式9举例，数字串可以重组分割为([0-4]{3})，([0-4]{3})，([0-4]{3})"
OMITTED = {61: (60, ((5, 14), (5, 13), (4, 14))),
           62: (21, ((4, 15), (4, 16), (5, 15)))}


def file_pin(path):
    payload = path.read_bytes()
    return {"bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest()}


class Paragraphs(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.paragraphs = []
        self.current = None

    def handle_starttag(self, tag, attrs):
        if tag == "p":
            assert self.current is None
            self.current = []
        elif tag == "br" and self.current is not None:
            self.current.append("\n")

    def handle_endtag(self, tag):
        if tag == "p" and self.current is not None:
            self.paragraphs.append("".join(self.current).strip())
            self.current = None

    def handle_data(self, data):
        if self.current is not None:
            self.current.append(data)


def from_html(html):
    assert TITLE in html and "2025年07月06日 09:42" in html
    content = html[html.index(NUMBERING):]
    parser = Paragraphs()
    parser.feed(content[content.index(COLUMN_START):content.index(COLUMN_END)])

    panels = {}
    rows = None
    for paragraph in parser.paragraphs:
        if not paragraph:
            continue
        heading = re.fullmatch(PATTERN, paragraph)
        if heading:
            pattern, size = map(int, heading.groups())
            assert pattern == len(panels) + 1
            rows = []
            panels[pattern] = (size, rows)
        elif rows is not None:
            assert re.fullmatch(r"[0-4]+", paragraph), paragraph
            rows.append(tuple(map(int, paragraph)))
    assert len(panels) == 9
    return panels


def scan_flat_markdown(markdown):
    assert TITLE in markdown and NUMBERING in markdown
    begin = markdown.index(COLUMN_START, markdown.index(NUMBERING))
    end = markdown.index("## " + COLUMN_END, begin)
    declared = list(re.finditer(r"(?m)^" + PATTERN + r"[ \t]*$", markdown[begin:end]))
    section = markdown[begin:end]
    panels = {}
    for index, label in enumerate(declared):
        if index + 1 < len(declared):
            stop = declared[index + 1].start()
        else:
            stop = section.index("![Image ", label.end())
        rows = []
        digits = []
        for glyph in section[label.end():stop]:
            if glyph in "01234":
                digits.append(ord(glyph) - ord("0"))
            elif glyph.isspace():
                if digits:
                    rows.append(tuple(digits))
                    digits = []
            else:
                raise ValueError(f"Unexpected character in numeric block: {glyph!r}")
        if digits:
            rows.append(tuple(digits))
        pattern, size = map(int, label.groups())
        assert pattern == len(panels) + 1
        panels[pattern] = (size, rows)
    assert len(panels) == 9
    return panels


def column():
    archive = (INPUT / "archived-bilibili.html").read_text(encoding="utf-8")
    primary = from_html(archive)
    for name in ("jina-read.txt", "jina-opus.txt"):
        markdown = (INPUT / name).read_text(encoding="utf-8")
        assert scan_flat_markdown(markdown) == primary, name
    match, = re.findall(EXAMPLE, archive.split("window.__INITIAL_STATE__", 1)[0])
    by_size = {size: name for name, size in PANEL_SIZES.items()}
    panels = {}
    for size, rows in primary.values():
        assert sum(map(len, rows)) == size
        assert len(rows) % 2 == 0
        assert all(len(row) == 39 for row in rows[:-2])
        assert all(0 < len(row) <= 39 for row in rows[-2:])
        name = by_size[size]
        assert name not in panels
        panels[name] = rows
    assert tuple(panels) == tuple(PANEL_SIZES)
    return panels, [int(digits, 5) for digits in match]


def matching_git_blob(path, expected):
    payload = path.read_bytes()
    header = f"blob {len(payload)}\0".encode("ascii")
    assert hashlib.sha1(header + payload).hexdigest() == expected
    return payload


def korean():
    tree = loads((INPUT / "korean-tree.json").read_bytes())
    assert tree["sha"] == COMMIT and tree["truncated"] is False
    blob = {node["path"]: node["sha"] for node in tree["tree"] if node["type"] == "blob"}
    assert blob["noita/RESEARCH.md"] == LOG_BLOB and blob["noita/data/seq.json"] == SEQ_BLOB
    log = matching_git_blob(INPUT / "korean.md", LOG_BLOB).decode("utf-8")
    section = log.split("\n## 1. 데이터 추출", 1)[1].split("\n## 2. ", 1)[0]
    assert "0=가운데, 1=위, 2=오른쪽, 3=아래, 4=왼쪽" in section
    assert "▽: 윗줄 g, g+1 + 아랫줄 g" in section
    assert "△: 아랫줄 g+1, g+2 + 윗줄 g+2" in section
    assert "(오아래, 왼아래, 위)" in section and "25a + 5b + c" in section
    assert "`data/seq.json`" in section
    size_line, = re.findall(r"(?m)^- 트라이그램 개수: (.*)$", section)
    sizes = {("east" if side == "e" else "west") + ordinal: int(size)
             for side, ordinal, size in re.findall(r"([ew])([1-5]) (\d+)", size_line)}
    assert sizes == {name: size // 3 for name, size in PANEL_SIZES.items()}
    prefix, = re.findall(r"east-1: `([\d ]+) …`", section)
    printed_prefix = list(map(int, prefix.split()))
    source = loads(matching_git_blob(INPUT / "seq.json", SEQ_BLOB))
    panels = {name.replace("-", ""): values for name, values in source.items()}
    assert set(panels) == set(PANEL_SIZES)
    for name, values in panels.items():
        assert len(values) == sizes[name] and all(type(value) is int and 0 <= value < 125
                                                 for value in values)
    assert panels["east1"][:len(printed_prefix)] == printed_prefix
    return panels, printed_prefix


def archived_quote():
    # Reuse W406's two-route check against the gatherer's exact archived line.
    helpers = run_path(str(ROOT / "scripts/work/W406/audit.py"))
    return helpers["read_quote"]()


def public_quote():
    html = (INPUT / "dcinside.html").read_text(encoding="utf-8")
    body = html.split('<div class="writing_view_box">', 1)[1]
    displayed, = re.findall(r"<b>(Rb%[^<]+)</b>", body)
    structured, = re.findall(r'(?m)^\s*"articleBody":(".*")\s*,?$', html)
    summary = unescape(unescape(loads(structured)))
    quoted, = re.findall(r"결과는\.\.(Rb%.*?)의미없는", summary)
    displayed = unescape(displayed).encode("ascii")
    assert displayed == quoted.encode("ascii")
    return displayed


def load_sources():
    digits, example = column()
    sequences, prefix = korean()
    quote = archived_quote()
    assert quote == public_quote()
    return digits, example, sequences, prefix, quote
