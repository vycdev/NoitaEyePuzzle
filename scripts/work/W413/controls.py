"""Fresh natural, deliberately dual-legal, and Euler wires."""

from collections import Counter, defaultdict
from pathlib import Path
import sys
from time import perf_counter

from feasibility import (BitGeometry, ForwardGeometry, PERIOD, SIZE, START_OFFSET,
                         screen, starts, wire395)

ROOT = Path(__file__).resolve().parents[3]
helpers = wire395.DRIVER["load_modules"](ROOT / "generated/work_W413", ROOT / "results/work/W413")
protocol, distinct, replay = (helpers[name] for name in ("protocol", "distinct", "replay"))
sys.path.insert(0, str(ROOT / "scripts/work/W395"))
import dual395

NAMESPACE = "W413|wire-controls"
ARMS = ("paired", "nearest", "dual", "euler")
RUNOS = {"EN": range(24, 31), "FI": range(31, 38)}
NATIVE = {"EN": 26, "FI": 28}
CHART = list(range(SIZE))
BODIES = (6, 9)


def support_by_arithmetic(source, length, start, charts, increments, width, used):
    """Independent literal support enumeration, including the dual rank edit."""
    next_phases = [(start + j) % PERIOD for j in range(length)]
    paired, nearest = (replay.deck_rows(charts[name], CHART) for name in ("paired", "neighbor"))
    excluded = {paired[start].index(66), nearest[start].index(66)}
    ordinary, constrained = [], []
    for lo, first in enumerate(source[:len(source) - length + 1]):
        hi = lo + length
        if first in excluded or any(lo < end and begin < hi for begin, end in used):
            continue
        ranks = source[lo:hi]
        if any(any(rows[p][x] == rows[q][y] for p, q, x, y in zip(next_phases, next_phases[1:], ranks, ranks[1:]))
               for rows in (paired, nearest)):
            continue
        ordinary.append(lo)
        edited = [rank + increments[p] for rank, p in zip(ranks, next_phases)]
        if max(edited) < width and all(a != b for a, b in zip(edited, edited[1:])):
            constrained.append(lo)
    return ordinary, constrained


def layout(books, language, index, attempt, occupied, literal=False):
    width, numbers = NATIVE[language], RUNOS[language]
    seeded = replay.rng if literal else protocol.seeded

    def stream(*parts):
        return seeded(NAMESPACE, language, index, attempt, *parts)

    if literal:
        owners = {phase: (base, increment)
                  for pair, base in zip(replay.phase_order(stream("phase-pairs")),
                                        distinct.independent_anchors(stream("anchors")))
                  for increment, phase in enumerate(pair)}
        increments = [owners[p][1] for p in range(PERIOD)]
        charts = {"paired": [owners[p][0] for p in range(PERIOD)],
                  "neighbor": [sum(owners[p]) % SIZE for p in range(PERIOD)]}
    else:
        charts, increments = dual395.chart_draw(protocol.pairing(stream("phase-pairs")),
                                               distinct.draw_anchors(stream("anchors")), PERIOD, SIZE)
    true_mask = stream("phase-mask").randrange(1, 256)
    rune_stream = stream("runes")
    pending, wires, windows = defaultdict(list), {arm: [] for arm in ARMS[:3]}, []
    origins = replay.origins(true_mask, START_OFFSET) if literal else starts(true_mask, 9)
    for panel, (framed, start) in enumerate(zip(protocol.LENGTHS, origins)):
        number = rune_stream.choice(numbers)
        length = framed - 1
        used = occupied[number] + pending[number]
        source = books[number] if literal else books[number].source
        if literal:
            direct, alias = support_by_arithmetic(source, length, start, charts, increments, width, used)
            alias_count = len(alias)
        else:
            support = dual395.fast_support(books[number], charts, used, (start, 66), length, protocol)
            aliases = dual395.alias_support(books[number], support, increments, width, start, length, protocol)
            alias_count = protocol.popcount(aliases)
        if not alias_count:
            return f"constrained_empty_{panel}", None
        slot = stream("start", panel, "dual").randrange(alias_count)
        dual = alias[slot] if literal else protocol.kth_bit(aliases, slot)
        if literal:
            direct = [lo for lo in direct if lo + length <= dual or lo >= dual + length]
            ordinary_count = len(direct)
        else:
            support &= ~protocol.interval(max(0, dual - length + 1), dual + length)
            ordinary_count = protocol.popcount(support)
        if not ordinary_count:
            return f"ordinary_empty_{panel}", None
        slot = stream("start", panel, "ordinary").randrange(ordinary_count)
        ordinary = direct[slot] if literal else protocol.kth_bit(support, slot)
        windows.append({"runo": number, "dual": [dual, dual + length], "ordinary": [ordinary, ordinary + length],
                        "support_after_disjoint": [alias_count, ordinary_count]})
        pending[number].extend(((dual, dual + length), (ordinary, ordinary + length)))
        for arm, lo, chart in (("paired", ordinary, "paired"), ("nearest", ordinary, "neighbor"),
                               ("dual", dual, "neighbor")):
            key = charts[chart]
            if literal:
                wheel = replay.deck_rows(key, CHART)
                wire = [66, *(wheel[(start + i) % PERIOD][rank] for i, rank in enumerate(source[lo:lo + length]))]
            else:
                wire = dual395.natural_row(source[lo:lo + length], CHART, key, start)
            wires[arm].append(wire)

    missing = [SIZE - len({glyph for row in wires[arm] for glyph in row[1:]}) for arm in ARMS[:3]]
    if any(missing):
        return "missing_" + "_".join(map(str, missing)), None
    return "accepted", {"windows": windows, "true_mask": true_mask, "shifts": charts, "increments": increments,
                        "wires": wires}


