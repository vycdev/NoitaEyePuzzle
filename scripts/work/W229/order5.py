"""Test relative order five against exact-four-gram source controls."""
import argparse
from collections import Counter
import hashlib
from itertools import chain
import math
from statistics import median
from time import perf_counter

import experiment as e
from ceiling import draw_four
from frontier_confirm import stage_data
from frontier_ceiling import STAGE as CEILING_STAGE
from neighborhood import SCOPE
from palette import construct
from replay import direct_encode, independent_rank, joint_counts, parse_runes, prefixes, quotient_counts
from stress import euler_three


STAGES = ("order5_dev", "order5_test")
KINDS = ("euler2", "euler3", "euler4")


def fixed_inputs(stage):
    is_test = stage == STAGES[1]
    prior = construct()[1] if is_test else None
    public, evaluator = {}, {}
    for language in e.BOOKS:
        if is_test:
            runes, _ = e.book_runes(language)
            old_public, old_answers, _ = stage_data(language, runes, prior)
            ordered = {
                (truth["index"], truth["kind"]): (name, old_public[name], truth)
                for name, truth in old_answers.items()
            }
            sources = [(index, ordered[index, "natural"][2]["original"], ordered[index, "natural"][2]["offsets"])
                       for index in range(24)]
        else:
            sources = e.coordinates(language, "development")
        for index, natural, offsets in sources:
            if is_test:
                name, _, plant = ordered[index, "natural"]
                chart, drift, bases = plant["chart"], plant["drift"], plant["bases"]
                conditions = {kind: (truth["source"], truth["bases"]) for kind in ("natural", "rebased", "euler2", "euler3")
                              for _, _, truth in (ordered[index, kind],)}
                alternate = list(natural)
                for slot in SCOPE:
                    alternate[slot] = draw_four(natural[slot], e.stream(name, CEILING_STAGE, slot))
            else:
                keys = e.stream(language, stage, index, "key")
                chart = e.canonical(keys.sample(range(e.MOD), e.MOD))
                drift = keys.choice(e.DRIFTS)
                bases = [keys.randrange(e.MOD) for _ in e.LENGTHS]
                conditions = {
                    "euler2": (e.draw_null(natural, e.stream(language, stage, index, "euler2")), bases),
                    "euler3": (euler_three(natural, e.stream(language, stage, index, "euler3")), bases),
                }
                alternate = list(natural)
                for slot in SCOPE:
                    alternate[slot] = draw_four(natural[slot], e.stream(language, stage, index, "euler4", slot))
            conditions["euler4"] = alternate, bases
            for condition, (source, applied_bases) in conditions.items():
                ciphertext = e.encode(source, chart, applied_bases, drift)
                role = "natural" if is_test and condition == "euler4" else condition
                rows, _ = e.menu(chart, ciphertext, e.stream(language, stage, index, role, "menu"))
                identifier = e.opaque_id(language, stage, index, condition)
                public[identifier] = dict(language=language, bodies=ciphertext,
                                          charts=[candidate for candidate, _, _ in rows])
                evaluator[identifier] = dict(
                    index=index, language=language, kind=condition, source=source, original=natural,
                    chart=chart, bases=applied_bases, drift=drift, offsets=offsets,
                )
    return public, evaluator


def key(a, b, c, d, f):
    return ((((b-a) % 83 * 83 + (c-a) % 83) * 83 + (d-a) % 83) * 83 + (f-a) % 83)


