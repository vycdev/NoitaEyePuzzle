"""W290: signed incidence equations on registered atlas coordinates."""

import argparse
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import random
import subprocess
import sys
import time
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W290"
NOTE = ROOT / "notes/work/WORK_W290.md"
EYE_JSON = ROOT / "data/derived/messages.json"
EYE_CSV = ROOT / "data/derived/trigrams.csv"

sys.path.insert(0, str(ROOT / "scripts/work/W129"))
from phase import ATLAS, LENGTHS, NAMES, atlas_rows

sys.path.insert(0, str(ROOT / "scripts/work/W267"))
from screen import read_eye

MODULUS = 83
PERIODS = (17, 34)
NULL_DRAWS = 199
ZERO = (0,) * len(NAMES)
ARMS = ("plant", "false_copy", "independent_origin")
STARTS = (0, *[sum(LENGTHS[:i]) for i in range(1, len(LENGTHS))])


class Pair(NamedTuple):
    left: tuple
    right: tuple
    rows: tuple


class Observation(NamedTuple):
    pair: Pair
    left_rank: int
    right_rank: int


@dataclass
class Forest:
    graph: list
    component: list
    total: list
    seen: set
    tree: list
    residuals: list


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def digest(payload):
    return sha256(json.dumps(payload, separators=(",", ":"), sort_keys=True).encode()).hexdigest()


def save(name, value):
    path = OUT / (name + ".json")
    temporary = path.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(value, separators=(",", ":"), sort_keys=True) + "\n")
    temporary.replace(path)


def load(name):
    return json.loads((OUT / (name + ".json")).read_text())


def protocol_digest():
    protocol = NOTE.read_text().split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("\n## What was run\n", 1)[0].split("\n### Follow-up", 1)[0]
    return sha256(protocol.strip().encode()).hexdigest()


class Components:
    """The graph partitions track connectivity independently of edge labels."""

    def __init__(self, size):
        self.parents = list(range(size))

    def find(self, value):
        while self.parents[value] != value:
            self.parents[value] = self.parents[self.parents[value]]
            value = self.parents[value]
        return value

    def join(self, start, end):
        a, b = self.find(start), self.find(end)
        if a == b:
            return False
        self.parents[b] = a
        return True


def register(rows, excluded=frozenset()):
    provenance = {}
    raw, masked = 0, 0
    for tag, ((a, lo, hi), (b, start, stop)) in rows:
        for i, j in zip(range(lo, hi), range(start, stop)):
            raw += 1
            left, right = sorted(((a, i), (b, j)))
            if left in excluded or right in excluded:
                masked += 1
                continue
            provenance.setdefault((left, right), []).append(int(tag[1:]))
    pairs = tuple(Pair(*coordinates, tuple(tags)) for coordinates, tags in provenance.items())
    return pairs, {"raw": raw, "masked": masked, "duplicates": raw - masked - len(pairs)}


def geometry():
    rows = atlas_rows()
    training, train_counts = register(rows[:9])
    occupied = {cell for pair in training for cell in pair[:2]}
    held, hold_counts = register(rows[9:], occupied)
    pooled, all_counts = register(rows)
    return (training, held, pooled), {
        "train": train_counts, "hold": hold_counts, "all": all_counts,
        "training_sites": len(occupied), "hold_groups": group_counts(held),
        "pairs_sha256": digest((training, held, pooled)),
    }


def group_counts(pairs):
    return dict(Counter(f"{NAMES[pair.left[0]]}/{NAMES[pair.right[0]]}" for pair in pairs))


def observe(bodies, pairs):
    return tuple(
        Observation(pair, bodies[pair.left[0]][pair.left[1]], bodies[pair.right[0]][pair.right[1]])
        for pair in pairs
    )


def phase_edges(observations, period, origins):
    return [
        ((pair.left[1] + origins[pair.left[0]]) % period,
         (pair.right[1] + origins[pair.right[0]]) % period,
         (rank_b - rank_a) % MODULUS)
        for pair, rank_a, rank_b in observations
    ]


def forest(period, edges, modulus=MODULUS):
    components = Components(period)
    graph = [[] for _ in range(period)]
    seen = set()
    tree, chords = [], []
    for index, (left, right, difference) in enumerate(edges):
        seen.update((left, right))
        if components.join(left, right):
            tree.append(index)
            graph[left].append((right, difference, index, 1))
            graph[right].append((left, -difference, index, -1))
        else:
            chords.append(index)

    total = [None] * period
    for root in range(period):
        if total[root] is not None:
            continue
        total[root] = 0
        pending = [root]
        while pending:
            node = pending.pop()
            for neighbor, difference, _, _ in graph[node]:
                if total[neighbor] is None:
                    total[neighbor] = (total[node] + difference) % modulus
                    pending.append(neighbor)

    residuals = []
    for index in chords:
        left, right, difference = edges[index]
        residual = (difference + total[left] - total[right]) % modulus
        if residual:
            residuals.append((index, residual))
    return Forest(graph, [components.find(i) for i in range(period)], total, seen, tree, residuals)


