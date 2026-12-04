"""Enumerate legal chart swaps with two edits and exact short-context counts."""
from bisect import bisect_left
from collections import Counter, defaultdict
import hashlib
import math
from statistics import median
from time import perf_counter

import experiment as e
from histogram_pair import geometry
from replay import Replayer, direct_encode, joint_counts, parse_runes


STAGE = "context_pair"
ORDERS = (2, 3)


def bank(runes):
    candidates = defaultdict(list)
    opportunities = Counter()
    for rune_id, text in enumerate(runes):
        clocks = {}
        for drift in e.DRIFTS:
            sites = [[] for _ in range(e.MOD)]
            for index, value in enumerate(text):
                sites[(value+index*drift) % e.MOD].append(index)
            clocks[drift] = sites
        for left in range(1, len(text)-e.MOD-1):
            right = left+e.MOD
            separation = abs(text[left]-text[right])
            if separation not in (1, 2):
                continue
            if (text[left-1], text[left+1]) != (text[right-1], text[right+1]):
                continue
            opportunities[2] += 1
            triple = left >= 2 and right+2 < len(text) and (
                (text[left-2], text[left+2]) == (text[right-2], text[right+2])
            )
            opportunities[3] += triple
            for drift, sites in clocks.items():
                a = (text[left]+left*drift) % e.MOD
                b = (text[right]+right*drift) % e.MOD
                for index in e.TEST:
                    width = e.LENGTHS[index]
                    first = max(0, right+2-width)
                    stop = min(left-1, len(text)-width)+1
                    for start in range(first, stop):
                        end = start+width
                        if bisect_left(sites[a], end)-bisect_left(sites[a], start) != 1:
                            continue
                        if bisect_left(sites[b], end)-bisect_left(sites[b], start) != 1:
                            continue
                        row = (index, rune_id, start, width, left-start, right-start)
                        candidates[2, drift].append(row)
                        if triple and left-start >= 3 and end-right >= 3:
                            candidates[3, drift].append(row)
    return candidates, dict(opportunities)


def intersects(window, others):
    rune, start, width = window
    return any(rune == other and start < a+w and a < start+width for other,a,w in others)


def construct():
    originals = e.load(e.BULK / "qualification_answers.json")
    public, evaluator, coverage = {}, {}, {}
    for language in e.BOOKS:
        runes, _ = e.book_runes(language)
        ranks = [tuple(e.RANKS[ch] for ch in rune) for rune in runes[25:]]
        sources, sites = bank(ranks)
        prior = sorted(
            ((name, answer) for name, answer in originals.items()
             if answer["kind"] == "natural" and answer["language"] == language),
            key=lambda row: row[1]["index"],
        )
        chosen = defaultdict(list)
        not_available = Counter()
        for parent, case in prior:
            chart, drift = case["chart"], case["drift"]
            original = case["source"]
            offsets = case["offsets"]
            for order in ORDERS:
                rng = e.stream(parent, STAGE, order, "selection")
                options = sources[order, drift][:]
                rng.shuffle(options)
                low_coordinates = {delta: rng.randrange(1, e.MOD-delta) for delta in (1,2)}
                silent = {
                    delta: [geometry(body, drift, low, low+delta)[0] for body in original]
                    for delta, low in low_coordinates.items()
                }
                for active, rune, start, width, left, right in options:
                    location = (rune,start,width)
                    if intersects(location, chosen[order]) or intersects(location, (o for i,o in enumerate(offsets) if i != active)):
                        continue
                    body = ranks[rune][start:start+width]
                    delta = abs(body[right]-body[left])
                    options_by_body = silent[delta]
                    if any(not entry for i,entry in enumerate(options_by_body) if i != active):
                        continue
                    a, b = (left,right) if body[left] < body[right] else (right,left)
                    low = low_coordinates[delta]
                    glyphs = (chart.index(low), chart.index(low+delta))
                    active_base = (low-body[a]-a*drift) % e.MOD
                    bases = [active_base if i == active else rng.choice(entry) for i,entry in enumerate(options_by_body)]
                    natural = [tuple(plaintext) for plaintext in original]
                    natural[active] = body
                    alternative = [list(plaintext) for plaintext in natural]
                    alternative[active][a],alternative[active][b] = alternative[active][b],alternative[active][a]
                    new_chart = e.swap_chart(chart, *glyphs)
                    ciphertext = e.encode(natural, chart, bases, drift)
                    rows, _ = e.menu(tuple(chart), ciphertext, e.stream(parent, STAGE, order, "menu"))
                    if not any(candidate == new_chart for candidate,_,_ in rows):
                        slot = max(i for i,(_,tag,_) in enumerate(rows) if tag == "swap")
                        rows[slot] = new_chart, "swap", glyphs
                    name = e.opaque_id(language, STAGE, case["index"], order)
                    public[name] = dict(language=language, charts=[candidate for candidate,_,_ in rows], bodies=ciphertext)
                    evaluator[name] = dict(
                        order=order, language=language, index=case["index"], parent=parent, active=active,
                        location=location, source=natural, alternate=alternative, bases=bases, delta=delta,
                        positions=(a,b), chart=tuple(chart), rival=new_chart, drift=drift, glyphs=glyphs,
                    )
                    chosen[order].append(location)
                    break
                else:
                    not_available[order] += 1
        coverage[language] = dict(
            opportunity_sites=sites, effects={f"{order}/{drift}": len(sources[order,drift])
                                              for order in ORDERS for drift in e.DRIFTS},
            placed={order: len(chosen[order]) for order in ORDERS}, unavailable=dict(not_available),
        )
    return public, evaluator, coverage


