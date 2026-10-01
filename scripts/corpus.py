"""Lossless corpus decoding and physical honeycomb trigram extraction."""
from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAMES = ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"]


def extract_decompilation() -> str:
    class PreParser(HTMLParser):
        def __init__(self):
            super().__init__()
            self.blocks = []
            self.active = False

        def handle_starttag(self, tag, attrs):
            if tag == "pre":
                self.active = True
                self.blocks.append([])

        def handle_endtag(self, tag):
            if tag == "pre":
                self.active = False

        def handle_data(self, text):
            if self.active:
                self.blocks[-1].append(text)

    parser = PreParser()
    parser.feed((ROOT / "data" / "raw" / "ninji_render_function.html").read_text("utf-8"))
    code = "".join(parser.blocks[-1])
    if "void __fastcall select_weird_eyes" not in code:
        raise ValueError("decompiled source block not located")
    return code


def parse_constants(text: str) -> list[list[tuple[int, int]]]:
    groups: list[list[tuple[int, int]]] = [[]]
    for line in text.splitlines():
        if "$num++;" in line:
            groups.append([])
        match = re.search(r"\$message\[\$num\]\[\]\s*=\s*\[\s*(0x[0-9a-f]+),\s*(0x[0-9a-f]+)\s*\]", line, re.I)
        if match:
            groups[-1].append(tuple(int(x, 16) for x in match.groups()))
    if len(groups) != 9 or not all(groups):
        raise ValueError("expected nine nonempty constant groups")
    return groups


def decode_engine(text: str) -> dict[str, str]:
    """Parse constants, never execute PHP. Python integers avoid precision loss."""
    groups = parse_constants(text)
    decoded = {}
    for name, pairs in zip(NAMES, groups):
        output = []
        for lo, hi in reversed(pairs):
            n = lo + (hi << 32)
            if n % 7 != 0:
                raise ValueError("base-7 chunk's discarded low digit is not zero")
            n //= 7
            while True:  # matches the PHP do-while, including n == 0
                output.append(n % 7 - 1)
                n //= 7
                if n == 0:
                    break
        output.reverse()
        if any(x not in range(6) for x in output):
            raise ValueError("unexpected invisible/padding glyph in these constants")
        decoded[name] = "".join(map(str, output))
    return decoded


def triangles(rows: list[list[int]]) -> list[dict]:
    """Read paired rows: up=(upper left, upper right, lower); down=(lower right, lower left, upper)."""
    result = []
    used = set()
    if len(rows) % 2:
        raise ValueError("unpaired physical row")
    for row in range(0, len(rows), 2):
        top, bottom = rows[row:row + 2]
        for col in range(0, len(top), 3):
            candidates = [("up", [(row, col), (row, col + 1), (row + 1, col)]),
                          ("down", [(row + 1, col + 2), (row + 1, col + 1), (row, col + 2)])]
            for direction, coords in candidates:
                valid = [(r, c) for r, c in coords if c < len(rows[r])]
                if not valid:
                    continue
                if len(valid) != 3:
                    raise ValueError(f"incomplete triangle at {row},{col},{direction}")
                if any(coord in used for coord in coords):
                    raise ValueError("overlapping triangles")
                used.update(coords)
                digits = [rows[r][c] for r, c in coords]
                result.append({"index": len(result), "row_pair": row // 2,
                               "type": direction, "coordinates": [list(c) for c in coords],
                               "digits": digits, "value": 25 * digits[0] + 5 * digits[1] + digits[2]})
    if used != {(r, c) for r, line in enumerate(rows) for c in range(len(line))}:
        raise ValueError("some physical eyes were dropped")
    return result


def load() -> dict[str, dict]:
    return json.loads((ROOT / "data" / "derived" / "messages.json").read_text("utf-8"))["messages"]


