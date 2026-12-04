"""Find exactly two-edit, count-matched legal chart rivals on reused plants."""
from collections import Counter
import hashlib
import math
from statistics import median
from time import perf_counter

import experiment as e
from replay import Replayer, direct_encode, joint_counts, parse_runes


STAGE = "histogram_pair"
ARMS = ("unigram_match", "bigram_match")


def geometry(body, drift, low, high):
    positions = [[] for _ in range(e.MOD)]
    for t, value in enumerate(body):
        positions[(value + t*drift) % e.MOD].append(t)
    silent, mono, bi = [], [], []
    for base in range(e.MOD):
        near, far = positions[(low-base) % e.MOD], positions[(high-base) % e.MOD]
        if not near and not far:
            silent.append(base)
        if len(near) != 1 or len(far) != 1:
            continue
        left, right = near[0], far[0]
        if (body[right]-body[left]) % e.MOD != high-low:
            continue
        assert abs(right-left) == e.MOD
        mono.append((base, left, right))
        if min(left, right) > 0 and max(left, right) < len(body)-1:
            if (body[left-1], body[left+1]) == (body[right-1], body[right+1]):
                bi.append((base, left, right))
    return silent, mono, bi


def draws(source, chart, drift, name):
    results = {arm: [] for arm in ARMS}
    for delta in (1, 2):
        coordinate = e.stream(name, STAGE, delta, "chart").randrange(1, e.MOD-delta)
        high = coordinate + delta
        pair = tuple(sorted((chart.index(coordinate), chart.index(high))))
        counts = [geometry(body, drift, coordinate, high) for body in source]
        for body_index in e.TEST:
            if any(not entry[0] for i, entry in enumerate(counts) if i != body_index):
                continue
            for arm, part in zip(ARMS, (1, 2)):
                for base, first, second in counts[body_index][part]:
                    results[arm].append((delta, pair, body_index, base, first, second, tuple(row[0] for row in counts)))
        yield delta, coordinate, counts, results


def generate():
    prior = e.load(e.BULK / "qualification_answers.json")
    public, evaluator, coverage = {}, {}, {}
    for parent, answer in prior.items():
        if answer["kind"] != "natural":
            continue
        language = answer["language"]
        source, chart, drift = answer["source"], answer["chart"], answer["drift"]
        alternatives = None
        exhaustive = []
        for delta, coordinate, counts, alternatives in draws(source, chart, drift, parent):
            exhaustive.append(dict(delta=delta, low=coordinate, counts=counts))
        coverage[parent] = dict(language=language, index=answer["index"], alternatives={a: len(v) for a,v in alternatives.items()},
                                exhaustive=exhaustive)
        for arm, candidates in alternatives.items():
            rng = e.stream(parent, STAGE, arm, "witness")
            if not candidates:
                continue
            delta, pair, active, base, first, second, silent_lists = rng.choice(candidates)
            bases = [base if i == active else rng.choice(silent) for i, silent in enumerate(silent_lists)]
            alternative = [list(body) for body in source]
            alternative[active][first], alternative[active][second] = alternative[active][second], alternative[active][first]
            wrong = e.swap_chart(chart, *pair)
            ciphertext = e.encode(source, chart, bases, drift)
            rows, _ = e.menu(tuple(chart), ciphertext, e.stream(parent, STAGE, arm, "menu"))
            if not any(candidate == wrong for candidate, _, _ in rows):
                slot = max(i for i, (_, tag, _) in enumerate(rows) if tag == "swap")
                rows[slot] = wrong, "swap", pair
            name = e.opaque_id(language, STAGE, answer["index"], arm)
            public[name] = dict(language=language, charts=[candidate for candidate, _, _ in rows], bodies=ciphertext)
            evaluator[name] = dict(
                index=answer["index"], language=language, parent=parent, arm=arm, chart=tuple(chart), rival=wrong,
                source=source, alternative=alternative, bases=bases, drift=drift, delta=delta,
                pair=pair, position=[active, first, second],
            )
    return public, evaluator, coverage


