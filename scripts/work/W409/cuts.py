"""Perturb independently supplied word cuts without changing any token or word-length histogram."""

import argparse
from collections import Counter, defaultdict
from itertools import accumulate, product
import json
from pathlib import Path
from time import perf_counter

from power import ARMS, BULK, decide, hash_file, protocol_hash, read, save


STAGE = "cuts"
HEADER = "### Follow-up 4 — Measure sensitivity to plausible cut errors"
PROFILES = ((0, "clean"), *product((5, 10, 20), ("train", "test", "both")))
OUT = BULK.parents[1] / "results/work/W409"


def corrupt(cuts, rate, draw):
    lengths = [hi - lo for lo, hi in zip((0, *cuts[:-1]), cuts)]
    starts = list(range(len(lengths) - 1))
    target = (len(starts) * rate + 50) // 100
    draw.shuffle(starts)
    used = set()
    plan = []
    for i in starts:
        if abs(lengths[i] - lengths[i + 1]) in (1, 2) and used.isdisjoint((i, i + 1)):
            used.update((i, i + 1))
            plan.append(i)
    altered = lengths[:]
    for i in plan[:target]:
        altered[i], altered[i + 1] = altered[i + 1], altered[i]
    return list(accumulate(altered))


def build():
    from audit import seeded

    protocol = protocol_hash(HEADER)
    prior = read("power_answers")
    approved = {tuple(keys): name for name, keys in prior["lookup"].items()}
    source = read("power_views")
    bank = []
    for edition, packet, arm, (rate, scope) in product(("EN", "FI"), range(16), ARMS, PROFILES):
        old = source[approved[edition, packet, 50, arm]][:12]
        bodies = []
        for body, (tokens, cuts) in enumerate(old):
            zone = "train" if body < 6 else "test"
            if scope in (zone, "both"):
                cuts = corrupt(cuts, rate, seeded(STAGE, "boundaries", edition, packet, body))
            bodies.append([tokens, cuts])
        bank.append(((edition, packet, arm, rate, scope), bodies))
    seeded(STAGE, "tickets").shuffle(bank)
    views, names = {}, {}
    for i, (conditions, tape) in enumerate(bank):
        ticket = f"t{i:04d}"
        views[ticket] = tape
        names[ticket] = conditions
    save(f"{STAGE}_views", views)
    save(f"{STAGE}_answers", {"lookup": names, "protocol_sha256": protocol})
    print(f"wrote {len(views)} opaque cut variants")


def score():
    views = read(f"{STAGE}_views")
    scores = {ticket: decide(tape, 6, 6) for ticket, tape in views.items()}
    checksum = save(f"{STAGE}_scores", scores)
    save(f"{STAGE}_seal", {"views_sha256": hash_file(BULK / f"{STAGE}_views.json"), "scores_sha256": checksum,
                           "score_sha256": hash_file(Path(__file__).with_name("score.py")),
                           f"{STAGE}_sha256": hash_file(Path(__file__)), "tickets": len(scores)})
    print(f"sealed {len(scores)} predictions: {checksum}")


def alternate_cuts(offsets, rate, draw):
    boundaries = [0] + offsets
    old_widths = [b - a for a, b in zip(boundaries, boundaries[1:])]
    candidate_order = list(range(1, len(offsets)))
    draw.shuffle(candidate_order)
    chosen = set()
    desired = (rate * len(candidate_order) + 50) // 100
    moved = boundaries[:]
    for boundary in candidate_order:
        if len(chosen) == desired:
            break
        left, right = old_widths[boundary - 1:boundary + 1]
        if 1 <= abs(left - right) <= 2 and boundary - 1 not in chosen and boundary + 1 not in chosen:
            chosen.add(boundary)
            moved[boundary] = boundaries[boundary - 1] + right
    assert Counter(b - a for a, b in zip(moved, moved[1:])) == Counter(old_widths)
    return moved[1:], [new - old for new, old in zip(moved, boundaries) if new != old]


def edge_offsets(tape, cuts, role):
    left = [0] + cuts[:-1]
    indices = left if role == 0 else [end - 1 for end in cuts]
    return {i for i, start, end in zip(indices, left, cuts) if end - start >= 3}


