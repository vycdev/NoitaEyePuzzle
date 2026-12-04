"""Confirm the fixed joint six-body thresholds on unused source windows."""
from collections import Counter
import hashlib
import math
import subprocess
from time import perf_counter

import experiment as e
from neighborhood import certificate, shape, ScoreAudit, SCOPE
from palette import all_reserved, construct
from replay import direct_encode, joint_counts
from six import KINDS, menu, replay_offsets
from stress import euler_three


STAGE = "frontier_test"


def stage_data(language, runes, used):
    reserved = list(all_reserved(language, runes))
    reserved.extend(offset for previous in used.values() if previous["language"] == language
                    for offset in previous["offsets"])
    source_rng = e.stream(language, STAGE, "source")
    draws = e.WindowDraws(runes[25:], reserved)
    public, evaluator = {}, {}
    for index in range(24):
        picked = [draws.draw(width, source_rng) for width in e.LENGTHS]
        original = [tuple(e.RANKS[ch] for ch in body) for body, _ in picked]
        offsets = [offset for _, offset in picked]
        keys = e.stream(language, STAGE, index, "key")
        drift = keys.choice(e.DRIFTS)
        bases = [keys.randrange(e.MOD) for _ in e.LENGTHS]
        chart = e.canonical(keys.sample(range(e.MOD), e.MOD))
        rng = e.stream(language, STAGE, index, "rebases")
        rebases = [rng.randrange(e.MOD) for _ in e.LENGTHS]
        source = {
            "natural": original,
            "rebased": original,
            "euler2": e.draw_null(original, e.stream(language, STAGE, index, "euler2")),
            "euler3": euler_three(original, e.stream(language, STAGE, index, "euler3")),
        }
        original_encoded = e.encode(original, chart, bases, drift)
        template, _ = e.menu(chart, original_encoded, e.stream(language, STAGE, index, "natural-template"))
        shared = [candidate for candidate, tag, _ in template if tag == "random"]
        for condition, source_body in source.items():
            current_bases = rebases if condition == "rebased" else bases
            ciphertext = e.encode(source_body, chart, current_bases, drift)
            if condition in ("natural", "rebased"):
                random_charts = shared
            else:
                template, _ = e.menu(chart, ciphertext, e.stream(language, STAGE, index, condition, "template"))
                random_charts = [candidate for candidate, tag, _ in template if tag == "random"]
            scored, family_count = menu(chart, ciphertext, random_charts,
                                        e.stream(language, STAGE, index, condition, "expanded"))
            scored = scored[:family_count]
            name = e.opaque_id(language, STAGE, index, condition)
            public[name] = dict(language=language, bodies=ciphertext, charts=[candidate for candidate, _, _ in scored])
            evaluator[name] = dict(
                index=index, kind=condition, original=original, source=source_body, chart=chart, drift=drift,
                bases=current_bases, offsets=offsets, types=[tag for _, tag, _ in scored],
                swaps=[cycles for _, _, cycles in scored],
            )
    return public, evaluator, reserved


def cutoffs():
    oracle = e.load(e.RESULTS / "frontier.json")
    assert oracle["score_source"] == e.digest(e.RESULTS / "six_seal.json")
    assert all(value["feasible"] for value in oracle["results"].values())
    return {language: {field: row[field] for field in ("raw", "margin")} for language, row in oracle["results"].items()}


