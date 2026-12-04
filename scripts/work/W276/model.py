"""Matched Finnish plants and clock-free controls for W276."""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W223"))

from comb import transplant
from histogram import erase_clock
from networks import graph_layouts
from panel import COPY_LAG, LABELS, LENGTHS, WIDTH, WINDOW_CAP
from panel import encode, non_double, seeded

BOOK = ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt"
RESULTS = ROOT / "results/work/W276"
BULK = ROOT / "generated/work_W276"
LEGACY = ROOT / "results/work/W223/four_calibration.json"
LETTERS = "abcdefghijklmnopqrstuvwxyzäö"
PERIOD = COPY_LAG
HALF = PERIOD // 2
DOSES = (0, 1, 2, 4, 8)
ARMS = ("independent", "cycle")
KINDS = tuple(f"dose{dose}" for dose in DOSES) + ("histogram", "stationary")
CALIBRATION = "W276|primary|cal"
HOLDOUT = "W276|primary|hold"


class Capped(RuntimeError):
    """A fixed proposal budget was exhausted."""


def source_runes():
    book = BOOK.read_text(encoding="utf-8").split("*** END OF", 1)[0].lower()
    sections = re.split(r"^ {2,4}[a-zäö]+ runo$", book, flags=re.MULTILINE)[1:]
    runes = []
    for section in sections:
        letters = re.sub("[^a-zäö]", "", section)
        letters = re.sub(r"(.)\1+", r"\1", letters)
        runes.append(tuple(LETTERS.index(letter) for letter in letters))
    assert len(runes) == 50 and min(map(len, runes)) >= 3 * max(LENGTHS)
    return runes


def region(namespace, index):
    if namespace == CALIBRATION:
        return range(1, 17), "whole"
    return (range(17, 34) if index % 24 < 12 else range(34, 51)), "first_two_thirds"


def chart_rows(shifts, labels=LABELS):
    return [tuple((rank + shift) % labels for rank in range(labels)) for shift in shifts]


def true_period(shifts):
    return next(
        step for step in range(1, len(shifts) + 1)
        if all(value == shifts[(phase + step) % len(shifts)]
               for phase, value in enumerate(shifts))
    )


def schedules(namespace, index, doses=DOSES):
    chart_rng = seeded(namespace, index, "chart")
    base = [chart_rng.randrange(LABELS) for _ in range(HALF)]
    phases = chart_rng.sample(range(HALF), HALF)
    delta = chart_rng.randrange(1, LABELS)
    shifts = {
        f"dose{dose}": base + [
            (shift + delta) % LABELS if phase in phases[:dose] else shift
            for phase, shift in enumerate(base)
        ]
        for dose in doses
    }
    shifts["stationary"] = [seeded(namespace, index, "stationary").randrange(LABELS)]
    return shifts, phases, delta


def draw_windows(runes, namespace, index, charts, rune_pool, portion):
    rune_ids = seeded(namespace, index, "runes").sample(rune_pool, len(LENGTHS))
    texts, windows = [], []
    for body, (rune_id, length) in enumerate(zip(rune_ids, LENGTHS)):
        rune = runes[rune_id - 1]
        boundary = 2 * len(rune) // 3
        begin = boundary if portion == "last_third" else 0
        end = boundary if portion == "first_two_thirds" else len(rune)
        rng = seeded(namespace, index, "windows", body)
        for attempt in range(1, WINDOW_CAP + 1):
            start = rng.randrange(begin, end - length + 1)
            source = rune[start:start + length]
            if all(non_double(encode(source, chart)) for chart in charts.values()):
                texts.append(source)
                windows.append((rune_id, start, attempt))
                break
        else:
            raise Capped(f"window cap for {namespace} case {index}, body {body}")
    return texts, windows


def draw_cycle(namespace, index, independent, charts):
    rng = seeded(namespace, index, "layout")
    for attempt in range(1, WINDOW_CAP + 1):
        order = rng.sample(range(len(LENGTHS)), len(LENGTHS))
        start = rng.randrange(min(LENGTHS) - COPY_LAG - WIDTH + 1)
        edges = graph_layouts(order, start)["cycle_8"]
        copied = {
            kind: transplant(packet, charts.get(kind), edges)
            for kind, packet in independent.items()
        }
        if all(packet is not None for packet in copied.values()):
            return copied, order, start, attempt
    raise Capped(f"cycle cap for {namespace} case {index}")


def copy_sources(sources, order, start):
    copied = [list(body) for body in sources]
    for donor, receiver, _ in graph_layouts(order, start)["cycle_8"]:
        target = start + COPY_LAG
        copied[receiver][target:target + WIDTH] = sources[donor][start:start + WIDTH]
    return copied


def make_case(runes, namespace, index, source_region=None, doses=DOSES):
    if source_region is None:
        source_region = region(namespace, index)
    shifts, phases, delta = schedules(namespace, index, doses)
    charts = {kind: chart_rows(rows) for kind, rows in shifts.items()}
    sources, windows = draw_windows(runes, namespace, index, charts, *source_region)
    independent = {
        kind: [encode(source, chart) for source in sources]
        for kind, chart in charts.items()
    }
    fold = independent["dose0"]
    try:
        erased = erase_clock({"clean": fold, "index": index, "period": HALF, "copies": []}, namespace)
    except RuntimeError as error:
        raise Capped(str(error)) from error
    independent["histogram"] = erased["clean"]
    cycle, order, start, attempt = draw_cycle(namespace, index, independent, charts)
    copied_sources = copy_sources(sources, order, start)
    assert all(list(map(tuple, cycle[kind])) == [encode(source, chart) for source in copied_sources]
               for kind, chart in charts.items())
    return {
        "index": index,
        "windows": windows,
        "source_portion": source_region[1],
        "shifts": shifts,
        "phase_order": phases,
        "delta": delta,
        "fundamentals": {kind: true_period(rows) for kind, rows in shifts.items()},
        "histogram_attempts": erased["attempts"],
        "order": order,
        "start": start,
        "layout_attempts": attempt,
        "packets": {
            kind: {"independent": packet, "cycle": cycle[kind]}
            for kind, packet in independent.items()
        },
    }, {"independent": sources, "cycle": copied_sources}
