"""Unrestricted-erasure bounds and transfer between different source formulas."""

import argparse
import hashlib
import json
import resource
from collections import Counter
from itertools import product
from random import Random
from time import perf_counter
from typing import NamedTuple

import formulas as f
import replay
from matching import rectangular, token_mask
from run import plant

GRAPH_SEED = 3662266500
PAIR = {("BI", 0): 2, ("BI", 2): 0, ("SHMAKH", 0): 1, ("SHMAKH", 1): 0}


class Occurrence(NamedTuple):
    family: str
    held_span: int
    train_span: int
    text: tuple
    held: tuple
    train: tuple


def from_csv(bodies, plan):
    pairs = [f.cells(bodies, plan, span) for span in plan.spans]
    runs = []
    for h, span in enumerate(plan.spans[3:], 3):
        word, coded = pairs[h]
        for family in dict.fromkeys(anchor for _, anchor in f.anchor_cells(plan.mode, span.formula)):
            train_formula = PAIR[family, span.formula]
            t = plan.order.index(train_formula)
            i_held = [i for i, anchor in f.anchor_cells(plan.mode, span.formula) if anchor == family]
            i_train = [i for i, anchor in f.anchor_cells(plan.mode, train_formula) if anchor == family]
            assert len(i_held) == len(i_train)
            runs.append(Occurrence(family, h, t, tuple(word[i] for i in i_held),
                                   tuple(coded[i] for i in i_held), tuple(pairs[t][1][i] for i in i_train)))
    return tuple(tuple(zip(*pair)) for pair in pairs), sorted(runs)


def from_physical(bodies, plan):
    source = f.CHUNKS if plan.mode else f.LITERALS
    groups = []
    for panel, start, formula in plan.spans:
        groups.append(tuple((token, bodies[panel][start + j]) for j, token in enumerate(source[formula])))
    runs = []
    for family in ("BI", "SHMAKH"):
        containing = [(i, s, source[s.formula].index(family)) for i, s in enumerate(plan.spans)
                      if family in source[s.formula]]
        width = 1 if plan.mode else len(family)
        for (t, train, u), (h, held, v) in product(containing, repeat=2):
            if t >= 3 or h < 3 or train.formula == held.formula:
                continue
            words, coded = zip(*groups[h][v:v + width])
            _, expected = zip(*groups[t][u:u + width])
            runs.append(Occurrence(family, h, t, words, coded, expected))
    return tuple(groups), sorted(runs)


def weight_tallies(groups, runs):
    counts = Counter(f.join(groups))
    train = Counter(f.join(groups[:3]))
    anchor = Counter(edge for run in runs for edge in zip(run.text, run.held) if edge in train)
    cross = Counter((token, held) for run in runs for token, held, expected in
                    zip(run.text, run.held, run.train) if held == expected)
    return counts, train, anchor, cross


def independent_tallies(groups, runs):
    whole = f.join(groups)
    known = f.join(groups[:3])
    active = [(token, held, guide) for run in runs for token, held, guide in
              zip(run.text, run.held, run.train)]
    return (Counter(dict((edge, whole.count(edge)) for edge in set(whole))),
            Counter(dict((edge, known.count(edge)) for edge in set(known))),
            Counter(edge for edge in ((x, y) for x, y, _ in active) if edge in known),
            Counter((x, y) for x, y, z in active if y == z))


def coupled(weights, forced=()):
    primary = token_mask(weights, forced)
    audit, witness = rectangular(weights, forced)
    assert primary == audit
    assert len(set(token for token, _ in witness)) == len(witness)
    assert len(set(glyph for _, glyph in witness)) == len(witness)
    return primary, witness


def summarize(bodies, check_bodies, plan):
    groups, runs = from_csv(bodies, plan)
    checks, checked_runs = from_physical(check_bodies, plan)
    assert groups == checks and runs == checked_runs
    counts, train, anchor, cross = weight_tallies(groups, runs)
    assert (counts, train, anchor, cross) == independent_tallies(checks, checked_runs)
    n = sum(counts.values())
    training_mins = sum(train.values()) - coupled(train)[0]
    local = [len(row) - coupled(Counter(row))[0] for row in groups]
    unconstrained = n - coupled(counts)[0]
    max_any, max_cross = coupled(anchor)[0], coupled(cross)[0]
    best = None
    eligible, audit_eligible = [], []
    complete_bi = [r for r in runs if r.family == "BI" and r.held == r.train]
    complete_sh = [r for r in runs if r.family == "SHMAKH" and r.held == r.train]
    for bi, sh in product(complete_bi, complete_sh):
        forced = set(zip(bi.text, bi.held)) | set(zip(sh.text, sh.held))
        if len(forced) != len({edge[0] for edge in forced}) or len(forced) != len({edge[1] for edge in forced}):
            continue
        if plan.mode and sum(cross[edge] for edge in forced) < 4:
            continue
        eligible.append((bi.held_span, sh.held_span))
        value, witness = coupled(counts, forced)
        retained = [(span, offset) for span, row in enumerate(checks)
                    for offset, eq in enumerate(row) if eq in witness]
        assert len(retained) == value
        assert sum(cross[edge] for edge in witness) >= (8, 4)[plan.mode]
        if best is None or value > best[0]:
            best = (value, {"BI_held_span": bi.held_span, "SHMAKH_held_span": sh.held_span,
                            "erased": [(span, offset) for span, row in enumerate(checks)
                                       for offset, eq in enumerate(row) if eq not in witness]})
    # Audit which restricted problems were eligible by reading the physical equations directly.
    for bi in [row for row in checked_runs if row.family == "BI" and row.held == row.train]:
        for sh in [row for row in checked_runs if row.family == "SHMAKH" and row.held == row.train]:
            pairs = tuple(zip(bi.text, bi.held)) + tuple(zip(sh.text, sh.held))
            plain, encoded = zip(*pairs)
            if replay.signature(plain) != replay.signature(encoded):
                continue
            if plan.mode:
                forecasts = sum(run.held == run.train and (run.text[0], run.held[0]) in pairs
                                for run in checked_runs)
                if forecasts < 4:
                    continue
            audit_eligible.append((bi.held_span, sh.held_span))
    assert eligible == audit_eligible
    return {"equations": n, "erase_unconditional": unconstrained,
            "erase_training_only": training_mins, "erase_local": local,
            "max_any_support": max_any, "max_cross_support": max_cross,
            "both_and_floor_min": None if best is None else n - best[0],
            "both_and_floor_witness": None if best is None else best[1],
            "distances": [(run.family, run.held_span, run.train_span,
                           sum(x != y for x, y in zip(run.held, run.train))) for run in runs],
            "eligible_full_pairs": eligible}