def score():
    start = perf_counter()
    thresholds = cutoffs()
    _, used = construct()
    seals = {}
    protocol = e.NOTE.read_text().split("### Follow-up 7", 1)[1]
    protocol = protocol.split("\n### Follow-up", 1)[0].split("\n## What was run", 1)[0].rstrip()
    for language in e.BOOKS:
        book, _ = e.book_runes(language)
        public, answers, _ = stage_data(language, book, used)
        ids = sorted(public)
        source = e.BULK / f"{STAGE}_{language}.in"
        result = e.BULK / f"{STAGE}_{language}.scores"
        e.write_native_input(source, e.training_path(language), public, ids, SCOPE)
        input_hash = e.digest(source)
        answer_hash = hashlib.sha256(e.json_bytes(answers)).hexdigest()
        e.save(e.RESULTS / f"{STAGE}_{language}_release.json", dict(
            utc=e.utc(), input_sha256=input_hash, answers_sha256=answer_hash,
            protocol_sha256=hashlib.sha256(protocol.encode()).hexdigest(),
            cutoffs=thresholds[language], source_sha256=e.digest(e.CODE / "frontier_confirm.py"),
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


def read_scores(handle, count):
    values = tuple(float(handle.readline().split()[1]) for _ in range(count))
    assert all(map(math.isfinite, values))
    return values


def grade():
    begin = perf_counter()
    _, prior = construct()
    sealed = e.load(e.RESULTS / f"{STAGE}_seal.json")
    thresholds = cutoffs()
    assert thresholds == sealed["cutoffs"]
    maximum_error = 0.0
    replayed = 0
    report = {}
    for language, pins in sealed["seals"].items():
        book, _ = e.book_runes(language)
        public, answers, reserved = stage_data(language, book, prior)
        output_path = e.BULK / f"{STAGE}_{language}.scores"
        assert hashlib.sha256(e.json_bytes(answers)).hexdigest() == pins["answers"]
        assert e.digest(output_path) == pins["scores"]
        assert e.digest(e.BULK / f"{STAGE}_{language}.in") == pins["input"]
        occupied = [set() for _ in book[25:]]
        for rune, start, width in reserved:
            interval = set(range(start, start + width))
            assert not interval & occupied[rune]
            occupied[rune].update(interval)
        parsed = ScoreAudit(language)
        chronological = {}
        cases = {}
        raw = thresholds[language]["raw"]
        gap = thresholds[language]["margin"]
        with output_path.open() as handle:
            for name in pins["ids"]:
                case, truth = public[name], answers[name]
                observed_chart = case["charts"].index(truth["chart"])
                origin = observed_chart*3 + e.DRIFTS.index(truth["drift"])
                if truth["index"] not in chronological:
                    replay_offsets(occupied, truth["offsets"], book[25:], truth["original"])
                    chronological[truth["index"]] = truth["offsets"]
                assert chronological[truth["index"]] == truth["offsets"]
                assert len(set(case["charts"])) == len(case["charts"])
                excluded = {glyph for body in case["bodies"][:3] for glyph in body[:8]}
                assert Counter(truth["types"]) == {"true": 1, "random": 31,
                                                    "swap": math.comb(e.MOD-len(excluded), 2)}
                assert all(not excluded.intersection(swaps[0]) for swaps in truth["swaps"] if swaps)
                cells = read_scores(handle, len(case["charts"])*3)
                for cipher, natural, source, base in zip(case["bodies"], truth["original"], truth["source"], truth["bases"]):
                    assert direct_encode(source, truth["chart"], truth["drift"], base) == cipher
                    if truth["kind"].startswith("euler"):
                        width = int(truth["kind"][-1])
                        assert joint_counts([natural], width) == joint_counts([source], width)
                        assert source[:width-1] == natural[:width-1] and source[1-width:] == natural[1-width:]
                    else:
                        assert natural == source
                assert (truth["source"] != truth["original"]) == truth["kind"].startswith("euler")
                order, margin, tied = e.rank(cells)
                peak = cells[order[0]]
                actual_win = tied == 1 and order[0] == origin
                keeps = tied == 1 and peak + e.TOLERANCE >= raw and (gap is None or margin + e.TOLERANCE >= gap)
                chosen = set(order[:tied+1]) | {origin, next(index for index in order if index != origin)}
                chosen.update(e.stream(name, "frontier-replay").sample(range(len(cells)), 32))
                heldouts = [case["bodies"][body] for body in SCOPE]
                labels, connected, repeat = certificate(heldouts)
                assert connected and repeat is not None
                rebuilt = {}
                for cell in chosen:
                    candidate, step = case["charts"][cell // 3], e.DRIFTS[cell % 3]
                    score_value = parsed.packet(shape(heldouts, candidate, step))
                    maximum_error = max(maximum_error, abs(score_value-cells[cell]))
                    rebuilt[cell] = score_value
                    replayed += 1
                assert abs(rebuilt[order[0]]-rebuilt[order[1]]-margin) <= e.TOLERANCE
                cases[truth["kind"], truth["index"]] = dict(
                    id=name, exact=actual_win, seen=len(labels), top=peak, margin=margin, called=keeps,
                    retained=keeps and actual_win, tied=tied, hypotheses=len(cells),
                )
            assert handle.readline() == ""
        per_condition = {}
        for kind in KINDS:
            group = [cases[kind, index] for index in range(24)]
            per_condition[kind] = dict(exact=sum(row["exact"] for row in group),
                                      called=sum(row["called"] for row in group),
                                      retained=sum(row["retained"] for row in group))
        paired = sum(all(cases[kind, i]["retained"] for kind in ("natural", "rebased")) for i in range(24))
        report[language] = dict(
            summary=per_condition, paired=paired,
            passed=paired >= 18 and all(per_condition[kind]["called"] <= 2 for kind in ("euler2", "euler3")),
            cases={f"{kind}_{index:02}": row for (kind, index), row in cases.items()},
        )
    assert maximum_error <= e.TOLERANCE
    e.save(e.RESULTS / f"{STAGE}.json", dict(
        utc=e.utc(), elapsed=perf_counter()-begin, maxima_error=maximum_error,
        replayed=replayed, report=report, cutoff=thresholds,
    ))
    print({language: {key: value for key, value in row.items() if key != "cases"}
           for language, row in report.items()})


if __name__ == "__main__":
    import sys

    {"score": score, "grade": grade}[sys.argv[1]]()