def run():
    begin = perf_counter()
    public, evaluator, coverage = generate()
    in_path, score_path, seal_path = e.filenames(STAGE)
    input_hash = e.save(in_path, public)
    commit = hashlib.sha256(e.json_bytes(dict(evaluator=evaluator, coverage=coverage))).hexdigest()
    protocol = e.NOTE.read_text().split("### Follow-up 10", 1)[1]
    protocol = protocol.split("\n### Follow-up", 1)[0].split("\n## What was run", 1)[0].rstrip()
    e.save(e.RESULTS / f"{STAGE}_release.json", dict(
        utc=e.utc(), input_sha256=input_hash, answers_sha256=commit,
        protocol_sha256=hashlib.sha256(protocol.encode()).hexdigest(),
        source_sha256=e.digest(e.CODE / "histogram_pair.py"),
    ))
    scored, timing = e.run_scorer(STAGE, public)
    e.save(seal_path, dict(
        utc=e.utc(), elapsed=perf_counter()-begin, input_sha256=input_hash, scores_sha256=e.save(score_path, scored),
        arms=e.ARMS, scores_seconds=timing, hypotheses=sum(len(case["scores"]) for case in scored.values()),
    ))


def brute_bases(body, chart, drift, low, high):
    near = chart.index(low)
    far = chart.index(high)
    silent, mono, bi = [], [], []
    for base in range(e.MOD):
        encrypted = direct_encode(body, chart, drift, base)
        indices = [i for i, label in enumerate(encrypted) if label in (near, far)]
        if not indices:
            silent.append(base)
            continue
        if len(indices) != 2 or abs(indices[0]-indices[1]) != e.MOD:
            continue
        if encrypted[indices[0]] == far:
            indices.reverse()
        left, right = indices
        if encrypted[left] != near or encrypted[right] != far:
            continue
        alternative = list(body)
        for i in indices:
            delta = high-low if encrypted[i] == near else low-high
            alternative[i] = (body[i]+delta) % e.MOD
        if Counter(body) != Counter(alternative):
            continue
        mono.append((base, left, right))
        if min(indices) > 0 and max(indices) < len(body)-1:
            if joint_counts([body], 2) == joint_counts([alternative], 2):
                bi.append((base, left, right))
    return silent, mono, bi


def unigram_likelihood(body, logs, shift):
    return math.fsum(logs[(value+shift) % e.MOD] for value in body)


