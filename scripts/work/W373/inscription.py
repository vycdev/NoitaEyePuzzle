"""Frozen placement menu and incremental partial-bijection checks."""

import importlib.util
import re
import sys
import unicodedata
from dataclasses import dataclass
from itertools import permutations

from framing import PANELS, ROOT


SOURCE = ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt"
LINES = {"A": (22388, 22389), "B": (22391, 22392)}
LITERALS = {
    "A": ("Keksi piirtämän kivessä,", "valeviivan kalliossa."),
    "B": ("kirjoitti kivehen kirjan", "miekalla tuliterällä,"),
}
MODES = ("letter", "word")
WORD = re.compile(r"[a-zåäö]+(?:['-][a-zåäö]+)*")


def load_metre():
    spec = importlib.util.spec_from_file_location("w328_metre", ROOT / "scripts/work/W328/metre.py")
    metre = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = metre
    spec.loader.exec_module(metre)
    return metre


def words(line):
    return tuple(WORD.findall(unicodedata.normalize("NFC", line.lower()).replace("’", "'")))


def letters(line, alphabet):
    return tuple(letter for letter in unicodedata.normalize("NFC", line.lower()) if letter in alphabet)


def source():
    metre = load_metre()
    lines = SOURCE.read_text(encoding="utf-8").splitlines()
    printed = {pair: tuple(lines[index - 1].strip() for index in indices) for pair, indices in LINES.items()}
    assert printed == LITERALS
    units = {"letter": {pair: tuple(letters(line, metre.ALPHABET) for line in two_lines)
                        for pair, two_lines in printed.items()},
             "word": {pair: tuple(words(line) for line in two_lines) for pair, two_lines in printed.items()}}
    scans = {pair: {parser: [metre.scan(words(line), parser) for line in two_lines]
                    for parser in metre.PARSERS} for pair, two_lines in printed.items()}
    return printed, units, scans


@dataclass(frozen=True)
class Placement:
    panel: str
    arm: str
    seam: int
    start: int
    stop: int

    @property
    def physical_id(self):
        return self.panel, self.seam, self.start, self.stop


def menu(bodies, breaks, lines):
    first, second = lines
    return tuple(Placement(panel, arm, seam, seam - len(first), seam + len(second))
                 for panel in PANELS
                 for arm, seams in (("native", tuple(s for s in breaks[panel] if 9 <= s <= 48)), ("cell24", (24,)))
                 for seam in seams if len(first) <= seam and seam + len(second) <= len(bodies[panel]))


def inspect(lines, cipher):
    first, second = lines
    plain = first + second
    split = len(first)
    assert len(cipher) == len(plain)
    forward, backward = {}, {}
    forecasts = tuple(split + index for index, unit in enumerate(second) if unit in first)
    reached = 0
    train_ok = False
    for index, (unit, glyph) in enumerate(zip(plain, cipher)):
        if index == split:
            train_ok = True
        known_glyph, known_unit = forward.get(unit), backward.get(glyph)
        conflicts = []
        if known_glyph is not None and known_glyph[0] != glyph:
            conflicts.append(known_glyph[1])
        if known_unit is not None and known_unit[0] != unit:
            conflicts.append(known_unit[1])
        if conflicts:
            return train_ok, forecasts, reached, (min(conflicts), index), {}
        forward.setdefault(unit, (glyph, index))
        backward.setdefault(glyph, (unit, index))
        reached += index >= split and unit in first
    chart = {unit: glyph for unit, (glyph, _) in forward.items()}
    assert len(chart) == len(set(chart.values()))
    assert tuple(chart[unit] for unit in plain) == cipher
    return True, forecasts, reached, None, chart


def evaluate(bodies, lines, placements, mode, record=False):
    minimum = 5 if mode == "letter" else 1
    cases = []
    compatible = []
    qualified = []
    eligible_by_arm = {"native": 0, "cell24": 0}
    for placement in placements:
        eligible_by_arm[placement.arm] += 1
        cipher = bodies[placement.panel][placement.start:placement.stop]
        train_ok, forecasts, reached, conflict, chart = inspect(lines, cipher)
        if conflict is None:
            compatible.append(placement)
            if reached >= minimum:
                qualified.append((placement, tuple(chart[unit] for unit in (lines[0] + lines[1]))))
        if record:
            row = dict(vars(placement), train_ok=train_ok, compatible=conflict is None,
                       qualifiers=reached >= minimum and conflict is None,
                       forecast_cells=[placement.start + pos for pos in forecasts],
                       forecast_units=sorted({(lines[0] + lines[1])[pos] for pos in forecasts}),
                       forecasts_before_first_conflict=reached)
            if conflict is not None:
                row["first_conflict"] = [
                    {"body": placement.start + pos, "raw": placement.start + pos + 1,
                     "source": (lines[0] + lines[1])[pos], "glyph": cipher[pos]} for pos in conflict]
            else:
                row["chart"] = chart
            cases.append(row)
    # Under a common bijection, a second encoding of the same complete ordered
    # pair must be identical. This also guarantees its local qualification.
    directions = [(p, q) for (p, tape), (q, target) in permutations(qualified, 2)
                  if p.panel != q.panel and tape == target]
    undirected = {tuple(sorted((p.physical_id, q.physical_id))) for p, q in directions}
    result = {"eligible": len(placements), "eligible_by_arm": eligible_by_arm,
              "unique_windows": len({p.physical_id for p in placements}),
              "compatible": len(compatible), "qualified": len(qualified),
              "directed_transfers": len(directions), "unique_transfers": len(undirected)}
    if record:
        result.update(cases=cases, transfers=[[vars(p), vars(q)] for p, q in directions])
    return result
