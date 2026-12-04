"""Challenge the fixed six-body confidence rule with exact-four-gram controls."""
from collections import Counter
import hashlib
import subprocess
from time import perf_counter

import experiment as e
from ceiling import draw_four
from frontier_confirm import STAGE as PARENT, cutoffs, read_scores, stage_data
from neighborhood import ScoreAudit, SCOPE, shape
from palette import construct
from replay import direct_encode, joint_counts
from stress import decoded
from replay import parse_runes, Replayer


STAGE = "frontier_ceiling"


def inputs(language, used):
    book, _ = e.book_runes(language)
    original, truth, _ = stage_data(language, book, used)
    public, evaluator = {}, {}
    for name, packet in original.items():
        parent = truth[name]
        if parent["kind"] != "natural":
            continue
        changed = list(parent["source"])
        for slot in SCOPE:
            changed[slot] = draw_four(changed[slot], e.stream(name, STAGE, slot))
        ciphertext = e.encode(changed, parent["chart"], parent["bases"], parent["drift"])
        assert ciphertext[:3] == packet["bodies"][:3]
        public[name] = dict(language=language, bodies=ciphertext, charts=packet["charts"])
        evaluator[name] = dict(parent=parent, alternate=changed)
    return public, evaluator


def score():
    start = perf_counter()
    thresholds = cutoffs()
    _, used = construct()
    seals = {}
    protocol = e.NOTE.read_text().split("### Follow-up 8", 1)[1]
    protocol = protocol.split("\n### Follow-up", 1)[0].split("\n## What was run", 1)[0].rstrip()
    for language in e.BOOKS:
        public, answers = inputs(language, used)
        ids = sorted(public)
        source = e.BULK / f"{STAGE}_{language}.in"
        result = e.BULK / f"{STAGE}_{language}.scores"
        e.write_native_input(source, e.training_path(language), public, ids, SCOPE)
        input_hash = e.digest(source)
        answer_hash = hashlib.sha256(e.json_bytes(answers)).hexdigest()
        e.save(e.RESULTS / f"{STAGE}_{language}_release.json", dict(
            utc=e.utc(), input_sha256=input_hash, answers_sha256=answer_hash,
            protocol_sha256=hashlib.sha256(protocol.encode()).hexdigest(),
            cutoffs=thresholds[language], source_sha256=e.digest(e.CODE / "frontier_ceiling.py"),
        ))
        began = perf_counter()
        with source.open("rb") as input_file, result.open("xb") as output_file:
            subprocess.run([str(e.BULK / "neighborhood")], stdin=input_file, stdout=output_file,
                           check=True, timeout=600)
        seals[language] = dict(scores=e.digest(result), input=input_hash, answers=answer_hash,
                               ids=ids, hypotheses=sum(3*len(packet["charts"]) for packet in public.values()),
                               seconds=perf_counter() - began)
    e.save(e.RESULTS / f"{STAGE}_seal.json", dict(utc=e.utc(), seals=seals,
                                                 total_seconds=perf_counter() - start, cutoffs=thresholds))


def read_original(pins, records, relevant, language):
    path = e.BULK / f"{PARENT}_{language}.scores"
    assert e.digest(path) == pins["scores"]
    indexed = {record["id"]: record for record in records.values()}
    originals = {}
    with path.open() as handle:
        for index in pins["ids"]:
            count = indexed[index]["hypotheses"]
            if index in relevant:
                originals[index] = read_scores(handle, count)
            else:
                for _ in range(count):
                    assert handle.readline()
        assert handle.readline() == ""
    return originals


def check_body(source, alternate, encrypted, chart, drift, base):
    assert len(source) == len(alternate)
    assert source[:3] == tuple(alternate[:3]) and source[-3:] == tuple(alternate[-3:])
    assert joint_counts([source], 4) == joint_counts([alternate], 4)
    assert direct_encode(alternate, chart, drift, base) == encrypted
    return sum(a != b for a, b in zip(source, alternate))


