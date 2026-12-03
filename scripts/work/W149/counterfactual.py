"""Audit the wider-window veto on the complete matched control support."""

import itertools
from collections import Counter
from fractions import Fraction
from time import perf_counter

import run
import common as c
import opaque
from grade import W049

import anchored
import audit
import locality
import replay


def valid(score):
    return not score["invalid"] and all(expected == doubled for _, _, expected, doubled in score["links"])


def body_score(body, phase, charts):
    queried = locality.windows(body, phase, None)
    profiles, _, links, _ = locality.body_stats(queried, charts)
    first = queried[0][0]
    post = full = 0
    for bit, chart in enumerate(charts):
        encoded = [chart[x] for x in body]
        if valid(W049.score_body(encoded[first:], 0)):
            post |= 1 << bit
            if valid(W049.score_body(encoded, phase)):
                full |= 1 << bit
    return (min(18, profiles), min(4, links), post, full)


def merge(x, y):
    return min(18, x[0] + y[0]), min(4, x[1] + y[1]), x[2] & y[2], x[3] & y[3]


def sum_bodies(scores, all_bits):
    total = (0, 0, all_bits, all_bits)
    for score in scores:
        total = merge(total, score)
    return total


def all_product(menus, all_bits):
    total = Counter({(0, 0, all_bits, all_bits): 1})
    for menu in menus:
        result = Counter()
        for x, nx in total.items():
            for y, ny in menu.items():
                result[merge(x, y)] += nx * ny
        total = result
    return total


def classify(score, bit):
    profiles, links, post, full = score
    coverage = profiles >= 18 and links >= 4
    return {
        "post_compatible": bool(post),
        "full_compatible": bool(full),
        "post_includes_true": bool(post & bit),
        "full_includes_true": bool(full & bit),
        "only_an_alternate_post": bool(post and not (post & bit)),
        "only_an_alternate_full": bool(full and not (full & bit)),
        "post_accept": coverage and bool(post),
        "full_accept": coverage and bool(full),
    }


def tally(support, bit):
    out = Counter()
    for score, number in support.items():
        for label, on in classify(score, bit).items():
            out[label] += number * on
    return dict(out)


def packet(row, training, arms, truth, charts, alternate):
    phase, original_key = truth["phase"], c.prior.canonical(truth["chart"])
    canonical = [tuple(map(int, key)) for key in charts]
    order = anchored.glyph_order(training)
    keys = [anchored.rename(key, order) for key in canonical]
    generating = canonical.index(original_key)
    bit, all_bits = 1 << generating, (1 << len(keys)) - 1
    plant = arms["plant"]
    initial = [body_score(body, phase, keys) for body in plant]
    original = sum_bodies(initial, all_bits)
    assert original[2] & bit and original[3] & bit
    result = {
        "plant": classify(original, bit),
        "alternate_audit": alternate,
        "sampled": {arm: classify(sum_bodies([body_score(body, phase, keys) for body in bodies], all_bits), bit)
                    for arm, bodies in arms.items() if arm != "plant"},
    }

    swaps = Counter()
    least, edits, menu, tested = locality.literal_swaps(plant, original_key, phase)
    assert {str(n): k for n, k in menu.items()} == truth["swap"]["menu"]
    assert least == truth["swap"]["violations"]
    assert tuple(truth["swap"]["edit"]) in edits
    example = None
    for body, left, right in edits:
        copied = list(plant[body])
        copied[left], copied[right] = copied[right], copied[left]
        changed = initial.copy()
        changed[body] = body_score(copied, phase, keys)
        score = sum_bodies(changed, all_bits)
        swaps[score] += 1
        if score[2] and example is None:
            breakdown = W049.score_body([keys[generating][g] for g in copied], phase)
            broken = [link for link in breakdown["links"] if link[2] != link[3]]
            assert broken and not breakdown["invalid"]
            example = {"edit": (body, left, right), "first_planted_break": broken[0],
                       "any_full_chart": bool(score[3]), "generating_chart_post": bool(score[2] & bit),
                       "witness_training_chart": canonical[(score[2] & -score[2]).bit_length() - 1]}
    assert sum(swaps.values()) == len(edits)
    result["swap"] = {"cases": len(edits), "counts": tally(swaps, bit),
                      "transpositions_checked": tested, "example": example}

    rotation_menus, small_menus = [], []
    sizes = []
    for bi, stream in enumerate(plant):
        start, rotations = locality.rotation_support(stream)
        assert start == truth["rotation"]["starts"][bi]
        assert dict(rotations)[truth["rotation"]["offsets"][bi]] == arms["rotation"][bi]
        sizes.append(len(rotations))
        observed = [body_score(other, phase, keys) for _, other in rotations]
        rotation_menus.append(Counter(observed))
        small_menus.append(observed[:3])
    rotations = all_product(rotation_menus, all_bits)
    capacity = locality.product(sizes)
    assert sum(rotations.values()) == capacity
    literal = Counter()
    for first, second, third in itertools.product(*small_menus):
        counts, links, post, full = zip(first, second, third)
        literal[(min(18, sum(counts)), min(4, sum(links)),
                 post[0] & post[1] & post[2], full[0] & full[1] & full[2])] += 1
    assert literal == all_product(list(map(Counter, small_menus)), all_bits)
    result["rotation"] = {"cases": capacity, "counts": tally(rotations, bit)}
    print(f"veto support {row} {len(keys)} charts {len(edits)} minimal swaps", flush=True)
    return result


