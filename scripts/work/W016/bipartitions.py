"""Screen disjoint Eye glyph pairs for two shared bipartitions."""

import hashlib
import json
import random
import sys
from collections import Counter, deque
from itertools import product
from math import prod
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from fa2101_glyphs import CSV_PATH, JSON_PATH, ORDER, published_sheet  # noqa: E402

OUTPUT = ROOT / "results/work/W016"
NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
LABELS = 83
ORIGINS = (0, 1)
PLANT_ORIGINS = (0, 1, 1, 0, 1, 0, 1, 0, 1)
TINY_SEED = 1600600
PLANT_SEED = 1601600
NULL_SEED = 1603600
NULL_COUNT = 199
CAP = 10


def check_time(deadline):
    if perf_counter() >= deadline:
        raise TimeoutError


def no_doubles(body):
    return all(left != right for left, right in zip(body, body[1:]))


def odd_cycle(edges):
    """Return one BFS conflict cycle with its original pair starts."""
    graph = {}
    for left, right, start in edges:
        graph.setdefault(left, {}).setdefault(right, start)
        graph.setdefault(right, {}).setdefault(left, start)
    colors = {}
    parents = {}
    for root in graph:
        if root in colors:
            continue
        colors[root] = 0
        parents[root] = None
        queue = deque([root])
        while queue:
            left = queue.popleft()
            for right in graph[left]:
                if right not in colors:
                    colors[right] = 1 - colors[left]
                    parents[right] = left
                    queue.append(right)
                elif colors[left] == colors[right]:
                    left_path = [left]
                    while parents[left_path[-1]] is not None:
                        left_path.append(parents[left_path[-1]])
                    right_path = []
                    ancestor = right
                    while ancestor not in left_path:
                        right_path.append(ancestor)
                        ancestor = parents[ancestor]
                    cycle = left_path[:left_path.index(ancestor) + 1]
                    cycle += list(reversed(right_path)) + [left]
                    starts = [graph[a][b] for a, b in zip(cycle, cycle[1:])]
                    return {"glyphs": cycle, "body_starts": starts}
    return None


def local_options(body):
    admissible = []
    records = []
    for origin in ORIGINS:
        edges = [(body[i], body[i + 1], i) for i in range(origin, len(body) - 1, 2)]
        cycle = odd_cycle(edges)
        records.append({
            "pair_occurrences": len(edges),
            "distinct_edges": len({tuple(sorted((a, b))) for a, b, _ in edges}),
            "odd_cycle": cycle,
        })
        if cycle is None:
            admissible.append((origin, edges))
    return admissible, records


class ParityUnion:
    """Store the colour difference to each parent and undo whole branch additions."""

    def __init__(self, label_count):
        self.parent = list(range(label_count))
        self.size = [1] * label_count
        self.difference = [0] * label_count
        self.history = []

    def root_color(self, label):
        color = 0
        while self.parent[label] != label:
            color ^= self.difference[label]
            label = self.parent[label]
        return label, color

    def separate(self, left, right):
        left_root, left_color = self.root_color(left)
        right_root, right_color = self.root_color(right)
        difference = left_color ^ right_color ^ 1
        if left_root == right_root:
            return difference == 0
        if self.size[left_root] < self.size[right_root]:
            left_root, right_root = right_root, left_root
        self.history.append((right_root, self.size[left_root]))
        self.parent[right_root] = left_root
        self.difference[right_root] = difference
        self.size[left_root] += self.size[right_root]
        return True

    def rollback(self, mark):
        while len(self.history) > mark:
            child, size = self.history.pop()
            self.size[self.parent[child]] = size
            self.parent[child] = child
            self.difference[child] = 0


def solve(bodies, label_count, deadline):
    options, local = zip(*(local_options(body) for body in bodies))
    remaining = prod(map(len, options)) * 2 ** (len(bodies) - 1)
    receipt = {
        "status": "UNSAT",
        "local": local,
        "joint_menu_after_local_pruning": remaining,
        "branch_attempts": 0,
        "union_conflicts": 0,
    }
    if not remaining:
        return receipt

    unions = (ParityUnion(label_count), ParityUnion(label_count))
    chosen = []

    def visit(index):
        check_time(deadline)
        if index == len(bodies):
            origins, parts = zip(*chosen)
            return {
                "origins": origins,
                "partitions": parts,
                "colors_by_glyph": [
                    [union.root_color(glyph)[1] for glyph in range(label_count)]
                    for union in unions
                ],
            }
        partition_ids = (0,) if index == 0 else (0, 1)
        for origin, edges in options[index]:
            for partition in partition_ids:
                check_time(deadline)
                receipt["branch_attempts"] += 1
                union = unions[partition]
                mark = len(union.history)
                witness = None
                if all(union.separate(a, b) for a, b, _ in edges):
                    chosen.append((origin, partition))
                    witness = visit(index + 1)
                    chosen.pop()
                else:
                    receipt["union_conflicts"] += 1
                union.rollback(mark)
                if witness is not None:
                    return witness
        return None

    try:
        witness = visit(0)
    except TimeoutError:
        receipt["status"] = "UNKNOWN"
    else:
        if witness is not None:
            receipt.update(status="SAT", witness=witness)
    return receipt


