"""Primary and independent readings of native row-local triplets."""

import hashlib
import json
import sys
from itertools import groupby
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W203"))

from replay import physical_eyes
from screen import NAMES

GEN = ROOT / "generated/work_W359"
RESULTS = ROOT / "results/work/W359"
DERIVED = ROOT / "data/derived"
LABELS = tuple(range(83))
ANCHOR = 64
TRIM = 25  # Raw positions 0..24 contain the external marker and 24 body cells.
PHASES = range(3)


def save(path, payload):
    path.write_text(json.dumps(payload, separators=(",", ":"), sort_keys=True) + "\n")


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def ledger():
    messages = read(DERIVED / "messages.json")["messages"]
    return tuple(
        tuple(tuple(t["value"] for t in group)
              for _, group in groupby(messages[name]["trigrams"], key=lambda t: t["row_pair"]))
        for name in NAMES
    )


def native_layout():
    """Keep control construction dependent on geometry, with no glyph-value access."""
    messages = read(DERIVED / "messages.json")["messages"]
    return tuple(
        tuple((len(top) + len(bottom)) // 3
              for top, bottom in zip(messages[name]["rows"][::2], messages[name]["rows"][1::2], strict=True))
        for name in NAMES
    )


def from_physical():
    """Rebuild every physical vertex and check the CSV, then cut by row lengths."""
    _, checked = physical_eyes()
    panels = []
    for words, widths in zip(checked, native_layout(), strict=True):
        cursor = 0
        rows = []
        for row, width in enumerate(widths):
            part = words[cursor:cursor + width]
            assert len(part) == width and all(word["row_pair"] == row for word in part)
            rows.append(tuple(word["value"] for word in part))
            cursor += width
        assert cursor == len(words)
        panels.append(tuple(rows))
    return tuple(panels)


def indexed(packet, phase, trim=TRIM):
    """Triplet starts are raw indices. Keep empty rows for exposure accounting."""
    panels = []
    for panel in packet:
        rows = []
        origin = 0
        for row in panel:
            rows.append(tuple((origin + offset, tuple(row[offset:offset + 3]))
                              for offset in range(phase, len(row) - 2, 3) if origin + offset >= trim))
            origin += len(row)
        panels.append(tuple(rows))
    return tuple(panels)


def indexed_scan(packet, phase, trim=TRIM):
    """Find complete runs by scanning individual physical cells once."""
    panels = []
    for panel in packet:
        row_tapes = []
        raw = 0
        for row in panel:
            triples = []
            pending = []
            for col, glyph in enumerate(row):
                if col >= phase:
                    pending.append(glyph)
                    if len(pending) == 3:
                        if raw - 2 >= trim:
                            triples.append((raw - 2, tuple(pending)))
                        pending.clear()
                raw += 1
            row_tapes.append(tuple(triples))
        panels.append(tuple(row_tapes))
    return tuple(panels)


def uninterrupted(index, arm):
    if arm == "free":
        return {f"{panel}:{row}": tape for panel, rows in enumerate(index)
                for row, tape in enumerate(rows) if tape}
    if arm == "carry":
        return {str(panel): merged for panel, rows in enumerate(index)
                if (merged := tuple(item for row in rows for item in row))}
    raise ValueError(f"unknown carry convention {arm}")


def exposure(packet, index):
    return [
        {"panel": name, "raw_row_widths": list(map(len, panel)),
         "scored_raw_starts": [[start for start, _ in row] for row in rows]}
        for name, panel, rows in zip(NAMES, packet, index, strict=True)
    ]