def grade():
    begin = perf_counter()
    public, sealed, _ = e.checked_scores(STAGE)
    regenerated, answers, coverage = generate()
    assert e.json_bytes(regenerated) == e.json_bytes(public)
    full_hash = hashlib.sha256(e.json_bytes(dict(evaluator=answers, coverage=coverage))).hexdigest()
    assert full_hash == e.load(e.RESULTS / f"{STAGE}_release.json")["answers_sha256"]
    prior = e.load(e.BULK / "qualification_answers.json")
    maximum_error = unigram_error = 0.0
    replayed = configurations = 0
    summary = {}
    packets = {}
    for language in e.BOOKS:
        runes = parse_runes(language)
        replayer = Replayer(runes[:25])
        counts = Counter(character for rune in runes[:25] for character in rune)
        denominator = sum(counts.values()) + e.MOD
        logs = [math.log((counts[value]+1)/denominator) for value in range(e.MOD)]
        for parent, variants in coverage.items():
            if variants["language"] != language:
                continue
            rule = prior[parent]
            chart, drift = rule["chart"], rule["drift"]
            expected = dict.fromkeys(ARMS, 0)
            for record in variants["exhaustive"]:
                delta, low = record["delta"], record["low"]
                evidence = [brute_bases(body, chart, drift, low, low+delta) for body in rule["source"]]
                assert evidence == record["counts"]
                configurations += len(rule["source"])*e.MOD
                for index in e.TEST:
                    if all(enumeration[0] for i, enumeration in enumerate(evidence) if i != index):
                        expected["unigram_match"] += len(evidence[index][1])
                        expected["bigram_match"] += len(evidence[index][2])
            assert expected == variants["alternatives"]
        for name, answer in answers.items():
            if answer["language"] != language:
                continue
            panel = public[name]
            chart, other, drift = answer["chart"], answer["rival"], answer["drift"]
            first = panel["charts"].index(list(chart))*3 + e.DRIFTS.index(drift)
            alt = panel["charts"].index(list(other))*3 + e.DRIFTS.index(drift)
            changes = []
            for body, source, rival, base in zip(panel["bodies"], answer["source"], answer["alternative"], answer["bases"]):
                assert direct_encode(source, chart, drift, base) == body
                assert direct_encode(rival, other, drift, base) == body
                assert Counter(source) == Counter(rival)
                if answer["arm"] == "bigram_match":
                    assert joint_counts([source], 2) == joint_counts([rival], 2)
                changes.append(sum(a != b for a,b in zip(source,rival)))
                for shift in range(e.MOD):
                    diff = abs(unigram_likelihood(source, logs, shift)-unigram_likelihood(rival, logs, shift))
                    unigram_error = max(unigram_error, diff)
            assert sum(changes) == 2 and changes[answer["position"][0]] == 2
            assert not ({glyph for body in panel["bodies"][:3] for glyph in body[:8]} & set(answer["pair"]))
            score_table = sealed[name]["scores"]
            selected = {first, alt, *e.stream(name, STAGE, "audit").sample(range(len(score_table)), 16)}
            methods = {}
            for arm, values in zip(e.ARMS, zip(*score_table)):
                order, _, tied = e.rank(values)
                selected.update(order[:tied+1])
                margin = values[first]-values[alt]
                methods[arm] = dict(
                    pair_correct=margin > e.TOLERANCE, pair_tied=abs(margin) <= e.TOLERANCE,
                    unique_full=order[0] == first and tied == 1, pair_margin=margin,
                )
            holdouts = [panel["bodies"][slot] for slot in e.TEST]
            for index in selected:
                candidate, step = panel["charts"][index//3], e.DRIFTS[index%3]
                independent = tuple(map(math.fsum, zip(*(replayer.body(body, candidate, step) for body in holdouts))))
                maximum_error = max(maximum_error, *(abs(a-b) for a,b in zip(independent, score_table[index])))
                replayed += len(e.ARMS)
            packets[name] = dict(
                language=language, index=answer["index"], arm=answer["arm"], methods=methods,
                positions=answer["position"], delta=answer["delta"], edits=changes,
            )
        summary[language] = {}
        for arm in ARMS:
            available = [record["methods"] for record in packets.values() if record["language"] == language and record["arm"] == arm]
            summary[language][arm] = dict(
                count=len(available),
                methods={
                    method: dict(
                        correct=sum(record[method]["pair_correct"] for record in available),
                        tied=sum(record[method]["pair_tied"] for record in available),
                        exact_full=sum(record[method]["unique_full"] for record in available),
                        median_margin=median(record[method]["pair_margin"] for record in available) if available else None,
                    ) for method in e.ARMS
                },
            )
    assert max(maximum_error, unigram_error) <= e.TOLERANCE
    e.save(e.RESULTS / f"{STAGE}.json", dict(
        utc=e.utc(), elapsed=perf_counter()-begin, summary=summary, cases=packets,
        available={parent: row["alternatives"] for parent, row in coverage.items()},
        maximum_error=maximum_error, maximum_unigram_error=unigram_error,
        replayed_scores=replayed, individually_checked_bases=configurations,
    ))
    print(summary)


if __name__ == "__main__":
    import sys

    {"run": run, "grade": grade}[sys.argv[1]]()