def fit(runes):
    table = Counter()
    for rune in runes:
        table.update(key(*gram) for gram in zip(rune, rune[1:], rune[2:], rune[3:], rune[4:]))
    normalizers = Counter()
    for number, count in table.items():
        normalizers[number // e.MOD] += count
    return table, normalizers


def run_score(holdouts, chart, drift, numerator, denominator):
    score = 0.0
    count_lookup = numerator.get
    context_lookup = denominator.get
    for ciphertext in holdouts:
        values = [(chart[glyph] - t*drift) % 83 for t, glyph in enumerate(ciphertext)]
        for a, b, c, d, f in zip(values, values[1:], values[2:], values[3:], values[4:]):
            code = ((((b-a) % 83 * 83 + (c-a) % 83) * 83 + (d-a) % 83) * 83 + (f-a) % 83)
            score += count_lookup(code, 0.0) - context_lookup(code // 83, DEFAULT)
    return score


DEFAULT = math.log(e.MOD)


def run(stage):
    began = perf_counter()
    if stage == STAGES[1]:
        assert release_scores(STAGES[0])[2]["scores_sha256"] == calibration()["scores_sha256"]
    public, evaluator = fixed_inputs(stage)
    in_path, score_path, seal_path = e.filenames(stage)
    pin = e.save(in_path, public)
    protocol = e.NOTE.read_text().split("### Follow-up 9", 1)[1]
    protocol = protocol.split("\n### Follow-up", 1)[0].split("\n## What was run", 1)[0].rstrip()
    e.save(e.RESULTS / f"{stage}_release.json", dict(
        utc=e.utc(), input_sha256=pin, answers_sha256=hashlib.sha256(e.json_bytes(evaluator)).hexdigest(),
        source_sha256=e.digest(e.CODE / "order5.py"), protocol_sha256=hashlib.sha256(protocol.encode()).hexdigest(),
    ))
    results = {}
    supports = {}
    durations = {}
    for language in e.BOOKS:
        start = perf_counter()
        training = e.training_path(language).read_text().splitlines()[1:]
        runes = [tuple(map(int, row.split()[1:])) for row in training]
        joint, normalizers = fit(runes)
        assert len(runes) == 25
        numerators = {gram: math.log(count + 1) for gram, count in joint.items()}
        denominators = {gram: math.log(count + e.MOD) for gram, count in normalizers.items()}
        supports[language] = dict(seen=len(joint), total=sum(joint.values()),
                                  packed_counts_sha256=hashlib.sha256(e.json_bytes(joint)).hexdigest())
        for name, packet in sorted(public.items()):
            if packet["language"] != language:
                continue
            heldouts = [packet["bodies"][slot] for slot in SCOPE]
            values = [run_score(heldouts, chart, drift, numerators, denominators)
                      for chart in packet["charts"] for drift in e.DRIFTS]
            order, _, _ = e.rank(values)
            results[name] = dict(values=values, order=order)
        durations[language] = perf_counter() - start
    e.save(seal_path, dict(
        utc=e.utc(), elapsed=perf_counter() - began, input_sha256=pin, scores_sha256=e.save(score_path, results),
        packets=len(public), hypotheses=sum(len(case["values"]) for case in results.values()),
        supports=supports, scores_seconds=durations,
    ))


def release_scores(stage):
    in_path, score_path, seal_path = e.filenames(stage)
    seal = e.load(seal_path)
    assert seal["scores_sha256"] == e.digest(score_path) and seal["input_sha256"] == e.digest(in_path)
    return e.load(in_path), e.load(score_path), seal


def calibration():
    return e.load(e.RESULTS / "order5_cutoffs.json")


def calibrate():
    _, panels, seal = release_scores(STAGES[0])
    thresholds = {}
    maxima = {}
    for language in e.BOOKS:
        ordered = []
        for i in range(24):
            pair = [e.opaque_id(language, STAGES[0], i, kind) for kind in KINDS]
            ordered.append(max(chain.from_iterable(panels[name]["values"] for name in pair)))
        maxima[language] = sorted(ordered)
        thresholds[language] = sorted(ordered)[22]
    e.save(e.RESULTS / "order5_cutoffs.json", dict(
        utc=e.utc(), scores_sha256=seal["scores_sha256"], thresholds=thresholds, sorted_maxima=maxima,
    ))


def independent_score(heldouts, chart, drift, relative, contexts):
    correction = []
    for body in heldouts:
        increments = [(chart[j] - chart[i] - drift) % e.MOD for i, j in zip(body, body[1:])]
        for first, second, third, fourth in zip(increments, increments[1:], increments[2:], increments[3:]):
            terms = (first, (first+second) % e.MOD, (first+second+third) % e.MOD,
                     (first+second+third+fourth) % e.MOD)
            correction.append(math.log1p(relative.get(terms, 0)) - math.log(e.MOD + contexts.get(terms[:-1], 0)))
    return math.fsum(correction)


def grade():
    begin = perf_counter()
    tested = calibration()["thresholds"]
    maximum_error = 0.0
    invariant_error = 0.0
    recount = 0
    results = {}
    for stage in STAGES:
        public, table, seal = release_scores(stage)
        regenerated, evaluator = fixed_inputs(stage)
        assert e.json_bytes(regenerated) == e.json_bytes(public)
        release = e.load(e.RESULTS / f"{stage}_release.json")
        assert hashlib.sha256(e.json_bytes(evaluator)).hexdigest() == release["answers_sha256"]
        editions = {}
        for language in e.BOOKS:
            runes = parse_runes(language)
            direct = quotient_counts(joint_counts(runes[:25], 5))
            contexts = prefixes(direct)
            compressed = {(a * e.MOD**3 + b * e.MOD**2 + c * e.MOD + d): count
                          for (a, b, c, d), count in direct.items()}
            packed_hash = hashlib.sha256(e.json_bytes(compressed)).hexdigest()
            assert packed_hash == seal["supports"][language]["packed_counts_sha256"]
            outcomes = {}
            for name, answer in evaluator.items():
                if answer["language"] != language:
                    continue
                panel = public[name]
                kind, index = answer["kind"], answer["index"]
                chart, drift = answer["chart"], answer["drift"]
                offsets = answer["offsets"]
                changes = []
                for i, body in enumerate(panel["bodies"]):
                    original, source = answer["original"][i], answer["source"][i]
                    rune, start, width = offsets[i]
                    assert tuple(original) == runes[rune+25][start:start+width]
                    assert direct_encode(source, chart, drift, answer["bases"][i]) == body
                    if kind.startswith("euler"):
                        width = int(kind[-1])
                        assert joint_counts([original], width) == joint_counts([source], width)
                        assert tuple(source[:width-1]) == tuple(original[:width-1])
                        assert tuple(source[1-width:]) == tuple(original[1-width:])
                    changes.append(sum(a != b for a,b in zip(original, source)))
                if kind == "euler4":
                    assert not any(changes[:3])
                origin = panel["charts"].index(list(chart))*3 + e.DRIFTS.index(drift)
                values = table[name]["values"]
                order = table[name]["order"]
                _, exact, tied, truth_rank, gap = independent_rank(values, origin, -math.inf)
                top = max(values)
                called = tied == 1 and top + e.TOLERANCE >= tested[language]
                sample = set(order[:tied+1]) | {origin}
                sample.update(e.stream(name, "order5-replay").sample(range(len(values)), 16))
                holdouts = [panel["bodies"][slot] for slot in SCOPE]
                for pos in sample:
                    hypothesis = panel["charts"][pos // 3]
                    step = e.DRIFTS[pos % 3]
                    reproduced = independent_score(holdouts, hypothesis, step, direct, contexts)
                    maximum_error = max(maximum_error, abs(reproduced-values[pos]))
                    recount += 1
                if kind == "natural" and index in (0, 7, 15, 23):
                    for cycle in range(e.MOD):
                        rebased = [direct_encode(answer["source"][slot], chart, drift,
                                                 (answer["bases"][slot]+cycle+11*slot) % e.MOD) for slot in SCOPE]
                        residual = independent_score(rebased, chart, drift, direct, contexts)
                        invariant_error = max(invariant_error, abs(residual-values[origin]))
                outcomes[kind,index] = dict(
                    called=called, exact=exact, tie=tied, rank=truth_rank, gap=gap, top=top, generating=values[origin],
                    changed=sum(changes), id=name,
                )
            if stage == STAGES[0]:
                peaks = [max(outcomes[kind, i]["top"] for kind in KINDS) for i in range(24)]
                assert sorted(peaks)[22] == tested[language]
            editions[language] = outcomes
        results[stage] = editions
    assert max(maximum_error, invariant_error) <= e.TOLERANCE
    summary = {}
    for language, rows in results[STAGES[1]].items():
        pairs = [rows["natural", i]["generating"] - rows["euler4", i]["generating"] for i in range(24)]
        selected = sum(all(rows[kind,i]["called"] and rows[kind,i]["exact"] for kind in ("natural", "rebased")) for i in range(24))
        summary[language] = dict(
            pair_advantage=sum(value > e.TOLERANCE for value in pairs), pair_ties=sum(abs(value) <= e.TOLERANCE for value in pairs),
            median_difference=median(pairs), paired=selected,
            conditions={kind: dict(
                calls=sum(rows[kind,i]["called"] for i in range(24)),
                exact=sum(rows[kind,i]["exact"] for i in range(24)),
            ) for kind in ("natural","rebased",*KINDS)},
        )
    memberships = {stage: {language: {f"{kind}_{index:02}": row for (kind,index),row in groups.items()}
                           for language, groups in editions.items()} for stage, editions in results.items()}
    e.save(e.RESULTS / "order5.json", dict(
        utc=e.utc(), duration=perf_counter()-begin, cutoffs=tested, summary=summary, cases=memberships,
        max_replay_error=maximum_error, max_invariance_error=invariant_error, scores_replayed=recount,
    ))
    print(summary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("run", "calibrate", "grade"))
    parser.add_argument("stage", nargs="?", choices=STAGES)
    args = parser.parse_args()
    action = globals()[args.action]
    action(args.stage) if args.action == "run" else action()


if __name__ == "__main__":
    main()