def score():
    start = perf_counter()
    public, answers, census = construct()
    in_path, score_path, seal_path = e.filenames(STAGE)
    input_hash = e.save(in_path, public)
    commit = hashlib.sha256(e.json_bytes(dict(answers=answers, census=census))).hexdigest()
    protocol = e.NOTE.read_text().split("### Follow-up 11", 1)[1]
    protocol = protocol.split("\n### Follow-up", 1)[0].split("\n## What was run", 1)[0].rstrip()
    e.save(e.RESULTS / f"{STAGE}_release.json", dict(
        utc=e.utc(), input_sha256=input_hash, answers_sha256=commit,
        protocol_sha256=hashlib.sha256(protocol.encode()).hexdigest(),
        source_sha256=e.digest(e.CODE / "context_pair.py"),
    ))
    results, runtime = e.run_scorer(STAGE, public)
    e.save(seal_path, dict(
        utc=e.utc(), elapsed=perf_counter()-start, input_sha256=input_hash, scores_sha256=e.save(score_path, results),
        scores_seconds=runtime, hypotheses=sum(len(case["scores"]) for case in results.values()),
    ))


def grade():
    begin = perf_counter()
    public, sealed, _ = e.checked_scores(STAGE)
    recreated, answers, census = construct()
    assert e.json_bytes(recreated) == e.json_bytes(public)
    commit = hashlib.sha256(e.json_bytes(dict(answers=answers, census=census))).hexdigest()
    assert commit == e.load(e.RESULTS / f"{STAGE}_release.json")["answers_sha256"]
    parents = e.load(e.BULK / "qualification_answers.json")
    records, summary = {}, {}
    error = trigram_score_change = 0.0
    replayed = 0
    for language in e.BOOKS:
        runes = parse_runes(language)
        replayer = Replayer(runes[:25])
        used = defaultdict(list)
        for name, answer in answers.items():
            if answer["language"] != language:
                continue
            case, order, index = public[name], answer["order"], answer["active"]
            prior = parents[answer["parent"]]
            assert not intersects(answer["location"], used[order])
            assert not intersects(answer["location"], (o for i,o in enumerate(prior["offsets"]) if i != index))
            used[order].append(answer["location"])
            rune, start, width = answer["location"]
            assert answer["source"][index] == runes[rune+25][start:start+width]
            assert abs(answer["positions"][0]-answer["positions"][1]) == e.MOD
            assert not (set(answer["glyphs"]) & {glyph for body in case["bodies"][:3] for glyph in body[:8]})
            for i,(before,after,base,ciphertext) in enumerate(zip(
                answer["source"], answer["alternate"], answer["bases"], case["bodies"]
            )):
                if index != i:
                    assert list(before) == prior["source"][i] == after
                assert len(ciphertext) == e.LENGTHS[i]
                assert direct_encode(before,answer["chart"],answer["drift"],base) == ciphertext
                assert direct_encode(after,answer["rival"],answer["drift"],base) == ciphertext
                assert sum(a!=b for a,b in zip(before,after)) == (2 if index == i else 0)
                assert joint_counts([before],order) == joint_counts([after],order)
                head = 3 if order == 3 else 1
                assert tuple(before[:head]) == tuple(after[:head])
                assert tuple(before[-order+1:]) == tuple(after[-order+1:])
            origin = 3*case["charts"].index(list(answer["chart"])) + e.DRIFTS.index(answer["drift"])
            other = 3*case["charts"].index(list(answer["rival"])) + e.DRIFTS.index(answer["drift"])
            table = sealed[name]["scores"]
            if order == 3:
                trigram_score_change = max(trigram_score_change, *(abs(table[origin][col]-table[other][col])
                                                                    for col in (0, 3)))
            methods = {}
            sample = {origin, other, *e.stream(name, STAGE, "audit").sample(range(len(table)), 16)}
            for arm,values in zip(e.ARMS, zip(*table)):
                ranks,_,ties = e.rank(values)
                marker = values[origin]-values[other]
                methods[arm] = dict(
                    correct=marker > e.TOLERANCE, tied=abs(marker) <= e.TOLERANCE,
                    unique_full=ranks[0] == origin and ties == 1, pair_margin=marker,
                )
                sample.update(ranks[:ties+1])
            holdouts = [case["bodies"][slot] for slot in e.TEST]
            for cell in sample:
                candidate, drift = case["charts"][cell//3], e.DRIFTS[cell%3]
                checked = tuple(map(math.fsum, zip(*(replayer.body(body,candidate,drift) for body in holdouts))))
                error = max(error, *(abs(a-b) for a,b in zip(checked, table[cell])))
                replayed += len(e.ARMS)
            records[name] = dict(
                index=answer["index"], order=order, language=language, active=index, edits=answer["positions"],
                location=answer["location"], delta=answer["delta"], methods=methods,
            )
        summary[language] = {}
        for order in ORDERS:
            subset = [row["methods"] for row in records.values() if row["language"] == language and row["order"] == order]
            summary[language][str(order)] = dict(
                available=len(subset), arms={arm: dict(
                    correct=sum(row[arm]["correct"] for row in subset),
                    tied=sum(row[arm]["tied"] for row in subset),
                    unique_full=sum(row[arm]["unique_full"] for row in subset),
                    median_margin=median(row[arm]["pair_margin"] for row in subset) if subset else None,
                ) for arm in e.ARMS},
            )
    assert max(error, trigram_score_change) <= e.TOLERANCE
    e.save(e.RESULTS / f"{STAGE}.json", dict(
        utc=e.utc(), elapsed=perf_counter()-begin, errors=error, max_trigram_change=trigram_score_change,
        replayed=replayed, records=records, details=census, summary=summary,
    ))
    print(summary)


if __name__ == "__main__":
    import sys

    {"score": score, "grade": grade}[sys.argv[1]]()
