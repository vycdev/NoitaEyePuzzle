"""Score the fixed menu and its conditional tree-preserving controls."""

import argparse
from collections import Counter
from dataclasses import dataclass
import hashlib
from itertools import combinations
import json
from os.path import commonprefix
import sys
import time

from plants import paired, verify
from protocol import (
    CLASSES, COORDINATES, DRAWS, FLANK, GREETING, HELD, LENGTHS, NAMES, OUT,
    PAIRS, ROOT, TERMS, depths, published_tree, utc,
)


@dataclass(frozen=True)
class Trial:
    long: int
    short: int
    fork: int
    term: str

    def cells(self, packet):
        long, short = packet[self.long], packet[self.short]
        d = self.fork
        end = d + len(self.term)
        return long[d - FLANK:end], long[end:end + FLANK], short[d:d + FLANK]

    def row(self):
        return [NAMES[self.long], NAMES[self.short], self.fork, self.term]


@dataclass(frozen=True)
class Check:
    flank_equalities: int
    greeting: bool
    held_pass: int
    chart: bool

    def witness(self, trial):
        return (self.flank_equalities == FLANK and self.greeting
                and self.held_pass == len(HELD[trial.term]) and self.chart)


def menu(packet, forks, pair_depths):
    eligible = []
    for (a, b), d in pair_depths.items():
        if d not in forks or packet[a][d - FLANK:d] != packet[b][d - FLANK:d]:
            continue
        for long, short in ((a, b), (b, a)):
            for term in TERMS:
                if d + len(term) + FLANK <= len(packet[long]) and d + FLANK <= len(packet[short]):
                    eligible.append(Trial(long, short, d, term))
    return tuple(eligible)


def pattern(items):
    return tuple(items.index(item) for item in items)


def inspect(packet, trial):
    spelling = GREETING + trial.term
    symbols, right, short = trial.cells(packet)
    held_pass = sum(symbols[spelling.index(letter)] == symbols[FLANK + offset]
                    for _, offset, letter in HELD[trial.term])
    return Check(
        sum(a == b for a, b in zip(right, short)),
        pattern(symbols[:FLANK]) == pattern(GREETING),
        held_pass,
        pattern(symbols) == pattern(spelling),
    )


def coherent(packet, a, b):
    tokens = GREETING + a.term + GREETING + b.term
    return pattern(tokens) == pattern(a.cells(packet)[0] + b.cells(packet)[0])


def disjoint(a, b):
    return not {a.long, a.short}.intersection((b.long, b.short))


def evaluate(packet, trials):
    checks = tuple(inspect(packet, trial) for trial in trials)
    witnesses = tuple(trial for trial, check in zip(trials, checks) if check.witness(trial))
    joint = {
        (a, b): len(set(HELD[a.term]).union(HELD[b.term]))
        for a, b in combinations(witnesses, 2)
        if disjoint(a, b) and coherent(packet, a, b)
    }
    return checks, witnesses, joint


def independent_chart(tokens, glyphs):
    contacts = set(zip(tokens, glyphs))
    forward = len({letter for letter, _ in contacts}) == len(contacts)
    reverse = len({glyph for _, glyph in contacts}) == len(contacts)
    return forward and reverse


def replay(packet, forks):
    # Build the pairs independently, test alignment by deleting the term, and
    # represent chart contacts as a bipartite graph with degrees at most one.
    replays = {}
    witnesses = {}
    for a, b in PAIRS:
        d = len(commonprefix([packet[a], packet[b]]))
        if d not in forks:
            continue
        for long, short in ((a, b), (b, a)):
            left, right = packet[long], packet[short]
            for term in TERMS:
                k = len(term)
                if not (d + k + FLANK <= len(left) and d + FLANK <= len(right)):
                    continue
                cut = left[d - FLANK:d] + left[d + k:d + k + FLANK]
                target = right[d - FLANK:d + FLANK]
                assert cut[:FLANK] == target[:FLANK]
                symbols = left[d - FLANK:d + k]
                tokens = GREETING + term
                held_count = 0
                for j, letter in enumerate(term, FLANK):
                    anchors = [i for i in range(j) if tokens[i] == letter]
                    if anchors:
                        held_count += symbols[anchors[0]] == symbols[j]
                trial = Trial(long, short, d, term)
                flags = Check(
                    2 * FLANK - sum(x != y for x, y in zip(cut, target)) - FLANK,
                    independent_chart(GREETING, symbols[:FLANK]),
                    held_count,
                    independent_chart(tokens, symbols),
                )
                replays[trial] = flags
                if cut == target and flags.chart:
                    witnesses[trial] = (tokens, symbols)
    joint = {}
    for a, b in combinations(witnesses, 2):
        if len({a.long, a.short, b.long, b.short}) == 4:
            t1, g1 = witnesses[a]
            t2, g2 = witnesses[b]
            if independent_chart(t1 + t2, g1 + g2):
                joint[a, b] = len({hit for term in (a.term, b.term) for hit in HELD[term]})
    return replays, tuple(witnesses), joint