def replay_pairs(body):
    return tuple(tuple(zip(body[origin::2], body[origin + 1::2])) for origin in ORIGINS)


def replay_bipartite(edges):
    """Independent stack traversal, with proposed colours checked on arrival."""
    graph = {}
    for left, right in edges:
        graph.setdefault(left, set()).add(right)
        graph.setdefault(right, set()).add(left)
    colors = {}
    for root in graph:
        if root in colors:
            continue
        pending = [(root, 0)]
        while pending:
            glyph, color = pending.pop()
            if glyph in colors:
                if colors[glyph] != color:
                    return False
                continue
            colors[glyph] = color
            pending.extend((other, 1 - color) for other in graph[glyph])
    return True


def verify_cycle(body, origin, cycle):
    glyphs = cycle["glyphs"]
    starts = cycle["body_starts"]
    assert len(glyphs) == len(starts) + 1 and len(starts) % 2 == 1
    assert glyphs[0] == glyphs[-1] and len(set(glyphs[:-1])) == len(starts)
    for (a, b), start in zip(zip(glyphs, glyphs[1:]), starts):
        assert origin <= start < len(body) - 1 and start % 2 == origin
        assert (a, b) in (tuple(body[start:start + 2]), tuple(body[start:start + 2][::-1]))


def verify_witness(bodies, witness):
    origins = witness["origins"]
    parts = witness["partitions"]
    colors = witness["colors_by_glyph"]
    assert len(origins) == len(parts) == len(bodies) and len(colors) == 2
    for body, origin, part in zip(bodies, origins, parts):
        assert origin in ORIGINS and part in (0, 1)
        chart = colors[part]
        for a, b in replay_pairs(body)[origin]:
            assert chart[a] in (0, 1) and chart[b] == 1 - chart[a]


def replay_local(bodies, receipt, deadline):
    admissible = []
    for body, records in zip(bodies, receipt["local"]):
        check_time(deadline)
        options = []
        for origin, (edges, record) in enumerate(zip(replay_pairs(body), records)):
            cycle = record["odd_cycle"]
            assert replay_bipartite(edges) == (cycle is None)
            assert len(edges) == record["pair_occurrences"]
            assert len({frozenset(edge) for edge in edges}) == record["distinct_edges"]
            if cycle is None:
                options.append(edges)
            else:
                verify_cycle(body, origin, cycle)
        admissible.append(options)
    if receipt["status"] == "SAT":
        verify_witness(bodies, receipt["witness"])
    return admissible


def replay_joint(admissible, deadline):
    tested = 0
    for edges_by_body in product(*admissible):
        for others in product((0, 1), repeat=len(admissible) - 1):
            check_time(deadline)
            tested += 1
            unions = ([], [])
            for part, edges in zip((0,) + others, edges_by_body):
                unions[part].extend(edges)
            if all(map(replay_bipartite, unions)):
                return {"status": "SAT", "assignments_replayed": tested}
    return {"status": "UNSAT", "assignments_replayed": tested}


TINY_COLORS = tuple((0,) + bits for bits in product((0, 1), repeat=3))


def tiny_oracle(bodies):
    fits = [
        [any(all(chart[a] != chart[b] for a, b in edges) for edges in replay_pairs(body))
         for body in bodies]
        for chart in TINY_COLORS
    ]
    return any(all(a or b for a, b in zip(left, right))
               for left, right in product(fits, repeat=2))


def draw_other(rng, alphabet_size, previous):
    if previous is None:
        return rng.randrange(alphabet_size)
    draw = rng.randrange(alphabet_size - 1)
    return draw + (draw >= previous)


def tiny_body(rng, length):
    body = []
    for _ in range(length):
        body.append(draw_other(rng, 4, body[-1] if body else None))
    return tuple(body)


