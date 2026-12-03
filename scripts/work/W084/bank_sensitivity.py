"""Nested shared banks test the availability/reuse tradeoff on fresh packets."""
from __future__ import annotations

import json
import random

import followups
import slots

BANK_SIZES = (16, 24, 32, 64)
PROPOSALS = 12288


def gather():
    heads = random.Random(840401)
    banks = random.Random(840402)
    profiles = random.Random(840403)
    placement = {n: random.Random(840410 + n) for n in BANK_SIZES}
    totals = {n: [] for n in BANK_SIZES}
    packets = {n: [] for n in BANK_SIZES}
    for proposal in range(1, PROPOSALS + 1):
        head = heads.randrange(slots.GLYPHS)
        opening_bank, master_bank = slots.banks(banks, max(BANK_SIZES))
        choices = followups.profile_choices(profiles)
        for size in BANK_SIZES:
            tail_bank = master_bank[:size]
            draw = slots.slot_packet(placement[size], opening_bank, tail_bank, choices)
            if draw is None:
                totals[size].append({"inventory": None, "opening": False})
                continue
            bodies, trace = draw
            support = slots.inventory(head, bodies)
            opening = len(slots.opening_groups(bodies)) >= 2
            totals[size].append({"inventory": support, "opening": opening})
            if support == slots.GLYPHS and len(packets[size]) < slots.SIZE:
                record = slots.packet_record(proposal, head, bodies, tail_bank, trace)
                record["tail_bank_size"] = size
                packets[size].append(record)
    return totals, packets


def main():
    totals, packets = gather()
    sealed = slots.seal_packets("banks", packets)
    summaries, scores = {}, {}
    for size, cohort in packets.items():
        scores[size] = [dict(slots.describe(packet), lcp_depths=followups.depths(packet))
                        for packet in cohort]
        summaries[size] = slots.summarize(f"bank_{size}", totals[size], scores[size])
        followups.add_summary_stats(summaries[size], totals[size], scores[size])
        exact = [r for r in scores[size] if sum(len(g) == 3 for g in r["groups"]) >= 2]
        summaries[size]["exact_three_joint"] = sum(row["late"] for row in exact)
        summaries[size]["exact_three_opening"] = len(exact)
    receipt = {"sizes": BANK_SIZES, "proposal_cap_per_cell": PROPOSALS,
               "seeds": {"heads": 840401, "banks": 840402, "profiles": 840403,
                         "placement": {n: 840410 + n for n in BANK_SIZES}},
               "late_menu_per_packet": slots.eligible_menu(), "summary": summaries,
               "packets": sealed, "scores": scores}
    (slots.RESULTS / "banks.json").write_text(json.dumps(receipt, separators=(",", ":")) + "\n")
    print(json.dumps({k: v for k, v in receipt.items() if k != "scores"}, indent=2))


if __name__ == "__main__":
    main()