def signed_path(graph, start, end):
    pending = [start]
    routes = {start: []}
    while pending:
        node = pending.pop()
        if node == end:
            return routes[node]
        for neighbor, _, index, sign in graph[node]:
            if neighbor not in routes:
                routes[neighbor] = routes[node] + [(index, sign)]
                pending.append(neighbor)
    raise ValueError("unconnected training phases")


def witness(fit, edges, observations):
    if not fit.residuals:
        return None
    index, residual = fit.residuals[0]
    left, right, _ = edges[index]
    walk = [(index, 1), *signed_path(fit.graph, right, left)]
    return {
        "residue": residual,
        "terms": [[i, sign, edges[i], observations[i]] for i, sign in walk],
    }


def prepare(training, period, origins):
    equations = phase_edges(training, period, origins)
    return equations, forest(period, equations)


def train_summary(equations, fit, observations, detail):
    result = {
        "rank": len(fit.tree),
        "seen": len(fit.seen),
        "cycles": len(equations) - len(fit.tree),
        "nonzero": len(fit.residuals),
    }
    if detail:
        result.update(tree=fit.tree, witness=witness(fit, equations, observations))
    return result


def forecast(fit, held, period, origins, detail):
    connected, matches = [], []
    for i, ((left, right, difference), (pair, _, _)) in enumerate(
        zip(phase_edges(held, period, origins), held)
    ):
        if left not in fit.seen or right not in fit.seen:
            continue
        if fit.component[left] != fit.component[right]:
            continue
        connected.append(pair)
        if not fit.residuals:
            predicted = (fit.total[right] - fit.total[left]) % MODULUS
            matches.append((i, predicted, difference))

    groups = group_counts(connected)
    supported = len(matches) >= 12 and len(groups) >= 2
    agrees = all(predicted == observed for _, predicted, observed in matches)
    eligible = supported and agrees
    result = {
        "connected": len(connected), "groups": groups,
        "predicted": len(matches),
        "agreed": sum(predicted == observed for _, predicted, observed in matches),
        "eligible": eligible,
    }
    if detail:
        result["comparisons"] = matches
    return result


def select(training, held, origins=ZERO, detail=False, prepared=None):
    if prepared is None:
        prepared = {p: prepare(training, p, origins) for p in PERIODS}
    candidates = {}
    for period, (equations, fit) in prepared.items():
        candidates[period] = {
            "train": train_summary(equations, fit, training, detail),
            "hold": forecast(fit, held, period, origins, detail),
        }

    score, selected = (-1, -1), None
    for period, candidate in candidates.items():
        hold = candidate["hold"]
        if hold["eligible"]:
            candidate_score = (hold["predicted"], len(hold["groups"]))
            if candidate_score > score:
                score, selected = candidate_score, period
    return {"periods": candidates, "selected": selected, "score": score}


def seed(purpose, index):
    return random.Random(f"W290|primary-v1|{purpose}|{index}")


def null_vectors(index):
    rng = seed("null", index)
    return [tuple(rng.randrange(34) for _ in NAMES) for _ in range(NULL_DRAWS)]


def compare_null(observed, training, held, origins):
    scores = []
    nominations = Counter()
    for vector in origins:
        outcome = select(training, held, vector)
        scores.append(outcome["score"])
        nominations[str(outcome["selected"])] += 1
    hits = 1 + sum(score >= observed["score"] for score in scores)
    return {
        "score_histogram": [[score, count] for score, count in sorted(Counter(scores).items())],
        "nominations": dict(nominations),
        "tail": [hits, len(scores) + 1],
        "lead": observed["selected"] is not None and 20 * hits <= len(scores) + 1,
    }


def index(cell):
    body, at = cell
    return STARTS[body] + at


def split_frame(frame):
    return tuple(tuple(frame[start:start + size]) for start, size in zip(STARTS, LENGTHS))