def qualify_tiny():
    word_count = origin_rejections = 0
    for length in range(1, 9):
        for body in product(range(4), repeat=length):
            if not no_doubles(body):
                continue
            word_count += 1
            _, records = local_options(body)
            for origin, (edges, record) in enumerate(zip(replay_pairs(body), records)):
                expected = any(all(chart[a] != chart[b] for a, b in edges)
                               for chart in TINY_COLORS)
                cycle = record["odd_cycle"]
                assert expected == (cycle is None)
                if cycle is not None:
                    verify_cycle(body, origin, cycle)
                    origin_rejections += 1

    rng = random.Random(TINY_SEED)
    counts = Counter()
    fixtures = {}
    packets = [tuple(tiny_body(rng, rng.randint(3, 16)) for _ in range(rng.randint(2, 5)))
               for _ in range(256)]
    for bodies in packets:
        receipt = solve(bodies, 4, float("inf"))
        assert (receipt["status"] == "SAT") == tiny_oracle(bodies)
        replay_local(bodies, receipt, float("inf"))
        counts[receipt["status"]] += 1

    forced = []
    for center in range(3):
        u, v = (glyph for glyph in range(3) if glyph != center)
        forced.append((center, u, v, center, u, center, v, center))
    for name, bodies, expected in (
        ("both_origins_blocked", [(0, 1, 2, 0, 1, 2, 0)], "UNSAT"),
        ("requires_two_partitions", forced[:2], "SAT"),
        ("requires_three_partitions", forced, "UNSAT"),
    ):
        receipt = solve(bodies, 4, float("inf"))
        assert receipt["status"] == expected
        assert tiny_oracle(bodies) == (expected == "SAT")
        admissible = replay_local(bodies, receipt, float("inf"))
        if name != "both_origins_blocked":
            assert all(len(options) == 1 for options in admissible)
            assert receipt["union_conflicts"] >= 1
        if expected == "SAT":
            assert len(set(receipt["witness"]["partitions"])) == 2
        fixtures[name] = receipt
    return {
        "single_bodies": word_count,
        "local_origin_checks": word_count * 2,
        "local_cycles_replayed": origin_rejections,
        "packet_seed": TINY_SEED,
        "packet_counts": dict(counts),
        "fixtures": fixtures,
    }


def make_plant(index):
    seed = PLANT_SEED + index
    rng = random.Random(seed)
    labels = list(range(LABELS))
    splits = []
    while len(splits) < 2:
        rng.shuffle(labels)
        split = set(labels[:41])
        if split not in splits:
            splits.append(split)
    colors = [[int(glyph not in split) for glyph in range(LABELS)] for split in splits]
    parts = [[tuple(glyph for glyph, color in enumerate(chart) if color == side)
              for side in ORIGINS] for chart in colors]
    origins = [origin ^ (index % 2) for origin in PLANT_ORIGINS]
    partitions = [(index + j) % 2 for j in range(len(LENGTHS))]
    bodies = []
    for length, origin, part in zip(LENGTHS, origins, partitions):
        body = [rng.randrange(LABELS)] if origin else []
        while len(body) + 1 < length:
            first = draw_other(rng, LABELS, body[-1] if body else None)
            second = rng.choice(parts[part][1 - colors[part][first]])
            body.extend((first, second))
        if len(body) < length:
            body.append(draw_other(rng, LABELS, body[-1]))
        bodies.append(body)
    assert tuple(map(len, bodies)) == LENGTHS and all(map(no_doubles, bodies))
    witness = {"origins": origins, "partitions": partitions, "colors_by_glyph": colors}
    verify_witness(bodies, witness)
    return seed, bodies, witness


def qualify_plants():
    rows = []
    for index in range(16):
        seed, bodies, planted = make_plant(index)
        began = perf_counter()
        receipt = solve(bodies, LABELS, began + CAP)
        assert receipt["status"] == "SAT", (seed, receipt["status"])
        replay_local(bodies, receipt, began + CAP)
        receipt.update(seed=seed, planted=planted, elapsed_s=perf_counter() - began)
        rows.append(receipt)
    return rows


def read_eyes():
    sheet = published_sheet()
    companion = json.loads(JSON_PATH.read_text(encoding="utf-8"))["messages"]
    assert tuple(sheet) == ORDER and set(companion) == set(ORDER)
    assert all(sheet[name] == companion[name]["values"] for name in ORDER)
    bodies = [sheet[name][1:] for name in ORDER]
    assert tuple(map(len, bodies)) == LENGTHS
    assert {glyph for body in bodies for glyph in body} == set(range(LABELS))
    assert all(map(no_doubles, bodies))
    hashes = {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
              for path in (CSV_PATH, JSON_PATH)}
    return bodies, hashes, [sheet[name][0] for name in ORDER]


