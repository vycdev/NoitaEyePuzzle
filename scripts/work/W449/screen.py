"""Fixed W449 shelf-transfer screen. Run from the repository root with python3 -B."""

import argparse
import csv
import hashlib
import json
import math
import random
import subprocess
import sys
import time
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W449"
BULK = ROOT / "generated/work_W449"
MESSAGES = ROOT / "data/derived/messages.json"
CSV = ROOT / "data/derived/trigrams.csv"
ATLAS = ROOT / "results/eye_passage_context_atlas_20261029/ATLAS.json"
NOTE = ROOT / "notes/work/WORK_W449.md"
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES, triangles

SHORT = tuple(name[0].upper() + name[-1] for name in NAMES)
MENU = ("up", "down", "unit25", "unit50", "unit75")
CUTS = (25, 50, 75)
SHELF = tuple(rank // 25 for rank in range(83))
WIDTHS = (25, 25, 25, 8)
KEEP = 24
DRAWS = 1999
HIST_DRAWS = 39
CASES = 24
EYE_SEED = 4492026121101
HIST_SEED = 4492026121102
PLANT_SEED = 4492026121103


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


@dataclass(frozen=True)
class Panel:
    name: str
    frame: int
    word: tuple
    row_ids: tuple
    atlas: frozenset

    def positions(self, include_atlas=False):
        joins, within = [], []
        for right in range(KEEP + 1, len(self.word)):
            left = right - 1
            if not include_atlas and (left in self.atlas or right in self.atlas):
                continue
            group = joins if self.row_ids[left] != self.row_ids[right] else within
            group.append(left)
        return within, joins


def load_panels():
    messages = json.loads(MESSAGES.read_text(encoding="utf-8"))["messages"]
    atlas = json.loads(ATLAS.read_text(encoding="utf-8"))["rows"]
    assert sorted(row["id"] for row in atlas) == [f"P{i:02}" for i in range(1, 19)]
    mask = {name: set() for name in SHORT}
    for row in atlas:
        legs = []
        for name, (start, end) in zip(row["bodies"], row["coordinates"]):
            raw = messages[NAMES[SHORT.index(name)]]["values"]
            assert 0 <= start < end <= len(raw) - 1 and end - start == row["length"]
            mask[name].update(range(start, end))
            legs.append(raw[start + 1:end + 1])
        arrows = sorted(set(zip(*legs)))
        assert arrows == [tuple(pair) for pair in row["forward_map"]]
        assert len(arrows) == len({x for x, _ in arrows}) == len({y for _, y in arrows})
    with CSV.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    expected = []
    panels = []
    for name, short in zip(NAMES, SHORT):
        message = messages[name]
        cells = triangles(message["rows"])
        assert cells == message["trigrams"]
        ranks = [cell["value"] for cell in cells]
        assert ranks == message["values"]
        expected.extend(
            dict(message=name, index=str(cell["index"]), row_pair=str(cell["row_pair"]),
                 type=cell["type"], digits_base5="".join(map(str, cell["digits"])),
                 value=str(cell["value"]))
            for cell in cells
        )
        panels.append(Panel(short, ranks[0], tuple(ranks[1:]),
                            tuple(cell["row_pair"] for cell in cells[1:]), frozenset(mask[short])))
    assert rows == expected
    assert {rank for p in panels for rank in p.word} == set(range(83))
    assert all(p.word[0] == 66 and all(a != b for a, b in zip(p.word, p.word[1:])) for p in panels)
    return panels


def edge_bins():
    bins = []
    for left in range(83):
        row = []
        for right in range(83):
            direction = 0
            if SHELF[left] < SHELF[right]:
                direction = 1
            elif SHELF[left] > SHELF[right]:
                direction = 2
            wrap = 0
            if abs(left - right) == 1 and max(left, right) in CUTS:
                wrap = 3 + CUTS.index(max(left, right))
            row.append((SHELF[left], direction, wrap))
        bins.append(row)
    return bins


EDGE_BINS = edge_bins()


@dataclass(frozen=True)
class Score:
    strata: tuple
    observed: int
    expected: float
    variance: float
    events: int
    z: object

    def exact(self):
        parts = [(Fraction(y, w), n, c) for w, y, n, c in self.strata if w]
        delta = sum((c - n * p for p, n, c in parts), Fraction(0))
        variance = sum((n * p * (1 - p) for p, n, _ in parts), Fraction(0))
        return delta, variance

    def sufficient(self):
        return self.events >= 5 and self.expected >= 1.0

    def report(self):
        return dict(zip(("strata_w_y_n_c", "observed", "expected", "variance", "events", "z"),
                        (self.strata, self.observed, self.expected, self.variance, self.events, self.z)))


def scores(tallies):
    within, joins = tallies
    out = []
    for event in range(1, len(MENU) + 1):
        strata = tuple((w[0], w[event], n[0], n[event]) for w, n in zip(within, joins))
        expected, variance, observed, events = [], [], 0, 0
        for w, y, n, c in strata:
            if w:
                p = y / w
                expected.append(n * p)
                variance.append(n * p * (1 - p))
                observed += c
                events += y + c
        mean, var = math.fsum(expected), math.fsum(variance)
        z = (observed - mean) / math.sqrt(var) if var else None
        out.append(Score(strata, observed, mean, var, events, z))
    return out


def score_packet(packet, positions):
    halves = [[[[0] * 6 for _ in range(4)] for _ in range(2)] for _ in range(2)]
    for panel_index, (word, geo) in enumerate(zip(packet, positions)):
        half = halves[panel_index >= 6]
        for group, left_positions in zip(half, geo):
            for i in left_positions:
                shelf, direction, unit = EDGE_BINS[word[i]][word[i + 1]]
                counts = group[shelf]
                counts[0] += 1
                if direction:
                    counts[direction] += 1
                if unit:
                    counts[unit] += 1
    return tuple(scores(half) for half in halves)


def cmp_exact(left, right, left_sign=1, right_sign=1, absolute=False):
    a, var_a = left.exact()
    b, var_b = right.exact()
    if absolute:
        a, b = abs(a), abs(b)
    else:
        a, b = a * left_sign, b * right_sign
    if a >= 0 > b:
        return 1
    if b >= 0 > a:
        return -1
    comparison = a * a * var_b - b * b * var_a
    return (-1 if a < 0 else 1) * ((comparison > 0) - (comparison < 0))


def choose(training):
    best = None
    for i, score in enumerate(training):
        if score.z is None:
            continue
        if best is None:
            best = i
            continue
        previous = training[best]
        if math.isclose(abs(score.z), abs(previous.z), rel_tol=1e-12, abs_tol=1e-12):
            if cmp_exact(score, previous, absolute=True) > 0:
                best = i
        elif abs(score.z) > abs(previous.z):
            best = i
    return best


@dataclass(frozen=True)
class Selection:
    index: object
    sign: int
    held: object
    enough: bool

    def transfer(self):
        if self.held is None or self.held.z is None or self.sign == 0:
            return -math.inf
        return self.sign * self.held.z

    def at_least(self, other):
        a, b = self.transfer(), other.transfer()
        if math.isfinite(a) and math.isfinite(b) and math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-12):
            return cmp_exact(self.held, other.held, self.sign, other.sign) >= 0
        return a >= b

    def report(self):
        score = self.transfer()
        return dict(event=MENU[self.index] if self.index is not None else None, sign=self.sign,
                    transfer=score if math.isfinite(score) else None, sufficient=self.enough)


