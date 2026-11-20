"""Freeze and grade archived synthetic letter pools without starting a puzzle search."""
from argparse import ArgumentParser
from collections import Counter
from dataclasses import replace
import json
from math import exp, fsum
from pathlib import Path

from cl1466_engine import load_case
from lb1394_common import PREFIXES
from lr1434_score import Model, select
from nm1399_run import physical
from pf1451_pool import score_config
from pf1489_stage0 import REPAIR
from pf1489_watch import OUT, WORK, checkpoint, remaining, setup
from sc1409_replay_io import pin, read, text_hash, verify
from w4c1471_grade import w4_physical
from w4c1471_inputs import case_for, with_prefixes
from w4r1482_run import CASES, ENGLISH, LADDER, OLD, inputs, manifest, matching, verified_path

PHASE = Path("results/w4phase_1486_20261119")
TYPES = Path("results/typeprobe38_1488_20261120")
EXACT = Path("results/w4exact_1414_20261118")
ORDER = Path("results/w4order_1421_20261118")
LANE1 = Path("../NoitaEyePuzzle")
CUTOFF = 0.95
TEMPERATURE = 0.25
TOP = 3
MIN_POOL = 2
CALIBRATION_CUTS = (.50, .80, .90, CUTOFF, .99, 1.0)


def relocated(spec, path):
    verify(spec | {"path": str(path)})
    return pin(path)


def archive_plan():
    archives = {folder: manifest(folder) for folder in (REPAIR, OLD, PHASE, TYPES, EXACT, ORDER)}

    def load(folder, path):
        return archives[folder][str(path)]

    def json_outputs(folder, run, *tags):
        return [load(folder, f"generated/{run}/outputs/{tag}.json") for tag in tags]

    plans = {}
    for name, spec in inputs().items():
        primary = json_outputs(REPAIR, "w4r1482", f"panel_P_{name}", f"panel_PR_{name}")
        more = json_outputs(OLD, "w4e1476", f"fix_{name}")
        if name.startswith("new_"):
            more += json_outputs(OLD, "w4e1476", f"control_{name}")
        else:
            more += json_outputs(REPAIR, "w4r1482", f"panel_control_{name}")
        if name in ("A_en", "new_en_C1"):
            more += json_outputs(PHASE, "w4g1486", f"pilot_{name}")
        if name == "C_fi":
            more += json_outputs(OLD, "w4e1476", "exact_C_fi")
        plans[name] = dict(packet=pin(spec["packet"]), primary=primary, extra=more)
    entry = read(LADDER / "DEV_INPUTS.json")["cases"]["A_fi"]
    packet = verified_path(entry["packet"], "generated/w4l1473/inputs/A_fi.json")
    plans["A_fi"] = dict(packet=pin(packet),
                         primary=json_outputs(OLD, "w4e1476", "exact_A_fi", "replay_A_fi"), extra=[])

    null_pin = read(EXACT / "PLANT_FREEZE.json")["cases"]["null"]["rungs"]["50"]["packet"]
    streams = [
        load(EXACT, "generated/w4x1414/outputs/null_50_1800.json.alltexts.jsonl"),
        load(ORDER, "generated/ro1421/outputs/main_null_50_1800.json.alltexts.jsonl"),
    ]
    null = dict(packet=relocated(null_pin, LANE1 / null_pin["path"]),
                archives=[relocated(spec, LANE1 / spec["path"]) for spec in streams])
    comparison = {}
    type_inputs = read(TYPES / "STAGE1_INPUTS.json")["cases"]
    for name in ("dev_EN_a", "dev_fi0", "opened_en0", "opened_fi1"):
        comparison[name] = dict(packet=type_inputs[name]["packet"], pools={
            arm: load(TYPES, f"generated/tp1488/jobs/{name}_{arm}/out.json")
            for arm in ("B", "O", "O_absent")})
    return dict(W4=plans, shuffle=null, L1249_comparison=comparison)