def exhaustive(weights, forced):
    tokens = sorted({token for token, _ in weights})
    options = [[None] + [glyph for x, glyph in weights if x == token] for token in tokens]
    best = -1
    for glyphs in product(*options):
        if len(set(glyph for glyph in glyphs if glyph is not None)) != sum(g is not None for g in glyphs):
            continue
        selected = {(token, glyph) for token, glyph in zip(tokens, glyphs) if glyph is not None}
        if forced <= selected:
            best = max(best, sum(weights[edge] for edge in selected))
    return best


def tiny_graphs():
    tested_forced = 0
    for index in range(96):
        rng = Random(GRAPH_SEED + index)
        tokens, glyphs = "ABCD"[:rng.randrange(2, 5)], range(rng.randrange(2, 6))
        weights = {(token, glyph): rng.randrange(1, 8) for token, glyph in product(tokens, glyphs)
                   if rng.randrange(3)}
        assert exhaustive(weights, set()) == coupled(weights)[0]
        if weights:
            forced = {rng.choice(sorted(weights))}
            assert exhaustive(weights, forced) == coupled(weights, forced)[0]
            tested_forced += 1
    return [96, tested_forced]


def fixtures(lengths, plans):
    records = []
    for i, plan in enumerate(plans):
        base, _, chart, _ = plant(lengths, plan, 200 + i)
        groups, _ = from_csv(base, plan)
        unused = next(g for g in range(83) if g != 66 and all(glyph != g for _, glyph in f.join(groups)))
        faulty, split, collision = ([list(body) for body in base] for _ in range(3))
        for j, span in enumerate(plan.spans):
            if span.formula == 2:
                split[span.panel][span.start] = unused
                if j >= 6:
                    faulty[span.panel][span.start + len(groups[j]) - 1] = unused
            for offset, (token, _) in enumerate(groups[j]):
                if token == ("SHMAKH" if plan.mode else "H"):
                    collision[span.panel][span.start + offset] = chart["BI" if plan.mode else "B"]
        record = [summarize(packet, packet, plan) for packet in (base, faulty, split, collision)]
        assert [x["both_and_floor_min"] for x in record] == [0, 1, None, None]
        assert all(distance > 0 for family, _, _, distance in record[2]["distances"] if family == "BI")
        assert {family for family, _, _, distance in record[3]["distances"] if distance == 0} == {"BI", "SHMAKH"}
        records.append(record)
    return records


def run(started_utc):
    started = perf_counter()
    resource.setrlimit(resource.RLIMIT_CPU, (600, 601))
    protocol = f.NOTE.read_text().split("### Follow-up B —", 1)[1].split("\n### Follow-up", 1)[0]
    protocol = protocol.split("\n## What was run", 1)[0].split("\n#### Outcome", 1)[0]
    raw_csv, (raw_physical, _) = f.load_csv(), replay.load_physical()
    assert raw_csv == raw_physical
    plans = tuple(f.plans(raw_csv))
    assert plans == tuple(replay.plans(raw_physical))
    eyes, check_eyes = f.body_values(raw_csv), replay.body_values(raw_physical)
    assert eyes == check_eyes
    tiny = tiny_graphs()
    synthetic = fixtures(tuple(map(len, eyes)), plans)
    results = [summarize(eyes, check_eyes, plan) for plan in plans]
    output = {"started_utc": started_utc, "graph_seed": GRAPH_SEED,
              "protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
              "tiny": tiny, "plant": synthetic, "eyes": results, "elapsed_seconds": perf_counter() - started}
    (f.RESULTS / "damage.json").write_text(json.dumps(output, separators=(",", ":")) + "\n")
    print({"tiny": tiny, "settings_with_both": sum(x["both_and_floor_min"] is not None for x in results),
           "seconds": output["elapsed_seconds"]})


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--started-utc", required=True)
    run(cli.parse_args().started_utc)
