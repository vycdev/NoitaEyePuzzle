"""Test whether a score-leading bank already fails an exact one-row path check."""
from collections import defaultdict
from itertools import combinations, permutations
from random import Random

from ft1578_runtime import read
import ho1783_run as h
from sp1788_paths import forced_edge, pairs

from js1789_audit import fill
from js1789_replay import OUT, setup, stage
from js1789_run import packet_for, prefix, unseal


def one_row(yes, no, n):
    support = {p for (a, b) in yes if a != b for p in (a, b)}
    support.update(a for a, b in no if a == b)
    fixed = {a for a, b in yes if a == b}
    if len(support) > 4 or support & fixed or yes & no:
        return False
    if not support:
        return True
    source = dict(yes)
    inverse = {b: a for a, b in yes}
    if len(source) != len(yes) or len(inverse) != len(yes):
        return False
    available = sorted(set(range(n)) - support - fixed)
    for size in (3, 4):
        if size < len(support):
            continue
        for additions in combinations(available, size - len(support)):
            sites = sorted(support.union(additions))
            if size == 3:
                a, b, c = sites
                moves = (((a, b), (b, c), (c, a)), ((a, c), (c, b), (b, a)))
            else:
                a, b, c, d = sites
                moves = (((a, b), (b, a), (c, d), (d, c)),
                         ((a, c), (c, a), (b, d), (d, b)),
                         ((a, d), (d, a), (b, c), (c, b)))
            for row in moves:
                changed = set(row)
                if not (changed & no) and all((a, b) in changed for a, b in yes if a != b):
                    return True
    return False


def obstruction(source_paths, bank, n=83):
    positives, negatives = defaultdict(set), defaultdict(set)
    for a, b, t, u, equal, _, hops in source_paths:
        if len(hops) != 1:
            continue
        row, clock, direction = hops[0]
        edge = forced_edge((bank[a] + t) % n, (bank[b] + u) % n, clock, direction)
        (positives if equal else negatives)[row].add(edge)
    for row in sorted(positives.keys() | negatives.keys()):
        yes, no = positives[row], negatives[row]
        if not one_row(yes, no, n):
            return dict(row=row, required=sorted(yes), forbidden_diagonal=sorted(a for a, b in no if a == b),
                        forbidden_edges=len(no), overlap=sorted(yes & no))
    return None


def row_oracle():
    size = 6
    lawful = []
    for move in permutations(range(size)):
        support = {a for a, b in enumerate(move) if a != b}
        if len(support) in (0, 3) or (len(support) == 4 and all(move[move[a]] == a for a in support)):
            lawful.append(set(enumerate(move)))
    rng = Random(1789127)
    edges = [(a, b) for a in range(size) for b in range(size)]
    for _ in range(96):
        yes = set(rng.sample(edges, rng.randrange(5)))
        no = set(rng.sample(edges, rng.randrange(12)))
        assert one_row(yes, no, size) == any(yes <= p and not (no & p) for p in lawful)
    return dict(cards=size, lawful_rows=len(lawful), tested_constraints=96)


def diagnose():
    setup()
    stage("DIAGNOSIS")
    dev = read(OUT / "DEVELOPMENT.json")["cases"]
    stage1 = read(OUT / "STAGE1.json")
    hold = stage1.get("cases", {}) if stage1 else {}
    seals = read(OUT / "HOLDOUT_SEALS.json")
    rows = {}
    for tag, grade in (dev | hold).items():
        if grade["status"] != "RANKED":
            continue
        packet = packet_for(tag) if tag in dev else unseal(tag, seals["draws"][tag])["packet"]
        short = prefix(packet, h.CUTS)
        source_paths = tuple(pairs(short))
        actual = fill(grade["true_used_sites"], grade["used"], packet["a"])
        assert obstruction(source_paths, actual) is None, tag
        best = fill(grade["best_used_sites"], grade["used"], packet["a"])
        origin = packet["sites"][grade["anchor"]]
        ever_used = {x for body in packet["crib"] for x in body}
        unused_changes = [x for x in range(packet["a"])
                          if x not in ever_used and best[x] != (packet["sites"][x] - origin) % 83]
        rows[tag] = dict(split=grade["split"], best_obstruction=obstruction(source_paths, best),
                         known_row_equivalence=grade["best_full_replay"] is not None,
                         unused_fillers_changed=unused_changes)
    h.checkpoint("DIAGNOSIS", status="COMPLETE", cases=rows, oracle=row_oracle(),
                 scope="Exact single-nonzero-update card paths. No obstruction leaves feasibility unresolved.")


if __name__ == "__main__":
    diagnose()
