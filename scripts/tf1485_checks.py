"""Exhaustive toy key/text equality and independent nine-message replays."""
from itertools import batched, product
from random import Random

import fs1467_toys as templates
import rv1454_toys as physical
from cl1466_engine import load_case
from lb1394_common import rows
from pf1474_common import verify_key
from tf1485_run import (BINARY, CHECKS, OPENED, DEV, ROOT, baseline, checkpoint, children, clean,
                        frontier, job, load, path, pin, planted_answer, stream)

SEED = 147720261119


def toy_oracle(fixture, readers):
    _, _, names, pins, ciphertext, crib = fixture
    keys = {}
    options = templates.row_options(readers)
    for moves in product(*options):
        if not all(physical.agree(row, pinning) for row, pinning in zip(moves, pins, strict=True)):
            continue
        for deck in physical.matching_names(names, ciphertext, crib, readers, moves):
            text = physical.decode(ciphertext, crib, deck, moves, readers)
            if text is not None:
                assert physical.encode(text, deck, moves, readers) == ciphertext
                keys[deck, moves] = text
    return keys


def toys():
    rng = Random(SEED)
    physical.ASSETS = baseline.ASSETS
    base = CHECKS / "toys"
    base.mkdir(parents=True, exist_ok=True)
    cases = []
    for batch in batched(range(24), 2):
        trials = []
        for index in batch:
            fixture, readers, plain = templates.toy(index, rng)
            plain = tuple(row[:8] for row in plain)
            cipher = tuple(row[:8] for row in fixture[-2])
            crib = tuple(row[:3] + (-1,) * 5 for row in plain)
            fixture = (*fixture[:4], cipher, crib)
            toy = base / str(index)
            toy.mkdir(exist_ok=True)
            packet, sites, native = toy / "input.txt", toy / "readers.txt", toy / "run/native.json"
            physical.packet(packet, fixture, readers=readers, budget=30, keep=1)
            sites.write_text(" ".join(map(str, readers)) + "\n")
            task = job(native.parent, 33, [BINARY, packet, native, "--reader-layout", sites,
                                           "--text-first", "--audit-toy-keys"])
            trials.append((index, fixture, readers, plain, native, task))
        reports = children(*(trial[-1] for trial in trials))
        for (index, fixture, readers, plain, native, _), report in zip(trials, reports, strict=True):
            clean(report)
            raw = load(native)
            n, a = fixture[:2]
            expected = toy_oracle(fixture, readers)
            actual = set()
            for flat in raw["solutions"]:
                assert len(flat) == n * (a + 1)
                moves = tuple(tuple((x - 1) % n for x in flat[i:i+n]) for i in range(0, n*a, n))
                actual.add((tuple(flat[-n:]), moves))
            texts = {tuple(map(tuple, row["witness"]["plaintext"]))
                     for row in rows(stream(native, "alltexts.jsonl"))}
            assert raw["status"] == "ALL" and raw["beam_pruned"] == 0, (index, raw["status"])
            assert actual == expected.keys() and len(raw["solutions"]) == len(actual), index
            assert texts == set(expected.values()) and plain in texts, index
            stats = load(stream(native, "textfirst.json"))
            cases.append(dict(case=index, readers=readers, keys=len(actual), texts=len(texts),
                              stats=stats, result=pin(native), child=pin(native.parent / "child.json")))
    assert sum(case["stats"]["first_candidates"] for case in cases) > 0
    return checkpoint("TOYS", status="PASS", seed=SEED, cases=cases,
                      keys=sum(case["keys"] for case in cases), texts=sum(case["texts"] for case in cases))


def replay_all(row, native):
    case = load_case(path(row["clause"]))
    witnesses = [verify_key(case, result["witness"]) for result in rows(stream(native, "alltexts.jsonl"))]
    actual = load(native)
    assert len(witnesses) == actual["distinct_texts"] == len(set(witnesses))
    return witnesses


def supplied(intake):
    cases = {}
    for batch in batched(OPENED + DEV, 2):
        planned = []
        for tag in batch:
            answer, _ = planted_answer(tag, intake[tag])
            task, native = frontier(tag, intake[tag], CHECKS / "supplied", 30, planted=answer)
            planned.append((tag, answer, native, task))
        reports = children(*(trial[-1] for trial in planned))
        for (tag, answer, native, _), report in zip(planned, reports, strict=True):
            clean(report)
            case = load_case(path(intake[tag]["clause"]))
            truth = verify_key(case, answer)
            actual = replay_all(intake[tag], native)
            assert actual == [truth] and len(truth) == 1027
            cases[tag] = dict(correct=len(truth), exact_messages=9, result=pin(native),
                              child=pin(native.parent / "child.json"))
    return checkpoint("SUPPLIED", status="PASS", cases=cases)


def regression():
    tag = "en0_floor_gate"
    history = ROOT / "results/frontentry_1469_20261119"
    stage = history / "STAGE1.json"
    old = load(stage)["floor"]["A"][tag]["grade"]
    assert old["correct"] == 1027
    archive = load(history / "BULK_MANIFEST.json")["files"]
    directory = f"generated/fe1469/stage1/A/{tag}/"
    specs = {spec["path"].removeprefix(directory): spec for spec in archive
             if spec["path"] in {directory + "input.txt", directory + "readers.txt"}}
    base = CHECKS / "archived_replay"
    base.mkdir(parents=True, exist_ok=True)
    originals = {item["path"]: item for item in load(history / "PINS.json")["files"]}
    input_spec = originals[f"generated/ld1460/packets/{tag}.txt"]
    answer_spec = originals[f"generated/ld1460/answers/{tag}.json"]
    readers = list(map(int, path(specs["readers.txt"]).read_text().split()))
    assert readers == list(baseline.READERS)
    with baseline.framing(baseline.PREFIXES_716):
        case = baseline.native_case(path(input_spec), readers)
    assert sum(x is not None for message in case.crib for x in message) == 449
    clause = base / "clause.json"
    baseline.save_case(case, clause)
    source = dict(native=specs["input.txt"], readers=specs["readers.txt"], input=input_spec,
                  reader_coordinates=readers, clause=pin(clause))
    task, native = frontier(tag, source, base, 1200)
    receipt = task.directory / "child.json"
    if receipt.is_file():
        child = load(receipt)
    else:
        child, = children(task)
    clean(child)
    actual = replay_all(source, native)
    pool = baseline.prepare_pool(source, native, child, baseline.PREFIXES_716)
    c1, rule = baseline.choose_c1(pool, baseline.ranked(pool))
    from pf1474_select import summarize_pick

    predicted = summarize_pick(c1, "C1", base)
    answer = load(path(answer_spec))
    truth = verify_key(case, answer)
    best = max((sum(a == b for a, b in zip(text, truth, strict=True)) for text in actual), default=None)
    c1_grade = baseline.grade_pick(predicted, case, truth)
    return checkpoint("ARCHIVED_REGRESSION", status="PASS" if truth in actual else "FAIL",
                      case=tag, known=449, best_correct=best, C1=c1_grade, C1_rule=rule,
                      native_status=load(native)["status"], all_certificates_replayed=len(actual),
                      exact_messages=9, input=source, archived_grade=pin(stage), archived_answer=answer_spec,
                      result=pin(native), child=pin(native.parent / "child.json"))