def grade():
    begin = perf_counter()
    _, used = construct()
    parents = e.load(e.RESULTS / f"{PARENT}.json")["report"]
    parent_seals = e.load(e.RESULTS / f"{PARENT}_seal.json")["seals"]
    sealed = e.load(e.RESULTS / f"{STAGE}_seal.json")
    thresholds = cutoffs()
    assert thresholds == sealed["cutoffs"]
    error = true_error = 0.0
    replayed = 0
    result = {}
    inspections = {}
    for language, pins in sealed["seals"].items():
        public, answers = inputs(language, used)
        old_cases = parents[language]["cases"]
        original = read_original(parent_seals[language], old_cases, public, language)
        proof = ScoreAudit(language)
        score_path = e.BULK / f"{STAGE}_{language}.scores"
        assert hashlib.sha256(e.json_bytes(answers)).hexdigest() == pins["answers"]
        assert e.digest(score_path) == pins["scores"]
        assert e.digest(e.BULK / f"{STAGE}_{language}.in") == pins["input"]
        raw, margin_cut = (thresholds[language][name] for name in ("raw", "margin"))
        rows = {}
        with score_path.open() as handle:
            for name in pins["ids"]:
                case = public[name]
                generating = answers[name]["parent"]
                source, alternative = generating["source"], answers[name]["alternate"]
                assert alternative[:3] == source[:3]
                chart, drift = generating["chart"], generating["drift"]
                actual = 3*case["charts"].index(chart) + e.DRIFTS.index(drift)
                candidate_scores = read_scores(handle, len(case["charts"])*3)
                assert len(original[name]) == len(candidate_scores)
                old = old_cases[f'natural_{generating["index"]:02}']
                changes = [check_body(source[slot], alternative[slot], case["bodies"][slot], chart, drift,
                                      generating["bases"][slot]) for slot in SCOPE]
                true_error = max(true_error, abs(original[name][actual] - candidate_scores[actual]))
                order, margin, tied = e.rank(candidate_scores)
                peak = candidate_scores[order[0]]
                actual_winner = tied == 1 and order[0] == actual
                called = tied == 1 and peak + e.TOLERANCE >= raw and (
                    margin_cut is None or margin + e.TOLERANCE >= margin_cut
                )
                selected = set(order[:tied+1]) | {actual}
                selected.update(e.stream(name, STAGE, "replay").sample(range(len(candidate_scores)), 32))
                heldouts = [case["bodies"][slot] for slot in SCOPE]
                for pos in selected:
                    score_value = proof.packet(shape(heldouts, case["charts"][pos // 3], e.DRIFTS[pos % 3]))
                    error = max(error, abs(score_value-candidate_scores[pos]))
                    replayed += 1
                rows[name] = dict(
                    index=generating["index"], changes=changes, exact=actual_winner, called=called,
                    score=peak, margin=margin, winner=order[0], parent_called=old["called"],
                    parent_margin=old["margin"], parent_score=old["top"],
                )
            assert handle.readline() == ""
        changed = [record for record in rows.values() if any(record["changes"])]
        worst_name = max(rows, key=lambda name: (sum(rows[name]["changes"]), -rows[name]["index"]))
        worst = rows[worst_name]
        packet = public[worst_name]
        model = Replayer(parse_runes(language)[:25])
        selected = worst["winner"]
        texts = decoded([packet["bodies"][slot] for slot in SCOPE], packet["charts"][selected//3],
                        e.DRIFTS[selected % 3], model)
        inspections[language] = dict(index=worst["index"], changes=worst["changes"], bodies=texts)
        result[language] = dict(
            changed_packets=len(changed), changed_bodies=sum(bool(amount) for row in changed for amount in row["changes"]),
            changed_chars=sum(sum(row["changes"]) for row in changed),
            correct=sum(row["exact"] for row in changed), null_calls=sum(row["called"] for row in changed),
            paired_calls=sum(row["called"] and row["parent_called"] for row in changed),
            parent_calls=sum(row["parent_called"] for row in changed), rows=rows,
        )
    assert max(error, true_error) <= e.TOLERANCE
    inspection_hash = e.save(e.BULK / f"{STAGE}_inspection.json", inspections)
    e.save(e.RESULTS / f"{STAGE}.json", dict(
        utc=e.utc(), elapsed=perf_counter() - begin, result=result, maximum_error=error,
        maximum_true_score_error=true_error, replayed=replayed, inspection_sha256=inspection_hash,
    ))
    print({language: {k: v for k, v in data.items() if k != "rows"} for language, data in result.items()})


if __name__ == "__main__":
    import sys

    {"score": score, "grade": grade}[sys.argv[1]]()
