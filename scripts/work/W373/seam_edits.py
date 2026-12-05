"""Exhaustive one-edit stationary crib checks over native row-pair cuts."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import permutations
import json
import random
from time import perf_counter
from typing import Optional

from framing import PANELS, ROOT, load
from homophones import banks, encode_with_bank, place
from inscription import Placement, source
from primary import fill


OUT = ROOT / "results/work/W373/seam_edits.json"
BULK = ROOT / "generated/work_W373/seam_edit_plants.json"
NULL_SEED = 20261203379
PLANT_SEED = 20261203380
KINDS = ("none", "omit", "insert")
DRAWS = 999
MINIMUM = 5


@dataclass(frozen=True)
class Window:
    panel: str
    cut: int
    start: int
    stop: int
    emitted: tuple
    source_indices: tuple
    arcs: tuple
    forecasted: tuple
    separator: Optional[int]
    separator_blocked: bool

    @property
    def registered(self):
        return self.cut == 24 or 9 <= self.cut <= 48


def operations(lengths):
    yield "none", -1, -1
    for kind in KINDS[1:]:
        for side, length in enumerate(lengths):
            for i in range(0 if kind == "omit" else 1, length):
                yield kind, side, i


def layout(lengths, edit):
    kind, side, offset = edit
    widths = list(lengths)
    indices = list(range(sum(lengths)))
    physical_slot = None
    if kind != "none":
        physical_slot = offset + sum(lengths[:side])
        widths[side] += 1 if kind == "insert" else -1
        if kind == "omit":
            indices.pop(physical_slot)
            physical_slot = None
    return tuple(widths), tuple(indices), physical_slot


def window(body, panel, cut, lengths, edit):
    widths, indices, skipped = layout(lengths, edit)
    start, stop = cut - widths[0], cut + widths[1]
    if start < 0 or stop > len(body):
        return None
    tape = body[start:stop]
    separator = None
    if skipped is not None:
        separator = tape[skipped]
        tape = tape[:skipped] + tape[skipped + 1:]
    known = {}
    arcs = []
    forecasted = []
    for glyph, index in zip(tape, indices):
        if glyph in known:
            arcs.append((known[glyph], index))
            if known[glyph] < lengths[0] <= index:
                forecasted.append(glyph)
        else:
            known[glyph] = index
    return Window(panel, cut, start, stop, tape, indices, tuple(arcs), tuple(forecasted), separator, separator in known)


def index(bodies, breaks, units):
    indexed = {}
    for pair, lines in units.items():
        lengths = tuple(map(len, lines))
        indexed[pair] = {}
        for edit in operations(lengths):
            windows = [window(bodies[panel], panel, cut, lengths, edit)
                       for panel in PANELS for cut in (24,) + breaks[panel]]
            indexed[pair][edit] = tuple(w for w in windows if w is not None)
    return indexed


def projection(item, plain):
    return {glyph: plain[index] for glyph, index in zip(item.emitted, item.source_indices)}


def joint(origin, target, ca, cb, split):
    if origin.panel == target.panel or origin.separator != target.separator:
        return False
    if not all(ca.get(glyph, letter) == letter for glyph, letter in cb.items()):
        return False
    known = sum(glyph in ca for glyph, i in zip(target.emitted, target.source_indices) if i >= split)
    return known >= MINIMUM


def counts(indexed, units, detailed=False):
    totals = {kind: Counter(eligible=0, registered=0, compatible=0, registered_compatible=0,
                            qualified=0, registered_qualified=0, transfers=0, registered_transfers=0)
              for kind in KINDS}
    survivors = []
    for pair, charts in indexed.items():
        plain = units[pair][0] + units[pair][1]
        split = len(units[pair][0])
        for edit, windows in charts.items():
            counter = totals[edit[0]]
            counter["eligible"] += len(windows)
            counter["registered"] += sum(w.registered for w in windows)
            valid = []
            for w in windows:
                if w.separator_blocked or any(plain[i] != plain[j] for i, j in w.arcs):
                    continue
                counter["compatible"] += 1
                counter["registered_compatible"] += w.registered
                accepted = len(w.forecasted) >= MINIMUM
                if accepted:
                    valid.append((w, projection(w, plain)))
                    counter["qualified"] += 1
                    counter["registered_qualified"] += w.registered
                if detailed:
                    survivors.append({"pair": pair, "edit": edit, "window": vars(w), "qualified": accepted})
            for (p, pc), (q, qc) in permutations(valid, 2):
                if joint(p, q, pc, qc, split):
                    counter["transfers"] += 1
                    counter["registered_transfers"] += p.registered and q.registered
    report = {kind: dict(results) for kind, results in totals.items()}
    if detailed:
        report["accepted_windows"] = survivors
    return report


def modal_distance(tape, plain):
    frequencies = defaultdict(Counter)
    for glyph, unit in zip(tape, plain):
        frequencies[glyph][unit] += 1
    return len(tape) - sum(max(counts.values()) for counts in frequencies.values())


def distance_receipt(indexed, units):
    output = []
    for pair, edits in indexed.items():
        first, second = units[pair]
        split = len(first)
        for w in edits[("none", -1, -1)]:
            tape = w.emitted
            output.append(dict(pair=pair, panel=w.panel, cut=w.cut, registered=w.registered,
                               first=modal_distance(tape[:split], first), second=modal_distance(tape[split:], second),
                               joint=modal_distance(tape, first + second)))
    return output


def packet_layout(lines, edit, chart, separator, rng):
    kind, side, offset = edit
    spelled = list(lines[side])
    if kind == "omit":
        spelled.pop(offset)
    actual = list(lines)
    actual[side] = tuple(spelled)
    if kind == "insert":
        # The reserved label breaks the emission run, so two equal letters can
        # legitimately choose the same alias on either side of the separator.
        first, second = actual
        plain = first + second
        gap = offset + sum(len(line) for line in actual[:side])
        before = encode_with_bank((plain[:gap], ()), chart, rng)
        after = encode_with_bank((plain[gap:], ()), chart, rng)
        return before + (separator,) + after
    return encode_with_bank(actual, chart, rng)


def plant_trials(bodies, cuts, units):
    rng = random.Random(PLANT_SEED)
    alphabet = sorted({letter for lines in units.values() for line in lines for letter in line})
    reports = []
    packets = []
    for kind in KINDS[1:]:
        for trial in range(16):
            pair = "AB"[trial % 2]
            side = (trial // 2) % 2
            lines = units[pair]
            lengths = tuple(map(len, lines))
            split = lengths[0]
            offset = rng.randrange(0 if kind == "omit" else 1, lengths[side])
            other_offset = rng.randrange(0 if kind == "omit" else 1, lengths[1 - side])
            edit = kind, side, offset
            alternate = kind, 1 - side, other_offset
            widths, _, _ = layout(lengths, edit)
            options = [(panel, cut) for panel in PANELS for cut in cuts[panel]
                       if cut >= max(lengths[0], widths[0]) + 1 and cut + max(lengths[1], widths[1]) + 1 <= len(bodies[panel])]
            p, pcut = rng.choice(options)
            q = rng.choice([panel for panel in PANELS if panel != p])
            chart = banks(alphabet, 2, rng)
            used = {glyph for glyphs in chart.values() for glyph in glyphs}
            separator = rng.choice([glyph for glyph in range(83) if glyph not in used]) if kind == "insert" else None
            record = {"kind": kind, "pair": pair, "edit": edit, "alternate": alternate, "trial": trial,
                      "panels_cuts": ((p, pcut), (q, 24)), "separator": separator, "arms": {}}
            packet = {"chart": chart, "arms": {}}
            for arm, applied in (("planted", edit), ("other_side", alternate)):
                widths, _, _ = layout(lengths, applied)
                generated = {panel: tuple(fill(len(bodies[panel]), rng)) for panel in PANELS}
                decoded = []
                for panel, cut in ((p, pcut), (q, 24)):
                    tape = packet_layout(lines, applied, chart, separator, rng)
                    pos = Placement(panel, "plant", cut, cut - widths[0], cut + widths[1])
                    place(generated, pos, tape, rng)
                    decoded.append(window(generated[panel], panel, cut, lengths, edit))
                a, b = decoded
                plain = lines[0] + lines[1]
                valid = [not w.separator_blocked and all(plain[i] == plain[j] for i, j in w.arcs) for w in decoded]
                assert arm != "planted" or all(valid)
                crossed = [all(valid) and min(len(a.forecasted), len(b.forecasted)) >= MINIMUM
                           and joint(origin, target, projection(origin, plain), projection(target, plain), split)
                           for origin, target in ((a, b), (b, a))]
                record["arms"][arm] = {"local_compatible": valid, "directed": crossed,
                                       "local_forecasts": [len(a.forecasted), len(b.forecasted)]}
                packet["arms"][arm] = generated
            reports.append(record)
            packets.append(packet)
    return reports, packets


def reduced(report):
    return [[report[kind][metric] for metric in ("compatible", "qualified", "transfers")] for kind in KINDS]


def run():
    start = perf_counter()
    _, units, _ = source()
    units = units["letter"]
    tables, breaks = load()
    bodies = {panel: tuple(cell.value for cell in table[1:]) for panel, table in tables.items()}
    indexed = index(bodies, breaks, units)
    trials, packets = plant_trials(bodies, breaks, units)
    BULK.write_text(json.dumps(packets, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    observed = counts(indexed, units, True)
    distances = distance_receipt(indexed, units)
    rng = random.Random(NULL_SEED)
    draws = []
    for _ in range(DRAWS):
        changed = {}
        for pair in "AB":
            parts = list(map(list, units[pair]))
            for row in parts:
                rng.shuffle(row)
            changed[pair] = tuple(map(tuple, parts))
        draws.append(reduced(counts(indexed, changed)))
    null_hits = sum(any(row[2] for row in draw) for draw in draws)
    observed_hits = any(observed[kind]["transfers"] for kind in KINDS)
    info = {"observed": observed, "replacement_distances": distances, "plants": trials, "plant_seed": PLANT_SEED,
            "null": {"seed": NULL_SEED, "n": DRAWS, "draw_counts": draws, "any_transfer": null_hits,
                     "tail": [1 + (null_hits if observed_hits else DRAWS), DRAWS + 1]},
            "runtime_seconds": perf_counter() - start}
    OUT.write_text(json.dumps(info, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({"observed": {kind: observed[kind] for kind in KINDS}, "null_transfers": null_hits,
                      "runtime_seconds": info["runtime_seconds"]}))


if __name__ == "__main__":
    run()
