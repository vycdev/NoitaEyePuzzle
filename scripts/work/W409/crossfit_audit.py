"""Independent rank, randomization census and source replay for W409 cross-fitting."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import chain, permutations, product
import json
from math import prod
from time import perf_counter

from audit import actual_score, alternate_ranks, lower_recursion, replay_sources, seeded, word_slices
from crossfit import ARMS, BULK, HEADER, LENGTHS, MINIMUM, PACKETS, SHUFFLES, STAGE
from power import hash_file, protocol_hash, read
from power_audit import checksums, tally_side


OUT = BULK.parents[1] / "results/work/W409"


def excluded_passages():
    seen = defaultdict(list)
    for stage in ("primary", "power"):
        for edition, record in read(f"{stage}_answers")["editions"].items():
            for packet in record["packets"]:
                for (runo, start, _), at_25, at_50 in zip(packet["roots"], packet["doses"]["25"], packet["doses"]["50"]):
                    seen[edition].append([runo, start, start + max(at_25["words"], at_50["words"])])
    return seen


def independent_statistic(groups, detail=False):
    per_edge = []
    for first in (True, False):
        folds = []
        counters = Counter()
        for f, group in enumerate(groups):
            unseen = tuple(word for word in group if len(word) > 2)
            train = list(chain.from_iterable(groups[i] for i in range(len(groups)) if i != f))
            labels = alternate_ranks(train, first)
            occurrence = [[label for label in word if label in labels] for word in unseen]
            at_edge = Counter(str(word[0 if first else -1]) for word in unseen if word[0 if first else -1] in labels)
            counters.update(at_edge)
            folds.append((labels, sum(at_edge.values()), [(len(selected), len(word))
                          for word, selected in zip(unseen, occurrence) if selected]))
        count = sum(sum(hits for hits, _ in terms) for _, _, terms in folds)
        n = sum(counters.values())
        if not detail and (n < 2 or Fraction(n, max(1, count)) < Fraction(4, 5)):
            return Fraction(1)
        per_edge.append((n, count, folds, counters))
    pure = all(hits >= 2 and Fraction(hits, max(n, 1)) >= Fraction(4, 5) for hits, n, _, _ in per_edge)
    value = Fraction(1)
    if pure:
        value = max(prod(lower_recursion([Fraction(n, total) for n, total in terms], hits) for _, hits, terms in folds)
                    for _, _, folds, _ in per_edge)
    if detail:
        return value, [{"hits": dict(counter), "total": total, "ranks": [labels for labels, _, _ in folds]}
                       for _, total, folds, counter in per_edge]
    return value


def shuffled_groups(groups, draw):
    bank = []
    for group in groups:
        words = []
        for word in group:
            positions = list(range(len(word)))
            draw.shuffle(positions)
            words.append(tuple(word[i] for i in positions))
        bank.append(words)
    return bank


def fixture_census():
    from crossfit import joint

    book = ((10, 4, 22), (10, 3, 22), (10, 5, 22), (10, 6, 22), (10, 7, 22),
            (10, 2, 22), (10, 8, 22), (10, 9, 22), (10, 2, 22))
    moves = [tuple(permutations(word)) for word in book[:4]]
    census = Counter()
    for variable in product(*moves):
        words = variable + book[4:]
        grouped = [words[i:i + 3] for i in (0, 3, 6)]
        value = independent_statistic(grouped)
        assert joint(grouped) == value
        census[value] += 1
    count = sum(census.values())
    passed = 0
    cumulative = 0
    for value, n in sorted(census.items()):
        cumulative += n
        if 20 * cumulative <= count:
            passed += n
    assert 20 * passed <= count and len(census) > 1
    return {"permutations": count, "statistic_atoms": len(census), "exact_p_at_most_05": passed}


def main():
    start = perf_counter()
    seal = checksums(STAGE, "crossfit.py")
    views, scores = read(f"{STAGE}_views"), read(f"{STAGE}_scores")
    answers = read(f"{STAGE}_answers")
    assert protocol_hash(HEADER) == answers["protocol_sha256"]
    order = list(product(("EN", "FI"), range(PACKETS), (50,), ARMS))
    seeded(STAGE, "tickets").shuffle(order)
    assert [tuple(item) for item in answers["lookup"].values()] == order
    lookup = {tuple(key): ticket for ticket, key in answers["lookup"].items()}
    source_counts = replay_sources(answers["editions"], lookup, views, stage=STAGE, body_lengths=LENGTHS,
                                   doses=(50,), reserves=excluded_passages(), natural=True, minimum=MINIMUM)
    rows = []
    for ticket, (edition, packet, _, arm) in answers["lookup"].items():
        frames = views[ticket]
        groups = [[word for frame in frames[i:i + 3] for word in word_slices(frame)] for i in (0, 3, 6)]
        recorded = scores[ticket]
        value, details = independent_statistic(groups, detail=True)
        assert (value, details) == (Fraction(*recorded["stat"]), recorded["details"]), ticket
        draw = seeded(STAGE, "calibration", ticket)
        equal_or_better, better, active = 0, 0, 0
        for _ in range(SHUFFLES):
            compared = independent_statistic(shuffled_groups(groups, draw))
            equal_or_better += compared <= value
            better += compared < value
            active += compared < 1
        assert (equal_or_better, better, active) == (recorded["equal_or_better_null"],
                   recorded["strictly_better_null"], recorded["non_abstained_null"]), ticket
        called = Fraction(1 + equal_or_better, 1 + SHUFFLES) <= Fraction(1, 20)
        assert called == recorded["call"]
        training = groups[0] + groups[1]
        baseline = [actual_score(groups[2], alternate_ranks(training, first), first) for first in (True, False)]
        assert baseline == recorded["baseline"]
        names = answers["editions"][edition]["packets"][packet]["naming"]
        gold = [{label for tag, label in names.items() if len(tag) > 1 and tag[0] == side} for side in "PS"]
        at_edge = [sum(count for label, count in item["hits"].items() if int(label) in codes)
                   for item, codes in zip(details, gold)]
        baseline_tallies = [tally_side(side, codes) for side, codes in zip(baseline, gold)]
        rows.append({"edition": edition, "packet": packet, "arm": arm, "ticket": ticket,
                     "call": called, "true_hits": at_edge, "truth_supported_joint": called and all(at_edge),
                     "baseline_call": all(cell["call"] for cell in baseline_tallies),
                     "baseline_truth_supported_joint": all(cell["call"] and cell["true_hits"] for cell in baseline_tallies),
                     "null_rank": 1 + equal_or_better, "better_null": better, "non_abstained_null": active,
                     "stat": recorded["stat"], "hits": [sum(cell["hits"].values()) for cell in details],
                     "counts": [cell["total"] for cell in details]})
    summary = []
    for edition, arm in product(("EN", "FI"), ARMS):
        active = [row for row in rows if (row["edition"], row["arm"]) == (edition, arm)]
        cross, base = ({row["packet"] for row in active if row[field]} for field in ("call", "baseline_call"))
        result = {"edition": edition, "arm": arm,
                  "crossfit_only_baseline_only_both_neither": [len(cross - base), len(base - cross), len(cross & base),
                                                               PACKETS - len(cross | base)],
                  "crossfit": len(cross), "baseline": len(base),
                  "truth_supported_joint": sum(row["truth_supported_joint"] for row in active),
                  "baseline_truth_supported_joint": sum(row["baseline_truth_supported_joint"] for row in active)}
        summary.append(result)
        print(edition, arm, result)
    fixture = fixture_census()
    report = {"seal": seal, "answers_sha256": hash_file(BULK / f"{STAGE}_answers.json"),
              "protocol_sha256": answers["protocol_sha256"], "audited_tickets": len(rows),
              "audited_bodies": len(rows) * 9, "audited_full_null_fits": len(rows) * SHUFFLES,
              "tiny_fixture": fixture, "source_counts": {edition: record for (edition, _), record in source_counts.items()},
              "summary": summary, "rows": rows, "audit_seconds": perf_counter() - start}
    (OUT / f"{STAGE}.json").write_text(json.dumps(report, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"replayed all ranks and sources in {report['audit_seconds']:.2f} seconds; tiny fixture {fixture}")


if __name__ == "__main__":
    main()
