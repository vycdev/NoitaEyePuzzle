"""Run and independently qualify the registered W278 screen."""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from random import Random
import sys
import time

from crib import (
    PANELS, WORDS, assess, equations, forks, menu, plan, planted_pair, shuffled,
)
from oracle import ROOT, oracle_check, oracle_forks, oracle_menu, oracle_spans, read_physical
from replay import CSV_NAMES

sys.path.insert(0, str(ROOT / "scripts"))
from corpus import load

RESULTS = ROOT / "results/work/W278"
PROTOCOL = ROOT / "notes/work/WORK_W278.md"
PLANT_SEED = 278226601
SHUFFLE_SEED = 278226602


def source_protocol():
    text = PROTOCOL.read_text()
    return text.split("## Test as fixed before running\n", 1)[1].split("\n## What was run\n", 1)[0]


def sha(text):
    return hashlib.sha256(text).hexdigest()


def exact_menu(bodies):
    split = forks(bodies)
    rows = tuple(menu(split))
    assert split == oracle_forks(bodies)
    assert set(rows) == oracle_menu(bodies)
    assert len(rows) == len(set(rows))
    return split, rows


def replay_menu(words, rows, bodies):
    for row in rows:
        spans, cuts = equations(words, row, bodies)
        check = assess(spans, cuts)
        assert check == oracle_check(words, row, bodies), row
        yield row, check


def load_eyes():
    messages = load()
    raw, physical = read_physical()
    for i, name in enumerate(CSV_NAMES):
        actual = tuple(trigram["value"] for trigram in messages[name]["trigrams"])
        assert raw[i] == actual
        assert tuple(tuple(trigram["coordinates"][j]) for trigram in messages[name]["trigrams"]
                     for j in range(3)) == tuple(point for triangle in physical[i] for point in triangle[-1])
    bodies = tuple(values[1:] for values in raw)
    assert sum(map(len, bodies)) == 1027
    assert all(body[0] == 66 and all(glyph in range(83) for glyph in body) for body in bodies)
    assert all(a != b for body in bodies for a, b in zip(body, body[1:]))
    return bodies, physical


def controls():
    time_started = time.perf_counter()
    rng = Random(PLANT_SEED)
    witnesses = []
    for i in range(16):
        target = plan(i)
        entry = {"plan": i, "target": row_fields(target)}
        for independent in (False, True):
            bodies, used = planted_pair(target, rng, independent)
            split, rows = exact_menu(bodies)
            assert target in rows
            results = dict(replay_menu(WORDS, rows, bodies))
            hit = results[target]
            assert not any(hit.local)
            assert hit.exact == (not independent)
            counts = dict(tested=len(rows), exact=sum(x.exact for x in results.values()),
                          qualifying=sum(bool(x.score) for x in results.values()))
            if independent:
                entry["independent"] = dict(counts, fork=split[tuple(sorted(target.panels))],
                                            training_legal=hit.frozen is not None, exact=hit.exact)
                continue
            assert hit.score >= 4
            entry["shared"] = dict(counts, fork=split[tuple(sorted(target.panels))], target_score=hit.score)
            (cell, predicted), *_ = hit.forecasts
            changed = list(bodies[target.second])
            changed[cell.body] = min(set(range(83)) - used - {66})
            assert changed[cell.body] != predicted
            damaged = list(bodies)
            damaged[target.second] = tuple(changed)
            _, mutation_rows = exact_menu(damaged)
            damaged_results = dict(replay_menu(WORDS, mutation_rows, damaged))
            miss = damaged_results[target]
            assert miss.frozen == hit.frozen
            assert tuple(x for _, x in miss.forecasts) == tuple(x for _, x in hit.forecasts)
            assert [(e.body, expected, e.glyph) for e, expected in miss.forecasts if e.glyph != expected] == [
                (cell.body, predicted, changed[cell.body])
            ]
            assert not miss.exact
            entry["mutation"] = dict(tested=len(mutation_rows),
                                     exact=sum(x.exact for x in damaged_results.values()),
                                     qualifying=sum(bool(x.score) for x in damaged_results.values()),
                                     cell=cell.body, expected=predicted, replacement=changed[cell.body])
        witnesses.append(entry)
    return {"plans": witnesses, "elapsed_s": time.perf_counter() - time_started}


def row_fields(row):
    return [PANELS[row.first], PANELS[row.second], WORDS[row.first_title], row.start, row.spaces, row.law]


