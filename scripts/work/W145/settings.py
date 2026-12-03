"""Public packet paths and deterministic experiment settings."""

from hashlib import sha256
from pathlib import Path
from random import Random
import sys

ROOT = Path(__file__).resolve().parents[3]
GENERATED = ROOT / "generated/work_W145"
RESULTS = ROOT / "results/work/W145"
ORDER = 83
WINDOWS = 4
LENGTH = 36
DISCLOSE = 28
CASES = 8

sys.path.append(str(ROOT / "scripts/work/W109"))
from common import digest, read_json, write_json  # W109 canonical artifact helpers


def rng_for(language, case, role, cohort="main"):
    tag = f"W145/{cohort}/{language}/{case}/{role}".encode()
    return Random(int.from_bytes(sha256(tag).digest()[:16], "big"))


def menu(packet):
    p = len(packet["chart"])
    used = sorted({glyph for window in packet["windows"] for glyph in window["glyphs"]})
    unseen = sorted(set(range(p)) - set(used))[:2]
    return [()] + [(glyph, missing) for glyph in used for missing in unseen]


def corrected_chart(chart, correction):
    chart = list(chart)
    if correction:
        left, right = correction
        chart[left], chart[right] = chart[right], chart[left]
    return chart


def chart_rows(windows, chart):
    return tuple(
        (chart[left], name, chart[right])
        for window in windows
        for left, name, right in zip(window["glyphs"], window["names"], window["glyphs"][1:])
    )
