"""W090's fixed six-leaf quartet screen and synthetic qualification."""

import argparse
import csv
import hashlib
import json
import random
import subprocess
import time
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
NOTE = ROOT / "notes/work/WORK_W090.md"
RESULT = ROOT / "results/work/W090"
CSV = ROOT / "data/derived/trigrams.csv"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3")
LEAVES = tuple(range(6))
QUARTETS = tuple(combinations(LEAVES, 4))
PATTERNS = ((0, 1, 2, 3), (0, 2, 1, 3), (0, 3, 1, 2))
SYNTHETIC_SEED = 9002133
NULL_SEED = 9002134
NULL_REPLICATES = 199
UNROTATED_PREFIX = 25


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def protocol_digest(heading):
    body = NOTE.read_text().split(f"\n## {heading}\n", 1)[1].split("\n## ", 1)[0].strip()
    return hashlib.sha256(body.encode()).hexdigest()


def save(name, value):
    (RESULT / name).write_text(json.dumps(value, indent=2) + "\n")


@lru_cache(maxsize=None)
def leaves(tree):
    if isinstance(tree, int):
        return (tree,)
    return tuple(sorted(leaves(tree[0]) + leaves(tree[1])))


def branch(left, right):
    return (left, right) if leaves(left)[0] < leaves(right)[0] else (right, left)


def newick(tree):
    if isinstance(tree, int):
        return str(tree)
    return f"({newick(tree[0])},{newick(tree[1])})"


@lru_cache(maxsize=None)
def generate_trees(taxa):
    if len(taxa) == 1:
        return taxa
    result = []
    for size in range(len(taxa) - 1):
        for extra in combinations(taxa[1:], size):
            left = (taxa[0],) + extra
            right = tuple(leaf for leaf in taxa if leaf not in left)
            result.extend((a, b) for a in generate_trees(left) for b in generate_trees(right))
    return tuple(result)


def paths(tree, path=()):
    yield path, tree
    if not isinstance(tree, int):
        for i, child in enumerate(tree):
            yield from paths(child, path + (i,))


def prune(tree, path):
    child, *tail = path
    sibling = tree[1 - child]
    if not tail:
        return sibling
    return branch(prune(tree[child], tail), sibling)


def graft(tree, path, subtree):
    if not path:
        return branch(tree, subtree)
    child, *tail = path
    return branch(graft(tree[child], tail, subtree), tree[1 - child])


def neighbors(tree):
    result = {}
    for path, detached in paths(tree):
        if not path:
            continue
        rest = prune(tree, path)
        for end, target in paths(rest):
            moved = graft(rest, end, detached)
            if moved != tree:
                result.setdefault(moved, (leaves(detached), leaves(target)))
    return result


def split_id(quad, pattern):
    a, b, c, d = (quad[i] for i in pattern)
    return f"{a}{b}|{c}{d}"


def split_signature(tree):
    clades = [set(leaves(node)) for path, node in paths(tree) if path]
    result = []
    for quad in QUARTETS:
        four = set(quad)
        possible = {frozenset(four & clade) for clade in clades if len(four & clade) == 2}
        selected = [split_id(quad, pattern) for pattern in PATTERNS
                    if (frozenset((quad[pattern[0]], quad[pattern[1]])) in possible or
                        frozenset((quad[pattern[2]], quad[pattern[3]])) in possible)]
        assert len(selected) == 1
        result.append(selected[0])
    return tuple(result)


