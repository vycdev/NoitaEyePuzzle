"""Selection stress test over a frozen finite menu of local word-cut changes."""

import argparse
from collections import Counter
from itertools import product
import hashlib
import json
from pathlib import Path
from time import perf_counter

from audit import actual_score, alternate_ranks, seeded, word_slices
from cuts import alternate_cuts, corrupt, edge_offsets
from power import ARMS, BULK, hash_file, protocol_hash, read, save
from power_audit import checksums
from score import holdout, train_rank, unpack


OUT = BULK.parents[1] / "results/work/W409"
HEADER = "### Follow-up 11 — Stress selection over a bank of plausible false cuts"
STAGE = "cutbank"
LAYOUTS = 128
RATE = 20


def build():
    frozen = protocol_hash(HEADER)
    frames, conditions = read("power_views"), read("power_answers")["lookup"]
    ticket = {tuple(keys): name for name, keys in conditions.items()}
    order = list(product(("EN", "FI"), range(16), ARMS))
    seeded(STAGE, "tickets").shuffle(order)
    views, names = {}, {}
    for i, (edition, packet, arm) in enumerate(order):
        name = f"t{i:03d}"
        views[name] = frames[ticket[edition, packet, 50, arm]][:12]
        names[name] = (edition, packet, arm)
    save(f"{STAGE}_views", views)
    save(f"{STAGE}_answers", {"lookup": names, "protocol_sha256": frozen})


def adapt(frames, ticket, profile, alternate=False):
    if profile == 0:
        return frames
    output = []
    for body, (tape, ends) in enumerate(frames):
        draw = seeded(STAGE, "layout", ticket, profile, body)
        offsets = alternate_cuts(ends, RATE, draw)[0] if alternate else corrupt(ends, RATE, draw)
        output.append([tape, offsets])
    return output


def pick_training(training, ranks):
    eligible = [word for word in training if len(word) >= 3]
    return [sum(word[position] in rank for word in eligible) for position, rank in zip((0, -1), ranks)]


def features(frames, alternate=False):
    if alternate:
        fit = [word for body in frames[:6] for word in word_slices(body)]
        held = [word for body in frames[6:] for word in word_slices(body)]
        ranks = [alternate_ranks(fit, first) for first in (True, False)]
        result = [actual_score(held, rank, first) for rank, first in zip(ranks, (True, False))]
        by_role = [sum(count for label, count in Counter(word[position] for word in fit if len(word) >= 3).items()
                       if label in rank) for position, rank in zip((0, -1), ranks)]
        return by_role, result
    fit = unpack(frames[:6])
    held = unpack(frames[6:])
    ranks = [train_rank(fit, side) for side in range(2)]
    return pick_training(fit, ranks), [holdout(held, side, rank) for side, rank in enumerate(ranks)]


def scan(ticket, original, alternate=False):
    digest = hashlib.sha256()
    known_layouts = set()
    yes = []
    candidates = []
    for profile in range(LAYOUTS):
        frames = adapt(original, ticket, profile, alternate)
        supports, sides = features(frames, alternate)
        for side in sides:
            side["hits"] = {str(label): count for label, count in side["hits"].items()}
        cuts = tuple(tuple(body[1]) for body in frames)
        known_layouts.add(cuts)
        digest.update((json.dumps([cuts, supports, sides], sort_keys=True, separators=(",", ":")) + "\n").encode())
        if all(side["call"] for side in sides):
            yes.append(profile)
        candidates.append((supports, sides))
    best = max(range(LAYOUTS), key=lambda i: (min(candidates[i][0]), sum(candidates[i][0]), -i))
    return {"layout_score_digest": digest.hexdigest(), "layout_distinct": len(known_layouts), "positives": yes,
            "training_choice": best, "training_call": best in yes, "any_call": bool(yes)}


