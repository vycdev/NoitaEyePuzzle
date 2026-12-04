"""W212 training-only selection and physical-body escape scoring."""

from collections import Counter
from dataclasses import dataclass
from itertools import combinations, product
from math import comb
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[3]
sys.path.append(str(ROOT / "scripts/work/W148"))
from fit import removed_blocks


ORDER = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
LABELS = tuple(range(83))
MODES = ("linked", "constant")


@dataclass(frozen=True)
class Leg:
    body: str
    core: tuple
    halo: tuple


PAIRS = {
    "P01": (Leg("E1", (52, 77), (77, 81)), Leg("E2", (64, 89), (89, 93))),
    "P02": (Leg("W1", (61, 86), (57, 61)), Leg("E2", (36, 61), (32, 36))),
    "P09": (Leg("E4", (67, 101), (63, 67)), Leg("W4", (70, 104), (66, 70))),
    "P18": (Leg("W4", (33, 66), (66, 70)), Leg("E5", (32, 65), (65, 69))),
}
TRAIN = ("P01", "P02")
TRANSFER = ("P09", "P18")


def bijection(left, right):
    assert len(left) == len(right)
    forward, reverse = {}, {}
    for a, b in zip(left, right):
        assert forward.get(a, b) == b and reverse.get(b, a) == a
        forward[a], reverse[b] = b, a
    return forward, reverse


def aligns(left, right, forward, reverse):
    if len(left) != len(right):
        return ()
    arrows = set(zip(left, right))
    if any(forward.get(a) != b or reverse.get(b) != a for a, b in arrows):
        return ()
    return sorted(arrows)


def placements(panel, legs, maps):
    halos = [panel[leg.body][slice(*leg.halo)] for leg in legs]
    choices = []
    for a, b in product(range(3), repeat=2):
        left, right = halos
        kept_left = left[:a] + left[a + 2:]
        kept_right = right[:b] + right[b + 2:]
        arrows = aligns(kept_left, kept_right, *maps)
        if len(arrows) >= 2:
            must = frozenset((left[a], right[b]))
            banned = frozenset(left[:a] + left[a + 1:] + right[:b] + right[b + 1:])
            choices.append((a, b, must, banned))
    return choices


def pools_for(choices, core_labels, labels):
    candidates = set()
    for joint in product(*choices):
        required = set().union(*(row[2] for row in joint))
        prohibited = core_labels.union(*(row[3] for row in joint))
        if required & prohibited or len(required) > 3 or not required <= labels:
            continue
        for extra in combinations(sorted(labels - required - prohibited), 3 - len(required)):
            candidates.add(tuple(sorted(required.union(extra))))
    return sorted(candidates)


class Registration:
    def __init__(self, panel, names):
        self.names = names
        self.panel = panel
        self.maps = {}
        self.legs_by_body = {}
        self.core_labels = set()
        for name in names:
            legs = PAIRS[name]
            cores = [panel[leg.body][slice(*leg.core)] for leg in legs]
            self.maps[name] = bijection(*cores)
            for leg, core in zip(legs, cores):
                self.legs_by_body.setdefault(leg.body, []).append(leg)
                self.core_labels.update(core)
        self.choices = {
            name: placements(panel, PAIRS[name], self.maps[name]) for name in self.names
        }

    def reductions(self, pool, mode):
        reductions = {}
        invalid = {}
        for body, legs in self.legs_by_body.items():
            glyphs = self.panel[body]
            blocks = removed_blocks(glyphs, pool, mode)
            if blocks is None:
                invalid[body] = "body_parse"
                continue
            for leg in legs:
                core_lo, core_hi = leg.core
                if any(start < core_hi and core_lo < end for start, end in blocks):
                    invalid[body] = "core_deletion"
                    break
            if body in invalid:
                continue
            for leg in legs:
                lo, hi = leg.halo
                hits = [(a, b) for a, b in blocks if a < hi and lo < b]
                if any(a < lo or b > hi for a, b in hits):
                    reductions[leg] = None
                    continue
                kept = [i for i in range(lo, hi) if not any(a <= i < b for a, b in hits)]
                reductions[leg] = {"kept": kept, "glyphs": [glyphs[i] for i in kept], "blocks": hits}
        return reductions, invalid

    def trials(self, pool, mode, names=None):
        names = self.names if names is None else names
        if pool is None:
            return {name: {"reason": "no_nominee"} for name in names}
        reductions, invalid = self.reductions(frozenset(pool), mode)
        trials = {}
        for name in names:
            legs = PAIRS[name]
            reasons = [invalid[leg.body] for leg in legs if leg.body in invalid]
            if reasons:
                trials[name] = {"reason": reasons[0]}
                continue
            kept = [reductions[leg] for leg in legs]
            if None in kept:
                trials[name] = {"reason": "halo_crossing"}
                continue
            left, right = kept
            if (len(left["kept"]) != len(right["kept"]) or len(left["kept"]) < 2
                    or not (left["blocks"] or right["blocks"])):
                trials[name] = {"reason": "halo_width_or_no_block"}
                continue
            arrows = aligns(left["glyphs"], right["glyphs"], *self.maps[name])
            if len(arrows) < 2:
                trials[name] = {"reason": "core_map"}
                continue
            trials[name] = {"reason": "pass", "legs": kept, "arrows": arrows}
        return trials