def physical_equation(e, physical):
    row_pair, face, digits, value, points = physical[e.panel][e.body + 1]
    assert e.glyph == value
    return [PANELS[e.panel], e.body, e.body + 1, e.tag, value, row_pair, face, digits, points]


def serialize_conflict(conflict, physical):
    if not conflict:
        return None
    kind, earlier, later = conflict
    return [kind, physical_equation(earlier, physical), physical_equation(later, physical)]


def stage(row, check):
    if check.exact:
        return "exact"
    current = check.conflict[-1]
    if current.panel == row.second:
        return "second_title" if current.body < check.first_holdout else "second_ending"
    first_cut = len(WORDS[row.first_title]) + row.spaces
    return "first_title" if current.body < row.start + first_cut else "first_ending"


def digest_row(row, check, physical):
    return [
        row_fields(row), check.exposure, [not fail for fail in check.local], stage(row, check),
        check.frozen is not None, check.score, serialize_conflict(check.conflict, physical),
        [[e.body, e.tag, e.glyph, predicted] for e, predicted in check.forecasts],
    ]


def record():
    control_receipt = controls()
    eyes, physical = load_eyes()
    splits, rows = exact_menu(eyes)
    eye = list(replay_menu(WORDS, rows, eyes))
    observed = max((x.score for _, x in eye), default=0)

    shuffle_data = []
    rng = Random(SHUFFLE_SEED)
    for _ in range(199):
        words = shuffled(WORDS, rng)
        assert all(sorted(got) == sorted(expected) for got, expected in zip(words, WORDS))
        shuffled_results = list(replay_menu(words, rows, eyes))
        shuffle_data.append({
            "words": words,
            "maximum": max((x.score for _, x in shuffled_results), default=0),
            "exact": sum(x.exact for _, x in shuffled_results),
            "unpowered": sum(x.exposure < 4 for _, x in shuffled_results),
            "legal_training": sum(x.frozen is not None for _, x in shuffled_results),
        })
    eligible = Counter(row.start for row in rows)
    stage_counts = Counter(stage(row, x) for row, x in eye)
    hits = 1 + sum(d["maximum"] >= observed for d in shuffle_data)
    return {
        "controls": control_receipt,
        "body_lengths": list(map(len, eyes)),
        "raw_trigrams_replayed": sum(map(len, physical)),
        "forks": [[PANELS[i], PANELS[j], split, None if split is None else split + 1]
                  for (i, j), split in splits.items()],
        "rows_by_start": dict(eligible),
        "rows_agreed": len(rows),
        "eye_row_schema": ["trial", "exposure", "local_compatibility", "first_conflict_stage",
                           "legal_training", "qualified_score", "physical_conflict", "forecasts"],
        "eye_rows": [digest_row(row, x, physical) for row, x in eye],
        "eye_conflict_stages": dict(stage_counts),
        "eye_maximum": observed,
        "eye_exact": sum(x.exact for _, x in eye),
        "eye_unpowered": sum(x.exposure < 4 for _, x in eye),
        "null_ge_inclusive": hits,
        "null_denominator": 200,
        "shuffles": shuffle_data,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--started-utc", required=True)
    args = parser.parse_args()
    started = time.perf_counter()
    protocol = source_protocol()
    result = record()
    result.update(
        started_utc=args.started_utc,
        elapsed_s=time.perf_counter() - started,
        seeds={"plants": PLANT_SEED, "shuffles": SHUFFLE_SEED},
        protocol_sha256=sha(protocol.encode()),
        source_hashes={
            str(path.relative_to(ROOT)): sha(path.read_bytes())
            for path in [Path(__file__), Path(__file__).with_name("crib.py"),
                         Path(__file__).with_name("oracle.py"), ROOT / "scripts/corpus.py",
                         ROOT / "scripts/work/W253/replay.py", ROOT / "scripts/work/W253/screen.py"]
        },
    )
    output = RESULTS / "registered.json"
    output.write_text(json.dumps(result, separators=(",", ":")) + "\n")
    print({k: result[k] for k in ("elapsed_s", "rows_agreed", "rows_by_start",
                                 "eye_conflict_stages", "eye_maximum", "eye_exact", "eye_unpowered",
                                 "null_ge_inclusive", "null_denominator")})


if __name__ == "__main__":
    main()