def checked(packet, trials, forks):
    checks, local, joint = evaluate(packet, trials)
    replay_checks, replay_local, replay_joint = replay(packet, forks)
    assert dict(zip(trials, checks)) == replay_checks
    assert local == replay_local and joint == replay_joint
    return checks, local, joint


def funnel(trials, checks):
    result = {}
    for term in TERMS:
        flags = [check for trial, check in zip(trials, checks) if trial.term == term]
        flanked = [check for check in flags if check.flank_equalities == FLANK]
        greeted = [check for check in flanked if check.greeting]
        predicted = [check for check in greeted if check.held_pass == len(HELD[term])]
        result[term] = {
            "trials": len(flags), "six_right": len(flanked), "plus_greeting": len(greeted),
            "plus_predictions": len(predicted), "plus_chart": sum(c.chart for c in predicted),
            "greeting_alone": sum(c.greeting for c in flags),
            "longest_right_count": max((c.flank_equalities for c in flags), default=0),
        }
    return result


def score(joint):
    return max(joint.values(), default=0)


def synthetic():
    results = {}
    for arm, forks in COORDINATES.items():
        receipts = []
        pair_depths = published_tree(forks)
        for case in range(24):
            plans, chart, pos, neg, rejected = paired(forks, case)
            targets = tuple(Trial(*plan) for plan in plans)
            scores = {}
            for packet, kind in ((pos, "insertion"), (neg, "substitution")):
                verify(packet, chart, plans, forks, kind)
                trials = menu(packet, forks, pair_depths)
                _, local, joint = checked(packet, trials, forks)
                value = score(joint)
                if kind == "insertion":
                    assert set(targets).issubset(local) and value >= 2
                else:
                    assert all(target not in local for target in targets) and value < 2
                scores[kind] = {"joint_score": value, "local": len(local), "trials": len(trials)}
            receipts.append({
                "case": case, "targets": [target.row() for target in targets],
                "rejected_orientation_attempts": rejected, **scores,
            })
        results[arm] = receipts
    return results


def input_and_walk():
    # The W194 modules are import-safe and read only the named Eye tables when
    # called here. Reuse its independently validated move and physical parser.
    sys.path.append(str(ROOT / "scripts/work/W194"))
    from tree_control import prefix_groups, qualification, walk
    from replay import physical_bodies

    path = ROOT / "data/derived/messages.json"
    source = json.loads(path.read_text())["messages"]
    packet = tuple(tuple(source[("east" if name[0] == "E" else "west") + name[1:]]["values"][1:])
                   for name in NAMES)
    assert physical_bodies() == packet
    assert tuple(map(len, packet)) == LENGTHS
    assert set().union(*map(set, packet)) == set(range(CLASSES))
    assert all(row[0] == 66 and all(a != b for a, b in zip(row, row[1:])) for row in packet)
    return packet, prefix_groups, qualification, walk


