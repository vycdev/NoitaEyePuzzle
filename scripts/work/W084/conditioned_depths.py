"""Supply opening depths by design, then test the unchanged shared-tail law."""
from __future__ import annotations

from collections import Counter
import json
import random

import followups
import histogram_null
import slots
import tail
import topology

CAP = 32768


def profiles(rng):
    banks = [[slots.no_double(rng, width) for _ in range(4)] for width in slots.WIDTHS[:3]]
    draws = rng.sample(range(64), 5)
    prefixes = [banks[0][i // 16] + banks[1][i // 4 % 4] + banks[2][i % 4] for i in draws]
    if len(set(prefixes)) < len(prefixes):
        return None
    by_role = []
    for depth, prefix in zip((5, 1), prefixes):
        stem = slots.no_double(rng, depth)
        options = [v for v in range(slots.GLYPHS) if v != stem[-1]]
        forks = rng.sample(options, 3)
        by_role.extend(prefix + stem + bytes([v]) + slots.no_double(rng, 6 - depth, v) for v in forks)
    by_role.extend(prefix + slots.no_double(rng, 7) for prefix in prefixes[2:])
    body_indices = rng.sample(range(9), 9)
    out = [None] * 9
    for i, body in enumerate(body_indices):
        out[body] = by_role[i]
    roles = [(24, sorted(body_indices[:3])), (20, sorted(body_indices[3:6]))]
    return out, roles


def gather():
    heads = random.Random(840601)
    banks = random.Random(840602)
    placements = random.Random(840603)
    draws = Counter()
    direct = []
    for index in range(1, CAP + 1):
        draws["proposals"] += 1
        head = heads.randrange(slots.GLYPHS)
        openings = profiles(banks)
        if openings is None:
            draws["profile_collision"] += 1
            continue
        prefixes, roles = openings
        if any(head == p[0] or any(x == y for x, y in zip(p, p[1:])) for p in prefixes):
            draws["opening_double"] += 1
            continue
        dictionary = [slots.no_double(banks, banks.randint(8, 16)) for _ in range(16)]
        materialized = [slots.draw_tail(placements, p, n, dictionary)
                        for p, n in zip(prefixes, slots.LENGTHS)]
        if any(draw is None for draw in materialized):
            draws["tail_stall"] += 1
            continue
        bodies = [body for body, _ in materialized]
        if slots.inventory(head, bodies) != slots.GLYPHS:
            draws["missing_inventory"] += 1
            continue
        record = slots.packet_record(index, head, bodies)
        record["depth_groups"] = roles
        direct.append(record)
        if len(direct) == slots.SIZE:
            break
    return draws, direct


def grade(record, position):
    row = dict(slots.describe(record), lcp_depths=followups.depths(record))
    assert {20, 24} <= set(row["lcp_depths"])
    assert row["adjacent_doubles"] == 0
    assert sorted(tuple(group) for _, group in record["depth_groups"]) == row["groups"]

    bodies = [bytes(body) for body in record["bodies"]]
    all_pairs, zeros, _ = tail.tails_scan(bodies)
    if position < 16:
        assert tail.diagonal_zero_pairs(bodies) == set(zeros)
    tail.validate_witnesses(bodies, zeros)
    assert all_pairs == {(i, j) for i, j, _ in row["pair_witnesses"]}
    nonliteral = {(i, j) for i, j, hits in row["pair_witnesses"] if "nonliteral" in hits}
    assert set(zeros) <= nonliteral
    graph, linked = topology.identify(nonliteral, row["groups"])
    assert (graph, linked) == topology.exhaustive(nonliteral, row["groups"])
    row.update({"zero_pairs": len(zeros), "graph": graph, "graph_linked": linked,
                "sharp_hit": linked and len(zeros) >= 7})
    return row


def main():
    draws, direct = gather()
    cohorts = {"conditioned_direct": direct, "conditioned_renamed": [], "conditioned_histogram": []}
    rename_rng = random.Random(840604)
    null_rng = random.Random(840605)
    caps = Counter()
    for parent in direct:
        bodies = list(map(bytes, parent["bodies"]))
        relettered, calls = tail.renamed_packet(parent, bodies, rename_rng)
        draws["renames"] += calls
        if relettered is None:
            caps["rename"] += 1
        else:
            tail.validate(parent, relettered)
            renamed = slots.packet_record(parent["proposal"], parent["head"], relettered)
            renamed["depth_groups"] = parent["depth_groups"]
            cohorts["conditioned_renamed"].append(renamed)
        matched, calls, _ = histogram_null.match(parent, null_rng)
        draws["null_draws"] += sum(calls)
        if matched is None:
            caps["histogram"] += 1
        else:
            matched["depth_groups"] = parent["depth_groups"]
            cohorts["conditioned_histogram"].append(matched)

    scores = {}
    summary = {}
    for arm, cohort in cohorts.items():
        scores[arm] = [grade(record, pos) for pos, record in enumerate(cohort)]
        rows = scores[arm]
        proposed = [{"inventory": slots.GLYPHS, "opening": True} for _ in rows]
        summary[arm] = slots.summarize(arm, proposed, rows)
        summary[arm].update({
            "three_nonliteral_joint": sum(row["nonliteral_late"] for row in rows),
            "three_zero_pairs": sum(row["zero_pairs"] >= 3 for row in rows),
            "seven_zero_pairs": sum(row["zero_pairs"] >= 7 for row in rows),
            "graph": sum(row["graph"] for row in rows),
            "graph_linked": sum(row["graph_linked"] for row in rows),
            "sharp_hit": sum(row["sharp_hit"] for row in rows),
        })

    parent_pairs = {r["proposal"]: [(a, b) for a, b, _ in r["pair_witnesses"]]
                    for r in scores["conditioned_direct"]}
    assert all([(a, b) for a, b, _ in r["pair_witnesses"]] == parent_pairs[r["proposal"]]
               for r in scores["conditioned_renamed"])
    sealed = slots.seal_packets("conditioned_depths", cohorts)
    receipt = {"seeds": [840601, 840602, 840603, 840604, 840605], "cap": CAP,
               "generator_counts": draws, "control_caps": caps, "summary": summary,
               "independent_zero_pair_classifications_per_complete_arm": 16 * 36,
               "packets": sealed, "scores": scores}
    (slots.RESULTS / "conditioned_depths.json").write_text(json.dumps(receipt, separators=(",", ":")) + "\n")
    print(json.dumps({k: v for k, v in receipt.items() if k != "scores"}, indent=2))


if __name__ == "__main__":
    main()
