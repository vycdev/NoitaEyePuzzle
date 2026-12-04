"""Pool independently matched donor crops without adding target evidence."""

import argparse
from collections import Counter
from math import fsum

from common import (
    ALPHABET, DOMAINS, NAME_NONE, NOTE, OUT, RESULTS, ROOT,
    dump, load, pack, phase, pin, stream, unpack, utc,
)
from interaction import (
    DATA, PERMUTATIONS, PERM_IDS, check_numbers, forecasts, literal_call, process_status, ticket_path,
)
from replay import Literal, decode_rows, epic, naming_menu, sign_test
from score import tables_for


DOSES = (1, 2, 4, 8)
ARMS = ("single", "multi")


def manifest(stage):
    return OUT / f"dose_{stage}.json"


def chart_orders(ticket, domain):
    rng = stream("follow4", "chart", ticket, domain)
    options = [p for p in PERMUTATIONS if all(i != j for i, j in enumerate(p))]
    assert len(options) == 44
    return [rng.choice(options) for _ in range(9)]


def score_domain(packet, folded, ticket, domain):
    hidden, tables = tables_for(packet)
    rows = decode_rows(packet["vector"])
    donor_orders = chart_orders(ticket, domain)
    rotated_rows = [[PERM_IDS[tuple(p[site] for site in order)] for p in PERMUTATIONS]
                    for order in donor_orders]
    report = []
    for target, row in enumerate(rows):
        held_sites = [site for site in row if site in hidden]
        held = [bytes(table[s] for s in held_sites) for table in tables]
        reports_by_dose = {}
        for dose in DOSES:
            donors = [(target + delta) % 9 for delta in range(1, dose + 1)]
            counts = {arm: Counter() for arm in ARMS}
            outcomes = {}
            for arm in ARMS:
                terms = []
                for donor in donors:
                    fold = folded[(donor - 1) % 9]
                    offsets = fold["masks"]["exact_" + arm]
                    scores = fold["models"]["epic"]["exact_" + arm]["scores"]
                    if not offsets:
                        assert not scores
                        continue
                    fragment = rows[donor][32:64]
                    counts[arm].update(fragment[p] for i in offsets for p in range(i, i + 4)
                                       if fragment[p] in hidden)
                    terms.append((len(offsets), scores, rotated_rows[donor]))
                width = sum(n for n, _, _ in terms)
                accurate = [fsum(n * scores[i] for n, scores, _ in terms) / width for i in range(120)] if terms else []
                wrong = [fsum(n * scores[indices[i]] for n, scores, indices in terms) / width
                         for i in range(120)] if terms else []
                outcomes[arm] = dict(count=width, scores=accurate, **forecasts(accurate, held))
                outcomes["wrong_" + arm] = dict(scores=wrong, **forecasts(wrong, held))
            assert counts["single"] == counts["multi"]
            reports_by_dose[str(dose)] = dict(donors=donors, counts=[counts["single"][s] for s in hidden],
                                              outcomes=outcomes)
        report.append(reports_by_dose)
    return dict(chart_orders=donor_orders, folds=report)


def score():
    reference = process_status("seal")
    dump(DATA / "dose_freeze.json", dict(utc=utc(), note=pin(ROOT / NOTE),
                                         script=pin(ROOT / "scripts/work/W305/dose.py"),
                                         inputs=pin(OUT / "interaction_seal.json")))

    def work(ticket):
        src, sealed = ticket_path("input", ticket), ticket_path("forecast", ticket)
        assert pin(src) == reference[ticket]["disclosure"]
        assert pin(sealed) == reference[ticket]["forecast"]
        packets, scored = unpack(src), unpack(sealed)
        report = {d: score_domain(packets[d], scored[d], ticket, d) for d in DOMAINS}
        target = ticket_path("dose", ticket)
        pack(target, report)
        return dict(forecast=pin(target), disclosure=pin(src), earlier=pin(sealed))

    phase("dose_seal", "entropy_audit", work)


def verify_domain(packet, original, report, ticket, domain, model):
    hidden, chart = naming_menu(packet)
    rows = decode_rows(packet["vector"])
    orders = [dict(zip(hidden, (hidden[i] for i in order))) for order in chart_orders(ticket, domain)]
    assert report["chart_orders"] == [[hidden.index(order[site]) for site in hidden] for order in orders]
    manifest = Counter()
    error = 0.0
    assert len(report["folds"]) == len(rows) == 9
    for target, (fold, row) in enumerate(zip(report["folds"], rows)):
        for depth, selected in fold.items():
            donors = [(target + i + 1) % 9 for i in range(int(depth))]
            assert selected["donors"] == donors and target not in donors
            by_arm = {}
            for arm in ARMS:
                cells, shifted = Counter(), Counter()
                natural_grams, altered_grams = [], []
                for donor in donors:
                    donor_fold = original[(donor - 1) % 9]
                    starts = donor_fold["masks"]["exact_" + arm]
                    text = rows[donor][32:64]
                    for start in starts:
                        positions = list(range(start, start + 4))
                        four = tuple(text[p] for p in positions)
                        unnatural = tuple(orders[donor].get(s, s) for s in four)
                        natural_grams.append(four)
                        altered_grams.append(unnatural)
                        cells.update(s for s in four if s in hidden)
                        shifted.update(s for s in unnatural if s in hidden)
                by_arm[arm] = (cells, shifted)
                assert [cells[s] for s in hidden] == selected["counts"]
                assert selected["outcomes"][arm]["count"] == len(natural_grams)
                for name, grams in ((arm, natural_grams), ("wrong_" + arm, altered_grams)):
                    scores = []
                    if grams:
                        for table in chart:
                            terms = [model.weight("".join(ALPHABET[table[s]] for s in gram)) for gram in grams]
                            scores.append(sum(terms) / len(grams))
                    outcome = selected["outcomes"][name]
                    error = max(error, check_numbers(scores, outcome["scores"]))
                    assert literal_call(scores, chart, row, hidden) == {k: outcome[k] for k in ("picks", "calls")}
                    manifest.update(scores=len(scores), calls=sum(s in hidden for s in row), donor_crops=len(donors))
            assert by_arm["single"] == by_arm["multi"]
    return dict(checks=manifest, maximum_error=error)