def audit_shuffles(packet, groups, walk, pair_depths, menus):
    steps = 4096
    histograms = list(map(Counter, packet))
    scored = set()
    for trial in menus["published"]:
        d = trial.fork
        for p in range(d - FLANK, d + len(trial.term) + FLANK):
            scored.add((trial.long, p))
        for p in range(d - FLANK, d + FLANK):
            scored.add((trial.short, p))

    def validate(draw):
        assert all(row[:2] == ref[:2] and all(x != y for x, y in zip(row, row[1:]))
                   for row, ref in zip(draw, packet))
        assert list(map(Counter, draw)) == histograms and depths(draw) == pair_depths

    ancestor, origin_moves = walk(packet, groups, "W226|tree|ancestor", steps)
    validate(ancestor)
    nulls = []
    for draw in range(1, DRAWS + 1):
        shuffled, moves = walk(ancestor, groups, f"W226|tree|{draw}", steps)
        validate(shuffled)
        arms = {}
        for arm, forks in COORDINATES.items():
            checks, local, joint = checked(shuffled, menus[arm], forks)
            arms[arm] = {
                "score": score(joint), "local": len(local),
                "right": sum(c.flank_equalities == FLANK for c in checks),
                "greeting": sum(c.greeting for c in checks),
            }
        nulls.append({
            "draw": draw, "scored_cells_changed": sum(shuffled[i][p] != packet[i][p] for i, p in scored),
            "prefix_moves": moves.get("prefix_move", 0), "tail_moves": moves.get("tail_move", 0), **arms,
        })
    return {"steps": steps, "origin_moves": origin_moves, "scored_cells": len(scored), "draws": nulls}


def pins():
    files = ("data/derived/messages.json", "data/derived/trigrams.csv", "scripts/work/W226/protocol.py",
             "scripts/work/W226/plants.py", "scripts/work/W226/run.py", "scripts/work/W194/tree_control.py",
             "scripts/work/W194/replay.py")
    pinned = {relative: hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() for relative in files}
    note = (ROOT / "notes/work/WORK_W226.md").read_text().split("## What was run", 1)[0].split(
        "## Test as fixed before running", 1
    )[1]
    pinned["WORK_W226 fixed test section"] = hashlib.sha256(note.encode()).hexdigest()
    return pinned


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plants-only", action="store_true")
    args = parser.parse_args()
    started, elapsed, cpu = utc(), time.monotonic(), time.process_time()
    controls = synthetic()
    if args.plants_only:
        print(json.dumps({
            "start": started, "end": utc(), "seconds": time.monotonic() - elapsed,
            "qualified": {arm: len(rows) for arm, rows in controls.items()},
            "holdouts": HELD,
        }))
        return
    packet, prefix_groups, qualification, walk = input_and_walk()
    independently_verified = qualification()
    pair_depths = depths(packet)
    assert pair_depths == published_tree(COORDINATES["published"])
    menus = {arm: menu(packet, forks, pair_depths) for arm, forks in COORDINATES.items()}
    groups = prefix_groups(packet, 2, max(pair_depths.values()))
    nulls = audit_shuffles(packet, groups, walk, pair_depths, menus)
    arms = {}
    for arm, forks in COORDINATES.items():
        trials = menus[arm]
        checks, local, joint = checked(packet, trials, forks)
        value = score(joint)
        at_least = sum(draw[arm]["score"] >= value for draw in nulls["draws"])
        p = (1 + at_least) / (DRAWS + 1)
        arms[arm] = {
            "forks": forks, "menu": len(trials), "funnel": funnel(trials, checks),
            "trials": [[*t.row(), c.flank_equalities, c.greeting, c.held_pass, c.chart]
                       for t, c in zip(trials, checks)],
            "local": [t.row() for t in local], "joint_score": value,
            "joint": [[a.row(), b.row(), count] for (a, b), count in joint.items()],
            "null_at_least": at_least, "p": p, "bonferroni": min(1.0, len(COORDINATES) * p),
        }
    record = {
        "pins": pins(), "start": started, "end": utc(), "seconds": time.monotonic() - elapsed,
        "cpu_seconds": time.process_time() - cpu, "python": sys.version.split()[0],
        "folded_greeting": GREETING, "held_out": HELD,
        "first_inequalities": [[NAMES[a], NAMES[b], d] for (a, b), d in pair_depths.items()],
        "physical_replay": {"raw_cells": sum(LENGTHS) + len(NAMES), "body_cells": sum(LENGTHS)},
        "synthetic": controls, "tiny_w194_walk_checks": independently_verified, "nulls": nulls, "arms": arms,
    }
    (OUT / "screen.json").write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps({arm: {k: item[k] for k in ("menu", "funnel", "joint_score", "p")}
                      for arm, item in arms.items()}))


if __name__ == "__main__":
    main()
