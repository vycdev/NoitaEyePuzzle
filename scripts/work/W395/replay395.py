"""Check the sealed transfer results, then grade the matched comparisons."""

from collections import defaultdict
from decimal import Decimal, localcontext
from fractions import Fraction
from math import fsum, prod
from statistics import mean, median
from time import perf_counter

import distinct
import protocol as rules
import replay
import transfer

from packets395 import (ARMS, EDITIONS, NAMESPACE, PACKETS, PRIOR_RECEIPT, RUNO_DELTA, assert_anatomy,
                        draw_namespace, exclusions, mapped, remap_windows)


CUTOFF = Decimal(".02")
FITTING = 6
WIDTHS = ("0", "24")
SINGLETONS = [(i,) for i in range(rules.PHASES)]


def rate(terms):
    num = prod(value ** power for value, power in terms.items() if power > 0)
    den = prod(value ** -power for value, power in terms.items() if power < 0)
    return Fraction(num, den)


def verify_call(pooled, separate, count, floating_score):
    ratio = rate(pooled) / rate(separate)
    with localcontext() as precision:
        precision.prec = 70
        boundary = (count * CUTOFF).exp()
        observed = Decimal(ratio.numerator) / Decimal(ratio.denominator)
        assert abs(boundary - observed) > Decimal("1e-60")
        decision = observed >= boundary
    assert decision == (floating_score >= float(CUTOFF))
    return decision


def read_sealed(bulk, compact):
    generation = rules.read(compact / "generation.json")
    for name, digest in generation["sha256"].items():
        assert rules.sha(bulk / name) == digest
    selection = rules.read(compact / "transfer_selection_seal.json")
    registered = rules.read(compact / "transfer_registration_seal.json")
    scored = rules.read(compact / "transfer_score_seal.json")
    assert (rules.sha(bulk / "transfer_selection.json") == selection["selection_sha256"]
            == registered["selection_sha256"])
    assert rules.sha(bulk / "transfer_training.json") == selection["train_sha256"]
    assert rules.sha(bulk / "transfer_registration.json") == registered["input_sha256"]
    assert (rules.sha(bulk / "transfer_registered.json") == registered["sha256"]
            == scored["registrations_sha256"])
    assert rules.sha(bulk / "transfer_holdout.json") == scored["heldout_sha256"]
    assert rules.sha(compact / "transfer_scores.json") == scored["sha256"]
    panels = {phase: {row["id"]: row["panels"] for row in rules.read(bulk / f"transfer_{phase}.json")}
              for phase in ("training", "registration", "holdout")}
    states = {"selection": rules.read(bulk / "transfer_selection.json"),
              "registration": rules.read(bulk / "transfer_registered.json"),
              "score": rules.read(compact / "transfer_scores.json")}
    assert all(rows.keys() == states["selection"].keys() for rows in (*panels.values(), *states.values()))
    assert len(states["selection"]) == generation["tickets"] == selection["tickets"]
    return panels, states


def fitted_counts(training, starts):
    return replay.phase_counts(training, starts, [rules.PREFIX] * FITTING, rules.PHASES)


