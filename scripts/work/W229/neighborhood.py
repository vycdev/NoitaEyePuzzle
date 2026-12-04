"""Audit all eligible early-matched single swaps and exact observed-shape ties."""
from collections import Counter
import itertools
import math
import subprocess
from time import perf_counter

import experiment as e
from replay import parse_runes, joint_counts, quotient_counts, prefixes


SCOPE = tuple(range(3, 9))


def build(public, answers):
    expanded, layouts = {}, {}
    for name, packet in public.items():
        answer = answers[name]
        truth = tuple(answer["chart"])
        excluded = {glyph for body in packet["bodies"][:3] for glyph in body[:8]}
        eligible = list(itertools.combinations(sorted(set(range(e.MOD)) - excluded), 2))
        randoms = [tuple(chart) for chart, role in zip(packet["charts"], answer["types"]) if role == "random"]
        rows = [(truth, "true", None), *((chart, "random", None) for chart in randoms)]
        rows.extend((e.swap_chart(truth, *pair), "swap", pair) for pair in eligible)
        assert len({chart for chart, _, _ in rows}) == len(rows)
        e.stream(name, "expanded-menu").shuffle(rows)
        expanded[name] = dict(language=packet["language"], bodies=packet["bodies"],
                              charts=[chart for chart, _, _ in rows])
        layouts[name] = [(tag, pair) for _, tag, pair in rows]
    return expanded, layouts


def certificate(bodies):
    label_sets = [set(body) for body in bodies]
    observed = set.union(*label_sets)
    connected = set(label_sets[0])
    while True:
        enlarged = connected.union(*(group for group in label_sets if connected & group))
        if enlarged == connected:
            break
        connected = enlarged
    for index, body in enumerate(bodies):
        first = {}
        for pos, glyph in enumerate(body):
            if glyph in first and (pos - first[glyph]) % e.MOD:
                return observed, connected == observed, (index, first[glyph], pos)
            first.setdefault(glyph, pos)
    return observed, connected == observed, None


def shape(bodies, chart, drift):
    return [tuple((chart[glyph] - chart[body[0]] - drift * pos) % e.MOD for pos, glyph in enumerate(body))
            for body in bodies]


class ScoreAudit:
    def __init__(self, language):
        self.joint = quotient_counts(joint_counts(parse_runes(language)[:25], 4))
        self.prefix = prefixes(self.joint)

    def packet(self, anchored_bodies):
        terms = []
        for body in anchored_bodies:
            for a, b, c, d in zip(body, body[1:], body[2:], body[3:]):
                gram = ((b - a) % e.MOD, (c - a) % e.MOD, (d - a) % e.MOD)
                terms.append(math.log1p(self.joint.get(gram, 0)) - math.log(e.MOD + self.prefix.get(gram[:2], 0)))
        return math.fsum(terms)


def load_inputs():
    public, answers = {}, {}
    for stage in ("development", "qualification"):
        stage_public, _, _ = e.checked_scores(stage)
        public.update(stage_public)
        for name, answer in e.load(e.BULK / f"{stage}_answers.json").items():
            answers[name] = dict(answer, stage=stage)
    assert len(public) == len(answers) == 192
    return public, answers


def score():
    start = perf_counter()
    public, answers = load_inputs()
    expanded, _ = build(public, answers)
    files = {}
    timings = {}
    for language in e.BOOKS:
        in_path = e.BULK / f"neighborhood_{language}.in"
        out_path = e.BULK / f"neighborhood_{language}.scores"
        ids = sorted(name for name, packet in expanded.items() if packet["language"] == language)
        e.write_native_input(in_path, e.training_path(language), expanded, ids, SCOPE)
        began = perf_counter()
        with in_path.open("rb") as input_file, out_path.open("xb") as output_file:
            subprocess.run([str(e.BULK / "neighborhood")], stdin=input_file, stdout=output_file,
                           check=True, timeout=600)
        timings[language] = round(perf_counter() - began, 6)
        files[language] = dict(input=e.digest(in_path), output=e.digest(out_path), ids=ids,
                               hypotheses=sum(len(expanded[name]["charts"]) * len(e.DRIFTS) for name in ids))
    e.save(e.RESULTS / "neighborhood_seal.json",
           dict(utc=e.utc(), time_seconds=perf_counter() - start, timings=timings, files=files,
                protocol=e.digest(e.NOTE), script=e.digest(e.CODE / "neighborhood.py"),
                native=e.digest(e.CODE / "neighborhood.cpp"), binary=e.digest(e.BULK / "neighborhood")))