def select(pair):
    training, held = pair
    i = choose(training)
    if i is None:
        return Selection(None, 0, None, False)
    first, second = training[i], held[i]
    signal = first.z if abs(first.z) > 1e-12 else first.exact()[0]
    sign = (signal > 0) - (signal < 0)
    return Selection(i, sign, second, bool(sign and second.z is not None
                     and first.sufficient() and second.sufficient()))


def edge_census(word):
    return Counter(zip(word, word[1:]))


class Trail:
    """Precompute the labeled graph for the OC2052/W060 uniform last-exit draw."""

    def __init__(self, word):
        self.word = tuple(word)
        self.sink = word[-1]
        self.targets = tuple(word[1:])
        self.nodes = tuple(dict.fromkeys(word[:-1]))
        self.exits = [[] for _ in range(83)]
        for label, source in enumerate(word[:-1]):
            self.exits[source].append(label)

    def draw(self, rng):
        rooted = [False] * 83
        rooted[self.sink] = True
        last = [-1] * 83
        visited = [-1] * 83
        steps = 0
        for source in self.nodes:
            node = source
            while not rooted[node]:
                label = rng.choice(self.exits[node])
                visited[node] = label
                node = self.targets[label]
                steps += 1
                if steps > 250_000:
                    raise TimeoutError("Wilson walk exceeded 250,000 steps")
            node = source
            while not rooted[node]:
                rooted[node] = True
                label = visited[node]
                last[node] = label
                node = self.targets[label]
        orders = list(self.exits)
        for node in self.nodes:
            final = last[node]
            outgoing = self.exits[node]
            if len(outgoing) == 1:
                continue
            order = [label for label in outgoing if label != final]
            rng.shuffle(order)
            if final >= 0:
                order.append(final)
            orders[node] = order
        cursors = [0] * 83
        result = [self.word[0]]
        for _ in self.targets:
            source = result[-1]
            result.append(self.targets[orders[source][cursors[source]]])
            cursors[source] += 1
        return tuple(result)