def score():
    begin = perf_counter()
    views = read(f"{STAGE}_views")
    results = {ticket: scan(ticket, original) for ticket, original in views.items()}
    checksum = save(f"{STAGE}_scores", results)
    save(f"{STAGE}_seal", {"views_sha256": hash_file(BULK / f"{STAGE}_views.json"), "scores_sha256": checksum,
                           "score_sha256": hash_file(Path(__file__).with_name("score.py")),
                           f"{STAGE}_sha256": hash_file(Path(__file__)), "tickets": len(results),
                           "seconds": perf_counter() - begin})
    print(f"sealed {len(results)} complete cut banks")


def evaluate_witness(frames, correct, gold, sides):
    observed = [0, 0]
    for (tape, claims), (_, actual) in zip(frames[6:], correct[6:]):
        for role in range(2):
            agreed = edge_offsets(tape, claims, role) & edge_offsets(tape, actual, role)
            observed[role] += sum(tape[i] in gold[role] and tape[i] in sides[role]["rank"] for i in agreed)
    return observed


def audit():
    begin = perf_counter()
    seal = checksums(STAGE, Path(__file__).name)
    views, calls = read(f"{STAGE}_views"), read(f"{STAGE}_scores")
    names = read(f"{STAGE}_answers")
    frozen = protocol_hash(HEADER)
    assert names["protocol_sha256"] == frozen
    truth = read("power_answers")
    power_views = read("power_views")
    old = {tuple(keys): key for key, keys in truth["lookup"].items()}
    order = list(product(("EN", "FI"), range(16), ARMS))
    seeded(STAGE, "tickets").shuffle(order)
    assert list(map(tuple, names["lookup"].values())) == order
    rows = []
    for ticket, (edition, packet, arm) in names["lookup"].items():
        original = views[ticket]
        assert original == power_views[old[edition, packet, 50, arm]][:12]
        selected = calls[ticket]
        assert scan(ticket, original, alternate=True) == selected
        mapping = truth["editions"][edition]["packets"][packet]["naming"]
        gold = [{label for tag, label in mapping.items() if len(tag) > 1 and tag[0] == side} for side in "PS"]
        row = {"edition": edition, "packet": packet, "arm": arm, "ticket": ticket, "positives": selected["positives"],
               "training_choice": selected["training_choice"], "distinct": selected["layout_distinct"]}
        profiles = {"clean": 0, "training": selected["training_choice"],
                    "any": selected["positives"][0] if selected["positives"] else None}
        for profile, chosen in profiles.items():
            if chosen in selected["positives"]:
                observed = adapt(original, ticket, chosen, alternate=True)
                _, sides = features(observed, alternate=True)
                at_edge = evaluate_witness(observed, original, gold, sides)
                row[profile] = {"call": True, "truth_positions": at_edge, "truth_supported": arm == "edge" and all(at_edge)}
            else:
                row[profile] = {"call": False, "truth_positions": [0, 0], "truth_supported": False}
        rows.append(row)
    summary = []
    for edition, arm in product(("EN", "FI"), ARMS):
        active = [row for row in rows if (row["edition"], row["arm"]) == (edition, arm)]
        cell = {"edition": edition, "arm": arm, "joint_layouts": sum(len(row["positives"]) for row in active),
                "min_distinct_layouts": min(row["distinct"] for row in active),
                "training_chose_clean": sum(row["training_choice"] == 0 for row in active)}
        for profile in ("clean", "training", "any"):
            cell.update({profile: sum(row[profile]["call"] for row in active),
                         f"{profile}_supported": sum(row[profile]["truth_supported"] for row in active)})
        print(cell)
        summary.append(cell)
    result = {"protocol_sha256": frozen, "seal": seal, "answers_sha256": hash_file(BULK / f"{STAGE}_answers.json"),
              "audited_tickets": len(rows), "audited_layouts": len(rows) * LAYOUTS,
              "audit_seconds": perf_counter() - begin, "summary": summary, "rows": rows}
    (OUT / "cutbank.json").write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("build", "score", "audit"))
    {"build": build, "score": score, "audit": audit}[parser.parse_args().stage]()