def grade():
    start = perf_counter()
    public, answers = load_inputs()
    expanded, layouts = build(public, answers)
    seal = e.load(e.RESULTS / "neighborhood_seal.json")
    cases = {}
    max_error = 0.0
    audited = Counter()
    for language, receipt in seal["files"].items():
        audit = ScoreAudit(language)
        path = e.BULK / f"neighborhood_{language}.scores"
        assert e.digest(path) == receipt["output"]
        assert e.digest(e.BULK / f"neighborhood_{language}.in") == receipt["input"]
        with path.open() as scores_file:
            for name in receipt["ids"]:
                case = expanded[name]
                answer = answers[name]
                charts = case["charts"]
                true_chart = tuple(answer["chart"])
                true_drift = answer["drift"]
                true_column = 3 * charts.index(true_chart) + e.DRIFTS.index(true_drift)
                pairs = [tuple(map(float, scores_file.readline().split())) for _ in range(3 * len(charts))]
                assert all(len(row) == 2 and all(map(math.isfinite, row)) for row in pairs)
                summary = {}
                for width, chosen, values in zip((3, 6), (e.TEST, SCOPE), zip(*pairs)):
                    bodies = [case["bodies"][index] for index in chosen]
                    observed, connected, repeat = certificate(bodies)
                    assert connected and repeat is not None, "Certificate premises failed"
                    truth_shape = shape(bodies, true_chart, true_drift)
                    order, gap, tied = e.rank(values)
                    at_truth = {i for i, score in enumerate(values) if abs(score - values[true_column]) <= e.TOLERANCE}
                    expected = {true_column}
                    for i, (tag, swap) in enumerate(layouts[name]):
                        if tag == "swap" and all(glyph not in observed for glyph in swap):
                            expected.add(3 * i + e.DRIFTS.index(true_drift))
                    sampled = e.stream(name, width, "neighborhood-replay").sample(range(len(values)), 64)
                    examined = set(sampled) | expected | at_truth | set(order[:tied + 1])
                    shape_match = set()
                    for index in examined:
                        chart_num, drift_num = divmod(index, 3)
                        candidate_shape = shape(bodies, charts[chart_num], e.DRIFTS[drift_num])
                        if candidate_shape == truth_shape:
                            shape_match.add(index)
                        checked = audit.packet(candidate_shape)
                        max_error = max(max_error, abs(checked - values[index]))
                        audited[str(width)] += 1
                    assert expected <= at_truth
                    assert expected == {i for i in shape_match if layouts[name][i // 3][0] != "random"}
                    # Random charts also have to agree up to a single translation on every observed label.
                    shift_matches = set()
                    gauge = min(observed)
                    for i, chart in enumerate(charts):
                        offset = chart[gauge] - true_chart[gauge]
                        if all((chart[glyph] - true_chart[glyph] - offset) % e.MOD == 0 for glyph in observed):
                            shift_matches.add(3 * i + e.DRIFTS.index(true_drift))
                    assert shift_matches == shape_match
                    assert len(shift_matches) >= 1 and shift_matches <= at_truth
                    assert max_error <= e.TOLERANCE
                    best = order[0]
                    exact = tied == 1 and best == true_column
                    better = sum(v > values[true_column] + e.TOLERANCE for v in values)
                    summary[str(width)] = dict(
                        unused=e.MOD - len(observed), repeat=repeat, same_shape=len(shape_match) - 1,
                        same_score=len(at_truth) - 1, better_than_true=better, unique_exact=exact,
                        best=best, best_rival_type=layouts[name][next(i for i in order if i != true_column) // 3][0],
                        tied_top=tied, gap=gap, true_margin=values[true_column] - values[next(i for i in order if i != true_column)],
                        replayed=len(examined),
                    )
                cases[name] = dict(language=language, kind=answer["kind"], stage=answer["stage"],
                                    index=answer["index"], eligible=len(charts) - 32, bodies=summary)
            assert scores_file.readline() == ""
    cutoffs = {
        width: sorted(case["bodies"][width]["gap"] for case in cases.values() if case["stage"] == "development")[45]
        for width in ("3", "6")
    }
    aggregates = {}
    for stage in ("development", "qualification"):
        aggregates[stage] = {}
        for language in e.BOOKS:
            by_kind = {}
            for kind in sorted({row["kind"] for row in cases.values() if row["stage"] == stage}):
                by_width = {}
                for width, cutoff in cutoffs.items():
                    rows = [case["bodies"][width] for case in cases.values()
                            if case["stage"] == stage and case["language"] == language and case["kind"] == kind]
                    for row in rows:
                        row["called"] = row["tied_top"] == 1 and row["gap"] + e.TOLERANCE >= cutoff
                    by_width[width] = dict(unique_exact=sum(row["unique_exact"] for row in rows),
                                           calls=sum(row["called"] for row in rows),
                                           retained=sum(row["unique_exact"] and row["called"] for row in rows),
                                           disconnected_charts=sum(row["same_shape"] > 0 for row in rows),
                                           accidental_score_aliases=sum(row["same_score"] - row["same_shape"] for row in rows),
                                           total_shape_aliases=sum(row["same_shape"] for row in rows),
                                           true_outranked=sum(row["better_than_true"] > 0 for row in rows))
                by_kind[kind] = by_width
            aggregates[stage][language] = by_kind
    e.save(e.RESULTS / "neighborhood.json", dict(utc=e.utc(), elapsed=perf_counter() - start, cutoffs=cutoffs,
                                                maximum_replay_error=max_error, replayed=dict(audited),
                                                aggregates=aggregates, cases=cases))
    print(aggregates)


if __name__ == "__main__":
    import sys
    {"score": score, "grade": grade}[sys.argv[1]]()
