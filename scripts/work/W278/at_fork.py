"""Check the W278 cribs beginning on each pair's first unequal cell."""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import replace
from itertools import permutations, product
import json
from pathlib import Path
from random import Random
import time

from crib import PANELS, PARITY, STATIONARY, WORDS, Trial, forks, menu, plan, planted_pair, shuffled
from run import RESULTS, PROTOCOL, digest_row, load_eyes, replay_menu, row_fields, sha, stage
from oracle import oracle_forks

SOURCE_SEED = 278226611
COLUMN_SEED = 278226612
CONTROL_SEED = 278226613


def protocol():
    text = PROTOCOL.read_text()
    heading = "### Follow-up 1 — Titles starting exactly at the observed fork\n"
    return text.split(heading, 1)[1].split("\n#### Outcome\n", 1)[0]


def true_menu(bodies):
    splits = forks(bodies)
    rows = tuple(
        Trial(i, j, form, split, spaces, law)
        for (u, v), split in splits.items() if split is not None
        for (i, j), form, spaces, law in product(
            ((u, v), (v, u)), (0, 1), (False, True), (PARITY, STATIONARY)
        )
    )
    independently = set()
    for i, j in permutations(range(len(bodies)), 2):
        left, right = bodies[i], bodies[j]
        for k in range(min(len(left), len(right))):
            if left[:k] == right[:k] and left[k] != right[k]:
                independently.update(Trial(i, j, t, k, s, law) for t, s, law in
                                     product((0, 1), (False, True), (PARITY, STATIONARY)))
                break
    assert splits == oracle_forks(bodies)
    assert set(rows) == independently and len(rows) == len(independently)
    return rows


def qualification():
    rng = Random(CONTROL_SEED)
    witnesses = []
    for i in range(16):
        primary = plan(i)
        target = replace(primary, start=primary.start + 1)
        bodies, used = planted_pair(target, rng, independent=False)
        rows = true_menu(bodies)
        before = dict(replay_menu(WORDS, rows, bodies))
        hit = before[target]
        assert hit.score >= 4
        cell, expectation = hit.forecasts[0]
        mutation = min(set(range(83)) - used - {66})
        damaged = [list(body) for body in bodies]
        damaged[cell.panel][cell.body] = mutation
        damaged = tuple(tuple(body) for body in damaged)
        assert rows == true_menu(damaged)
        after = dict(replay_menu(WORDS, rows, damaged))
        miss = after[target]
        assert not miss.exact and miss.frozen == hit.frozen
        assert [(e.body, g, e.glyph) for e, g in miss.forecasts if g != e.glyph] == [
            (cell.body, expectation, mutation)
        ]
        witnesses.append({
            "row": row_fields(target), "fit": hit.score,
            "changed_body_cell": cell.body, "expected": expectation, "mutated": mutation,
            "rows": len(rows), "exact_full_menu": sum(x.exact for x in before.values()),
            "mutated_exact_full_menu": sum(x.exact for x in after.values()),
        })
    return witnesses


def source_draw(rng):
    tails = shuffled((WORDS[0][1:], WORDS[1][1:], WORDS[2]), rng)
    output = (WORDS[0][0] + tails[0], WORDS[1][0] + tails[1], tails[2])
    assert all(sorted(a) == sorted(b) for a, b in zip(output, WORDS))
    return output


def column_draw(eyes, rng):
    bodies = [list(body) for body in eyes]
    labels = [x for x in range(83) if x != 66]
    rejected = 0
    for cell in range(1, 40):
        for proposal in range(256):
            draw = labels.copy()
            rng.shuffle(draw)
            mapper = dict(zip(labels, draw))
            mapper[66] = 66
            replacement = [mapper[body[cell]] for body in bodies]
            predecessors = [body[cell - 1] for body in bodies]
            if any(previous == new for previous, new in zip(predecessors, replacement)):
                continue
            if cell == 39 and any(body[40] == new for body, new in zip(bodies, replacement)):
                continue
            for body, new in zip(bodies, replacement):
                body[cell] = new
            rejected += proposal
            break
        else:
            raise TimeoutError(f"column proposal cap at body cell {cell}")
    shuffled_bodies = tuple(tuple(body) for body in bodies)
    assert oracle_forks(shuffled_bodies) == forks(eyes)
    for a, b in zip(eyes, shuffled_bodies):
        assert a[0] == b[0] and a[40:] == b[40:]
        assert all((u == 66) == (v == 66) for u, v in zip(a, b))
        assert not any(u == v for u, v in zip(b, b[1:]))
    for cell in range(40):
        original = [row[cell] for row in eyes]
        new = [row[cell] for row in shuffled_bodies]
        assert all((a == b) == (u == v) for (a, u), (b, v) in product(zip(original, new), repeat=2))
    return shuffled_bodies, rejected


def summary(checks):
    return {
        "maximum": max((x.score for _, x in checks), default=0),
        "exact": sum(x.exact for _, x in checks),
        "legal_training": sum(x.frozen is not None for _, x in checks),
        "local_fits": sum(sum(not conflict for conflict in x.local) for _, x in checks),
        "unpowered": sum(x.exposure < 4 for _, x in checks),
    }


def record():
    controls = qualification()
    eyes, physical = load_eyes()
    splits = forks(eyes)
    original_rows = tuple(menu(splits))
    assert len(original_rows) == 816
    assert all(x.start < splits[tuple(sorted(x.panels))] for x in original_rows)
    assert WORDS[0][0] != WORDS[1][0]

    rows = true_menu(eyes)
    assert len(rows) == 576
    actual = list(replay_menu(WORDS, rows, eyes))
    result = summary(actual)
    source_rng, column_rng = Random(SOURCE_SEED), Random(COLUMN_SEED)
    source, columns = [], []
    for _ in range(199):
        words = source_draw(source_rng)
        source.append(dict(summary(list(replay_menu(words, rows, eyes))), words=words))

        bodies, rejected = column_draw(eyes, column_rng)
        columns.append(dict(summary(list(replay_menu(WORDS, rows, bodies))),
                            rejected_column_proposals=rejected))
    return {
        "qualification": controls,
        "registered_prefix_obstructions": len(original_rows),
        "raw_trigrams_replayed": sum(map(len, physical)),
        "tested": len(rows),
        "rows_by_start": dict(Counter(x.start for x in rows)),
        "eye_summary": result,
        "eye_conflict_stages": dict(Counter(stage(row, x) for row, x in actual)),
        "eye_rows": [digest_row(row, x, physical) for row, x in actual],
        "source_null": source,
        "glyph_null": columns,
        "source_inclusive": 1 + sum(draw["maximum"] >= result["maximum"] for draw in source),
        "glyph_inclusive": 1 + sum(draw["maximum"] >= result["maximum"] for draw in columns),
        "null_denominator": 200,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--started-utc", required=True)
    args = parser.parse_args()
    t0 = time.perf_counter()
    fixed = protocol()
    result = record()
    result.update(
        started_utc=args.started_utc,
        elapsed_s=time.perf_counter() - t0,
        seeds={"sources": SOURCE_SEED, "columns": COLUMN_SEED, "plants": CONTROL_SEED},
        protocol_sha256=sha(fixed.encode()),
        source_sha256=sha(Path(__file__).read_bytes()),
    )
    (RESULTS / "at_fork.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")
    print({k: result[k] for k in ("elapsed_s", "tested", "eye_summary", "eye_conflict_stages",
                                  "source_inclusive", "glyph_inclusive", "null_denominator")})


if __name__ == "__main__":
    main()
