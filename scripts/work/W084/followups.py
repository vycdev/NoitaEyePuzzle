"""W084 fresh fixed cohorts, paired tail control and opening calculations."""
from __future__ import annotations

import itertools
import json
import random

import occupancy
import slots

N = 8192
SIZE = 256
HEADS = {"independent": 840101, "correlated": 840201}
BANKS = {"independent": 840102, "correlated": 840202}


def profile_choices(rng):
    profiles = rng.sample(range(64), 3)
    digits = [(p // 16, (p // 4) % 4, p % 4) for p in profiles]
    return [rng.choice(digits) + (rng.randrange(4),) for _ in slots.LENGTHS]


def gather(arm):
    head_rng = random.Random(HEADS[arm])
    rng = random.Random(BANKS[arm])
    proposals, accepted = [], []
    for proposal in range(1, N + 1):
        head = head_rng.randrange(slots.GLYPHS)
        opening_bank, tail_bank = slots.banks(rng)
        choices = profile_choices(rng) if arm == "correlated" else None
        draw = slots.slot_packet(rng, opening_bank, tail_bank, choices)
        if draw is None:
            proposals.append({"inventory": None, "opening": False})
            continue
        bodies, trace = draw
        support = slots.inventory(head, bodies)
        opening = len(slots.opening_groups(bodies)) >= 2
        proposals.append({"inventory": support, "opening": opening})
        if support == slots.GLYPHS and len(accepted) < SIZE:
            accepted.append(slots.packet_record(proposal, head, bodies, tail_bank, trace))
    return proposals, accepted


def prefix_matched_control(parents):
    rng = random.Random(840203)
    width = sum(slots.WIDTHS)
    proposals, controls = [], []
    for parent in parents:
        bodies = [bytes(body) for body in parent["bodies"]]
        prefixes = [body[:width] for body in bodies]
        opening = len(slots.opening_groups(prefixes)) >= 2
        for _ in range(1024):
            new_bodies = [
                prefix + slots.no_double(rng, len(body) - len(prefix), prefix[-1])
                for body, prefix in zip(bodies, prefixes)
            ]
            support = slots.inventory(parent["head"], new_bodies)
            proposals.append({"inventory": support, "opening": opening})
            if support == slots.GLYPHS:
                controls.append(slots.packet_record(parent["proposal"], parent["head"], new_bodies))
                break
    return proposals, controls


def depths(record):
    out = set()
    for left, right in itertools.combinations(record["bodies"], 2):
        for i, (x, y) in enumerate(zip(left, right)):
            if x != y:
                out.add(i)
                break
        else:
            out.add(min(len(left), len(right)))
    return sorted(out)


def add_summary_stats(summary, proposals, rows):
    qualified = [row for row in rows if row["adjacent_doubles"] == 0]
    joint_forks = [row for row in rows if row["joint"] and {20, 24} <= set(row["lcp_depths"])]
    summary.update({
        "available_accepts": sum(record["inventory"] == slots.GLYPHS for record in proposals),
        "first_256_last_proposal": rows[-1]["proposal"] if rows else None,
        "lcp20": sum(20 in row["lcp_depths"] for row in rows),
        "lcp24": sum(24 in row["lcp_depths"] for row in rows),
        "lcp20_and_24": sum({20, 24} <= set(row["lcp_depths"]) for row in rows),
        "joint_and_lcp20_and_24": len(joint_forks),
        "at_least_eight_nonliteral_pairs": sum(
            sum("nonliteral" in p[2] for p in row["pair_witnesses"]) >= 8 for row in rows),
        "no_double_opening": sum(r["opening"] for r in qualified),
        "no_double_late": sum(r["late"] for r in qualified),
        "no_double_joint": sum(r["joint"] for r in qualified),
    })


def main():
    theory = occupancy.main()
    proposals, packets = {}, {}
    for arm in BANKS:
        proposals[arm], packets[arm] = gather(arm)
    control = "prefix_matched"
    proposals[control], packets[control] = prefix_matched_control(packets["correlated"])
    sealed = slots.seal_packets("followups", packets)
    summaries, scores = {}, {}
    for arm, cohort in packets.items():
        scores[arm] = [dict(slots.describe(packet), lcp_depths=depths(packet)) for packet in cohort]
        summaries[arm] = slots.summarize(arm, proposals[arm], scores[arm], SIZE)
        add_summary_stats(summaries[arm], proposals[arm], scores[arm])

    exact_open = theory["exact_opening"]["decimal"]
    both_depths = theory["fourth_bank_fork_union_bounds"]["both"]["decimal"]
    for arm in BANKS:
        summary = summaries[arm]
        lower = occupancy.acceptance_lower(N, summary["available_accepts"])
        summary["acceptance_99_5pct_lower"] = lower
        if lower > 0:
            summary["accepted_forks_both_upper"] = min(1.0, both_depths / lower)
            if arm == "independent":
                upper = min(1.0, exact_open / lower)
                summary["accepted_opening_upper"] = upper
                summary["at_least_16_joint_in_256_probability_upper"] = (
                    occupancy.binomial_at_least(SIZE, 16, upper)
                )

    receipt = {"seed_heads": HEADS, "seed_banks": BANKS, "seed_matched": 840203,
               "late_menu_per_packet": slots.eligible_menu(), "summary": summaries,
               "theory": theory, "packets": sealed, "scores": scores,
               "proposals": {arm: [[p["inventory"], p["opening"]] for p in records]
                             for arm, records in proposals.items()}}
    (slots.RESULTS / "followups.json").write_text(json.dumps(receipt, separators=(",", ":")) + "\n")
    print(json.dumps({"summary": summaries, "theory": theory, "packets": sealed}, indent=2))


if __name__ == "__main__":
    main()