def freeze():
    assert remaining() > 180
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    assert not (OUT / "STAGE1_FREEZE.json").exists()
    plan = archive_plan()
    for spec in plan["W4"].values():
        for pin_record in [spec["packet"], *spec["primary"], *spec["extra"]]:
            verify(pin_record)
    for spec in plan["L1249_comparison"].values():
        for pin_record in [spec["packet"], *spec["pools"].values()]:
            verify(pin_record)
    checkpoint(
        "STAGE1_FREEZE", status="FROZEN_BEFORE_OPENED_ANSWER_GRADING",
        stage0=pin(OUT / "STAGE0.json"), implementation=pin(Path(__file__).relative_to(Path.cwd())),
        cases=plan, pool_definition=(
            "Per case, accept only all-nine physically replayed witnesses; one vote per plaintext in "
            "first encounter order. Primary W4 pool is 1482 panel P then P+R. A_fi is an extra 1476 "
            "Finnish control. Expanded W4 pools add the explicitly listed unassisted captures from "
            "1476/1482/1486. A_en's 1486 rung A is a legal subset of C. No crib/type oracles in W4."
        ),
        uniform="Each distinct text contributes a unit vote at every hidden coordinate.",
        weighted=f"One vote per distinct text weighted by exp((S5 - max(S5))/{TEMPERATURE}).",
        agreement="Modal letter share of the total weight; ties by lowest letter index.",
        threshold=CUTOFF, calibration_curve_thresholds=CALIBRATION_CUTS, min_pool=MIN_POOL,
        candidate_rule=(
            f"Union all pool letters at that position with the top {TOP} full-alphabet S5 fills. "
            "Score one letter replacement at a time in the highest-S5 certified text "
            "(first on ties), using the frozen hidden-endpoint score. Ties favor the lower letter."
        ),
        grade=(
            "Calibration is correct modal letters divided by fixed hidden positions. Coverage is "
            "contested hidden positions with the true letter in the candidate set divided by all "
            "contested positions. Report undefined empty denominators, pool-only coverage, and "
            "consensus correct / best oracle member / highest-S5 member / unchanged C1 return."
        ),
        decision="GO if weighted primary meets all cuts on at least two English cases. "
                 "Require >=99% calibration, >=half of 578 hidden positions fixed, >=90% coverage, "
                 "and at least two distinct texts in each passing pool. Uniform and expanded results "
                 "are descriptive comparisons.",
        shuffle_note="Opened encrypted shuffled-text null from 1414/1421, the same control case in "
                     "both archives, graded at its historical 50% mask and rescored at 7/16. "
                     "The archived membership was generated with 62 additional known letters.",
        comparison_note="1488 L1249 under 3/8 read-only. Keep unassisted B, full type oracle O, "
                        "and absent-type oracle O_absent distinct. Excluded from W4 decision.",
    )


def unique_certificates(case, records, checker):
    distinct = {}
    for record in records:
        key = record["witness"]
        candidate = key["plaintext"]
        assert list(map(len, candidate)) == list(map(len, case.ciphertext))
        checker(case.packet(), key, candidate, case.names, case.moves)
        digest = text_hash(candidate)
        assert record.get("text_sha256", digest) == digest
        distinct.setdefault(digest, record)
    return list(distinct.values())


def records(specs):
    for spec in specs:
        path = Path(verify(spec)["path"])
        capture = read(path)
        if "certificates" in capture:
            yield from capture["certificates"]
            continue
        streams = read(OUT / "STAGE1_ADAPTER.json")["phase_streams"]
        stream_path = Path(verify(streams[str(path)])["path"])
        with stream_path.open() as stream:
            rows = list(map(json.loads, stream))
        assert len(rows) == capture["keys"]
        yield from rows


def top_fills(model, anchor, message, index, alphabet):
    # A changed letter affects at most five hidden endpoints in this message.
    line = anchor[message].copy()
    affected = [i for i in model.hidden[message] if index <= i < index + 5]
    ranking = []
    for letter in range(alphabet):
        line[index] = letter
        terms = model.terms(line, 5)
        ranking.append((-fsum(terms[i] for i in affected), letter))
    return {letter for _, letter in sorted(ranking)[:TOP]}


def ratio(yes, total):
    return None if not total else yes / total