def synthetic(pooled, case):
    period = PERIODS[case // 12]
    mask = seed("mask", case).sample(range(MODULUS), period)
    rng = seed("origin", case)
    origins = tuple(rng.randrange(period) for _ in NAMES)
    cells = tuple((panel, at) for panel, size in enumerate(LENGTHS) for at in range(size))
    components = Components(len(cells))
    for pair in pooled:
        components.join(index(pair.left), index(pair.right))
    groups = {}
    for i in range(len(cells)):
        groups.setdefault(components.find(i), []).append(i)
    shifts = [[mask[(at + offset[panel]) % period] for panel, at in cells]
              for offset in (ZERO, origins)]

    rng = seed("source", case)
    source = [None] * len(cells)
    for group in groups.values():
        forbidden = set()
        for i in group:
            panel, at = cells[i]
            neighbors = ([i - 1] if at else []) + ([i + 1] if at + 1 < LENGTHS[panel] else [])
            for j in neighbors:
                if source[j] is not None:
                    forbidden.update((source[j] + s[j] - s[i]) % MODULUS for s in shifts)
        rank = rng.choice([rank for rank in range(MODULUS) if rank not in forbidden])
        for i in group:
            source[i] = rank

    aligned, staggered = [split_frame([(rank + offset) % MODULUS for rank, offset in zip(source, s)])
                          for s in shifts]
    rng = seed("relabel", case)
    permutations = [rng.sample(range(MODULUS), MODULUS) for _ in NAMES]
    false = tuple(tuple(permutation[rank] for rank in body)
                  for permutation, body in zip(permutations, aligned))
    packet = dict(zip(ARMS, (aligned, false, staggered)))

    for bodies in packet.values():
        assert all(all(a != b for a, b in zip(body, body[1:])) for body in bodies)
    assert all(source[index(pair.left)] == source[index(pair.right)] for pair in pooled)
    false_equal = sum(
        (rank_a - shifts[0][index(pair.left)] - rank_b + shifts[0][index(pair.right)]) % MODULUS == 0
        for pair, rank_a, rank_b in observe(false, pooled)
    )
    return packet, {
        "period": period, "mask": mask, "origins": origins, "source_sha256": digest(source),
        "frames_sha256": {name: digest(bodies) for name, bodies in packet.items()},
        "false_equal_pairs": false_equal, "source_components": len(groups),
    }


def qualifies(rows):
    true = Counter(row["period"] for row in rows
                   if row["arms"]["plant"]["null"]["lead"]
                   and row["arms"]["plant"]["observed"]["selected"] == row["period"])
    false = {
        arm: sum(row["arms"][arm]["null"]["lead"] for row in rows)
        for arm in ARMS[1:]
    }
    passed = all(true[p] >= 10 for p in PERIODS) and all(count <= 2 for count in false.values())
    return {"passed": passed, "true": dict(true), "false": false}


def calibration():
    started = time.monotonic()
    (train_pairs, held_pairs, pooled), layout = geometry()
    rows = []
    for case in range(24):
        packet, record = synthetic(pooled, case)
        vectors = null_vectors(case)
        arms = {}
        for arm, bodies in packet.items():
            training, held = observe(bodies, train_pairs), observe(bodies, held_pairs)
            observed = select(training, held)
            arms[arm] = {"observed": observed, "null": compare_null(observed, training, held, vectors)}
        rows.append({"case": case, **record, "null_vectors_sha256": digest(vectors), "arms": arms})
    result = qualifies(rows)
    save("calibration", {
        "protocol": protocol_digest(), "script": sha(Path(__file__)), "atlas": sha(ATLAS),
        "elapsed_seconds": time.monotonic() - started, "finished": utc(), "layout": layout,
        "cases": rows, "qualification": result,
    })
    print(json.dumps({"layout": layout, "qualification": result, "elapsed": time.monotonic() - started}))


def deletion_menu(observations, row_count, period):
    equations = phase_edges(observations, period, ZERO)
    row_bits = [sum(1 << (row - 1) for row in obs.pair.rows) for obs in observations]
    cases = []
    for size in range(3):
        for deleted in combinations(range(1, row_count + 1), size):
            mask = sum(1 << (row - 1) for row in deleted)
            retained = [edge for edge, bits in zip(equations, row_bits) if bits & ~mask]
            fit = forest(period, retained)
            cases.append([deleted, len(retained), len(fit.tree), len(fit.residuals)])
    return cases


def eye():
    started = time.monotonic()
    assert load("calibration")["protocol"] == protocol_digest()
    assert load("calibration")["script"] == sha(Path(__file__))
    (train_pairs, held_pairs, pooled), layout = geometry()
    bodies = read_eye()
    chart = sorted({glyph for body in bodies for glyph in body})
    assert chart == list(range(MODULUS))
    training = observe(bodies, train_pairs)
    prepared = {p: prepare(training, p, ZERO) for p in PERIODS}
    period_seals = {p: train_summary(*prepared[p], training, True) for p in PERIODS}
    seal = {
        "sealed": utc(), "protocol": protocol_digest(), "script": sha(Path(__file__)),
        "input_sha256": {p.name: sha(p) for p in (EYE_JSON, EYE_CSV, ATLAS)},
        "layout": layout, "chart": chart, "training_sha256": digest(training),
        "periods": period_seals,
    }
    save("eye_train_seal", seal)
    held = observe(bodies, held_pairs)
    pooled = observe(bodies, pooled)
    observed = select(training, held, detail=True, prepared=prepared)
    vectors = null_vectors("eye")
    null = compare_null(observed, training, held, vectors)
    deletions = {p: {"training": deletion_menu(training, 9, p),
                     "all_atlas": deletion_menu(pooled, 18, p)} for p in PERIODS}
    save("eye", {
        "observed": observed, "null": null, "layout": layout, "deletions": deletions,
        "held_sha256": digest(held), "pool_sha256": digest(pooled),
        "training_seal_sha256": sha(OUT / "eye_train_seal.json"),
        "null_vectors_sha256": digest(vectors),
        "elapsed_seconds": time.monotonic() - started, "finished": utc(),
    })
    print(json.dumps({"observed": observed, "null": null, "elapsed": time.monotonic() - started}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("qualify", "eye"))
    stage = parser.parse_args().stage
    {"qualify": calibration, "eye": eye}[stage]()