class Reference:
    def __init__(self, packet, locked):
        self.packet = packet
        self.locked = locked
        self.plans = []
        self.edges = [edge_census(word) for word in packet]
        self.counts = [Counter(word) for word in packet]
        for word, mask in zip(packet, locked):
            ends = sorted(set(mask) | {0, len(word) - 1})
            self.plans.append([(left, right, Trail(word[left:right + 1]))
                               for left, right in zip(ends, ends[1:]) if right - left > 1])

    def draw(self, rng):
        packet = []
        for word, plan, edges, counts, locked in zip(
                self.packet, self.plans, self.edges, self.counts, self.locked):
            out = list(word)
            for left, right, trail in plan:
                segment = trail.draw(rng)
                out[left:right + 1] = segment
            assert len(out) == len(word) and out[-1] == word[-1] and out[:KEEP] == list(word[:KEEP])
            assert all(out[i] == word[i] for i in locked)
            assert edge_census(out) == edges and Counter(out) == counts
            packet.append(out)
        return packet


def packet_reference(packet, rng, locked, positions, draws, deadline, detailed=False):
    reference = Reference(packet, locked)
    pair = score_packet(packet, positions)
    observed = select(pair)
    selection_counts, transfers = Counter(), []
    moved = []
    ge, ties, called, undefined = 0, 0, 0, 0
    replay_rows = []
    for ix in range(draws):
        if ix % 32 == 0 and time.monotonic() > deadline:
            raise TimeoutError(f"Elapsed cap, {ix}/{draws} reference packets")
        draw = reference.draw(rng)
        null = select(score_packet(draw, positions))
        gte = null.at_least(observed)
        ge += gte
        ties += gte and observed.at_least(null)
        called += null.enough
        stat = null.transfer()
        if math.isfinite(stat):
            transfers.append(stat)
        else:
            undefined += 1
        event = null.report()["event"]
        selection_counts[f"{event}:{null.sign:+d}"] += 1
        if detailed:
            moved.append(sum(a != b for orig, sample in zip(packet, draw)
                             for a, b in zip(orig, sample)))
            replay_rows.append(dict(words=draw, selection=null.report()))
    p = (ge + 1) / (draws + 1)
    report = dict(observed=observed.report(), null_draws=draws, null_at_least=ge, null_ties=ties,
                  inclusive_p=p, null_undefined_transfer=undefined, null_sufficient=called,
                  null_selections=dict(sorted(selection_counts.items())),
                  null_transfer_range=[min(transfers), max(transfers)] if transfers else None,
                  call=(observed.enough and observed.transfer() > 0 and p <= .05))
    if detailed:
        def score_rows(rows):
            return {key: value.report() for key, value in zip(MENU, rows)}
        report["scores"] = dict(selection=score_rows(pair[0]), transfer=score_rows(pair[1]))
        report["moved_cells_range"] = [min(moved), max(moved)]
        report["distinct_draws"] = len({tuple(map(tuple, row["words"])) for row in replay_rows})
        report["null_mean_changed_cells"] = sum(moved) / draws
    return report, replay_rows


