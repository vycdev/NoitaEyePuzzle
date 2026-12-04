"""Preserve exact order-four source counts and measure the specificity ceiling."""
from collections import Counter
import hashlib
from time import perf_counter

import experiment as e
from replay import Replayer, direct_encode, independent_rank, joint_counts, parse_runes
from stress import METHODS, check_calibration, decoded, read_audit


STAGE = "ceiling"


def draw_four(body, rng):
    triples = tuple(zip(body, body[1:], body[2:]))
    trail = e.EulerSampler(triples).draw(rng)
    candidate = list(trail[0]) + [triple[2] for triple in trail[1:]]
    return candidate


def inputs():
    parents, _, _, answers = read_audit("stress_test")
    selected = {name: packet for name, packet in parents.items() if answers[name]["kind"] == "natural"}
    assert len(selected) == 48
    public, evaluator = {}, {}
    for parent, packet in selected.items():
        truth = answers[parent]
        source = list(truth["source"])
        for slot in e.TEST:
            source[slot] = draw_four(source[slot], e.stream(parent, "exact4", slot))
        assert source[:6] == truth["source"][:6]
        public[parent] = dict(language=packet["language"], charts=packet["charts"],
                              bodies=e.encode(source, truth["chart"], truth["bases"], truth["drift"]))
        evaluator[parent] = dict(source=source, truth=truth)
    return public, evaluator


def prepare():
    public, evaluator = inputs()
    in_path, _, _ = e.filenames(STAGE)
    section = e.NOTE.read_text().split("### Follow-up 3", 1)[1]
    protocol = section.split("\n### Follow-up", 1)[0].split("\n## What was run", 1)[0].rstrip()
    e.save(e.RESULTS / f"{STAGE}_release.json", dict(
        utc=e.utc(), input_sha256=e.save(in_path, public),
        answers_sha256=hashlib.sha256(e.json_bytes(evaluator)).hexdigest(), packets=len(public),
        protocol_sha256=hashlib.sha256(protocol.encode()).hexdigest(),
        source_sha256=e.digest(e.CODE / "ceiling.py"),
    ))


def grade():
    begin = perf_counter()
    public, sealed, seal = e.checked_scores(STAGE)
    original, old_scores, _ = e.checked_scores("stress_test")
    regenerated, evaluator = inputs()
    assert public == regenerated
    assert hashlib.sha256(e.json_bytes(evaluator)).hexdigest() == e.load(e.RESULTS / f"{STAGE}_release.json")["answers_sha256"]
    calibration = check_calibration()
    reports = {}
    max_true_error = 0.0
    max_base_error = 0.0
    literal_cells = 0
    inspections = {}
    for language in e.BOOKS:
        model = Replayer(parse_runes(language)[:25])
        rows = {}
        for name, panel in public.items():
            reference = evaluator[name]["truth"]
            if reference["language"] != language:
                continue
            assert panel["bodies"][:6] == original[name]["bodies"][:6]
            assert panel["charts"] == original[name]["charts"]
            truth_chart = panel["charts"].index(reference["chart"])
            truth_drift = reference["drift"]
            truth_index = truth_chart * 3 + e.DRIFTS.index(truth_drift)
            absolute_differences = [abs(a - b) for a, b in zip(sealed[name]["scores"][truth_index],
                                                                 old_scores[name]["scores"][truth_index])]
            max_true_error = max(max_true_error, *absolute_differences)
            changes = []
            ngram_count_difference = Counter()
            for body_index in e.TEST:
                a = reference["source"][body_index]
                b = evaluator[name]["source"][body_index]
                assert len(a) == len(b) == e.LENGTHS[body_index]
                assert a[:3] == b[:3] and a[-3:] == b[-3:]
                assert joint_counts([a], 4) == joint_counts([b], 4)
                assert direct_encode(b, reference["chart"], truth_drift,
                                     reference["bases"][body_index]) == panel["bodies"][body_index]
                changes.append(sum(x != y for x, y in zip(a, b)))
                for order in (4, 5):
                    counts_a = joint_counts([a], order)
                    counts_b = joint_counts([b], order)
                    ngram_count_difference[str(order)] += sum((counts_a - counts_b).values())
                abs_a = model.literal_baselines(original[name]["bodies"][body_index], reference["chart"], truth_drift)
                abs_b = model.literal_baselines(panel["bodies"][body_index], reference["chart"], truth_drift)
                max_base_error = max(max_base_error, *(abs(x - y) for u, v in zip(abs_a, abs_b) for x, y in zip(u, v)))
                literal_cells += sum(len(terms) for terms in abs_a)
            calls = {}
            for method, col in METHODS.items():
                calls[method] = {}
                for kind, score_table in (("original", old_scores), ("euler4", sealed)):
                    values = [entry[col] for entry in score_table[name]["scores"]]
                    margin, exact, tied, rank, gap = independent_rank(values, truth_index,
                                                                    calibration["fixed_margin"][method])
                    top = tied == 1 and max(values) + e.TOLERANCE >= calibration["cutoffs"][language][method]
                    calls[method][kind] = dict(margin_call=margin, top_call=top, exact=exact,
                                               tied=tied, rank=rank, gap=gap, winner=values.index(max(values)))
            rows[name] = dict(index=reference["index"], changes=changes, methods=calls,
                              changed_grams=dict(ngram_count_difference))
        assert max(max_true_error, max_base_error) <= e.TOLERANCE
        changed = [record for record in rows.values() if any(record["changes"])]
        worst_name = max(rows, key=lambda name: (sum(rows[name]["changes"]), -rows[name]["index"]))
        worst = rows[worst_name]
        packet = public[worst_name]
        best = worst["methods"]["relative4"]["euler4"]["winner"]
        texts = decoded([packet["bodies"][index] for index in e.TEST],
                        packet["charts"][best // 3], e.DRIFTS[best % 3], model)
        inspections[language] = dict(index=worst["index"], changes=worst["changes"], bodies=texts)
        summary = {}
        for method in METHODS:
            summary[method] = {}
            for rule in ("top_call", "margin_call"):
                summary[method][rule] = dict(
                    original_changed_subset=sum(record["methods"][method]["original"][rule] for record in changed),
                    euler4_changed_subset=sum(record["methods"][method]["euler4"][rule] for record in changed),
                    paired_changed_subset=sum(all(record["methods"][method][kind][rule]
                                                   for kind in ("original", "euler4")) for record in changed),
                    euler4_all=sum(record["methods"][method]["euler4"][rule] for record in rows.values()),
                )
        reports[language] = dict(cases=rows, summary=summary, changed_packets=len(changed),
                                 changed_bodies=sum(bool(amount) for record in changed for amount in record["changes"]),
                                 total_changed_characters=sum(sum(record["changes"]) for record in changed),
                                 max_packet_changes=max(sum(record["changes"]) for record in changed) if changed else 0)
    inspection_digest = e.save(e.BULK / "ceiling_inspection.json", inspections)
    e.save(e.RESULTS / "ceiling.json", dict(utc=e.utc(), elapsed=perf_counter() - begin, reports=reports,
                                           max_true_score_change=max_true_error, max_literal_base_change=max_base_error,
                                           literal_base_cells=literal_cells, inspected_sha256=inspection_digest,
                                           seal=seal["scores_sha256"]))


if __name__ == "__main__":
    import sys

    {"prepare": prepare, "score": lambda: e.score(STAGE), "grade": grade}[sys.argv[1]]()