def audit(digest):
    assert pin(manifest("seal"))["sha256"] == digest
    sealed = {r["ticket"]: r for r in load(manifest("seal"))["tickets"]}
    model = Literal(epic()[:16])

    def work(ticket):
        src, earlier, forecast = (ticket_path(k, ticket) for k in ("input", "forecast", "dose"))
        assert pin(src) == sealed[ticket]["disclosure"] and pin(earlier) == sealed[ticket]["earlier"]
        assert pin(forecast) == sealed[ticket]["forecast"]
        packets, original, report = unpack(src), unpack(earlier), unpack(forecast)
        return dict(audit={d: verify_domain(packets[d], original[d], report[d], ticket, d, model)
                           for d in DOMAINS})

    phase("dose_audit", "dose_seal", work)


def tally(sample, fold, truth):
    sample.update(folds=1, cells=len(truth), exposure=sum(fold["counts"]),
                  distinct=sum(bool(v) for v in fold["counts"]))
    for label, outcome in fold["outcomes"].items():
        calls = bytes.fromhex(outcome["calls"])
        assert len(calls) == len(truth)
        sample[label] += sum(a == b for a, b in zip(calls, truth))
        sample[label + "_called"] += sum(a != NAME_NONE for a in calls)


def grade_domain(packet, report, naming):
    hidden, _ = naming_menu(packet)
    rows = decode_rows(packet["vector"])
    populations = ("all", "all_five", "common_four")
    summaries = {str(q): {group: Counter() for group in populations} for q in DOSES}
    for row, entries in zip(rows, report["folds"]):
        truth = [naming[site] for site in row if site in hidden]
        for q, fold in entries.items():
            if any(fold["counts"]):
                tally(summaries[q]["all"], fold, truth)
            if all(fold["counts"]):
                tally(summaries[q]["all_five"], fold, truth)
            if all(entries["4"]["counts"]):
                tally(summaries[q]["common_four"], fold, truth)
    return summaries


def reveal(digest):
    assert pin(manifest("audit"))["sha256"] == digest
    sealed = {r["ticket"]: r for r in load(manifest("seal"))["tickets"]}
    earlier = process_status("prepare")

    def work(ticket):
        src, pred, gold = (ticket_path(k, ticket) for k in ("input", "dose", "answer"))
        assert pin(src) == sealed[ticket]["disclosure"] and pin(pred) == sealed[ticket]["forecast"]
        assert pin(gold) == earlier[ticket]["evaluator"]
        packets, grades, answer = unpack(src), unpack(pred), unpack(gold)
        return dict(grades={d: grade_domain(packets[d], grades[d], answer["ring"]["lambda_"])
                            for d in DOMAINS})

    tickets = phase("dose_reveal", "entropy_reveal", work)
    pairs = [r for r in tickets if r["status"] == "complete"
             and all(r["grades"][d]["4"]["all_five"]["folds"] for d in DOMAINS)]
    totals = {}
    for d in DOMAINS:
        doses = {str(q): {label: Counter() for label in ("all", "all_five", "common_four")} for q in DOSES}
        for r in tickets:
            if r["status"] == "complete":
                for q, row in r["grades"][d].items():
                    for subset, counts in row.items():
                        doses[q][subset].update(counts)
        differences, cells = [], 0
        for r in pairs:
            tally = r["grades"][d]["4"]["all_five"]
            differences.append(tally["multi"] - tally["single"])
            cells += tally["cells"]
        totals[d] = dict(doses=doses, paired_four=dict(cells=cells, tail=sign_test(differences)))
    score = totals["prose"]["paired_four"]
    gain = score["tail"]["observed"] / score["cells"] if score["cells"] else None
    qualifies = len(pairs) >= 18 and gain >= .10 and score["tail"]["p"] <= .05
    audit_path = manifest("audit")
    dump(RESULTS / "dose.json", dict(
        totals=totals, pairs=len(pairs), gain=gain, qualifies=qualifies, tickets=tickets,
        records=[pin(manifest(k)) for k in ("seal", "audit", "reveal")],
        audit=load(audit_path)["tickets"], freeze=pin(DATA / "dose_freeze.json")))
    print("gain", gain, "pairs", len(pairs), "qualifies", qualifies, score["tail"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("score", "audit", "reveal"))
    parser.add_argument("digest", nargs="?")
    args = parser.parse_args()
    if args.step == "score":
        score()
    else:
        if not args.digest:
            parser.error("this stage requires a digest")
        {"audit": audit, "reveal": reveal}[args.step](args.digest)