def score_terms(test, starts, counts, groups):
    first_cells = [rules.PREFIX + (length - rules.PREFIX) // 2 for length in rules.LENGTHS[FITTING:]]
    heldout = replay.phase_counts(test, starts, first_cells, rules.PHASES)
    return replay.symbolic(counts, heldout, groups, rules.LABELS)


def check_registration(guides, counts, pairs, stages):
    for k in WIDTHS:
        for kind, groups in (("pooled", pairs), ("separate", SINGLETONS)):
            exact = []
            for guide in guides:
                factors = [transfer.symbolic_factors(counts, guide[:int(k)], start, rules.PREFIX, groups)
                           for start in (0, rules.OFFSET)]
                exact.append(rules.OFFSET if rate(factors[1]) > rate(factors[0]) else 0)
            assert exact == stages["widths"][k][kind]["starts"]


def verify_ticket(panels, sealed, token, case):
    training = panels["training"][token]
    guides = panels["registration"][token]
    heldout = panels["holdout"][token]
    pick = sealed["selection"][token]
    registered = sealed["registration"][token]
    scored = sealed["score"][token]
    result = transfer.verify_ticket(training, guides, heldout, pick, registered, scored, case)
    if result["status"] != "complete":
        return result
    assert sum(map(len, training)) == 533 and sum(map(len, heldout)) == result["heldout"] == 140
    count = result["heldout"]
    truth = replay.origins(case["mask"], rules.OFFSET)
    starts = replay.origins(pick["start_mask"] << 3, rules.OFFSET)[:FITTING]
    pairs = pick["matching"]
    counts = fitted_counts(training, starts)
    check_registration(guides, counts, pairs, registered)
    for width, values in result["widths"].items():
        chosen = values["pooled_starts"]
        terms = [score_terms(heldout, chosen, counts, groups) for groups in (pairs, SINGLETONS)]
        values["call"] = verify_call(*terms, count, values["gain"])
        values["correct_starts"] = sum(a == b for a, b in zip(chosen, truth[FITTING:]))
    oracle = [replay.log_value(score_terms(heldout, truth[FITTING:], counts, group)) / count
              for group in (SINGLETONS, pairs)]
    result["oracle_test_starts"] = {"pooled_nats": oracle[1], "gain": oracle[1] - oracle[0]}
    result["paired_call"] = result["widths"]["24"]["call"] and result["correct_pairs"] >= 12
    return result


def grade(cases):
    output = {}
    for lang in EDITIONS:
        rows = [case for case in cases if case["language"] == lang]
        assert len(rows) == PACKETS
        summary = {}
        for arm in ARMS:
            done = [case[arm] for case in rows if case.get(arm, {}).get("status") == "complete"]
            views = [row["widths"]["24"] for row in done]
            calls = sum(row["call"] for row in views)
            matched = sum(row["paired_call"] for row in done)
            missing = PACKETS - len(done)
            row = {"complete": len(done), "calls24": [calls, calls + missing],
                   "calls_with_12_scaffold_pairs": [matched, matched + missing]}
            if done:
                row.update(mean_gain24=mean(view["gain"] for view in views),
                           gain24_range=[min(view["gain"] for view in views), max(view["gain"] for view in views)],
                           starts24_correct=sum(view["correct_starts"] for view in views),
                           starts0_correct=sum(item["widths"]["0"]["correct_starts"] for item in done),
                           calls0=sum(item["widths"]["0"]["call"] for item in done),
                           mean_gain0=mean(item["widths"]["0"]["gain"] for item in done),
                           mean_oracle_test_gain=mean(item["oracle_test_starts"]["gain"] for item in done),
                           mean_full_oracle_gain=mean(item["oracle_scores"][1] - item["oracle_scores"][0] for item in done),
                           median_scaffold_pairs=median(item["correct_pairs"] for item in done),
                           n_ge12_scaffold_pairs=sum(item["correct_pairs"] >= 12 for item in done),
                           mean_pooled24=mean(view["pooled_nats"] for view in views),
                           mean_sep_registered24=mean(view["separately_registered_nats"] for view in views))
            summary[arm] = row
        paired = summary["paired"]["calls_with_12_scaffold_pairs"]
        ctrl = [summary[arm]["calls24"] for arm in ARMS[1:]]
        qualified = paired[0] >= 6 and all(bounds[1] <= 1 for bounds in ctrl)
        refuted = paired[1] < 6 or any(bounds[0] > 1 for bounds in ctrl)
        aliases = {arm: "yes" if summary[arm]["calls24"][0] >= 6 else
                   "no" if summary[arm]["calls24"][1] < 6 else "unresolved"
                   for arm in ("neighbor", "distinct")}
        output[lang] = {"arms": summary, "qualification": "pass" if qualified else "fail" if refuted else "unresolved",
                        "predictive_aliases": aliases}
    return output


def audit(bulk, compact, root):
    began = perf_counter()
    panels, sealed = read_sealed(bulk, compact)
    answers = rules.read(bulk / "quartets.json")
    books = {lang: replay.independent_books(lang) for lang in EDITIONS}
    with draw_namespace("W376|distinct-shifts"):
        occupied, previous = exclusions({lang: mapped(book) for lang, book in books.items()},
                                        rules.read(root / PRIOR_RECEIPT))
    assert previous == rules.read(compact / "generation.json")["legacy_exclusion"]
    for lang, windows in occupied.items():
        intervals = [(r, lo, hi) for r, bounds in sorted(windows.items()) for lo, hi in bounds]
        assert remap_windows(intervals) == answers["old_windows"][lang]
    independent = {lang: [books[lang][r + RUNO_DELTA - 1] if r in distinct.RUNES else ()
                          for r in range(1, 51)] for lang in EDITIONS}
    reports, seen = [], set()
    with draw_namespace(NAMESPACE):
        for case in answers["cases"]:
            lang, index = case["language"], case["index"]
            report = {"language": lang, "index": index, "status": case["status"], "attempts": len(case["attempts"])}
            wires = distinct.replay_case(independent[lang], occupied[lang], case)
            reports.append(report)
            if case["status"] != "complete":
                continue
            twin = case["euler_panels"]
            report.update(windows=remap_windows(case["windows"]), true_starts=replay.origins(case["mask"], rules.OFFSET),
                          euler_changes=replay.audit_twin(wires["paired"], twin),
                          distinct_shifts={arm: len(set(shifts)) for arm, shifts in case["shifts"].items()})
            assert set(report["true_starts"]) == {0, rules.OFFSET}
            assert report["distinct_shifts"] == dict(paired=17, neighbor=34, distinct=34)
            for arm, wire in dict(wires, euler=twin).items():
                token = case["tickets"][arm]
                assert token not in seen and token == rules.ticket(NAMESPACE, lang, index, arm)
                seen.add(token)
                assert_anatomy(wire)
                assert panels["training"][token] == [p[24:] for p in wire[:6]]
                assert panels["registration"][token] == [p[24:24 + (n - 24) // 2] for p, n in zip(wire[6:], rules.LENGTHS[6:])]
                assert panels["holdout"][token] == [p[24 + (n - 24) // 2:] for p, n in zip(wire[6:], rules.LENGTHS[6:])]
                report[arm] = verify_ticket(panels, sealed, token, case)
    assert seen == sealed["selection"].keys()
    assert {(row["language"], row["index"]) for row in reports} == {(lang, i) for lang in EDITIONS for i in range(PACKETS)}
    report = grade(reports)
    rules.store(compact / "audit.json", {"summary": report, "cases": reports, "seconds": perf_counter() - began})
    print(report)