def audit():
    from audit import actual_score, alternate_ranks, seeded, word_slices
    from power_audit import checksums

    start = perf_counter()
    seal = checksums(STAGE, Path(__file__).name)
    views, scores = read(f"{STAGE}_views"), read(f"{STAGE}_scores")
    roll = read(f"{STAGE}_answers")
    assert protocol_hash(HEADER) == roll["protocol_sha256"]
    plan = [(ed, pk, arm, rate, scope) for ed, pk, arm, (rate, scope) in product(("EN", "FI"), range(16), ARMS, PROFILES)]
    seeded(STAGE, "tickets").shuffle(plan)
    assert [tuple(items) for items in roll["lookup"].values()] == plan
    power_answers, old_views = read("power_answers"), read("power_views")
    old_labels = {tuple(keys): name for name, keys in power_answers["lookup"].items()}
    lookup = {tuple(keys): name for name, keys in roll["lookup"].items()}
    summaries, packets = {}, []
    for ticket, (edition, packet, arm, rate, scope) in roll["lookup"].items():
        base = old_views[old_labels[edition, packet, 50, arm]][:12]
        truth = power_answers["editions"][edition]["packets"][packet]
        gold = [{label for tag, label in truth["naming"].items() if len(tag) > 1 and tag[0] == side} for side in "PS"]
        tape = views[ticket]
        diagnostics = Counter()
        exposure = [[0, 0] for _ in range(2)]
        selected_at_correct_edges = [0, 0]
        for i, ((old_tokens, old_cuts), (new_tokens, new_cuts)) in enumerate(zip(base, tape)):
            assert old_tokens == new_tokens
            selected_zone = scope in ("both", "train" if i < 6 else "test")
            if selected_zone:
                expected, shifts = alternate_cuts(old_cuts, rate, seeded(STAGE, "boundaries", edition, packet, i))
                assert expected == new_cuts
                diagnostics["targeted_internal"] += len(old_cuts) - 1
                diagnostics["asked_to_move"] += ((len(old_cuts) - 1) * rate + 50) // 100
                diagnostics.update(str(shift) for shift in shifts)
            else:
                assert old_cuts == new_cuts
            if i >= 6 and arm == "edge":
                for side in range(2):
                    old = {j for j in edge_offsets(old_tokens, old_cuts, side) if old_tokens[j] in gold[side]}
                    still_valid = old & edge_offsets(new_tokens, new_cuts, side)
                    exposure[side][0] += len(old)
                    exposure[side][1] += len(still_valid)
                    selected = scores[ticket][side]["rank"]
                    selected_at_correct_edges[side] += sum(new_tokens[j] in selected for j in still_valid)
        if arm == "shuffled":
            paired = views[lookup[edition, packet, "edge", rate, scope]]
            assert [cuts for _, cuts in tape] == [cuts for _, cuts in paired]
        training = [word for body in tape[:6] for word in word_slices(body)]
        testing = [word for body in tape[6:] for word in word_slices(body)]
        alternate = [actual_score(testing, alternate_ranks(training, first), first) for first in (True, False)]
        assert alternate == scores[ticket], ticket
        called = [cell["call"] for cell in alternate]
        cell = summaries.setdefault((edition, arm, rate, scope), Counter())
        cell.update(diagnostics)
        cell.update(prefix_call=called[0], suffix_call=called[1], joint_call=all(called),
                    truth_supported_joint=arm == "edge" and all(called) and all(selected_at_correct_edges))
        if arm == "edge":
            original = scores[lookup[edition, packet, arm, 0, "clean"]]
            for i, tag in enumerate("PS"):
                baseline = set(original[i]["rank"]) & gold[i]
                learned = set(alternate[i]["rank"]) & gold[i]
                cell.update({f"{tag}_original_ranked": len(baseline), f"{tag}_lost_ranked": len(baseline - learned),
                             f"{tag}_new_ranked": len(learned - baseline), f"{tag}_original_exposures": exposure[i][0],
                             f"{tag}_preserved_exposures": exposure[i][1]})
        packets.append({"ticket": ticket, "edition": edition, "packet": packet, "arm": arm, "rate": rate, "scope": scope,
                        "called": called, "true_positions_hit": selected_at_correct_edges, "moves": diagnostics})
    rows = []
    for ed, (rate, scope) in product(("EN", "FI"), PROFILES):
        by_arm = {arm: summaries[ed, arm, rate, scope] for arm in ARMS}
        passed = by_arm["edge"]["truth_supported_joint"] >= 12 and all(by_arm[arm]["joint_call"] <= 2 for arm in ARMS[1:])
        rows.append({"edition": ed, "rate": rate, "scope": scope, "by_arm": by_arm, "scope_pass": passed})
        edge = by_arm["edge"]
        achieved = sum(edge[str(i)] for i in (-2, -1, 1, 2)) / max(1, edge["targeted_internal"])
        print(ed, rate, scope, f"achieved={achieved:.3f}", edge["prefix_call"], edge["suffix_call"],
              edge["joint_call"], edge["truth_supported_joint"], [by_arm[arm]["joint_call"] for arm in ARMS[1:]], passed)
    result = {"seal": seal, "answers_sha256": hash_file(BULK / f"{STAGE}_answers.json"), "protocol_sha256": roll["protocol_sha256"],
              "audited_packets": len(packets), "audited_bodies": 12 * len(packets), "audit_seconds": perf_counter() - start,
              "summary": rows, "packets": packets}
    (OUT / f"{STAGE}.json").write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("build", "score", "audit"))
    {"build": build, "score": score, "audit": audit}[parser.parse_args().stage]()