def aggregate(rows):
    by_arm, totals, means = {}, Counter(), {}
    for kind in ("swap", "rotation"):
        counts, probability = Counter(), Counter()
        for case in rows.values():
            arm = case[kind]
            totals[kind] += arm["cases"]
            counts.update(arm["counts"])
            for name, value in arm["counts"].items():
                probability[name] += Fraction(value, arm["cases"])
        means[kind] = {name: float(value / len(rows)) for name, value in probability.items()}
        by_arm[kind] = dict(counts)
    return {"cases": len(rows), "menu_totals": dict(totals), "support_counts": by_arm,
            "mean_conditional_probability": means}


def main():
    start, wall = c.utc(), perf_counter()
    protocol = run.GENERATED / "counterfactual_protocol.md"
    with protocol.open("xb") as f:
        f.write(run.NOTE.read_bytes())
    anchored_inputs = anchored.inputs()
    frozen_anchor = anchored.load_sealed("fit")["packets"]
    anchor_results = c.load(anchored.receipt("grade"))["packets"]
    training = anchored.load("train", anchored_inputs)
    answered = anchored.load("truth", anchored_inputs)
    old_inputs = run.inputs()
    old_training = run.load_input("training", old_inputs)
    old_answers = run.load_input("answers", old_inputs)
    old_census = replay.read_census()["packets"]
    c.save(run.RESULTS / "counterfactual_freeze.json", {
        "utc": c.utc(), "protocol": c.record(protocol),
        "source": c.record(run.SCRIPTS / "counterfactual.py"),
        "anchored_fit_seal": c.record(anchored.receipt("fit_seal")),
        "primary_replay_seal": c.record(run.RESULTS / "replay_seal.json"),
    })

    old = {}
    for pid, candidate in old_census.items():
        chartset = next(row["charts"] for row in candidate["phases"] if row.get("census") == "complete")
        arms, truth = (old_answers[pid][name] for name in ("arms", "truth"))
        old[pid] = packet(pid, old_training[pid], arms, truth, chartset, "already_replayed")
    extended = {}
    for pid, candidate in frozen_anchor.items():
        if candidate.get("census") != "complete":
            continue
        alternate = anchor_results[pid].get("alternate_replay")
        if alternate is None:
            alternate = anchored.independent_census(training[pid], candidate)
        arms, truth = (answered[pid][name] for name in ("arms", "answer"))
        scored = packet(pid, training[pid], arms, truth, candidate["charts"], alternate)
        for arm in c.ARMS:
            outcome = scored["plant"] if arm == "plant" else scored["sampled"][arm]
            assert outcome["post_accept"] == anchor_results[pid]["scores"]["all_exposure"][arm]["joint_veto_accept"]
        extended[pid] = scored
    details = run.GENERATED / "counterfactual_support.json"
    c.save(details, {"primary": old, "anchored": extended})
    aggregate_result = {"primary": aggregate(old), "anchored": aggregate(extended)}
    replay_counts = Counter(row["audit"] for packet in extended.values() for row in packet["alternate_audit"])
    c.save(run.RESULTS / "counterfactual.json", {
        "began_utc": start, "ended_utc": c.utc(), "wall_seconds": perf_counter() - wall,
        "details": c.record(details), "aggregates": aggregate_result,
        "anchored_alternate_replay": dict(replay_counts),
    })
    print(aggregate_result, dict(replay_counts), flush=True)


if __name__ == "__main__":
    main()