def select(panel, labels=LABELS):
    registered = Registration(panel, TRAIN)
    labels = set(labels)
    single = {name: pools_for([choices], registered.core_labels, labels)
              for name, choices in registered.choices.items()}
    shortlist = sorted(set(single[TRAIN[0]]) & set(single[TRAIN[1]]))
    full_rows = {}
    for mode in MODES:
        passing = {}
        for name, candidates in single.items():
            passing[name] = {}
            for pool in candidates:
                row = registered.trials(pool, mode, names=(name,))[name]
                if row["reason"] == "pass":
                    passing[name][pool] = row
        joint = sorted(set(passing[TRAIN[0]]) & set(passing[TRAIN[1]]))
        ranks = {pool: sum(len(passing[name][pool]["arrows"]) for name in TRAIN)
                 for pool in joint}
        best = max(ranks.values(), default=None)
        tops = [pool for pool in joint if ranks[pool] == best]
        nominee = tops[0] if len(tops) == 1 else None
        full_rows[mode] = {
            "nominee": nominee,
            "best": best,
            "tops": tops,
            "pair_pass_counts": {name: len(rows) for name, rows in passing.items()},
            "pair_pass_candidates": {name: sorted(rows) for name, rows in passing.items()},
            "joint_passes": len(joint),
            "nominee_aligned": {name: passing[name][nominee] for name in TRAIN}
            if nominee is not None else {},
        }
    return {
        "universe": comb(len(labels), 3),
        "physical_opportunities": {name: 9 for name in TRAIN},
        "map_opportunities": {name: len(rows) for name, rows in registered.choices.items()},
        "pair_shortlist": {name: len(rows) for name, rows in single.items()},
        "joint_shortlist": len(shortlist),
        "modes": full_rows,
    }


def transfer(panel, training):
    registered = Registration(panel, TRANSFER)
    linked, constant = (training["modes"][mode]["nominee"] for mode in MODES)
    trials = {
        "linked": registered.trials(linked, "linked"),
        "constant": registered.trials(constant, "constant"),
        "constant_linked_pool": registered.trials(linked, "constant"),
    }
    return {
        "physical_opportunities": {name: 9 for name in TRANSFER},
        "map_opportunities": {name: len(rows) for name, rows in registered.choices.items()},
        "passes": {mode: sum(row["reason"] == "pass" for row in rows.values())
                   for mode, rows in trials.items()},
        "trials": trials,
    }


def panel_slice(panel, names):
    return {leg.body: panel[leg.body] for name in names for leg in PAIRS[name]}


def summarize_rows(rows):
    return {mode: dict(sorted(Counter(row["transfer"]["passes"][mode] for row in rows).items()))
            for mode in ("linked", "constant", "constant_linked_pool")}