def statistics(case, pool, truth):
    positions = [(message, i) for message, line in enumerate(case.crib)
                 for i, letter in enumerate(line) if letter is None]
    if not pool:
        return dict(pool=0, hidden=len(positions), best=None, highest_S5=None, C1=None,
                    uniform=None, weighted=None)
    model = Model(case)
    picks, rows = select(model, pool, score_config()["thresholds"])
    texts = [row["witness"]["plaintext"] for row in pool]
    lead = max(range(len(rows)), key=lambda i: rows[i]["S"])
    score = rows[lead]["S"]
    weights = [exp((row["S"] - score) / TEMPERATURE) for row in rows]
    base = {}
    distributions = dict(uniform=[], weighted=[])
    candidates = []
    for msg, i in positions:
        letters = [text[msg][i] for text in texts]
        counts = Counter(letters)
        weighted = {x: fsum(w for y, w in zip(letters, weights, strict=True) if y == x) for x in counts}
        for name, votes in (("uniform", counts), ("weighted", weighted)):
            letter = min(votes, key=lambda x: (-votes[x], x))
            share = votes[letter] / fsum(votes.values())
            distributions[name].append((letter, share))
        target = truth[msg][i]
        fills = top_fills(model, texts[lead], msg, i, case.a)
        candidates.append((target in counts, target in counts.keys() | fills, target, len(counts.keys() | fills)))
    for name, distribution in distributions.items():
        consensus = [line.copy() for line in case.crib]
        for (msg, i), (letter, _) in zip(positions, distribution, strict=True):
            consensus[msg][i] = letter
        calibrated = []
        for threshold in CALIBRATION_CUTS:
            fixed = [j for j, (_, share) in enumerate(distribution)
                     if len(pool) >= MIN_POOL and share >= threshold]
            correct = sum(distribution[j][0] == candidates[j][2] for j in fixed)
            calibrated.append(dict(threshold=threshold, fixed=len(fixed), correct=correct,
                                   accuracy=ratio(correct, len(fixed))))
        frozen = next(item for item in calibrated if item["threshold"] == CUTOFF)
        contested = [choice for choice, (_, agree) in zip(candidates, distribution, strict=True)
                     if len(pool) < MIN_POOL or agree < CUTOFF]
        seen = sum(row[0] for row in contested)
        covered = sum(row[1] for row in contested)
        base[name] = dict(
            fixed=frozen["fixed"], fixed_correct=frozen["correct"], calibration=frozen["accuracy"],
            fixed_share=ratio(frozen["fixed"], len(positions)), contested=len(contested),
            pool_letter_hits=seen, pool_letter_coverage=ratio(seen, len(contested)),
            candidate_hits=covered, coverage=ratio(covered, len(contested)),
            candidate_mean_size=ratio(sum(row[3] for row in contested), len(contested)),
            consensus_correct=matching(truth, consensus), consensus_S5=model.score(consensus),
            consensus_is_pool_member=any(consensus == other for other in texts),
            calibration_curve=calibrated,
        )
    c1 = picks["C1"]
    return dict(pool=len(pool), hidden=len(positions), best=max(matching(truth, text) for text in texts),
                highest_S5=matching(truth, texts[lead]), highest_S5_score=score,
                exact_pool_members=sum(truth == text for text in texts),
                C1=None if c1 is None else matching(truth, texts[c1]),
                C1_sha256=None if c1 is None else rows[c1]["sha256"],
                C1_rule=next((name for name in ("R2", "R0_guarded") if picks[name] is not None), None),
                old4_floor_hits=sum(row["old4"] >= score_config()["floor"] for row in rows),
                **base)


def w4_grades(specs):
    answers = inputs(include_answers=True)
    row = read(LADDER / "DEV_INPUTS.json")["cases"]["A_fi"]["answer"]
    answers["A_fi"] = dict(answer=verified_path(row, "generated/w4l1473/answers/A_fi.json"))
    grades = {}
    for name, spec in specs.items():
        case = load_case(verify(spec["packet"])["path"])
        answer = read(answers[name]["answer"])
        truth = answer["plaintext"]
        assert len(truth) == 9 and sum(map(len, truth)) == 1027
        assert sum(x is None for line in case.crib for x in line) == 578
        w4_physical(case.packet(), answer, truth, case.names, case.moves)
        primary = unique_certificates(case, records(spec["primary"]), w4_physical)
        expanded = unique_certificates(case, records(spec["extra"]), w4_physical)
        # Keep the frozen primary encounter order before all additions.
        by_digest = {text_hash(row["witness"]["plaintext"]): row for row in primary}
        for row in expanded:
            by_digest.setdefault(text_hash(row["witness"]["plaintext"]), row)
        grades[name] = dict(answer_pin=pin(answers[name]["answer"]),
                            primary=statistics(case, primary, truth),
                            expanded=statistics(case, list(by_digest.values()), truth))
    return grades