def keep_windows(occupied, frame):
    for record in frame["windows"]:
        used = occupied[record["runo"]]
        for kind in ("dual", "ordinary"):
            lo, hi = record[kind]
            assert all(hi <= a or b <= lo for a, b in used)
            used.append((lo, hi))


def scalar_replay(wire, origins, shifts, width, multiplicity):
    if multiplicity == 2:
        wire395.replay_witness(list(wire395.fragments(wire, origins, "full")), CHART, shifts, width)
    assert set(Counter(shifts).values()) == {multiplicity}
    wheel = replay.deck_rows(shifts, CHART)
    source = []
    for row, origin in zip(wire, origins):
        columns = [wheel[(origin + i) % PERIOD] for i in range(len(row) - 1)]
        ranks = [bank.index(glyph) for bank, glyph in zip(columns, row[1:])]
        assert all(rank < width for rank in ranks)
        assert all(a != b for a, b in zip(ranks, ranks[1:]))
        assert row == [66, *(bank[rank] for bank, rank in zip(columns, ranks))]
        source.append(ranks)
    return source


def generate():
    before = perf_counter()
    cases, verified_proposals = [], 0
    for language, loader in (("EN", protocol.english_runes), ("FI", protocol.finnish_runes)):
        parsed = loader()
        independently_parsed = replay.independent_books(language)
        books = {}
        for r in RUNOS[language]:
            assert list(parsed[r - 1]) == list(independently_parsed[r - 1])
            books[r] = protocol.Rune(parsed[r - 1])
        alternate = {r: independently_parsed[r - 1] for r in RUNOS[language]}
        occupied, alternate_occupied = defaultdict(list), defaultdict(list)
        for index in range(4):
            attempts = []
            case = {"language": language, "index": index, "attempts": attempts, "status": "proposal_cap"}
            cases.append(case)
            for attempt in range(1, protocol.PROPOSALS + 1):
                outcome, frame = layout(books, language, index, attempt, occupied)
                assert (outcome, frame) == layout(alternate, language, index, attempt, alternate_occupied, literal=True)
                verified_proposals += 1
                attempts.append(outcome)
                if frame is not None:
                    break
            if frame is None:
                continue
            keep_windows(occupied, frame)
            keep_windows(alternate_occupied, frame)
            case.update(frame)
            try:
                twin = protocol.euler_twin(frame["wires"]["paired"], NAMESPACE, language, index)
            except RuntimeError as err:
                case.update(status="euler_cap", error=str(err))
                continue
            if twin == frame["wires"]["paired"]:
                case["status"] = "euler_identity"
                continue
            case["status"] = "complete"
            for row, other in zip(frame["wires"]["paired"], twin):
                assert row[:24] == other[:24] and row[-1] == other[-1]
                assert Counter(zip(row, row[1:])) == Counter(zip(other, other[1:]))
            frame["wires"]["euler"] = twin
            for wire in frame["wires"].values():
                assert tuple(map(len, wire)) == tuple(protocol.LENGTHS)
                assert all(row[0] == 66 and all(a != b for a, b in zip(row, row[1:])) for row in wire)
                assert {g for row in wire for g in row[1:]} == set(CHART)
            origins = starts(frame["true_mask"], 9)
            ranks_by_arm = {}
            for arm, key, n in (("paired", "paired", 2), ("nearest", "neighbor", 1), ("dual", "neighbor", 1)):
                ranks = scalar_replay(frame["wires"][arm], origins, frame["shifts"][key], NATIVE[language], n)
                for record, row in zip(frame["windows"], ranks):
                    lo, hi = record["dual" if arm == "dual" else "ordinary"]
                    assert row == list(alternate[record["runo"]][lo:hi])
                ranks_by_arm[arm] = ranks
            alternative = scalar_replay(frame["wires"]["dual"], origins, frame["shifts"]["paired"], NATIVE[language], 2)
            for origin, ordinary, edited in zip(origins, ranks_by_arm["dual"], alternative):
                assert edited == [rank + frame["increments"][(origin + j) % PERIOD] for j, rank in enumerate(ordinary)]
    return cases, {"wall_seconds": perf_counter() - before, "independently_replayed_proposals": verified_proposals}