def normalize() -> dict:
    raw = ROOT / "data" / "raw"
    manifest = json.loads((raw / "manifest.json").read_text("utf-8"))
    for source in manifest["sources"]:
        if "sha256" in source:
            digest = hashlib.sha256((raw / source["file"]).read_bytes()).hexdigest()
            if digest != source["sha256"]:
                raise ValueError(f"raw source changed: {source['file']}")
    rendered = json.loads((raw / "ngraham_eyes.json").read_text("utf-8"))["messages"]
    constant_text = (raw / "xkeeper_noita_eyes.php").read_text("utf-8")
    engine = decode_engine(constant_text)
    constant_pairs = [p for group in parse_constants(constant_text) for p in group]
    code = extract_decompilation()
    c_lows = [int(x, 16) for x in re.findall(r"local_50\._0_4_ = (0x[0-9a-f]+);", code)]
    c_explicit_pairs = [tuple(int(x, 16) for x in p) for p in re.findall(
        r"local_50\._0_4_ = (0x[0-9a-f]+);\s*local_50\._4_4_ = (0x[0-9a-f]+);", code)]
    assert Counter(c_lows) == Counter(p[0] for p in constant_pairs), "C constant low words differ"
    assert Counter(c_explicit_pairs) == Counter(p for p in constant_pairs if p[1]), "C explicit high/low words differ"
    if rendered != engine:
        raise ValueError("engine constants and orientation transcription disagree")
    with (raw / "ngraham_trigrams.csv").open(encoding="utf-8-sig", newline="") as handle:
        csv_rows = list(csv.reader(handle))[1:]
    csv_values = {NAMES[int(row[0])]: [int(x) for x in row[2:] if x] for row in csv_rows}
    # A third text rendering is cross-checked, without assuming source independence.
    intro = (raw / "eye_messages_intro.txt").read_text("utf-8-sig")
    intro_digits = re.findall(r"(?m)^([0-5]{10,})\s*$", intro)
    assert "".join(intro_digits) == "".join(rendered[name] for name in NAMES), "intro transcription differs"
    messages = {}
    for engine_id, name in enumerate(NAMES):
        stream = rendered[name]
        if not stream.endswith("5"):
            raise ValueError("missing final row delimiter")
        rows = [[int(x) for x in s] for s in stream[:-1].split("5")]
        tri = triangles(rows)
        values = [t["value"] for t in tri]
        if values != csv_values[name]:
            raise ValueError(f"physical reading and numeric CSV disagree: {name}")
        messages[name] = {"engine_id": engine_id, "side": "east" if name.startswith("east") else "west",
                          "ordinal": int(name[-1]), "rendered_stream": stream, "rows": rows,
                          "glyphs": [{"row": r, "col": c, "x2": 2 * c + r % 2, "orientation": v}
                                     for r, line in enumerate(rows) for c, v in enumerate(line)],
                          "trigrams": tri, "values": values}
    out = ROOT / "data" / "derived"
    out.mkdir(parents=True, exist_ok=True)
    (out / "ninji_render_function.c").write_text(code, "utf-8", newline="\n")
    payload = {"orientation_labels": ["center", "up", "right", "down", "left"],
               "row_delimiter": 5, "coordinate_convention": "row/col zero-based; x2=2*col+(row%2), relative geometry only",
               "crosschecks": ["game-constant decode == JSON orientations", "physical trigrams == CSV", "intro digit strings == JSON",
                               "published C low words and explicit word pairs match PHP constants as multisets"],
               "messages": messages}
    (out / "messages.json").write_text(json.dumps(payload, indent=2) + "\n", "utf-8", newline="\n")
    with (out / "trigrams.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["message", "index", "row_pair", "type", "digits_base5", "value"])
        for name, message in messages.items():
            for t in message["trigrams"]:
                writer.writerow([name, t["index"], t["row_pair"], t["type"], "".join(map(str, t["digits"])), t["value"]])
    audit = {"messages": {n: {"eyes": sum(map(len, m["rows"])), "row_lengths": list(map(len, m["rows"])),
                               "trigrams": len(m["values"])} for n, m in messages.items()},
             "total_trigrams": sum(len(m["values"]) for m in messages.values()),
             "crosschecks_passed": payload["crosschecks"]}
    (out / "source_audit.json").write_text(json.dumps(audit, indent=2) + "\n", "utf-8", newline="\n")
    return audit


if __name__ == "__main__":
    audit = normalize()
    print(json.dumps({"total_trigrams": audit["total_trigrams"], "message_lengths": {n: m["trigrams"] for n, m in audit["messages"].items()}, "crosschecks": audit["crosschecks_passed"]}, indent=2))