def shuffle_grades(spec):
    expected = read(EXACT / "PLANT_FREEZE.json")["cases"]["null"]["answer"]
    answer_pin = relocated(expected, LANE1 / expected["path"])
    truth = read(answer_pin["path"])
    case = case_for(read(verify(spec["packet"])["path"]))
    assert sum(x is not None for line in case.crib for x in line) == 511
    w4_physical(case.packet(), truth, truth["plaintext"], case.names, case.moves)
    reduced = with_prefixes(case, truth["plaintext"], PREFIXES)
    pools = {}
    output = {}
    for file in spec["archives"]:
        path = Path(verify(file)["path"])
        with path.open() as stream:
            distinct = unique_certificates(case, map(json.loads, stream), w4_physical)
        name = path.parts[-3]
        pools[name] = {text_hash(row["witness"]["plaintext"]) for row in distinct}
        output[name] = dict(historical_50=statistics(case, distinct, truth["plaintext"]),
                            rescore_716=statistics(reduced, distinct, truth["plaintext"]))
    return dict(answer_pin=answer_pin, archives=output,
                same_distinct_text_set=len(set(map(frozenset, pools.values()))) == 1)


def comparison_grades(specs):
    grades = {}
    saved = manifest(TYPES)
    for name, spec in specs.items():
        if remaining() <= 240:
            grades[name] = dict(status="DROPPED_FOR_AWAKE_LIMIT")
            continue
        case = load_case(verify(spec["packet"])["path"])
        path = f"generated/tp1488/evaluator/{name}.json"
        answer_pin = verify(saved[path])
        key = read(path)
        physical(case.packet(), key, key["plaintext"], case.names, case.moves)
        assert sum(x is None for row in case.crib for x in row) == 642
        grades[name] = dict(answer_pin=answer_pin, archives={
            arm: statistics(case, unique_certificates(case, records([entry]), physical), key["plaintext"])
            for arm, entry in spec["pools"].items()
        })
    return grades


def passes(grades, method):
    qualifying = []
    for name in ENGLISH:
        stats = grades[name]["primary"][method]
        if (stats and (stats["calibration"] or 0) >= .99 and (stats["fixed_share"] or 0) >= .5
                and (stats["coverage"] or 0) >= .90):
            qualifying.append(name)
    return qualifying


def grade():
    assert remaining() > 180
    assert not (OUT / "STAGE1.json").exists()
    frozen_path = OUT / "STAGE1_FREEZE.json"
    frozen = read(frozen_path)
    assert frozen["status"] == "FROZEN_BEFORE_OPENED_ANSWER_GRADING"
    adapter = OUT / "STAGE1_ADAPTER.json"
    if adapter.exists():
        correction = read(adapter)
        assert correction["freeze"] == pin(frozen_path)
        relocated(frozen["implementation"], WORK / "pools_before_adapter.py")
        verify(correction["implementation"])
        label = "STAGE1_RESUME"
    else:
        verify(frozen["implementation"])
        label = "STAGE1_START"
    verify(frozen["stage0"])
    checkpoint(label, status="STARTED", freeze=pin(frozen_path))
    plan = frozen["cases"]
    grades = w4_grades(plan["W4"])
    shuffle = shuffle_grades(plan["shuffle"])
    compare = comparison_grades(plan["L1249_comparison"])
    go = passes(grades, "weighted")
    checkpoint("STAGE1", status="GO" if len(go) >= 2 else "STOP_POOL_POWER",
               freeze=pin(frozen_path), adapter=pin(adapter) if adapter.exists() else None,
               qualifiers=dict(weighted=go, uniform=passes(grades, "uniform")),
               W4=grades, shuffle=shuffle, L1249_comparison=compare, new_solver_calls=0)


def fix_archive_adapter():
    assert not (OUT / "STAGE1.json").exists()
    frozen_path = OUT / "STAGE1_FREEZE.json"
    original = relocated(read(frozen_path)["implementation"], WORK / "pools_before_adapter.py")
    archive = manifest(PHASE)
    streams = {}
    for name in ("A_en", "new_en_C1"):
        path = Path(f"generated/w4g1486/outputs/pilot_{name}.json")
        stream = path.with_suffix(".certificates.jsonl")
        streams[str(path)] = verify(archive[str(stream)])
    checkpoint("STAGE1_ADAPTER", status="ARCHIVE_STREAM_PATHS_FIXED",
               reason="1486 summaries have key counts; their certificates are stored in JSONL sidecars. "
                      "The initial grade halted before any statistics were emitted. Planned runs and "
                      "the frozen statistical definitions are unchanged.",
               freeze=pin(frozen_path), original_implementation=original, phase_streams=streams,
               implementation=pin(Path(__file__).relative_to(Path.cwd())))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("freeze", "fix-archive-adapter", "grade"))
    args = parser.parse_args()
    setup()
    {"freeze": freeze, "fix-archive-adapter": fix_archive_adapter, "grade": grade}[args.step]()
