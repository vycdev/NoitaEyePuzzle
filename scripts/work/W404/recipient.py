"""Test a common anonymous recipient slot inside the two note-verbale cues."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import product
import json
from random import Random
from string import ascii_uppercase
from time import perf_counter

import replay
import screen


PREFIX = "PRESENTSITSCOMPLIMENTSTO"
OPEN = "ASSURING"
SUFFIX = "OFITSHIGHESTCONSIDERATION"
HEAD_N = len(PREFIX)
OPEN_N = len(OPEN)
SUFFIX_N = len(SUFFIX)
LAST_N = len("CONSIDERATION")
LENGTHS = range(6, 19)


@dataclass(frozen=True)
class Placement:
    panel: int
    anchor: int
    length: int
    head: int
    tail: int
    end: int

    @property
    def head_end(self):
        return self.head + HEAD_N + self.length

    @property
    def suffix(self):
        return self.end - SUFFIX_N


def build_menu(packet):
    menu = []
    for i, panel in enumerate(packet):
        for anchor in range(4):
            head = (2, panel.pair_starts[1])[anchor // 2]
            end = (len(panel.glyphs), panel.pair_starts[-1])[anchor % 2]
            for length in LENGTHS:
                tail = end - SUFFIX_N - length - OPEN_N
                if head + HEAD_N + length <= tail:
                    menu.append(Placement(i, anchor, length, head, tail, end))
    for i, panel in enumerate(packet):
        for h, stop in product((False, True), repeat=2):
            head, end = (panel.pair_starts[1] if h else 2), (panel.pair_starts[-1] if stop else len(panel.glyphs))
            limit = (end - head - HEAD_N - OPEN_N - SUFFIX_N) // 2
            scanned = {p.length for p in menu if p.panel == i and p.anchor == 2 * h + stop}
            assert scanned == set(range(6, min(18, limit) + 1))
    return tuple(menu)


def slot_union_find(bindings, pairs):
    parents = {}

    def root(glyph):
        while glyph in parents:
            glyph = parents[glyph]
        return glyph

    for a, b in pairs:
        left, right = root(a), root(b)
        if left != right:
            parents[left] = right
    signatures = {}
    for glyph, letter in bindings:
        if signatures.setdefault(root(glyph), letter) != letter:
            return False
    return True


def slot_reachability(bindings, pairs):
    graph = defaultdict(set)
    names = defaultdict(set)
    for a, b in pairs:
        graph[a].add(b)
        graph[b].add(a)
    for glyph, letter in bindings:
        names[glyph].add(letter)
    remaining = set(graph) | set(names)
    while remaining:
        component = set()
        frontier = {next(iter(remaining))}
        while frontier:
            component |= frontier
            frontier = set().union(*(graph[g] for g in frontier)) - component
        if len(set().union(*(names[g] for g in component))) > 1:
            return False
        remaining -= component
    return True


def tiny_test():
    rng = Random(404926600)
    outcomes = Counter()
    for i in range(256):
        symbols = range(2 + i % 5)
        bindings = tuple((rng.choice(symbols), rng.choice("AB")) for _ in range(i % 7))
        pairs = tuple((rng.choice(symbols), rng.choice(symbols)) for _ in range(i % 9))
        possible = any(
            all(candidate[g] == c for g, c in bindings) and all(candidate[a] == candidate[b] for a, b in pairs)
            for candidate in product("AB", repeat=len(symbols))
        )
        assert possible == slot_union_find(bindings, pairs) == slot_reachability(bindings, pairs)
        outcomes["consistent" if possible else "contradictory"] += 1
    return dict(outcomes)


def classify(wire, row):
    head = wire[row.head : row.head + HEAD_N]
    tail_named = wire[row.tail : row.tail + OPEN_N] + wire[row.suffix : row.end]
    letters = OPEN + SUFFIX
    head_chart = {}
    # Round up the hard head failures via a different grouping direction.
    head_ok = slot_reachability(tuple(zip(head, PREFIX)), ())
    assert head_ok == screen.bind(head, PREFIX, head_chart)
    if not head_ok:
        return "head_conflict", (), ()

    predicted = tuple(i for i, glyph in enumerate(tail_named) if glyph in head_chart)
    agrees = tuple(i for i in predicted if head_chart[tail_named[i]] == letters[i])
    credit = sorted({i for i, g in enumerate(tail_named) for h in head if g == h})
    verified = sorted({i for i, (g, c) in enumerate(zip(tail_named, letters))
                       for h, ch in zip(head, PREFIX) if (g, c) == (h, ch)})
    assert predicted == tuple(credit) and agrees == tuple(verified)
    if len(predicted) < 10 or not any(i >= len(letters) - LAST_N for i in predicted):
        return "too_few_forecasts", predicted, agrees
    if predicted != agrees:
        return "wrong_forecast", predicted, agrees
    bindings = tuple(zip(head + tail_named, PREFIX + letters))
    free = screen.bind(tail_named, letters, head_chart)
    assert free == slot_reachability(bindings, ())
    if not free:
        return "named_conflict", predicted, agrees
    head_slot = wire[row.head + HEAD_N : row.head_end]
    tail_slot = wire[row.tail + OPEN_N : row.suffix]
    pairs = tuple(zip(head_slot, tail_slot))
    assert len(pairs) == row.length
    shared = slot_union_find(bindings, pairs)
    assert shared == slot_reachability(bindings, pairs)
    return ("shared" if shared else "free_only"), predicted, agrees


def scan(packet, menu):
    return {row: classify(packet[row.panel].glyphs, row) for row in menu}


def score(outcomes):
    linked = {row.panel for row, hit in outcomes.items() if hit[0] == "shared"}
    free = {row.panel for row, hit in outcomes.items() if hit[0] in ("shared", "free_only")}
    return len(linked), len(free)


def cue_certificate(packet):
    result = {}
    for name, panel in zip(screen.NAMES, packet):
        records = {"heads": [], "ends": []}
        for start in (2, panel.pair_starts[1]):
            bindings = tuple(zip(panel.glyphs[start : start + HEAD_N], PREFIX))
            ok = slot_union_find(bindings, ())
            assert ok == slot_reachability(bindings, ())
            records["heads"].append([start, ok])
        for end in (len(panel.glyphs), panel.pair_starts[-1]):
            bindings = tuple(zip(panel.glyphs[end - SUFFIX_N : end], SUFFIX))
            ok = slot_union_find(bindings, ())
            assert ok == slot_reachability(bindings, ())
            records["ends"].append([end, ok])
        result[name] = records
    return result


def synthesize(packet, menu, palette, case):
    rng = Random(404926600 + case)
    selected = []
    length = 6 + case % len(LENGTHS)
    for panel, anchor in ((case % 9, case % 4), ((case + 1 + case // 9) % 9, 3 - case % 4)):
        choices = [row for row in menu if row.panel == panel and row.length == length]
        selected.append(min(choices, key=lambda row: (row.anchor - anchor) % 4))
    return make_plant_pair(packet, palette, selected, rng)


def make_plant_pair(packet, palette, selected, rng):
    chart = screen.chart_for(palette, rng)
    proposals = [[rng.sample(palette, 3) for _ in panel.glyphs] for panel in packet]
    by_panel = {row.panel: row for row in selected}
    base = []
    mate = []
    witnesses = {}
    inverse = {g: (c, a) for c, bank in chart.items() for a, g in enumerate(bank)}
    for i, panel in enumerate(packet):
        sequence = [None] * len(panel.glyphs)
        sequence[:2] = panel.glyphs[:2]
        if i in by_panel:
            row = by_panel[i]
            head = screen.encode(PREFIX, chart, rng, previous=66 if row.head == 2 else None, head=True)
            known = set(head)
            first = rng.choice(sorted(known - {head[-1]}))
            start_letter = inverse[first][0]
            name = start_letter + "".join(rng.choices(ascii_uppercase, k=row.length - 1))
            head_slot = (first,) + screen.encode(name[1:], chart, rng, previous=first, head=True)
            sequence[row.head : row.head_end] = head + head_slot
            tail_wire = []
            previous = head_slot[-1] if row.head_end == row.tail else None
            for j, letter in enumerate(OPEN + name + SUFFIX):
                legal = tuple(g for g in chart[letter] if g != previous)
                known_aliases = tuple(g for g in legal if g in known)
                previous = rng.choice(known_aliases or legal)
                tail_wire.append(previous)
            sequence[row.tail : row.end] = tail_wire
            mate_index = row.tail + OPEN_N
            different = sorted(g for g in known if inverse[g][0] != start_letter and
                               g not in (sequence[mate_index - 1], sequence[mate_index + 1]))
            replacement = rng.choice(different)
            witnesses[i] = (name, inverse[replacement][0] + name[1:])
        for j in range(2, len(sequence)):
            if sequence[j] is None:
                following = sequence[j + 1] if j + 1 < len(sequence) else None
                sequence[j] = next(g for g in proposals[i][j] if g not in (sequence[j - 1], following))
        base.append(screen.Panel(tuple(sequence), panel.pair_starts))
        if i in by_panel:
            sequence[mate_index] = replacement
        mate.append(screen.Panel(tuple(sequence), panel.pair_starts))
    return tuple(base), tuple(mate), selected, chart, witnesses


def audit_synthetic(packet, widths, selected, chart, names, is_mate):
    inverse = {g: (c, a) for c, bank in chart.items() for a, g in enumerate(bank)}
    for i, (panel, dimensions) in enumerate(zip(packet, widths)):
        assert not screen.has_double(panel.glyphs)
        reading = tuple(inverse[g] for g in panel.glyphs)
        encoded = tuple(chart[c][a] for c, a in reading)
        assert encoded == panel.glyphs
        assert tuple(t["value"] for t in replay.triangles(replay.rebuild_rows(encoded, dimensions))) == panel.glyphs
        for row in selected:
            if row.panel == i:
                text = "".join(c for c, _ in reading)
                head_recipient, mate_recipient = names[i]
                tail_recipient = mate_recipient if is_mate else head_recipient
                assert text[row.head : row.head_end] == PREFIX + head_recipient
                assert text[row.tail : row.end] == OPEN + tail_recipient + SUFFIX


def mask_and_blocks(packet, menu):
    def cells(spans):
        return {i for a, b in spans for i in range(a, b)}

    panels = []
    for i, panel in enumerate(packet):
        ending = [(row.tail, row.end) for row in menu if row.panel == i]
        protected = [(row.head, row.head_end) for row in menu if row.panel == i]
        marks = sorted({point for span in ending + protected for point in span})
        tail_cells = cells(ending) - cells(protected)
        blocks = tuple((a, b) for a, b in zip(marks, marks[1:]) if a in tail_cells)
        assert cells(blocks) == tail_cells and max(tail_cells, default=0) < len(panel.glyphs)
        panels.append(blocks)
    return tuple(panels)


def null_draws(eye, menu, limit):
    blocks = mask_and_blocks(eye, menu)
    rng = Random(4049266399)
    summary = Counter()
    moved = Counter()
    attempts_max = 0
    for _ in range(399):
        null, attempts = screen.shuffle_packet(eye, blocks, rng)
        for panel, (old, new) in enumerate(zip(eye, null)):
            spans = blocks[panel]
            eligible = {i for a, b in spans for i in range(a, b)}
            assert not screen.has_double(new.glyphs)
            assert all(i in eligible or a == b for i, (a, b) in enumerate(zip(old.glyphs, new.glyphs)))
            moved[screen.NAMES[panel]] += old.glyphs != new.glyphs
        for row in menu:
            old, new = eye[row.panel].glyphs, null[row.panel].glyphs
            assert old[row.head : row.head_end] == new[row.head : row.head_end]
            assert Counter(old[row.tail : row.end]) == Counter(new[row.tail : row.end])
        summary[score(scan(null, menu))] += 1
        attempts_max = max(attempts_max, *attempts)
    exceed = sum(count for scores, count in summary.items() if max(scores) >= limit)
    return {"counts": [[*scores, count] for scores, count in sorted(summary.items())], "moved": dict(moved),
            "max_proposals_per_panel": attempts_max, "blocks": blocks, "inclusive_tail": (1 + exceed) / 400}


def main(utc):
    started = perf_counter()
    tiny = tiny_test()
    eye, records = screen.load_csv()
    geometry = replay.audit_carriers(records, eye)
    menu = build_menu(eye)
    palette = sorted({g for panel in eye for g in panel.glyphs})
    cases = []
    for case in range(24):
        plant, mate, declared, chart, names = synthesize(eye, menu, palette, case)
        paired = []
        for packet, is_mate in ((plant, False), (mate, True)):
            assert {g for panel in packet for g in panel.glyphs} == set(palette)
            audit_synthetic(packet, geometry, declared, chart, names, is_mate)
            outcome = scan(packet, menu)
            paired.append({"declared": [outcome[row][0] for row in declared],
                           "forecasts": [len(outcome[row][1]) for row in declared],
                           "off_target": sum(row not in declared and value[0] in ("shared", "free_only")
                                             for row, value in outcome.items())})
        cases.append({"case": case, "length": declared[0].length,
                      "anchor_types": [screen.ANCHORS[row.anchor] for row in declared],
                      "plant": paired[0], "mate": paired[1]})
    result = scan(eye, menu)
    count = score(result)
    certificate = cue_certificate(eye)
    null = null_draws(eye, menu, count[0])
    passed = sum(case["plant"]["declared"] == ["shared", "shared"] and
                 case["mate"]["declared"] == ["free_only", "free_only"] for case in cases)
    receipt = {"utc": utc, "menu_per_arm": len(menu), "tiny": tiny, "passed_plant_pairs": passed,
               "cases": cases, "eye": {"counts": count, "first_stages": dict(Counter(o[0] for o in result.values())),
                                        "cue_certificate": certificate},
               "null": null, "runtime_seconds": perf_counter() - started}
    output = screen.ROOT / "results/work/W404/recipient.json"
    output.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("menu/arm", len(menu), "counts", count, "passing plant pairs", passed, "tail", null["inclusive_tail"],
          "stage counts", receipt["eye"]["first_stages"], "runtime", receipt["runtime_seconds"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True, help="UTC timestamp from date -u")
    main(parser.parse_args().utc)