def check_packet(bodies, deadline, independent_joint=False):
    receipt = solve(bodies, LABELS, deadline)
    try:
        admissible = replay_local(bodies, receipt, deadline)
        if independent_joint and receipt["status"] != "UNKNOWN":
            replay = replay_joint(admissible, deadline)
            assert replay["status"] == receipt["status"]
            receipt["independent_joint"] = replay
        check_time(deadline)
    except TimeoutError:
        receipt["status"] = "UNKNOWN"
        receipt.pop("witness", None)
    return receipt


def null_packet(bodies, histograms, index):
    seed = NULL_SEED + index
    rng = random.Random(seed)
    began = perf_counter()
    deadline = began + CAP
    shuffled = []
    attempts = []
    try:
        for body in bodies:
            proposal = list(body)
            used = 0
            while True:
                check_time(deadline)
                rng.shuffle(proposal)
                used += 1
                if no_doubles(proposal):
                    break
            attempts.append(used)
            shuffled.append(proposal)
        assert tuple(map(len, shuffled)) == LENGTHS
        assert all(map(no_doubles, shuffled))
        assert list(map(Counter, shuffled)) == histograms
        receipt = check_packet(shuffled, deadline)
    except TimeoutError:
        receipt = {"status": "UNKNOWN"}
    receipt.update(seed=seed, shuffle_attempts=attempts, elapsed_s=perf_counter() - began)
    return receipt


def write_receipt(filename, record, compact=False):
    options = {"separators": (",", ":")} if compact else {"indent": 2}
    (OUTPUT / filename).write_text(json.dumps(record, **options) + "\n", encoding="utf-8")


def main():
    began = perf_counter()
    tiny = qualify_tiny()
    plants = qualify_plants()
    control_seconds = perf_counter() - began
    bodies, hashes, discarded_frames = read_eyes()
    eye_begin = perf_counter()
    eyes = check_packet(bodies, eye_begin + CAP, independent_joint=True)
    eyes["elapsed_s"] = perf_counter() - eye_begin

    null_begin = perf_counter()
    histograms = list(map(Counter, bodies))
    null_rows = [null_packet(bodies, histograms, index) for index in range(NULL_COUNT)]
    counts = Counter(row["status"] for row in null_rows)
    lower_p = (1 + counts["SAT"]) / (NULL_COUNT + 1)
    upper_p = (1 + counts["SAT"] + counts["UNKNOWN"]) / (NULL_COUNT + 1)
    if eyes["status"] == "UNSAT":
        verdict, rank = "NOTHING", [1.0, 1.0]
    elif eyes["status"] == "UNKNOWN":
        verdict, rank = "UNCLEAR", None
    else:
        rank = [lower_p, upper_p]
        verdict = "SIGNAL" if upper_p <= .05 else "NOTHING" if lower_p > .05 else "UNCLEAR"

    summary = {
        "input_sha256": hashes,
        "natural_order": NAMES,
        "body_lengths": LENGTHS,
        "discarded_raw_index_0": discarded_frames,
        "label_count": LABELS,
        "max_joint_menu": 2 ** (2 * len(bodies) - 1),
        "packet_cap_s": CAP,
        "control_seconds": control_seconds,
        "tiny": tiny,
        "plant_count": len(plants),
        "eye": eyes,
        "null_seconds": perf_counter() - null_begin,
        "null_counts": {status: counts[status] for status in ("SAT", "UNSAT", "UNKNOWN")},
        "null_survival_bounds": [counts["SAT"] / NULL_COUNT,
                                 (counts["SAT"] + counts["UNKNOWN"]) / NULL_COUNT],
        "eye_upper_rank_bounds": rank,
        "verdict": verdict,
        "elapsed_s": perf_counter() - began,
    }
    OUTPUT.mkdir(parents=True, exist_ok=True)
    write_receipt("screen.json", summary)
    write_receipt("plants.json", plants, compact=True)
    write_receipt("nulls.json", null_rows, compact=True)
    print(json.dumps({
        "eye": eyes["status"],
        "eye_admissible_origins_by_body": [
            [origin for origin, record in enumerate(row) if record["odd_cycle"] is None]
            for row in eyes["local"]
        ],
        "null_counts": summary["null_counts"],
        "verdict": verdict,
        "elapsed_s": round(summary["elapsed_s"], 3),
    }))


if __name__ == "__main__":
    main()