class TreeBank:
    def __init__(self):
        self.trees = sorted(generate_trees(LEAVES), key=newick)
        self.names = [newick(tree) for tree in self.trees]
        index = {tree: i for i, tree in enumerate(self.trees)}
        self.support = defaultdict(int)
        self.signatures = [split_signature(tree) for tree in self.trees]
        self.moves = []
        self.move_masks = []
        self.full = (1 << len(self.trees)) - 1
        for i, tree in enumerate(self.trees):
            for split in self.signatures[i]:
                self.support[split] |= 1 << i
            links = {index[moved]: move for moved, move in neighbors(tree).items()}
            self.moves.append(links)
            self.move_masks.append(sum(1 << j for j in links))
        assert len(self.trees) == len(index) == 945
        assert len(set(self.signatures)) == 105 and len(self.support) == 45

    def candidates(self, splits):
        candidates = self.full
        for split in splits:
            candidates &= self.support[split]
        return candidates

    def witness(self, left, right):
        while left:
            lowest = left & -left
            i = lowest.bit_length() - 1
            reached = self.move_masks[i] & right
            if reached:
                j = (reached & -reached).bit_length() - 1
                cut, target = self.moves[i][j]
                return dict(left=self.names[i], right=self.names[j], cut=list(cut),
                            graft_into=list(target))
            left ^= lowest
        return None


def split_sites(bodies, cuts, window=None):
    sides = defaultdict(list), defaultdict(list)
    for quad in QUARTETS:
        horizon = min(len(bodies[i]) for i in quad)
        for clock in range(horizon):
            side = [clock < cuts[i] for i in quad]
            if any(side) and not all(side):
                continue
            if window is not None:
                distances = [abs(2 * (clock - cuts[i]) + 1) for i in quad]
                if max(distances) > 2 * window:
                    continue
            row = [bodies[i][clock] for i in quad]
            for pattern in PATTERNS:
                a, b, c, d = (row[i] for i in pattern)
                if a == b and c == d and a != c:
                    sides[int(not side[0])][split_id(quad, pattern)].append(clock)
                    break
    return [{split: sorted(clocks) for split, clocks in sorted(side.items())} for side in sides]


def count(mask):
    return bin(mask).count("1")


def evaluate(bank, sites):
    split_counts = [len(side) for side in sites]
    masks = [bank.candidates(side) for side in sites]
    adequate = min(split_counts) >= 4
    joint = masks[0] & masks[1]
    witness = bank.witness(*masks) if adequate and not joint else None
    return dict(splits=split_counts, clocks=[len({t for clocks in side.values() for t in clocks})
                                           for side in sites],
                incidences=[sum(map(len, side.values())) for side in sites],
                supporting_trees=list(map(count, masks)), combined_trees=count(joint),
                adequate=adequate, witness=witness, score=min(split_counts) if witness else 0)


def label_site(rng, split, previous, alphabet=83):
    first, second = split.split("|")
    groups = [tuple(map(int, pair)) for pair in (first, second)]
    groups.extend((i,) for i in LEAVES if str(i) not in first + second)
    while True:
        row = [None] * 6
        for group, value in zip(groups, rng.sample(range(alphabet), 4)):
            for i in group:
                row[i] = value
        if all(a != b for a, b in zip(row, previous)):
            return row


def synthetic(bank):
    rng = random.Random(SYNTHETIC_SEED)
    packets = {}
    for arm in ("one_move", "fixed", "distant"):
        packets[arm] = []
        for _ in range(8):
            left = rng.randrange(945)
            if arm == "one_move":
                right = rng.choice(sorted(bank.moves[left]))
            elif arm == "fixed":
                right = left
            else:
                right = rng.randrange(945)
                while right == left or right in bank.moves[left]:
                    left, right = rng.randrange(945), rng.randrange(945)
            rows = []
            sampled = []
            previous = [None] * 6
            for i in (left, right):
                for _ in range(60):
                    split = rng.choice(bank.signatures[i])
                    previous = label_site(rng, split, previous)
                    sampled.append(split)
                    rows.append(previous)
            sites = split_sites(tuple(zip(*rows)), (60,) * 6)
            assert sum(sum(map(len, side.values())) for side in sites) == 120
            packets[arm].append(dict(truth=[bank.names[i] for i in (left, right)],
                                     sampled_splits=sampled, rows=rows,
                                     result=evaluate(bank, sites)))
    counts = {arm: sum(bool(packet["result"]["score"]) for packet in group)
              for arm, group in packets.items()}
    return dict(seed=SYNTHETIC_SEED, positive_counts=counts, packets=packets,
                qualified=counts["one_move"] >= 6 and counts["fixed"] <= 1 and counts["distant"] <= 1)


