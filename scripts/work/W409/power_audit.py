"""Independently replay new packet draws, splits, and gold-label exposure diagnostics."""

from collections import Counter
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
from time import perf_counter

from audit import actual_score, alternate_ranks, replay_sources, seeded, word_slices
from power import ARMS, BULK, HEADER, LENGTHS, SPLITS, hash_file, protocol_hash, read


OUT = BULK.parents[1] / "results/work/W409"


def checksums(stage, score_script):
    seal = read(f"{stage}_seal")
    for key in ("views", "scores"):
        assert seal[f"{key}_sha256"] == hash_file(BULK / f"{stage}_{key}.json")
    assert seal["score_sha256"] == hash_file(Path(__file__).with_name("score.py"))
    assert seal[f"{stage}_sha256"] == hash_file(Path(__file__).with_name(score_script))
    return seal


def tally_side(score, gold=None):
    hits = sum(score["hits"].values())
    true_hits = None if gold is None else sum(n for sym, n in score["hits"].items() if int(sym) in gold)
    tail = Fraction(*score["tail"])
    return {"call": score["call"], "hits": hits, "total": score["total"], "tail": float(tail),
            "enough_hits": hits >= 2, "pure": 5 * hits >= 4 * score["total"], "tail_pass": tail <= Fraction(1, 40),
            "true_hits": true_hits}


def replay_scores(views, scores, answers):
    tickets = []
    editions = answers["editions"]
    for ticket, (edition, packet, dose, arm) in answers["lookup"].items():
        naming = editions[edition]["packets"][packet]["naming"]
        gold = [[value for key, value in naming.items() if len(key) > 1 and key[0] == side] for side in "PS"]
        words = [word_slices(body) for body in views[ticket]]
        profiles = []
        for (train, test), scored in zip(SPLITS, scores[ticket]):
            training = [word for body in words[:train] for word in body]
            held = [word for body in words[train:train + test] for word in body]
            independent = [actual_score(held, alternate_ranks(training, first), first) for first in (True, False)]
            assert scored == independent, (ticket, train, test)
            item = {"edges": [tally_side(score, labels) for score, labels in zip(scored, gold)]}
            if arm == "edge":
                oracle = [actual_score(held, labels, first) for first, labels in zip((True, False), gold)]
                item["oracle"] = [tally_side(score, labels) for score, labels in zip(oracle, gold)]
            profiles.append(item)
        tickets.append({"edition": edition, "packet": packet, "dose": dose, "arm": arm, "profiles": profiles})
    return tickets


def cell_report(rows):
    output = []
    for edition, dose, (index, split) in product(("EN", "FI"), (25, 50), enumerate(SPLITS)):
        active = [row for row in rows if (row["edition"], row["dose"]) == (edition, dose)]
        report = {"edition": edition, "dose": dose, "split": split, "by_arm": {}}
        joint = {}
        for arm in ARMS:
            packets = {row["packet"]: row["profiles"][index] for row in active if row["arm"] == arm}
            joint[arm] = {packet for packet, profile in packets.items() if all(edge["call"] for edge in profile["edges"])}
            directions = [sum(row["edges"][side]["call"] for row in packets.values()) for side in range(2)]
            report["by_arm"][arm] = directions + [len(joint[arm])]
            if arm != "edge":
                continue
            report["truth_supported_joint"] = sum(all(side["call"] and side["true_hits"] for side in row["edges"])
                                                  for row in packets.values())
            report["oracle"] = [sum(row["oracle"][side]["call"] for row in packets.values()) for side in range(2)]
            report["oracle"].append(sum(all(edge["call"] for edge in row["oracle"]) for row in packets.values()))
            report["oracle_rescues"] = [sum(not row["edges"][side]["call"] and row["oracle"][side]["call"]
                                            for row in packets.values()) for side in range(2)]
            report["failure_hits_purity_tail"] = [
                [sum(not row["edges"][side][key] for row in packets.values()) for key in ("enough_hits", "pure", "tail_pass")]
                for side in range(2)]
            report["gold_holdout_hit_hist"] = [dict(sorted(Counter(row["oracle"][side]["hits"] for row in packets.values()).items()))
                                               for side in range(2)]
        report["paired_edge_only_null_only_both_neither"] = {
            arm: [len(joint["edge"] - joint[arm]), len(joint[arm] - joint["edge"]), len(joint["edge"] & joint[arm]),
                  16 - len(joint["edge"] | joint[arm])] for arm in ARMS if arm != "edge"}
        report["scope_pass"] = report["truth_supported_joint"] >= 12 and all(len(joint[arm]) <= 2 for arm in ARMS[1:])
        output.append(report)
    return output


def main():
    begin = perf_counter()
    seal = checksums("power", "power.py")
    views, scores = read("power_views"), read("power_scores")
    answers = read("power_answers")
    assert protocol_hash(HEADER) == answers["protocol_sha256"]
    order = list(product(("EN", "FI"), range(16), (25, 50), ARMS))
    seeded("power", "tickets").shuffle(order)
    assert [tuple(item) for item in answers["lookup"].values()] == order
    lookup = {tuple(key): ticket for ticket, key in answers["lookup"].items()}
    previous = read("primary_answers")["editions"]
    reserves = {edition: [root for row in rec["packets"] for root in row["roots"]] for edition, rec in previous.items()}
    counters = replay_sources(answers["editions"], lookup, views, stage="power", body_lengths=LENGTHS,
                              reserves=reserves, natural=True)
    tickets = replay_scores(views, scores, answers)
    report = {"seal": seal, "answers_sha256": hash_file(BULK / "power_answers.json"), "protocol_sha256": answers["protocol_sha256"],
              "audited_tickets": len(tickets), "audited_bodies": len(tickets) * len(LENGTHS), "score_replays": len(tickets) * len(SPLITS) * 2,
              "source_counts": {f"{edition}-{dose}": counts for (edition, dose), counts in counters.items()},
              "summary": cell_report(tickets), "tickets": tickets, "audit_seconds": perf_counter() - begin}
    (OUT / "power.json").write_text(json.dumps(report, separators=(",", ":")) + "\n", encoding="utf-8")
    for cell in report["summary"]:
        print(cell["edition"], cell["dose"], cell["split"], cell["by_arm"]["edge"], cell["truth_supported_joint"], cell["oracle"],
              [cell["by_arm"][arm][2] for arm in ARMS[1:]], cell["scope_pass"])
    print(f"replayed all scores and witnesses in {report['audit_seconds']:.2f} seconds")


if __name__ == "__main__":
    main()