def evaluate(cases):
    before = perf_counter()
    rows = []
    tallies = {str(n): {str(m): {arm: Counter() for arm in ARMS} for m in (1, 2)} for n in BODIES}
    for case in cases:
        row = {k: case[k] for k in ("language", "index", "status", "attempts")}
        rows.append(row)
        if row["status"] != "complete":
            continue
        row.update(views={}, true_mask=case["true_mask"], windows=case["windows"])
        width = NATIVE[row["language"]]
        for n in BODIES:
            view = row["views"][str(n)] = {}
            for arm, full_wire in case["wires"].items():
                wire = full_wire[:n]
                first, second = BitGeometry(wire, PERIOD, SIZE, width), ForwardGeometry(wire, CHART, PERIOD, width)
                result = screen(first, second, n, use_w395=(wire, CHART, width))
                view[arm] = result
                effective = row["true_mask"] & ~((1 << (9 - n)) - 1)
                for mult, info in result["multiplicity"].items():
                    multiplicity = int(mult)
                    tally = tallies[str(n)][mult][arm]
                    counts = info["counts"]
                    status = "admit" if counts.get("admit") else "cap" if counts.get("cap") else "exclude"
                    tally[status] += 1
                    if info["survivors"].get(effective, {}).get("status") == "admit":
                        tally["true_mask_admit"] += 1
                    for mask, detail in info["survivors"].items():
                        for route in detail.get("routes", []):
                            if route["status"] == "admit":
                                scalar_replay(wire, starts(mask, n), route["witness"], width, multiplicity)
    assert len(rows) == 8
    for tally in tallies.values():
        for arm_totals in tally.values():
            for arm_counts in arm_totals.values():
                arm_counts["generation_missing"] = len(rows) - sum(arm_counts[s] for s in ("admit", "exclude", "cap"))
    qualified = all(view["2"]["paired"]["true_mask_admit"] >= 6
                    and view["1"]["nearest"]["true_mask_admit"] == 8
                    and all(view[m]["dual"]["true_mask_admit"] == 8 for m in ("1", "2"))
                    for view in tallies.values())
    return {"qualified": qualified, "summary": tallies, "cases": rows,
            "wall_seconds": perf_counter() - before}