def read_csv():
    with CSV.open(newline="") as handle:
        lists = {name: [] for name in NAMES}
        for row in csv.DictReader(handle):
            name = row["message"]
            if name in lists:
                value = int(row["value"])
                assert int(row["index"]) == len(lists[name])
                assert int(row["digits_base5"], 5) == value
                lists[name].append((int(row["row_pair"]), value))
    assert all(entries[0] == (0, 66) for entries in lists.values())
    bodies = tuple(tuple(value for _, value in lists[name][1:]) for name in NAMES)
    cuts = tuple(tuple(sum(pair <= k for pair, _ in lists[name][1:]) for name in NAMES)
                 for k in range(3))
    assert all(all(a != b for a, b in zip(body, body[1:])) for body in bodies)
    return bodies, cuts


def rotated(body, shift, prefix=UNROTATED_PREFIX):
    tail = body[prefix:]
    return body[:prefix] + tail[shift:] + tail[:shift]


def valid_shifts(body, prefix=UNROTATED_PREFIX):
    tail = body[prefix:]
    return [i for i in range(len(tail)) if body[prefix - 1] != tail[i]
            and (i == 0 or tail[-1] != tail[0])]


def eye(bank):
    qualification = RESULT / "qualification.json"
    replay = json.loads((RESULT / "qualification_replay.json").read_text())
    assert replay["qualification_sha256"] == digest(qualification)
    assert replay["qualified"] is True
    assert json.loads(qualification.read_text())["qualified"] is True
    bodies, cuts = read_csv()
    packets = [split_sites(bodies, cut) for cut in cuts]
    observed = [evaluate(bank, sites) for sites in packets]
    maximum = max(row["score"] for row in observed)
    menus = [valid_shifts(body) for body in bodies]
    assert all(0 in shifts for shifts in menus)
    rng = random.Random(NULL_SEED)
    nulls = []
    for _ in range(NULL_REPLICATES):
        shifts = [rng.choice(menu) for menu in menus]
        control = tuple(rotated(body, shift) for body, shift in zip(bodies, shifts))
        rows = [evaluate(bank, split_sites(control, cut)) for cut in cuts]
        nulls.append(dict(shifts=shifts, scores=[row["score"] for row in rows],
                          adequate=[row["adequate"] for row in rows]))
    null_scores = [max(row["scores"]) for row in nulls]
    numerator = 1 + sum(score >= maximum for score in null_scores)
    denominator = 1 + NULL_REPLICATES
    lead = bool(maximum) and numerator * 20 <= denominator
    return dict(csv_sha256=digest(CSV), seed=NULL_SEED, names=NAMES, body_lengths=list(map(len, bodies)),
                physical_cuts=cuts, observed=observed, sites=packets, observed_maximum=maximum,
                valid_shift_counts=list(map(len, menus)), nulls=nulls,
                null_max_histogram=dict(sorted(Counter(null_scores).items())),
                inclusive_tail=[numerator, denominator], lead_before_witness_replay=lead)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("synthetic", "eye"))
    stage = parser.parse_args().stage
    started = utc()
    clock = time.perf_counter()
    bank = TreeBank()
    payload = synthetic(bank) if stage == "synthetic" else eye(bank)
    payload.update(started_utc=started, ended_utc=utc(), wall_seconds=time.perf_counter() - clock,
                   protocol_sha256=protocol_digest("Test as fixed before running"),
                   screen_sha256=digest(Path(__file__)))
    save("qualification.json" if stage == "synthetic" else "eye.json", payload)
    keys = ("positive_counts", "qualified") if stage == "synthetic" else (
        "observed", "observed_maximum", "null_max_histogram", "inclusive_tail")
    print(json.dumps({key: payload[key] for key in keys + ("wall_seconds",)}, indent=2))


if __name__ == "__main__":
    main()