def histogram_controls(packet, positions):
    rng = random.Random(HIST_SEED)
    scores_out = []
    for _ in range(HIST_DRAWS):
        drawn = []
        for word in packet:
            tail = list(word[KEEP:])
            rng.shuffle(tail)
            shuffled = list(word[:KEEP]) + tail
            assert Counter(shuffled) == Counter(word)
            drawn.append(shuffled)
        statistic = select(score_packet(drawn, positions))
        new_doubles = sum(a == b for word in drawn for a, b in zip(word, word[1:]))
        scores_out.append(dict(**statistic.report(), doubles=new_doubles))
    return scores_out


def plant_pair(panels, seed):
    rng = random.Random(seed)
    pair = [[], []]
    for panel in panels:
        word = [66]
        for _ in range(KEEP - 1):
            word.append((word[-1] + rng.randrange(1, 83)) % 83)
        affected, random_phase = word.copy(), word.copy()
        for i in range(KEEP, len(panel.word)):
            step = rng.randrange(1, 83)
            if panel.row_ids[i - 1] != panel.row_ids[i]:
                last = affected[-1]
                target_shelf = (SHELF[last] + 1) % 4
                affected.append(25 * target_shelf + (last % 25) % WIDTHS[target_shelf])
            else:
                affected.append((affected[-1] + step) % 83)
            random_phase.append((random_phase[-1] + step) % 83)
        for word, bank in zip((affected, random_phase), pair):
            assert all(a != b for a, b in zip(word, word[1:]))
            bank.append(tuple(word))
    return pair


def calibration(panels, positions, deadline, report):
    master = random.Random(PLANT_SEED)
    cases = []
    report["cases"] = cases
    for i in range(CASES):
        ticket = master.getrandbits(64)
        pair = plant_pair(panels, ticket)
        row = dict(index=i + 1, seed=ticket)
        for label, packet in zip(("adjusted", "random_phase"), pair):
            seed = master.getrandbits(64)
            locked = [range(KEEP)] * len(packet)
            out, _ = packet_reference(packet, random.Random(seed), locked, positions, DRAWS, deadline)
            row[label] = dict(seed=seed, **out)
        cases.append(row)
        print(f"Calibration {i+1}/{CASES}: adjusted={row['adjusted']['call']}, "
              f"random_phase={row['random_phase']['call']}", flush=True)
    passing = [sum(case[arm]["call"] for case in cases) for arm in ("adjusted", "random_phase")]
    report["call_counts"] = passing
    report["calibrated"] = passing[0] >= 18 and passing[1] <= 2


def raw_geometry(panels, positions):
    return [{"name": panel.name, "body_length": len(panel.word), "frame": panel.frame,
             "row_starts": [i for i in range(1, len(panel.word))
                            if panel.row_ids[i] != panel.row_ids[i - 1]],
             "atlas_cells": len(panel.atlas), "within_edges": len(within), "join_edges": len(join),
             "join_right_body_indices": [i + 1 for i in join],
             "join_rank_pairs": [[panel.word[i], panel.word[i+1]] for i in join],
             "raw_edges": len(panel.word), "body_edges": len(panel.word) - 1}
            for panel, (within, join) in zip(panels, positions)]


def run(mode):
    start, tick = utc(), time.monotonic()
    report = dict(start_utc=start, source_sha256=digest(Path(__file__)))
    panels = load_panels()
    positions = [panel.positions() for panel in panels]
    packet = [panel.word for panel in panels]
    report["inputs"] = {str(path.relative_to(ROOT)): digest(path) for path in (MESSAGES, CSV, ATLAS)}
    try:
        if mode == "eye":
            report["geometry"] = raw_geometry(panels, positions)
            result, null_rows = packet_reference(
                packet, random.Random(EYE_SEED), [range(KEEP)] * len(packet), positions,
                DRAWS, tick + 120, detailed=True)
            report["primary"] = result
            report["histogram"] = histogram_controls(packet, positions)
            raw = BULK / "eye_euler.json"
            write(raw, null_rows)
            report["euler_bank"] = dict(path=str(raw.relative_to(ROOT)), bytes=raw.stat().st_size,
                                        sha256=digest(raw))
        else:
            calibration(panels, positions, tick + 1080, report)
    except TimeoutError as error:
        report["cap"] = str(error)
    report.update(end_utc=utc(), wall_seconds=time.monotonic() - tick)
    write(RESULTS / f"{mode}.json", report)
    print(f"{mode}: {report['wall_seconds']:.2f}s", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("eye", "calibrate"))
    run(parser.parse_args().mode)
